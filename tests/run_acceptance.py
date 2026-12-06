"""一键复现工程验收；只操作项目内生成目录，不触碰个人知识空间。"""
import json
import subprocess
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PY=sys.executable
WS=ROOT/'fixtures'/'demo-installed.json'

def run(*args):
    p=subprocess.run([PY,*map(str,args)],capture_output=True,text=True,encoding='utf-8')
    print(p.stdout.strip())
    if p.returncode:
        print(p.stderr,file=sys.stderr);raise SystemExit(p.returncode)
    return json.loads(p.stdout) if p.stdout.strip().startswith('{') else None

run(ROOT/'fixtures'/'build_demo.py')
WS.unlink(missing_ok=True)
run(ROOT/'scripts'/'workspace.py','import','--input',ROOT/'fixtures'/'demo-workspace.json','--workspace',WS)
run(ROOT/'scripts'/'workspace.py','apply','--workspace',WS,'--patch',ROOT/'fixtures'/'incremental-index.patch.json')
run(ROOT/'scripts'/'workspace.py','render','--workspace',WS,'--out',ROOT/'demo')
run(ROOT/'tests'/'browser_e2e.py')
run(ROOT/'scripts'/'workspace.py','apply','--workspace',WS,'--patch',ROOT/'demo'/'evidence'/'browser.patch.json')
run(ROOT/'scripts'/'workspace.py','render','--workspace',WS,'--out',ROOT/'demo')
run(ROOT/'scripts'/'build_design_system.py')
run(ROOT/'tests'/'browser_design.py')
run(ROOT/'scripts'/'workspace.py','audit','--workspace',WS)
run(ROOT/'fixtures'/'build_stress.py')
run(ROOT/'tests'/'browser_perf.py')
p=subprocess.run([PY,'-m','unittest','discover','-s',str(ROOT/'tests'),'-v'],capture_output=True,text=True,encoding='utf-8')
print(p.stderr)
if p.returncode:raise SystemExit(p.returncode)
print('ACCEPTANCE COMPLETE: unit + browser + performance + incremental + attempt merge')
