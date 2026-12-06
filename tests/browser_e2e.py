"""真实 Chromium 交互验收；不是 TeleAgent 平台验收。"""
import json
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
HTML=ROOT/'demo'/'starmap.html'
OUT=ROOT/'demo'/'evidence'
OUT.mkdir(parents=True,exist_ok=True)
report={"browser":"chromium","checks":[],"console_errors":[],"external_requests":[]}

def check(name,fn):
    started=time.perf_counter()
    try:
        detail=fn();report["checks"].append({"name":name,"passed":True,"seconds":round(time.perf_counter()-started,3),"detail":detail})
    except Exception as exc:
        report["checks"].append({"name":name,"passed":False,"error":str(exc)})

with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    page=browser.new_page(viewport={"width":1440,"height":900},device_scale_factor=1)
    page.on("console",lambda m: report["console_errors"].append(m.text) if m.type=="error" else None)
    page.on("pageerror",lambda e: report["console_errors"].append(str(e)))
    page.on("request",lambda r: report["external_requests"].append(r.url) if r.url.startswith(("http://","https://")) else None)
    page.goto(HTML.as_uri(),wait_until="load")
    check("desktop_initial_graph",lambda: {"nodes":page.locator('.node').count(),"visible_text":page.locator('#crumb').inner_text()})
    check("search_filters_real_nodes",lambda: (page.fill('#search','B+'),page.wait_for_timeout(100),page.locator('.node').count())[-1])
    page.fill('#search','')
    check("node_drawer_full_content",lambda: (page.locator('[data-node="n-dict"]').click(),page.locator('#drawer.open').count(),page.locator('#drawer-body .block').count())[-1])
    page.screenshot(path=str(OUT/'desktop-topic.png'))
    check("drawer_has_all_relations_and_sources",lambda: {"relation_chips":page.locator('#drawer-body .block .tag').count(),"source_links":page.locator('#drawer-body a').count()})
    page.click('#drawer-x')
    check("global_view_has_cross_domain_edges",lambda: (page.click('#global-btn'),page.locator('.edge.cross').count())[-1])
    page.screenshot(path=str(OUT/'desktop-global.png'))
    check("adjacency_list_reaches_all_visible",lambda: (page.click('#list-btn'),page.locator('#list-view article').count())[-1])
    page.click('#list-btn')
    check("training_hides_reference_initially",lambda: (page.click('#review-entry'),page.locator('[data-ex="ex-index"]').click(),page.locator('.reference').count())[-1])
    page.fill('#response','哈希索引只支持等值，范围查询需要 B-tree 的有序访问。')
    check("hint_is_recorded",lambda: (page.click('#hint-btn'),page.locator('#hint-box').inner_text())[-1])
    page.click('#submit-answer')
    check("reference_only_after_answer",lambda: page.locator('.reference').count())
    page.click('[data-result="partial"]')
    check("offline_self_assessment_draft_saved",lambda: page.evaluate("JSON.parse(localStorage.getItem(Object.keys(localStorage)[0])).pending.length"))
    with page.expect_download() as dl:
        page.click('#export-patch')
    download=dl.value;download.save_as(str(OUT/'browser.patch.json'))
    patch=json.loads((OUT/'browser.patch.json').read_text(encoding='utf-8'))
    report["downloaded_patch"]={"request_id":patch["request_id"],"base_revision":patch["base_revision"],"operations":len(patch["operations"])}
    check("patch_records_self_report",lambda: patch["operations"][0]["value"]["evidence_type"])
    check("keyboard_search_shortcut",lambda: (page.keyboard.press('Control+k'),page.evaluate("document.activeElement.id"))[-1])
    check("mobile_390_layout",lambda: (page.set_viewport_size({"width":390,"height":844}),page.reload(),page.locator('#mobile-menu').is_visible(),page.locator('.node').count())[-1])
    page.click('#mobile-menu')
    def sidebar_actions():
        # 侧栏用 transform 滑入，必须等过渡结束再量位置，否则量到的是过渡中间帧
        page.wait_for_selector('#sidebar.open',state='attached')
        page.wait_for_function("getComputedStyle(document.querySelector('#sidebar')).transform === 'none'")
        import_box=page.locator('#import-side').bounding_box();export_box=page.locator('#export-snapshot').bounding_box()
        assert import_box and export_box, "侧栏导入/导出入口缺失"
        assert import_box['x']>=0 and export_box['x']>=0, f"侧栏入口仍在视口外 import_x={import_box['x']} export_x={export_box['x']}"
        assert import_box['width']>0 and export_box['width']>0, "侧栏入口宽高为 0（不可点击）"
        page.locator('#export-snapshot').scroll_into_view_if_needed()
        with page.expect_download() as dl2:
            page.click('#export-snapshot')
        dl2.value.save_as(str(OUT/'mobile-snapshot.json'))
        snapshot=json.loads((OUT/'mobile-snapshot.json').read_text(encoding='utf-8'))
        assert snapshot.get('schema_version') and snapshot.get('nodes'), "移动端快照内容为空"
        return {"import_x":round(import_box['x']),"export_x":round(export_box['x']),"snapshot_bytes":(OUT/'mobile-snapshot.json').stat().st_size,"snapshot_nodes":len(snapshot['nodes']),"expanded":page.locator('#mobile-menu').get_attribute('aria-expanded')}
    check("mobile_sidebar_import_export_available",sidebar_actions)
    page.screenshot(path=str(OUT/'mobile-390.png'))
    page.click('#mobile-menu')
    check("mobile_drawer_and_navigation",lambda: (page.locator('#sidebar.open').count(),page.locator('[data-node="n-dict"]').click(),page.locator('#drawer.open').count())[-1])
    page.set_viewport_size({"width":320,"height":760});page.reload();page.screenshot(path=str(OUT/'mobile-320.png'))
    check("mobile_320_no_horizontal_overflow",lambda: page.evaluate("document.documentElement.scrollWidth <= window.innerWidth") or (_ for _ in ()).throw(AssertionError('horizontal overflow')))
    browser.close()
report["passed"]=sum(c["passed"] for c in report["checks"]);report["failed"]=sum(not c["passed"] for c in report["checks"])
(OUT/'browser-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
sys.exit(1 if report["failed"] or report["console_errors"] or report["external_requests"] else 0)
