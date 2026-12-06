"""生成与产品共用 CSS 的离线设计规范页。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOKENS = json.loads((ROOT / "assets" / "design-tokens.json").read_text(encoding="utf-8"))
CSS = (ROOT / "assets" / "viewer.css").read_text(encoding="utf-8")


def swatch(name, value):
    return f'<div class="swatch"><div class="swatch-color" style="background:{value}"></div><div class="swatch-label">{name}<br>{value}</div></div>'


def build():
    colors = "".join(swatch(k, v) for k, v in TOKENS["color"].items())
    spacing = "".join(f'<div class="spec-card"><div style="width:{v};height:14px;background:var(--color-accent);border-radius:3px"></div><h3 style="margin-top:12px">{k} · {v}</h3></div>' for k, v in TOKENS["space"].items())
    radii = "".join(f'<div class="spec-card"><div style="width:72px;height:52px;border:1px solid var(--color-accent);border-radius:{v};background:var(--color-accent-soft)"></div><h3 style="margin-top:12px">{k} · {v}</h3></div>' for k, v in TOKENS["radius"].items())
    html = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>忆星图 · 设计规范系统 2.0</title><style>{CSS}
.token-code{{font:11px/1.6 var(--font-mono);color:var(--color-ink-secondary);word-break:break-all}}
.spec-component{{min-height:150px}}
.spec-sample-node{{padding:16px;border:1px solid var(--color-border);border-left:4px solid var(--color-domain-2);border-radius:12px;background:var(--color-surface-raised);box-shadow:var(--shadow-sm)}}
.spec-sample-node small{{color:var(--color-domain-2);font-weight:700;letter-spacing:.08em}}
.spec-sample-node h3{{margin:6px 0;font-size:15px}}
.spec-sample-node p{{margin:0;color:var(--color-muted);font-size:12px}}
.spec-toolbar{{display:flex;gap:6px;padding:5px;border:1px solid var(--color-border);border-radius:10px;background:var(--color-surface);width:max-content}}
.spec-demo-row{{display:flex;gap:8px;flex-wrap:wrap;align-items:center}}
</style></head><body><main class="spec-page"><div class="spec-shell">
<header class="spec-hero"><div class="modal-kicker">STARMAP DESIGN SYSTEM · V2.0.0</div><h1>让复杂知识，<br>安静地被理解。</h1><p>忆星图个人知识空间的设计语言：安静承载复杂、证据优先、多入口访问、保存状态透明。本页面与产品共用同一套设计令牌。</p><div class="row"><a class="btn primary" href="demo/starmap.html">打开产品样例</a><a class="btn" href="DESIGN-SYSTEM.md">阅读完整规范</a></div></header>
<section class="spec-section"><h2>01 · 设计原则</h2><p>不是装饰规则，而是产品做决策时的优先级。</p><div class="spec-grid"><article class="spec-card"><h3>安静地承载复杂</h3><p>关系线保持低对比，实体、当前路径和主动作拥有最高视觉优先级。</p></article><article class="spec-card"><h3>证据优先于成绩</h3><p>区分未评估、自评、提示后作答、独立通过与延迟通过，不用单个分数制造确定感。</p></article><article class="spec-card"><h3>同一事实，多种入口</h3><p>画布探索关系，详情深入阅读，邻接列表完整访问，训练验证回忆。</p></article><article class="spec-card"><h3>保存状态透明</h3><p>本地草稿、已导出与已合并是不同状态，界面必须使用不同文案。</p></article></div></section>
<section class="spec-section"><h2>02 · 颜色令牌</h2><p>运行时以 viewer.css 的 :root 为准；本页展示机器可读镜像。</p><div class="swatches">{colors}</div></section>
<section class="spec-section"><h2>03 · 字体与排版</h2><div class="spec-card"><div class="type-row"><small>DISPLAY · 46 / 1.15</small><div style="font-size:38px;font-weight:700;letter-spacing:-.03em">知识需要被连接</div></div><div class="type-row"><small>H1 · 25 / 1.3</small><div style="font-size:25px;font-weight:680">Python 字典</div></div><div class="type-row"><small>BODY · 14 / 1.85</small><div>字典把可哈希的键映射到值。常见操作包括查询、插入、删除，遍历顺序与字典推导式。</div></div><div class="type-row"><small>CODE · 12 / 1.75</small><code class="token-code">counts = {{}}<br>for ch in text: counts[ch] = counts.get(ch, 0) + 1</code></div></div></section>
<section class="spec-section"><h2>04 · 间距与圆角</h2><p>4px 基础网格；相关元素 8–12px，无关模块 20–32px。</p><div class="spec-grid">{spacing}</div><div class="spec-grid" style="margin-top:16px">{radii}</div></section>
<section class="spec-section"><h2>05 · 组件状态</h2><div class="spec-grid"><article class="spec-card spec-component"><h3>按钮</h3><div class="spec-demo-row"><button class="btn primary">开始训练</button><button class="btn">导入快照</button><button class="btn" disabled>不可用</button></div><p style="margin-top:12px">默认 / 悬停 / 按压 / 焦点 / 禁用</p></article><article class="spec-card spec-component"><h3>视图切换</h3><div class="seg"><button>全局</button><button class="active">专题</button></div><p style="margin-top:12px">当前状态必须有文字与 aria-pressed。</p></article><article class="spec-card spec-component"><h3>领域节点</h3><div class="spec-sample-node"><small>CONCEPT</small><h3>B-tree 索引</h3><p>保持键有序，支持范围扫描与前缀定位。</p></div></article><article class="spec-card spec-component"><h3>证据状态</h3><div class="evidence-box" style="margin:0"><b>个人学习证据</b><br>未评估。浏览知识不等于已经掌握。</div></article><article class="spec-card spec-component"><h3>提示反馈</h3><div class="hint" style="margin:0">提示 1：先区分键定位与有序访问。</div></article><article class="spec-card spec-component"><h3>画布工具</h3><div class="spec-toolbar"><button class="control" aria-label="放大">+</button><button class="control" aria-label="缩小">−</button><button class="control" aria-label="适应画布">⤢</button></div></article></div></section>
<section class="spec-section"><h2>06 · 表单与训练</h2><div class="spec-card"><label for="spec-answer"><b>独立作答</b></label><p>先写下答案，不要参考其他节点。提交后才会显示参考答案。</p><textarea id="spec-answer" class="answer" placeholder="在这里练习输入状态…"></textarea><div class="row"><button class="btn">请求提示</button><button class="btn primary">提交自评</button></div></div></section>
<section class="spec-section"><h2>07 · 空状态与同步</h2><div class="spec-grid"><article class="spec-card"><h3>空知识空间</h3><p>说明下一步，给出自然语言示例，不展示伪造节点或假进度。</p></article><article class="spec-card"><h3>未同步草稿</h3><div class="sync pending" style="margin:0;padding-top:12px">未同步 · 2 项本地草稿</div><p style="margin-top:12px">颜色 + 文字 + 数量，不能只靠颜色。</p></article><article class="spec-card"><h3>错误反馈</h3><div class="hint" style="margin:0">快照结构无效，未导入。原有工作区没有被修改。</div></article></div></section>
<section class="spec-section"><h2>08 · 响应式与无障碍</h2><div class="spec-note">桌面：252px 侧栏 + 自适应画布。≤900px：侧栏抽屉、全屏详情、底部弹层。≤380px：压缩品牌与按钮。所有交互支持键盘；节点可 Enter/Space；弹层焦点循环；尊重减少动态效果。</div><table class="spec-table" style="margin-top:16px"><thead><tr><th>检查项</th><th>标准</th></tr></thead><tbody><tr><td>正文对比度</td><td>≥ 4.5:1；大标题 ≥ 3:1</td></tr><tr><td>触控点击区</td><td>移动端 ≥ 40px</td></tr><tr><td>横向溢出</td><td>320px 视口不得产生</td></tr><tr><td>网络依赖</td><td>0 个外部请求</td></tr><tr><td>数据入口</td><td>所有关系可通过列表访问</td></tr></tbody></table></section>
<section class="spec-section"><h2>09 · 使用与治理</h2><div class="spec-note">新增页面复用 viewer.css 令牌与组件类。修改颜色、间距、圆角时同步 design-tokens.json。新增组件必须定义默认、悬停、焦点、禁用、空与错误状态，并完成桌面与移动端验收。完整规则见 DESIGN-SYSTEM.md。</div></section>
<footer class="spec-section"><p class="empty">忆星图 VNext · Design System 2.0.0 · 2026-12-04 · 离线可用，无外部字体或 CDN。</p></footer>
</div></main></body></html>'''
    for target in (ROOT / "design-system.html", ROOT / "demo" / "design-system.html"):
        page = html
        if target.parent.name == "demo":
            page = page.replace('href="demo/starmap.html"', 'href="starmap.html"').replace('href="DESIGN-SYSTEM.md"', 'href="../DESIGN-SYSTEM.md"')
        target.write_text(page, encoding="utf-8", newline="\n")
    return [str(ROOT / "design-system.html"), str(ROOT / "demo" / "design-system.html")]


if __name__ == "__main__":
    print("\n".join(build()))
