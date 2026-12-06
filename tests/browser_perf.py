"""100/150 与 500/800 真实 Chromium 负载测量。

压力夹具是**合成压测数据，不随技能包分发**（避免把大量结构相同的重复实体
打进面向用户的产物）。缺失时由 fixtures/build_stress.py 现场生成。
"""
import json,sys,time,subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from graph_core import read_json,atomic_json
from compile_view import compile_workspace
OUT=ROOT/'demo'/'evidence';OUT.mkdir(parents=True,exist_ok=True)
STRESS=ROOT/'fixtures'/'stress-500.json'
if not STRESS.exists():
    p=subprocess.run([sys.executable,str(ROOT/'fixtures'/'build_stress.py')],capture_output=True,text=True,encoding='utf-8')
    if p.returncode or not STRESS.exists():
        print(p.stdout,p.stderr,file=sys.stderr);raise SystemExit('压力夹具生成失败')
stress=read_json(STRESS)
small_ids={n['id'] for n in stress['nodes'][:100]}
small_edges=[{'id':f'e-s-{i}','from':f'n-{i%100}','to':f'n-{(i*7+13+(i//100)*37)%100}','type':'explains','predicate':'用于压力测试','reason':'合成关系','status':'confirmed','source_refs':['src-stress']} for i in range(150)]
small={**stress,'workspace_id':'stress-100','nodes':stress['nodes'][:100],'edges':small_edges}
small['revision']=1
atomic_json(ROOT/'fixtures'/'stress-100.json',small)
report={'environment':'Windows 11 / headless Chromium / Playwright Python','checks':[]}
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for name,workspace in [('100_150',ROOT/'fixtures'/'stress-100.json'),('500_800',ROOT/'fixtures'/'stress-500.json')]:
        out=OUT/name;compile_workspace(workspace,out)
        page=browser.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        start=time.perf_counter();page.goto((out/'starmap.html').as_uri(),wait_until='load');loaded=time.perf_counter()-start
        start=time.perf_counter();page.click('#global-btn');page.wait_for_timeout(100);global_ready=time.perf_counter()-start
        count=page.locator('.node').count();edge_count=page.locator('.edge').count()
        page.fill('#search','压力实体 499' if name=='500_800' else '压力实体 99');page.wait_for_timeout(80);search_count=page.locator('.node').count()
        page.fill('#search','');page.click('#list-btn');list_count=page.locator('#list-view article').count()
        cdp=page.context.new_cdp_session(page);cdp.send('Performance.enable');metrics=cdp.send('Performance.getMetrics')['metrics'];heap=next(m['value'] for m in metrics if m['name']=='JSHeapUsedSize')
        row={'fixture':name,'load_seconds':round(loaded,3),'global_ready_seconds':round(global_ready,3),'nodes':count,'edges':edge_count,'search_results':search_count,'list_reachable':list_count,'js_heap_mb':round(heap/1024/1024,2),'errors':errors,'target_under_2s':loaded<2}
        report['checks'].append(row);page.close()
    browser.close()
(OUT/'performance-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
sys.exit(1 if any(c['errors'] or c['nodes']!=(500 if c['fixture']=='500_800' else 100) or c['edges']!=(800 if c['fixture']=='500_800' else 150) for c in report['checks']) else 0)
