"""虚构数据平台探针：只探测当前执行环境，不冒充 TeleAgent。"""
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
report = {
    "tested_at": datetime.now(timezone.utc).isoformat(),
    "runtime": {"python": sys.version, "platform": platform.platform(), "executable": sys.executable},
    "teleagent_executable": shutil.which("TeleAgent") or shutil.which("teleagent"),
    "checks": [],
}

def check(name, fn):
    try:
        value = fn()
        report["checks"].append({"name": name, "passed": True, "result": value})
    except Exception as exc:
        report["checks"].append({"name": name, "passed": False, "error": str(exc)})

def attachments():
    """探测执行环境能否读取附件。

    待探测文件路径通过环境变量 STARMAP_PROBE_FILES 提供（分号分隔），
    不在代码中硬编码任何个人路径。未设置时返回 skipped，不视为失败。
    """
    raw = os.environ.get("STARMAP_PROBE_FILES", "").strip()
    if not raw:
        return {"skipped": True, "reason": "未设置 STARMAP_PROBE_FILES，跳过附件读取探测"}
    files = [Path(p.strip()) for p in raw.split(";") if p.strip()]
    return [{"path": p.name, "exists": p.is_file(), "bytes": p.stat().st_size if p.exists() else None} for p in files]

def write_read():
    p = ROOT / "probe-write.json"
    p.write_text(json.dumps({"probe": "fictional"}), encoding="utf-8")
    return json.loads(p.read_text(encoding="utf-8"))

def html_preview():
    p = ROOT / "probe.html"
    p.write_text("<!doctype html><meta charset='utf-8'><title>probe</title><button onclick='this.textContent=\"clicked\"'>probe</button>", encoding="utf-8")
    return {"path": str(p), "exists": p.is_file(), "browser_runtime": "not tested by this probe"}

def network():
    import urllib.request
    with urllib.request.urlopen("https://docs.python.org/3/library/stdtypes.html", timeout=10) as response:
        return {"http_status": response.status, "bytes_read": len(response.read(100))}

check("attachment_read", attachments)
check("workspace_write_read", write_read)
check("local_html_generation", html_preview)
check("network_retrieval", network)
_exe = sys.executable.lower()
_executor = "TeleAgent" if "teleagent" in _exe else ("WorkBuddy" if "workbuddy" in _exe else "本地执行器")
report["limitations"] = [
    f"当前执行器：{_executor}（按运行时路径识别）；PATH 中的 teleagent 可执行文件：{report['teleagent_executable'] or '未发现'}。",
    "Skill 安装/注册状态以平台技能列表为准；公开分享、公共调用与内嵌预览需单独实测，本探针不覆盖。",
    "HTML 预览与浏览器 JS 需单独实测，不能由本地文件生成推定平台支持。",
]
(ROOT / "platform-probe.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(report, ensure_ascii=False, indent=2))
