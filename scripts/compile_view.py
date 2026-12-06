"""固定模板 + 安全数据序列化 → 可重复构建的单文件离线 HTML。"""
import json
from pathlib import Path
from graph_core import GraphError, atomic_json, public_workspace, read_json, validate_workspace

ROOT = Path(__file__).resolve().parents[1]

def safe_json(data):
    return json.dumps(data, ensure_ascii=False, allow_nan=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")

def compile_workspace(workspace, out_dir, view=None):
    w = read_json(workspace)
    validate_workspace(w)
    css = (ROOT / "assets" / "viewer.css").read_text(encoding="utf-8")
    js = (ROOT / "assets" / "viewer.js").read_text(encoding="utf-8")
    data = public_workspace(w)
    if view:
        ids = {n["id"] for n in data["nodes"] if n["domain"] == view}
        data["nodes"] = [n for n in data["nodes"] if n["id"] in ids]
        data["edges"] = [e for e in data["edges"] if e["from"] in ids and e["to"] in ids]
    html = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>忆星图 · 知识空间</title><meta name="description" content="把学习、连接与真实作答变成可追溯的个人知识网络。"><meta name="theme-color" content="#f4f5f1"><style>__CSS__</style></head><body>
<a class="skip-link" href="#graph">跳到知识画布</a>
<div class="app">
<header class="topbar"><button class="control mobile-menu" id="mobile-menu" aria-label="打开主题导航" aria-expanded="false" aria-controls="sidebar">☰</button><div class="brand-lockup"><div class="brand-mark" aria-hidden="true"><svg width="22" height="22" viewBox="0 0 24 24" fill="none"><path d="M5 16.5 11.8 5l6.7 11.5M8.2 12h7.4" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/><circle cx="5" cy="16.5" r="2" fill="currentColor"/><circle cx="18.5" cy="16.5" r="2" fill="currentColor"/><circle cx="11.8" cy="5" r="1.8" fill="#9ed8ca"/></svg></div><div class="brand">忆<span>星图</span></div></div><div class="subtitle">知识实体网络 · 证据驱动</div><div class="spacer"></div><label class="search"><span class="search-icon" aria-hidden="true">⌕</span><input id="search" placeholder="搜索实体、别名…" aria-label="搜索实体"><kbd>Ctrl K</kbd></label><div class="seg" role="group" aria-label="知识视图"><button id="global-btn" aria-pressed="false">全局</button><button id="topic-btn" class="active" aria-pressed="true">专题</button></div><button class="control" id="list-btn" aria-pressed="false" title="切换到可访问的结构化列表">邻接列表</button><button class="control" id="import-file">导入快照</button><input type="file" id="import-input" accept="application/json" hidden><button class="btn primary" id="export-patch" title="导出尚未同步的作答与批注">导出补丁</button></header>
<aside class="sidebar" id="sidebar" aria-label="知识空间导航"><section class="space-card" aria-label="空间概览"><div class="space-card-top"><span aria-hidden="true">✦</span> 个人知识空间</div><h1 id="space-title">我的知识宇宙</h1><p id="space-description">让每一次学习，都连接到更大的图景。</p><div class="space-metrics"><div><strong id="metric-nodes">0</strong><span>知识实体</span></div><div><strong id="metric-domains">0</strong><span>知识领域</span></div><div><strong id="metric-due">0</strong><span>待复习</span></div></div></section><div class="side-title"><span>知识宇宙</span><span>领域</span></div><button class="domain active" id="all-domains"><span class="dot"></span>全部领域<span class="count" id="all-count">__NODES__</span></button><div id="domains"></div><div class="side-divider"></div><div class="side-title">学习与数据</div><section class="learning-card" aria-label="今日学习"><div class="eyebrow">TODAY · 主动提取</div><strong id="due-title">建立学习节奏</strong><p id="due-copy">先独立回忆，再核对答案。每次作答都会留下证据。</p><button class="btn" id="review-entry">开始训练</button></section><button class="side-action" id="export-snapshot"><span aria-hidden="true">↓</span>导出完整快照</button><button class="side-action" id="import-side"><span aria-hidden="true">↑</span>导入快照（预检）</button><button class="side-action" id="export-hints"><span aria-hidden="true">⌖</span>导出布局锚点</button><div class="sync" id="sync" role="status" aria-live="polite">本地快照</div></aside>
<main class="main" id="main"><div class="canvas-head"><div class="canvas-context"><div class="canvas-eyebrow">KNOWLEDGE CANVAS</div><div class="breadcrumb" id="crumb"></div></div><div class="legend"><select class="control" id="edge-filter" aria-label="关系筛选"></select><span class="chip level" id="level-chip">语义层级 · 概念</span><span class="chip">点击阅读</span><span class="chip">双击进入专题</span></div></div><div id="graph" role="application" aria-label="知识语义网络；也可使用邻接列表访问"></div><div id="list-view" class="list-view" style="display:none"></div><section class="empty-state" id="empty-state" aria-labelledby="empty-title"><div class="empty-state-inner"><div class="empty-orbit" aria-hidden="true"></div><h2 id="empty-title">你的知识宇宙，等待第一颗星</h2><p>把一段笔记、一节课或一个岗位要求交给智能体。它会提炼实体、建立关系，并为下一步学习留下入口。</p><button class="btn primary" id="empty-guide">查看开始方式</button><code>“把今天的索引学习加入我的个人知识空间”</code></div></section><div class="stats" id="stats" aria-live="polite"></div><div class="toolbar" role="group" aria-label="画布控制"><button id="zoom-in" aria-label="放大" title="放大">+</button><button id="zoom-out" aria-label="缩小" title="缩小">−</button><button id="fit" aria-label="适应画布" title="适应画布">⤢</button></div></main>
</div>
<div class="drawer-scrim" id="drawer-scrim"></div>
<aside class="drawer" id="drawer" aria-label="知识详情" aria-hidden="true"><div class="drawer-head" id="drawer-head"></div><div class="drawer-body" id="drawer-body"></div></aside>
<div class="modal-bg" id="modal" role="dialog" aria-modal="true" aria-labelledby="modal-title"><section class="modal"><button class="close" id="close-modal" aria-label="关闭">×</button><div class="modal-kicker">ACTIVE RECALL · 学习证据</div><h2 id="modal-title"></h2><div id="modal-body"></div></section></div>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<noscript><div class="spec-note" style="position:fixed;inset:auto 16px 16px;z-index:50">交互画布需要启用 JavaScript；也可直接读取同目录的 workspace.snapshot.json。</div></noscript>
<script id="workspace-data" type="application/json">__DATA__</script><script>__JS__</script></body></html>"""
    html = html.replace("__CSS__", css).replace("__DATA__", safe_json(data)).replace("__JS__", js).replace("__NODES__", str(len(w["nodes"])))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    html_path = out / "starmap.html"
    tmp = out / ".starmap.html.tmp"
    tmp.write_text(html, encoding="utf-8", newline="\n")
    tmp.replace(html_path)
    atomic_json(out / "workspace.snapshot.json", data)
    return {"status": "ok", "revision": w["revision"], "output_paths": [str(html_path.resolve()), str((out / "workspace.snapshot.json").resolve())],
            "network_requests": 0, "note": "外链仅在用户主动点击时打开；浏览器草稿需导出补丁后合并"}
