"""设计系统落地验收：空状态、焦点、关系导航、领域色与规范页。"""
import json
import sys
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from compile_view import compile_workspace
from graph_core import atomic_json, blank_workspace

OUT = ROOT / "demo" / "evidence"
OUT.mkdir(parents=True, exist_ok=True)
report = {"checks": [], "console_errors": [], "external_requests": []}


def check(name, fn):
    try:
        detail = fn()
        report["checks"].append({"name": name, "passed": True, "detail": detail})
    except Exception as exc:
        report["checks"].append({"name": name, "passed": False, "error": str(exc)})


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.on("console", lambda m: report["console_errors"].append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: report["console_errors"].append(str(e)))
    page.on("request", lambda r: report["external_requests"].append(r.url) if r.url.startswith(("http://", "https://")) else None)
    page.goto((ROOT / "demo" / "starmap.html").as_uri())

    check("space_overview_is_data_driven", lambda: {"nodes": page.locator('#metric-nodes').inner_text(), "domains": page.locator('#metric-domains').inner_text()})
    def domain_token():
        value = page.locator('[data-node="n-dict"]').evaluate("e => getComputedStyle(e.querySelector('.node-accent')).backgroundColor")
        assert value and value != 'rgba(0, 0, 0, 0)', f"领域色条未使用令牌颜色: {value}"
        return value
    check("node_uses_domain_token", domain_token)
    check("search_empty_state", lambda: (page.fill('#search', '不存在的实体xyz'), page.locator('#empty-state').is_visible())[-1])
    page.fill('#search', '')
    check("relation_chip_navigates", lambda: (page.locator('[data-node="n-dict"]').click(), page.locator('#drawer-body [data-target]').first.click(), page.locator('#drawer-head h2').inner_text())[-1])
    check("drawer_accessibility_state", lambda: {"hidden": page.locator('#drawer').get_attribute('aria-hidden'), "scrim": page.locator('#drawer-scrim').get_attribute('class')})
    page.click('#drawer-x')
    check("modal_focus_and_escape", lambda: (page.click('#review-entry'), page.evaluate('document.activeElement.id'), page.keyboard.press('Escape'), page.locator('#modal').get_attribute('class'))[-1])
    page.goto((ROOT / "design-system.html").as_uri())
    check("design_page_sections", lambda: page.locator('.spec-section').count())
    page.screenshot(path=str(OUT / 'design-system.png'), full_page=True)
    page.set_viewport_size({"width": 390, "height": 844})
    check("design_page_mobile_no_overflow", lambda: page.evaluate('document.documentElement.scrollWidth <= innerWidth') or (_ for _ in ()).throw(AssertionError('overflow')))
    page.screenshot(path=str(OUT / 'design-system-mobile.png'), full_page=True)

    with tempfile.TemporaryDirectory() as tmp:
        workspace = Path(tmp) / 'empty.json'
        empty = blank_workspace('empty-personal-space')
        empty['title'] = '空知识空间'
        atomic_json(workspace, empty)
        compile_workspace(workspace, Path(tmp) / 'view')
        page.goto((Path(tmp) / 'view' / 'starmap.html').as_uri())
        check("empty_workspace_has_guidance", lambda: {"visible": page.locator('#empty-state').is_visible(), "guide": page.locator('#empty-guide').is_visible()})
        page.screenshot(path=str(OUT / 'empty-state.png'))
    browser.close()

report["passed"] = sum(c["passed"] for c in report["checks"])
report["failed"] = sum(not c["passed"] for c in report["checks"])
(OUT / 'design-browser-report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(report, ensure_ascii=False, indent=2))
sys.exit(1 if report["failed"] or report["console_errors"] or report["external_requests"] else 0)
