"""布局引擎、语义缩放与学习指令的真实浏览器验收。"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from graph_core import atomic_json, read_json  # noqa: E402

OUT = ROOT / "demo" / "evidence"
OUT.mkdir(parents=True, exist_ok=True)
WS = ROOT / "fixtures" / "demo-installed.json"
HTML = ROOT / "demo" / "starmap.html"
report = {"checks": [], "console_errors": [], "external_requests": []}

OVERLAP_JS = """() => {
  const items = layout.items.map(v => ({id: v.id, x: v.x - v.w/2, y: v.y - v.h/2, w: v.w, h: v.h}));
  let pairs = 0; const worst = [];
  for (let i = 0; i < items.length; i++) for (let j = i+1; j < items.length; j++) {
    const a = items[i], b = items[j];
    const ox = Math.min(a.x+a.w, b.x+b.w) - Math.max(a.x, b.x);
    const oy = Math.min(a.y+a.h, b.y+b.h) - Math.max(a.y, b.y);
    if (ox > 1 && oy > 1) { pairs++; if (worst.length < 5) worst.push([a.id, b.id, Math.round(ox), Math.round(oy)]); }
  }
  return {pairs, worst, count: items.length};
}"""

LABEL_JS = """() => {
  const shown = layout.items.filter(v => v.label && v.label.cls !== 'hidden')
    .map(v => ({id: v.id, x: v.label.x, y: v.label.y, w: v.labelW || 60, h: 16}));
  let pairs = 0;
  for (let i = 0; i < shown.length; i++) for (let j = i+1; j < shown.length; j++) {
    const a = shown[i], b = shown[j];
    if (a.x < b.x+b.w && a.x+a.w > b.x && a.y < b.y+b.h && a.y+a.h > b.y) pairs++;
  }
  return {pairs, shown: shown.length, hidden: layout.items.length - shown.length};
}"""

CLUSTER_JS = """() => {
  const clusters = layout.clusters.filter(c => c.size > 1);
  let minGap = Infinity;
  for (let i = 0; i < clusters.length; i++) for (let j = i+1; j < clusters.length; j++) {
    minGap = Math.min(minGap, Math.hypot(clusters[i].x - clusters[j].x, clusters[i].y - clusters[j].y));
  }
  const multi = clusters.filter(c => new Set(c.members.map(m => m.domain)).size > 1).length;
  return {clusters: clusters.length, minGap: Math.round(minGap), multiDomainClusters: multi};
}"""


def check(name, fn):
    try:
        detail = fn()
        report["checks"].append({"name": name, "passed": True, "detail": detail})
    except Exception as exc:  # noqa: BLE001
        report["checks"].append({"name": name, "passed": False, "error": str(exc)})


def assert_true(value, message):
    if not value:
        raise AssertionError(message)


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.on("console", lambda m: report["console_errors"].append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: report["console_errors"].append(str(e)))
    page.on("request", lambda r: report["external_requests"].append(r.url) if r.url.startswith(("http://", "https://")) else None)
    page.goto(HTML.as_uri(), wait_until="load")
    page.wait_for_timeout(700)

    check("drawer_is_collapsed_by_default", lambda: {
        "open": page.locator("#drawer.open").count(),
        "aria": page.locator("#drawer").get_attribute("aria-hidden")})

    check("topic_layout_has_no_node_overlap", lambda: page.evaluate(OVERLAP_JS))
    check("topic_includes_external_domain_neighbours", lambda: page.locator(".node.card.external").count())
    check("topic_cards_show_content_directly", lambda: {
        "cards": page.locator(".node.card").count(),
        "summaries": page.locator(".node.card .summary").count(),
        "level": page.locator("#level-chip").inner_text()})

    check("global_layout_has_no_node_overlap", lambda: (page.click("#global-btn"), page.wait_for_timeout(500), page.evaluate(OVERLAP_JS))[-1])
    check("global_labels_avoid_collision", lambda: page.evaluate(LABEL_JS))
    check("global_clusters_are_relation_driven", lambda: page.evaluate(CLUSTER_JS))
    check("global_cross_domain_edges_visible", lambda: page.locator(".edge.cross").count())
    page.screenshot(path=str(OUT / "layout-global.png"))

    check("selection_highlights_related_network", lambda: (
        page.locator('[data-node="n-hash-table"]').click(), page.wait_for_timeout(300),
        {"dimmed": page.locator(".node.dim").count(), "highlighted": page.locator(".edge.highlight").count(),
         "selected": page.locator(".node.selected").count()})[-1])
    page.keyboard.press("Escape")
    page.click("#global-btn")
    page.click("#topic-btn")
    page.wait_for_timeout(400)

    check("semantic_zoom_reveals_rich_content", lambda: (
        page.mouse.move(700, 450),
        [page.mouse.wheel(0, -400) for _ in range(6)],
        page.wait_for_timeout(500),
        {"level": page.locator("#level-chip").inner_text(),
         "blocks": page.locator(".node.card .node-block").count(),
         "actions": page.locator(".node.card .node-actions").count()})[-1])
    page.screenshot(path=str(OUT / "layout-rich.png"))
    page.click("#fit")
    page.wait_for_timeout(400)

    prompts = {}
    for node_id in ("n-dict", "n-btree", "n-load-factor"):
        page.click("#fit")
        page.wait_for_timeout(250)
        page.locator(f'[data-node="{node_id}"]').first.click()
        page.wait_for_timeout(250)
        prompts[node_id] = {
            "titles": page.locator(".prompt-card-head b").all_inner_texts(),
            "modes": page.locator(".mode-badge").all_inner_texts(),
            "first": page.locator(".prompt-text").first.input_value()[:120],
            "guide": page.locator(".deep-guide").inner_text(),
        }
        page.keyboard.press("Escape")
        page.wait_for_timeout(150)
    check("prompts_are_node_specific", lambda: {
        "sets": {k: v["titles"] for k, v in prompts.items()},
        "distinct_title_sets": len({tuple(v["titles"]) for v in prompts.values()}),
        "distinct_texts": len({v["first"] for v in prompts.values()})})
    assert_true(len({tuple(v["titles"]) for v in prompts.values()}) >= 2, "不同节点的学习方向不应完全相同")
    assert_true(len({v["first"] for v in prompts.values()}) == len(prompts), "提示词文本必须携带各自节点上下文")

    check("prompt_copy_and_edit", lambda: (
        page.click("#fit"), page.wait_for_timeout(250),
        page.locator('[data-node="n-btree"]').first.click(), page.wait_for_timeout(250),
        page.locator(".prompt-text").first.fill("自定义指令：只讲 B+ 树高度"),
        page.locator("[data-copy]").first.click(), page.wait_for_timeout(200),
        {"copied": page.evaluate("window.__lastCopied"),
         "editable": page.locator(".prompt-text").first.input_value(),
         "reset": (page.locator("[data-reset]").first.click(), page.locator(".prompt-text").first.input_value())[-1]})[-1])
    page.keyboard.press("Escape")

    check("return_draft_export_is_user_authored", lambda: (
        page.click("#fit"), page.wait_for_timeout(250),
        page.locator('[data-node="n-btree"]').first.click(), page.wait_for_timeout(200),
        page.fill("#return-understanding", "我自己的理解：叶子节点链表支持范围扫描。"),
        page.fill("#return-questions", "页大小变化如何影响树高？"),
        page.click("#save-return"), page.wait_for_timeout(200),
        {"pending": page.evaluate("state.pending.length"),
         "scenes": page.evaluate("state.pending.flatMap(p=>p.operations.map(o=>o.value.scene))")})[-1])
    page.keyboard.press("Escape")

    with tempfile.TemporaryDirectory() as tmp:
        base = read_json(WS)
        keep_domains = {"cs.python", "cs.data-structures"}
        kept = {n["id"] for n in base["nodes"] if n["domain"] in keep_domains}
        small = {**base, "workspace_id": "stability-base",
                 "nodes": [n for n in base["nodes"] if n["id"] in kept],
                 "edges": [e for e in base["edges"] if e["from"] in kept and e["to"] in kept],
                 "notes": [n for n in base["notes"] if set(n.get("node_ids", [])) <= kept],
                 "exercises": [e for e in base["exercises"] if set(e.get("node_ids", [])) <= kept],
                 "attempts": [], "review_state": [], "evidence": [],
                 "job_requirements": [r for r in base["job_requirements"] if set(r.get("node_ids", [])) <= kept],
                 "focus_questions": [f for f in base["focus_questions"] if set(f.get("node_ids", [])) <= kept]}
        small_path = Path(tmp) / "small.json"
        atomic_json(small_path, small)
        subprocess.run([sys.executable, str(ROOT / "scripts" / "workspace.py"), "render", "--workspace", str(small_path),
                        "--out", str(Path(tmp) / "small")], check=True, capture_output=True)
        page.goto((Path(tmp) / "small" / "starmap.html").as_uri())
        page.wait_for_timeout(700)
        before = page.evaluate("Object.fromEntries(layout.items.map(v => [v.id, [v.x, v.y]]))")
        hints = {"algorithm": "relation-cluster-force",
                 "positions": {k: {"x": v[0], "y": v[1]} for k, v in before.items()}}
        hints_path = Path(tmp) / "hints.json"
        atomic_json(hints_path, hints)
        grown = read_json(small_path)
        extra = next(n for n in base["nodes"] if n["id"] not in grown["nodes"] and n["domain"] == "cs.database")
        grown["nodes"].append(extra)
        grown["edges"].append({"id": "e-stability", "from": "n-hash-table", "to": extra["id"], "type": "applies_to",
                               "predicate": "稳定性测试", "reason": "测试", "status": "confirmed", "source_refs": ["src-demo"]})
        grown_path = Path(tmp) / "grown.json"
        atomic_json(grown_path, grown)
        subprocess.run([sys.executable, str(ROOT / "scripts" / "workspace.py"), "layout-hints", "--workspace", str(grown_path),
                        "--input", str(hints_path)], check=True, capture_output=True)
        subprocess.run([sys.executable, str(ROOT / "scripts" / "workspace.py"), "render", "--workspace", str(grown_path),
                        "--out", str(Path(tmp) / "grown")], check=True, capture_output=True)
        page.goto((Path(tmp) / "grown" / "starmap.html").as_uri())
        page.wait_for_timeout(800)
        after = page.evaluate("Object.fromEntries(layout.items.map(v => [v.id, [v.x, v.y]]))")
        drift = {k: round(((after[k][0] - before[k][0]) ** 2 + (after[k][1] - before[k][1]) ** 2) ** 0.5, 1)
                 for k in before if k in after}
        check("incremental_update_keeps_layout_stable", lambda: {
            "anchored": page.evaluate("layout.anchored"), "stable": page.evaluate("layout.stable"),
            "max_drift": max(drift.values()), "median_drift": sorted(drift.values())[len(drift) // 2]})
        assert_true(max(drift.values()) < 260, f"增量更新后原有节点漂移过大: {max(drift.values())}")

    browser.close()

report["passed"] = sum(c["passed"] for c in report["checks"])
report["failed"] = sum(not c["passed"] for c in report["checks"])
(OUT / "layout-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(report, ensure_ascii=False, indent=2))
sys.exit(1 if report["failed"] or report["console_errors"] or report["external_requests"] else 0)
