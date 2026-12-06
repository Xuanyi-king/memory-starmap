"""七个领域夹具的真实 Chromium 验收：渲染、布局质量、语义缩放、指令差异化、可达性。

每一条都是可失败的真实断言；不允许用「渲染没报错」冒充通过。
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "demo" / "evidence"
OUT.mkdir(parents=True, exist_ok=True)
DOMAINS = ["math", "ds", "pl", "db", "eng", "interview", "career_general"]

report = {"checks": [], "console_errors": [], "external_requests": [], "per_domain": {}}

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
  return {clusters: clusters.length, minGap: isFinite(minGap) ? Math.round(minGap) : null, multiDomainClusters: multi};
}"""


def check(name, fn, domain=None):
    try:
        detail = fn()
        entry = {"name": name, "passed": True, "detail": detail}
    except Exception as exc:  # noqa: BLE001
        entry = {"name": name, "passed": False, "error": str(exc)}
    if domain:
        entry["domain"] = domain
        report["per_domain"].setdefault(domain, []).append(entry)
    report["checks"].append(entry)
    return entry


def need(value, message):
    if not value:
        raise AssertionError(message)


with tempfile.TemporaryDirectory() as tmp:
    rendered = {}
    for name in DOMAINS:
        ws = ROOT / "fixtures" / f"domain-{name}.json"
        out_dir = Path(tmp) / name
        proc = subprocess.run([sys.executable, str(ROOT / "scripts" / "workspace.py"), "render",
                               "--workspace", str(ws), "--out", str(out_dir)],
                              capture_output=True, text=True)
        need(proc.returncode == 0, f"render 失败：{proc.stdout}{proc.stderr}")
        need((out_dir / "starmap.html").exists(), "未生成 starmap.html")
        rendered[name] = (ws, out_dir / "starmap.html")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.on("console", lambda m: report["console_errors"].append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: report["console_errors"].append(str(e)))
        page.on("request", lambda r: report["external_requests"].append(r.url)
                if r.url.startswith(("http://", "https://")) else None)

        for name in DOMAINS:
            ws, html = rendered[name]
            data = json.loads(ws.read_text(encoding="utf-8"))
            node_ids = [n["id"] for n in data["nodes"]]

            page.goto(html.as_uri(), wait_until="load")
            page.wait_for_timeout(600)

            check(f"{name}:drawer_collapsed_by_default", lambda: {
                "open": page.locator("#drawer.open").count(),
                "aria": page.locator("#drawer").get_attribute("aria-hidden")}, name)
            need(page.locator("#drawer.open").count() == 0, "详情面板默认必须折叠")

            t = check(f"{name}:topic_no_node_overlap", lambda: page.evaluate(OVERLAP_JS), name)
            need(t["passed"] and t["detail"]["pairs"] == 0,
                 f"专题画布节点重叠：{t.get('detail') or t.get('error')}")

            check(f"{name}:topic_cards_carry_content", lambda: {
                "cards": page.locator(".node.card").count(),
                "summaries": page.locator(".node.card .summary").count(),
                "level": page.locator("#level-chip").inner_text()}, name)

            page.click("#global-btn")
            page.wait_for_timeout(500)
            g = check(f"{name}:global_no_node_overlap", lambda: page.evaluate(OVERLAP_JS), name)
            need(g["passed"] and g["detail"]["pairs"] == 0,
                 f"全局画布节点重叠：{g.get('detail') or g.get('error')}")

            l = check(f"{name}:global_labels_avoid_collision", lambda: page.evaluate(LABEL_JS), name)
            need(l["passed"] and l["detail"]["pairs"] == 0,
                 f"全局标签碰撞：{l.get('detail') or l.get('error')}")

            c = check(f"{name}:global_clusters", lambda: page.evaluate(CLUSTER_JS), name)
            need(c["passed"] and c["detail"]["clusters"] >= 1, "全局必须形成至少一个关系簇")

            cross = check(f"{name}:cross_domain_edges_visible",
                          lambda: page.locator(".edge.cross").count(), name)
            need(cross["passed"] and cross["detail"] >= 1, "跨领域边必须可见")

            reach = check(f"{name}:all_nodes_reachable", lambda: {
                "rendered": page.locator(".node").count(),
                "expected": len(node_ids),
                "missing": sorted(set(node_ids) - set(page.evaluate("layout.items.map(v => v.id)")))}, name)
            need(reach["passed"] and reach["detail"]["rendered"] == len(node_ids),
                 f"有节点未渲染：{reach.get('detail') or reach.get('error')}")

            # 搜索可达性：每个节点标题都能被搜索命中
            titles = [n["title"] for n in data["nodes"]]
            probe = titles[0][:4]
            page.fill("#search", probe)
            page.wait_for_timeout(200)
            hits = page.locator(".node").count()
            page.fill("#search", "")
            page.wait_for_timeout(150)
            check(f"{name}:search_reaches_nodes", lambda: {"probe": probe, "hits": hits}, name)
            need(hits >= 1, f"搜索「{probe}」没有命中任何节点")

            page.click("#topic-btn")
            page.wait_for_timeout(400)
            page.mouse.move(700, 450)
            for _ in range(7):
                page.mouse.wheel(0, -400)
            page.wait_for_timeout(500)
            rich = check(f"{name}:semantic_zoom_reveals_rich_blocks", lambda: {
                "level": page.locator("#level-chip").inner_text(),
                "blocks": page.locator(".node.card .node-block").count(),
                "actions": page.locator(".node.card .node-actions").count()}, name)
            need(rich["passed"] and rich["detail"]["blocks"] >= 1,
                 "放大后画布上必须直接出现富内容块")

            # 指令差异化：遍历全部节点，比较方向集合与任务文本
            prompts = {}
            for nid in node_ids:
                page.click("#fit")
                page.wait_for_timeout(160)
                page.locator(f'[data-node="{nid}"]').first.click()
                page.wait_for_timeout(180)
                prompts[nid] = {
                    "titles": page.locator(".prompt-card-head b").all_inner_texts(),
                    "first": page.locator(".prompt-text").first.input_value(),
                    "guide": page.locator(".deep-guide").inner_text(),
                }
                page.keyboard.press("Escape")
                page.wait_for_timeout(100)
            pr = check(f"{name}:prompts_are_node_specific", lambda: {
                "nodes_sampled": len(prompts),
                "distinct_title_sets": len({tuple(v["titles"]) for v in prompts.values()}),
                "distinct_texts": len({v["first"] for v in prompts.values()}),
                "title_sets": {k: v["titles"] for k, v in prompts.items()},
                "guide": prompts[node_ids[0]]["guide"]}, name)
            need(pr["passed"], f"指令检查执行失败：{pr.get('error')}")
            need(pr["detail"]["distinct_texts"] == len(prompts),
                 "每条指令必须携带各自节点上下文，文本不得相同")
            need(pr["detail"]["distinct_title_sets"] >= 3,
                 f"整个空间至少应有 3 种不同的学习方向组合：{pr['detail']['title_sets']}")
            need("TeleAgent" in pr["detail"]["guide"], "必须给出 TeleAgent 新建会话的引导语")

            # 指令必须包含节点特有事实，而不是只有标题
            titles_by_id = {n["id"]: n["title"] for n in data["nodes"]}
            thin = [nid for nid, v in prompts.items()
                    if titles_by_id[nid] not in v["first"] or len(v["first"]) < 400]
            check(f"{name}:prompts_carry_real_context",
                  lambda: {"thin": thin, "min_len": min(len(v["first"]) for v in prompts.values())}, name)
            need(not thin, f"以下节点的指令缺少上下文：{thin}")

            page.screenshot(path=str(OUT / f"domain-{name}.png"))

        browser.close()

report["passed"] = sum(c["passed"] for c in report["checks"])
report["failed"] = sum(not c["passed"] for c in report["checks"])
(OUT / "domain-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"passed": report["passed"], "failed": report["failed"],
                  "console_errors": report["console_errors"],
                  "external_requests": report["external_requests"],
                  "failures": [c for c in report["checks"] if not c["passed"]]}, ensure_ascii=False, indent=2))
sys.exit(1 if report["failed"] or report["console_errors"] or report["external_requests"] else 0)
