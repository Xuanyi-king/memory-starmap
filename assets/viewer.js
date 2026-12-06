/* 忆星图 VNext：关系驱动的知识网络 + 语义缩放专题画板 + 上下文学习指令。
   原生 SVG/DOM，无外部请求。浏览器仅持有临时草稿，导出补丁后才可提交。 */
const DATA = JSON.parse(document.getElementById('workspace-data').textContent);
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const nodeMap = new Map(DATA.nodes.map(n => [n.id, n]));
const byId = id => nodeMap.get(id);
const domainNames = { 'cs.python': 'Python 语言', 'cs.data-structures': '数据结构与机制', 'cs.database': '数据库与索引',
  'cs.systems': '系统与缓存', 'career.backend': '就业与验证', 'math.linear-algebra': '线性代数',
  'math.probability': '概率与统计', 'cs.algorithms': '算法与复杂度', 'lang.javascript': 'JavaScript 运行时',
  'eng.distributed': '工程与分布式', 'interview.review': '面试复盘', 'legacy.general': '迁移知识',
  'cs.datastructure': '数据结构', 'cs.concurrency': '并发与运行时', 'cs.ml': '机器学习', 'se.system': '系统设计',
  'career.interview': '面试复盘', 'career.general': '通用求职与政策', 'career.compliance': '就业权益与政策',
  'career.expression': '结构化面试表达' };
const domainLabel = d => domainNames[d] || d;
const state = { mode: 'topic', domain: null, selected: null, scale: 1, x: 0, y: 0, level: 1, edgeFilter: 'all',
  search: '', pending: [], list: false, hintLevel: 0, autoFit: true, drawerOpen: false, currentExercise: null };
let layout = null, edgeEls = [], nodeEls = new Map(), stageEl, edgesEl, nodesEl, graphEl;
const draftKey = `starmap-draft-${DATA.workspace_id}-${DATA.revision}`;
const LEVELS = ['结构', '概念', '富内容', '详情'];
const LEVEL_AT = [0.42, 0.8, 1.3];

/* ---------- 确定性工具 ---------- */
function hash32(str) { let h = 2166136261; for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function color(i) { return getComputedStyle(document.documentElement).getPropertyValue('--color-domain-' + (i % 6 + 1)).trim() || '#26796e'; }
const domainOrder = [...new Set(DATA.nodes.map(n => n.domain))];
const domainColor = d => color(Math.max(0, domainOrder.indexOf(d)));
function toast(msg) { const el = $('#toast'); el.textContent = msg; el.classList.add('show'); clearTimeout(toast.timer); toast.timer = setTimeout(() => el.classList.remove('show'), 3200); }
function saveDraft() { const count = state.pending.length; try { localStorage.setItem(draftKey, JSON.stringify({ pending: state.pending, at: new Date().toISOString() })); $('#sync').textContent = `未同步 · ${count} 项本地草稿`; } catch { $('#sync').textContent = '未同步 · 浏览器禁用本地存储，请及时导出'; } $('#sync').classList.toggle('pending', count > 0); }
function dueItems() { const now = Date.now(); return DATA.review_state.filter(r => !r.due || new Date(r.due).getTime() <= now); }
function stateName(s) { return { unassessed: '未评估', needs_support: '需加强', demonstrated: '本题独立通过', demonstrated_delayed: '延迟独立通过' }[s] || s; }

/* ---------- 图结构与权重 ---------- */
function edgeWeight(e) { return e.status === 'candidate' ? 0.35 : 1; }
function buildGraph(nodes, edges) {
  const ids = new Set(nodes.map(n => n.id));
  const adj = new Map(nodes.map(n => [n.id, new Map()]));
  const deg = new Map(nodes.map(n => [n.id, 0]));
  const used = [];
  for (const e of edges) {
    if (!ids.has(e.from) || !ids.has(e.to)) continue;
    const w = edgeWeight(e);
    adj.get(e.from).set(e.to, (adj.get(e.from).get(e.to) || 0) + w);
    adj.get(e.to).set(e.from, (adj.get(e.to).get(e.from) || 0) + w);
    deg.set(e.from, deg.get(e.from) + w);
    deg.set(e.to, deg.get(e.to) + w);
    used.push(e);
  }
  return { adj, deg, edges: used };
}
function importance(n, deg) {
  const d = deg.get(n.id) || 0;
  const focus = (DATA.focus_questions || []).some(f => (f.node_ids || []).includes(n.id)) ? 2.5 : 0;
  const ex = DATA.exercises.some(e => e.node_ids.includes(n.id)) ? 1.2 : 0;
  const blocks = Math.min(3, (n.blocks || []).length) * 0.4;
  return d + focus + ex + blocks;
}

/* ---------- 关系驱动聚类（贪心模块度，确定性） ---------- */
function detectClusters(nodes, g) {
  const m = g.edges.reduce((s, e) => s + edgeWeight(e), 0);
  const comm = new Map(nodes.map(n => [n.id, n.id]));
  if (!m) return comm;
  const tot = new Map(nodes.map(n => [n.id, g.deg.get(n.id) || 0]));
  const order = nodes.map(n => n.id).sort();
  const gain = (id, cid) => {
    let w = 0;
    for (const [o, wv] of g.adj.get(id)) if (comm.get(o) === cid) w += wv;
    return w - (tot.get(cid) || 0) * (g.deg.get(id) || 0) / (2 * m);
  };
  let improved = true, rounds = 0;
  while (improved && rounds < 12) {
    improved = false; rounds++;
    for (const id of order) {
      const cur = comm.get(id), ki = g.deg.get(id) || 0;
      tot.set(cur, (tot.get(cur) || 0) - ki);
      let best = cur, bestGain = gain(id, cur);
      const seen = new Set([cur]);
      for (const [o] of g.adj.get(id)) {
        const oc = comm.get(o);
        if (seen.has(oc)) continue;
        seen.add(oc);
        const gv = gain(id, oc);
        if (gv > bestGain + 1e-9) { bestGain = gv; best = oc; }
      }
      comm.set(id, best);
      tot.set(best, (tot.get(best) || 0) + ki);
      if (best !== cur) improved = true;
    }
  }
  // 孤立小簇并入边权最高的邻居簇，避免出现无意义的游离点。
  const size = new Map();
  for (const [, c] of comm) size.set(c, (size.get(c) || 0) + 1);
  for (const id of order) {
    const c = comm.get(id);
    if ((size.get(c) || 0) > 1) continue;
    let best = null, bw = 0;
    for (const [o, wv] of g.adj.get(id)) { if (comm.get(o) !== c && wv > bw) { bw = wv; best = comm.get(o); } }
    if (best) { comm.set(id, best); size.set(c, 0); size.set(best, (size.get(best) || 0) + 1); }
  }
  return comm;
}

/* ---------- 力导向布局（网格加速 + 碰撞消解 + 锚点稳定） ---------- */
function resolveCollisions(nodes, gap, passes) {
  let maxDim = 0;
  for (const n of nodes) maxDim = Math.max(maxDim, n.w, n.h);
  const cell = Math.max(120, maxDim + gap);
  for (let p = 0; p < passes; p++) {
    const grid = new Map();
    for (const n of nodes) {
      const key = Math.floor(n.x / cell) + ',' + Math.floor(n.y / cell);
      let arr = grid.get(key); if (!arr) { arr = []; grid.set(key, arr); } arr.push(n);
    }
    for (const n of nodes) {
      const cx = Math.floor(n.x / cell), cy = Math.floor(n.y / cell);
      for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++) {
        const arr = grid.get((cx + dx) + ',' + (cy + dy));
        if (!arr) continue;
        for (const o of arr) {
          if (o === n) continue;
          const ox = (n.w + o.w) / 2 + gap - Math.abs(n.x - o.x);
          const oy = (n.h + o.h) / 2 + gap - Math.abs(n.y - o.y);
          if (ox > 0 && oy > 0) {
            if (ox < oy) { const s = (n.x < o.x ? -1 : 1) * ox / 2; n.x += s; o.x -= s; }
            else { const s = (n.y < o.y ? -1 : 1) * oy / 2; n.y += s; o.y -= s; }
          }
        }
      }
    }
  }
}
function forceLayout(nodes, edges, opts) {
  const n = nodes.length;
  if (!n) return;
  const idx = new Map(nodes.map((v, i) => [v.id, i]));
  const k = opts.k || Math.sqrt((opts.area || 100000) / n);
  let temp = opts.temp || k * 0.9;
  const iters = opts.iterations;
  for (let it = 0; it < iters; it++) {
    const cell = Math.max(k * 1.6, 90);
    const grid = new Map();
    for (const v of nodes) {
      const key = Math.floor(v.x / cell) + ',' + Math.floor(v.y / cell);
      let arr = grid.get(key); if (!arr) { arr = []; grid.set(key, arr); } arr.push(v);
    }
    for (const v of nodes) { v.fx = 0; v.fy = 0; }
    for (const v of nodes) {
      const cx = Math.floor(v.x / cell), cy = Math.floor(v.y / cell);
      for (let dx = -2; dx <= 2; dx++) for (let dy = -2; dy <= 2; dy++) {
        const arr = grid.get((cx + dx) + ',' + (cy + dy));
        if (!arr) continue;
        for (const o of arr) {
          if (o === v) continue;
          let ddx = v.x - o.x, ddy = v.y - o.y, d2 = ddx * ddx + ddy * ddy;
          if (d2 < 1e-4) { const h = hash32(v.id + '|' + o.id); ddx = ((h % 7) - 3) * 0.13 || 0.13; ddy = (((h >> 3) % 7) - 3) * 0.13 || 0.13; d2 = ddx * ddx + ddy * ddy; }
          const d = Math.sqrt(d2);
          const rep = (k * k) / d * opts.repulsion * (0.6 + 0.4 * Math.min(3, o.mass));
          v.fx += ddx / d * rep; v.fy += ddy / d * rep;
        }
      }
    }
    for (const e of edges) {
      const a = nodes[idx.get(e.from)], b = nodes[idx.get(e.to)];
      if (!a || !b) continue;
      const ddx = b.x - a.x, ddy = b.y - a.y, d = Math.sqrt(ddx * ddx + ddy * ddy) || 1;
      const f = (d * d) / k * (e._w != null ? e._w : edgeWeight(e)) * opts.attraction;
      a.fx += ddx / d * f; a.fy += ddy / d * f; b.fx -= ddx / d * f; b.fy -= ddy / d * f;
    }
    for (const v of nodes) {
      if (v.cx != null) { v.fx += (v.cx - v.x) * opts.gravity; v.fy += (v.cy - v.y) * opts.gravity; }
      if (v.anchor) { v.fx += (v.anchor.x - v.x) * opts.anchor; v.fy += (v.anchor.y - v.y) * opts.anchor; }
    }
    for (const v of nodes) {
      const f = Math.sqrt(v.fx * v.fx + v.fy * v.fy) || 1;
      const step = Math.min(f, temp) / Math.max(1, v.mass);
      v.x += v.fx / f * step; v.y += v.fy / f * step;
    }
    temp *= opts.cooling;
    if (it % 3 === 0) resolveCollisions(nodes, opts.gap, 1);
  }
  resolveCollisions(nodes, opts.gap, 4);
}

/* ---------- 标签避碰（全局视图） ---------- */
function placeLabels(nodes) {
  const placed = [];
  const overlaps = (a, b) => a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;
  const sorted = [...nodes].sort((a, b) => b.imp - a.imp || a.id.localeCompare(b.id));
  for (const n of sorted) {
    const w = n.labelW, h = 16;
    const cands = [
      { cls: '', x: n.x + 12, y: n.y - h / 2 },
      { cls: 'left', x: n.x - 12 - w, y: n.y - h / 2 },
      { cls: 'below', x: n.x - w / 2, y: n.y + 12 },
      { cls: 'above', x: n.x - w / 2, y: n.y - 12 - h }];
    let chosen = null;
    for (const c of cands) {
      const rect = { x: c.x, y: c.y, w, h };
      if (placed.some(p => overlaps(rect, p))) continue;
      if (nodes.some(o => o !== n && overlaps(rect, { x: o.x - 9, y: o.y - 9, w: 18, h: 18 }))) continue;
      chosen = c; placed.push(rect); break;
    }
    if (!chosen) { n.label = { cls: 'hidden', x: n.x + 12, y: n.y - h / 2 }; placed.push({ x: n.x + 12, y: n.y - h / 2, w, h }); }
    else n.label = chosen;
  }
}

/* ---------- 画布空间利用：按视口比例压缩过长的轴，再消解碰撞 ---------- */
function itemsBounds(items) {
  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
  for (const v of items) {
    minX = Math.min(minX, v.x - v.w / 2); maxX = Math.max(maxX, v.x + v.w / 2);
    minY = Math.min(minY, v.y - v.h / 2); maxY = Math.max(maxY, v.y + v.h / 2);
  }
  return { x: minX, y: minY, w: Math.max(1, maxX - minX), h: Math.max(1, maxY - minY) };
}
function compactToAspect(items, target, gap, tolerance) {
  for (let guard = 0; guard < 14; guard++) {
    const b = itemsBounds(items), a = b.w / b.h;
    if (a < target * (1 - tolerance)) {
      const f = clamp(a / target, 0.6, 1), cy = b.y + b.h / 2;
      for (const v of items) v.y = cy + (v.y - cy) * f;
    } else if (a > target * (1 + tolerance)) {
      const f = clamp(target / a, 0.6, 1), cx = b.x + b.w / 2;
      for (const v of items) v.x = cx + (v.x - cx) * f;
    } else break;
    resolveCollisions(items, gap, 6);
  }
}

/* ---------- 布局入口（带缓存与锚点） ---------- */
const layoutCache = new Map();
function measureLabel(text, font) {
  if (!measureLabel.ctx) measureLabel.ctx = document.createElement('canvas').getContext('2d');
  measureLabel.ctx.font = font;
  return Math.ceil(measureLabel.ctx.measureText(text).width);
}
function computeLayout(footprint) {
  const nodes = visibleNodes();
  const vb = graphEl ? graphEl.getBoundingClientRect() : { width: 1200, height: 760 };
  const targetAspect = clamp((vb.width - 72) / Math.max(200, vb.height - 178), 0.6, 3.2);
  const key = [state.mode, state.domain || '-', state.search, footprint, nodes.length,
    hash32(nodes.map(n => n.id).join(',')), DATA.revision, Math.round(targetAspect * 8)].join('|');
  if (layoutCache.has(key)) return layoutCache.get(key);
  const ids = new Set(nodes.map(n => n.id));
  const edges = DATA.edges.filter(e => ids.has(e.from) && ids.has(e.to));
  const g = buildGraph(nodes, edges);
  const comm = detectClusters(nodes, g);
  const anchors = (DATA.layout && DATA.layout.positions) || {};
  const anchored = nodes.filter(n => anchors[n.id]).length;
  const clusterIds = [...new Set([...comm.values()])].sort();
  const clusterInfo = clusterIds.map((cid, i) => {
    const members = nodes.filter(n => comm.get(n.id) === cid);
    return { id: cid, index: i, members, size: members.length,
      domains: [...new Set(members.map(n => n.domain))],
      label: members.length > 1 ? (domainLabel(members[0].domain) + ' · ' + members.length) : members[0].title };
  });
  // 簇图：簇间边权决定多中心结构，而不是按领域排成大圆。
  const cIndex = new Map(clusterInfo.map(c => [c.id, c]));
  const inter = new Map();
  for (const e of edges) {
    const a = comm.get(e.from), b = comm.get(e.to);
    if (a === b) continue;
    const k2 = a < b ? a + '|' + b : b + '|' + a;
    inter.set(k2, (inter.get(k2) || 0) + edgeWeight(e));
  }
  const clusterEdges = [...inter.entries()].map(([k2, w]) => { const [a, b] = k2.split('|'); return { from: a, to: b, w }; });
  const order = [...clusterInfo].sort((a, b) => b.size - a.size || a.id.localeCompare(b.id));
  const golden = Math.PI * (3 - Math.sqrt(5));
  const clusterSpread = clamp(60 + Math.sqrt(nodes.length) * 20, 100, 320);
  const cNodes = order.map((c, i) => {
    const r = Math.sqrt(i + 0.6) * clusterSpread;
    return { id: c.id, x: Math.cos(i * golden) * r, y: Math.sin(i * golden) * r,
      w: 90 + c.size * 16, h: 90 + c.size * 16, mass: 1 + c.size * 0.3, imp: c.size };
  });
  forceLayout(cNodes, clusterEdges.map(e => ({ from: e.from, to: e.to, _w: e.w })), {
    k: clusterSpread, iterations: 200, temp: clusterSpread * 0.8, cooling: 0.985,
    repulsion: 1.0, attraction: 0.1, gravity: 0.8, anchor: 0, gap: 40 });
  const cPos = new Map(cNodes.map(c => [c.id, c]));
  // 节点初始位置：簇中心 + 确定性散布；已有锚点的节点保持原位。
  const rand = rng(hash32(nodes.map(n => n.id).join(',')) + DATA.revision);
  const items = nodes.map(n => {
    const c = cPos.get(comm.get(n.id));
    const imp = importance(n, g.deg);
    const a = anchors[n.id];
    const spread = Math.min(170, 24 + Math.sqrt(clusterInfo.find(x => x.id === comm.get(n.id)).size) * 30);
    const ang = rand() * Math.PI * 2, rad = Math.sqrt(rand()) * spread;
    return { id: n.id, node: n, imp, mass: 1 + Math.min(3, imp / 3),
      x: a ? a.x : c.x + Math.cos(ang) * rad, y: a ? a.y : c.y + Math.sin(ang) * rad,
      anchor: a ? { x: a.x, y: a.y } : null, cx: c.x, cy: c.y,
      w: 18, h: 18, cluster: comm.get(n.id) };
  });
  const itemById = new Map(items.map(v => [v.id, v]));
  if (footprint === 'dot') {
    for (const v of items) {
      const r = clamp(5 + Math.sqrt(v.imp) * 2.2, 6, 15);
      v.w = v.h = r * 2; v.r = r;
      v.labelW = measureLabel(v.node.title, '600 13px "Segoe UI", "Microsoft YaHei", sans-serif');
    }
  } else {
    for (const v of items) { const s = sizeFor(v.node, footprint); v.w = s.w; v.h = s.h; }
  }
  const gap = footprint === 'dot' ? 16 : 26;
  const stable = anchored / Math.max(1, nodes.length) > 0.8;
  const avgW = items.reduce((s, v) => s + v.w, 0) / Math.max(1, items.length);
  const avgH = items.reduce((s, v) => s + v.h, 0) / Math.max(1, items.length);
  const kNode = footprint === 'dot' ? 40 : clamp(Math.max(avgW, avgH) * 0.5, 100, 240);
  forceLayout(items, edges, {
    k: kNode,
    iterations: stable ? 70 : (nodes.length > 220 ? 110 : nodes.length > 90 ? 170 : 260),
    temp: stable ? kNode * 0.25 : kNode * 0.85, cooling: 0.985,
    repulsion: 1.0, attraction: footprint === 'dot' ? 0.09 : 0.06,
    gravity: footprint === 'dot' ? 0.7 : 0.75, anchor: 0.4, gap });
  compactToAspect(items, targetAspect, gap, stable ? 0.45 : 0.22);
  if (footprint === 'dot') placeLabels(items);
  const result = { items, itemById, edges, clusters: clusterInfo.map(c => ({ ...c, x: cPos.get(c.id).x, y: cPos.get(c.id).y })),
    footprint, stable, anchored };
  layoutCache.set(key, result);
  return result;
}

/* ---------- 卡片尺寸（先渲染测量，再布局） ---------- */
const sizeCache = new Map();
function sizeFor(node, footprint) {
  const key = node.id + '|' + footprint;
  if (sizeCache.has(key)) return sizeCache.get(key);
  const w = footprint === 'detail' ? 400 : footprint === 'rich' ? 340 : footprint === 'structure' ? 300 : 240;
  const probe = document.createElement('div');
  probe.className = 'node card';
  probe.style.cssText = `position:absolute;visibility:hidden;left:-9999px;top:0;width:${w}px`;
  probe.innerHTML = cardHTML(node, footprint, true);
  document.body.appendChild(probe);
  const h = Math.ceil(probe.getBoundingClientRect().height) || 80;
  probe.remove();
  const size = { w, h };
  sizeCache.set(key, size);
  return size;
}

/* ---------- 卡片内容（语义缩放决定信息量） ---------- */
function blockHTML(b) {
  const kind = b.kind === 'code' ? 'code' : b.kind;
  const body = b.kind === 'code' ? `<pre>${esc(b.text)}</pre>`
    : b.kind === 'table' ? tableHTML(b.text)
    : `<p>${esc(b.text)}</p>`;
  return `<div class="node-block ${esc(kind)}"><h4>${esc(b.heading || b.kind)}</h4>${body}</div>`;
}
function tableHTML(text) {
  const rows = text.split('\n').filter(r => r.trim().startsWith('|'));
  if (rows.length < 2) return `<p>${esc(text)}</p>`;
  const cells = rows.map(r => r.trim().replace(/^\||\|$/g, '').split('|').map(c => c.trim()));
  const head = cells[0], body = cells.slice(1).filter(r => !r.every(c => /^[-:]+$/.test(c)));
  return `<table><thead><tr>${head.map(c => `<th>${esc(c)}</th>`).join('')}</tr></thead><tbody>${body.map(r => `<tr>${r.map(c => `<td>${esc(c)}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
}
function relCount(node) { return DATA.edges.filter(e => e.from === node.id || e.to === node.id).length; }
function cardHTML(node, footprint, measuring) {
  const kind = `<div class="kind">${esc(node.type)}${node.external ? ' · 外部领域' : ''}</div>`;
  const title = `<div class="title">${esc(node.title)}</div>`;
  if (footprint === 'structure') return `${title}`;
  if (footprint === 'compact') return `${kind}${title}<p class="summary">${esc(node.summary)}</p>`;
  const blocks = node.blocks || [];
  const shown = footprint === 'rich' ? blocks.slice(0, 2) : blocks;
  const parts = [kind, title, `<p class="summary">${esc(node.summary)}</p>`];
  if (shown.length) parts.push(`<div class="node-blocks">${shown.map(blockHTML).join('')}</div>`);
  if (footprint === 'detail' && !measuring) {
    const sources = (node.source_refs || []).map(sid => DATA.sources.find(s => s.id === sid)).filter(Boolean);
    if (sources.length) parts.push(`<div class="node-sources">来源：${sources.map(s => `${esc(s.title)}（${esc(s.verification)}）`).join('；')}</div>`);
    parts.push(`<div class="node-actions"><button class="btn small primary" data-open-node="${esc(node.id)}">打开详情与学习指令</button><button class="btn small" data-practice-node="${esc(node.id)}">针对此节点练习</button></div>`);
  }
  return parts.join('');
}

/* ---------- 视图与渲染 ---------- */
function visibleNodes() {
  let ns = DATA.nodes;
  if (state.mode === 'topic' && state.domain && !state.search) {
    const inDomain = ns.filter(n => n.domain === state.domain);
    const ids = new Set(inDomain.map(n => n.id));
    const external = new Set();
    DATA.edges.forEach(e => { if (ids.has(e.from) && !ids.has(e.to)) external.add(e.to); if (ids.has(e.to) && !ids.has(e.from)) external.add(e.from); });
    ns = inDomain.concat(ns.filter(n => external.has(n.id)).map(n => ({ ...n, external: true })));
  }
  if (state.search) {
    const q = state.search;
    ns = ns.filter(n => (n.title + ' ' + n.id + ' ' + (n.aliases || []).join(' ') + ' ' + (n.summary || '')).toLowerCase().includes(q));
  }
  return ns;
}
function footprintForLevel(lv) { return state.mode === 'global' ? 'dot' : (lv >= 3 ? 'detail' : lv === 2 ? 'rich' : lv === 0 ? 'structure' : 'compact'); }
function footprintFor() { return footprintForLevel(state.level); }
function paddedBounds(items) {
  const b = itemsBounds(items);
  const pad = state.mode === 'global' ? 90 : 40;
  return { x: b.x - pad, y: b.y - pad, w: b.w + pad * 2, h: b.h + pad * 2 };
}
function fit() {
  if (!DATA.nodes.length) return;
  const v = viewportBox();
  let chosen = 0, chosenScale = 0.2;
  for (let lv = 3; lv >= 0; lv--) {
    const lay = computeLayout(footprintForLevel(lv));
    if (!lay.items.length) continue;
    const b = paddedBounds(lay.items);
    const s = clamp(Math.min(v.availW / b.w, v.availH / b.h), 0.2, 1.25);
    const lower = lv === 0 ? 0.2 : LEVEL_AT[lv - 1];
    if (s >= lower || lv === 0) { chosen = lv; chosenScale = s; break; }
  }
  state.level = chosen;
  render();
  const b = bounds();
  state.scale = chosenScale;
  state.x = (v.rect.width - v.drawerW) / 2 - (b.x + b.w / 2) * state.scale;
  state.y = v.top + v.availH / 2 - (b.y + b.h / 2) * state.scale;
  state.autoFit = true;
  applyTransform(); updateLevelChip();
}
function levelFromScale(s) {
  const cur = state.level;
  const up = (i) => s >= LEVEL_AT[i] + (cur > i ? -0.04 : 0.04);
  let lv = 0;
  for (let i = 0; i < LEVEL_AT.length; i++) if (up(i)) lv = i + 1;
  return lv;
}
function ensureStage() {
  if (stageEl) return;
  graphEl = $('#graph');
  graphEl.innerHTML = '<div class="stage" id="stage"><svg class="stage-edges" id="stage-edges" aria-hidden="true"><defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#8fa39c"/></marker></defs><g id="edges"></g><g id="edge-labels"></g></svg><div class="stage-nodes" id="stage-nodes"></div></div>';
  stageEl = $('#stage'); edgesEl = $('#edges'); nodesEl = $('#stage-nodes');
}
function render() {
  ensureStage();
  const fp = footprintFor();
  layout = computeLayout(fp);
  const items = layout.items;
  $('#crumb').innerHTML = `<b>${esc(DATA.title)}</b> ${state.mode === 'global' ? '/ 全局知识宇宙' : state.domain ? '/ ' + esc(domainLabel(state.domain)) : '/ 专题空间'}`;
  nodesEl.innerHTML = '';
  nodeEls = new Map();
  const halos = [];
  if (state.mode === 'global') {
    for (const c of layout.clusters) {
      if (c.size < 2) continue;
      const r = 60 + Math.sqrt(c.size) * 46;
      halos.push(`<circle class="cluster-halo" cx="${c.x.toFixed(1)}" cy="${c.y.toFixed(1)}" r="${r.toFixed(1)}" style="--cluster-color:${domainColor(c.members[0].domain)}"></circle>`);
    }
  }
  const svgEl = $('#stage-edges');
  svgEl.innerHTML = `<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#8fa39c"/></marker></defs><g id="edges">${halos.join('')}</g><g id="edge-labels"></g>`;
  edgesEl = $('#edges');
  for (const v of items) {
    const n = v.node;
    const el = document.createElement('div');
    el.dataset.node = n.id;
    el.style.setProperty('--node-color', domainColor(n.domain));
    if (fp === 'dot') {
      el.className = 'node dot' + (n.external ? ' external' : '');
      el.style.cssText = `left:${v.x.toFixed(1)}px;top:${v.y.toFixed(1)}px;width:${v.w}px;height:${v.h}px;margin:${(-v.h / 2).toFixed(1)}px 0 0 ${(-v.w / 2).toFixed(1)}px`;
      const showLabel = state.level >= 2 || v.imp >= 6 || v.id === state.selected;
      el.innerHTML = `<span class="dot-label ${v.label.cls}${showLabel ? '' : ' hidden'}" style="left:${(v.label.x - v.x).toFixed(1)}px;top:${(v.label.y - v.y).toFixed(1)}px">${esc(n.title)}</span>`;
    } else {
      el.className = 'node card ' + fp + (n.external ? ' external' : '');
      el.style.cssText = `left:${(v.x - v.w / 2).toFixed(1)}px;top:${(v.y - v.h / 2).toFixed(1)}px;width:${v.w}px`;
      el.innerHTML = `<span class="node-accent"></span>${fp !== 'structure' ? `<span class="rel-count">${relCount(n)}</span>` : ''}${cardHTML(n, fp, false)}`;
    }
    el.setAttribute('tabindex', '0');
    el.setAttribute('role', 'button');
    el.setAttribute('aria-label', n.title + '，查看详情与学习指令');
    el.addEventListener('click', ev => {
      const open = ev.target.closest('[data-open-node]');
      const practice = ev.target.closest('[data-practice-node]');
      state.selected = n.id; renderSelection();
      if (practice) { openExercises(n.id); return; }
      showNode(n.id);
    });
    el.addEventListener('keydown', ev => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); state.selected = n.id; showNode(n.id); } });
    nodesEl.appendChild(el);
    nodeEls.set(n.id, el);
  }
  if (state.mode === 'global') {
    for (const c of layout.clusters) {
      if (c.size < 2) continue;
      const lab = document.createElement('div');
      lab.className = 'cluster-label';
      lab.style.cssText = `left:${c.x.toFixed(1)}px;top:${(c.y - (60 + Math.sqrt(c.size) * 46) - 14).toFixed(1)}px`;
      lab.textContent = c.label;
      nodesEl.appendChild(lab);
    }
  }
  $('#empty-state').classList.toggle('visible', !items.length);
  $('#graph').style.visibility = items.length ? 'visible' : 'hidden';
  renderEdges(); applyTransform(); renderSelection(); renderList(); updateStats();
}
function clipToRect(v, tx, ty) {
  const dx = tx - v.x, dy = ty - v.y;
  if (!dx && !dy) return { x: v.x, y: v.y };
  const hw = v.w / 2 + 2, hh = v.h / 2 + 2;
  const sx = dx ? hw / Math.abs(dx) : Infinity, sy = dy ? hh / Math.abs(dy) : Infinity;
  const s = Math.min(sx, sy, 1);
  return { x: v.x + dx * s, y: v.y + dy * s };
}
function renderEdges() {
  if (!layout) return;
  const labels = $('#edge-labels');
  edgesEl.innerHTML = '';
  if (labels) labels.innerHTML = '';
  edgeEls = [];
  const filter = e => state.edgeFilter === 'all' || e.type === state.edgeFilter;
  layout.edges.filter(filter).forEach((e, i) => {
    const a = layout.itemById.get(e.from), b = layout.itemById.get(e.to);
    if (!a || !b) return;
    const p1 = clipToRect(a, b.x, b.y), p2 = clipToRect(b, a.x, a.y);
    const mx = (p1.x + p2.x) / 2, my = (p1.y + p2.y) / 2;
    const nx = -(p2.y - p1.y), ny = (p2.x - p1.x), len = Math.hypot(nx, ny) || 1;
    const bend = ((i % 5) - 2) * 0.06;
    const cx = mx + nx / len * len * bend, cy = my + ny / len * len * bend;
    const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    const cross = a.node.domain !== b.node.domain;
    path.setAttribute('d', `M${p1.x.toFixed(1)},${p1.y.toFixed(1)} Q${cx.toFixed(1)},${cy.toFixed(1)} ${p2.x.toFixed(1)},${p2.y.toFixed(1)}`);
    path.setAttribute('class', 'edge' + (cross ? ' cross' : '') + (e.status === 'candidate' ? ' candidate' : ''));
    path.setAttribute('marker-end', 'url(#arrow)');
    path.dataset.id = e.id;
    edgesEl.appendChild(path);
    edgeEls.push({ el: path, e });
    const near = state.selected === e.from || state.selected === e.to;
    if (labels && (near || state.level >= 2)) {
      const t = document.createElementNS('http://www.w3.org/2000/svg', 'text');
      t.setAttribute('class', 'edge-label');
      t.setAttribute('x', cx.toFixed(1)); t.setAttribute('y', cy.toFixed(1));
      t.setAttribute('text-anchor', 'middle');
      t.textContent = e.predicate;
      labels.appendChild(t);
    }
  });
  renderSelection();
}
function renderSelection() {
  const sel = state.selected;
  nodeEls.forEach((el, id) => {
    el.classList.toggle('selected', id === sel);
    const near = !sel || id === sel || DATA.edges.some(e => (e.from === sel && e.to === id) || (e.to === sel && e.from === id));
    el.classList.toggle('dim', !!sel && !near);
  });
  edgeEls.forEach(({ el, e }) => {
    const near = !sel || e.from === sel || e.to === sel;
    el.classList.toggle('dim', !!sel && !near);
    el.classList.toggle('highlight', !!sel && near);
  });
}
function applyTransform() { if (stageEl) stageEl.style.transform = `translate(${state.x.toFixed(1)}px,${state.y.toFixed(1)}px) scale(${state.scale.toFixed(4)})`; }
function bounds() {
  const items = layout ? layout.items : [];
  if (!items.length) return { x: 0, y: 0, w: 800, h: 600 };
  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
  for (const v of items) {
    minX = Math.min(minX, v.x - v.w / 2); maxX = Math.max(maxX, v.x + v.w / 2);
    minY = Math.min(minY, v.y - v.h / 2); maxY = Math.max(maxY, v.y + v.h / 2);
  }
  const pad = state.mode === 'global' ? 90 : 40;
  return { x: minX - pad, y: minY - pad, w: maxX - minX + pad * 2, h: maxY - minY + pad * 2 };
}
function viewportBox() {
  const rect = graphEl.getBoundingClientRect();
  const drawerW = state.drawerOpen && rect.width > 900 ? Math.min(460, rect.width * 0.4) : 0;
  const top = rect.width < 900 ? 74 : 104, bottom = 74;
  return { rect, drawerW, top, bottom, availW: Math.max(120, rect.width - drawerW - 72), availH: Math.max(120, rect.height - top - bottom) };
}
function updateLevelChip() { const chip = $('#level-chip'); if (chip) chip.textContent = `语义层级 · ${LEVELS[state.level]}`; }
function focusNode(id, minScale) {
  const v = layout && layout.itemById.get(id);
  if (!v) return;
  const box = viewportBox();
  if (minScale) state.scale = Math.max(state.scale, minScale);
  state.x = (box.rect.width - box.drawerW) / 2 - v.x * state.scale;
  state.y = box.top + box.availH / 2 - v.y * state.scale;
  state.autoFit = false;
  applyTransform(); syncLevel();
}
function zoom(f) {
  const r = graphEl.getBoundingClientRect(), mx = r.width / 2, my = r.height / 2;
  const old = state.scale, next = clamp(old * f, 0.18, 3.2);
  state.x = mx - (mx - state.x) * next / old; state.y = my - (my - state.y) * next / old;
  state.scale = next; state.autoFit = false;
  applyTransform(); syncLevel();
}
function syncLevel() {
  const next = levelFromScale(state.scale);
  if (next === state.level) { updateLevelChip(); return; }
  const focus = state.selected;
  state.level = next;
  render();
  updateLevelChip();
  if (focus && layout.itemById.get(focus)) focusNode(focus);
}
function updateStats() {
  $('#stats').innerHTML = `<span><b>${layout.items.length}</b>可见实体</span><span><b>${layout.edges.length}</b>语义关系</span><span><b>${DATA.nodes.length} / ${DATA.edges.length}</b>全图实体 / 关系</span>`;
}
function setMode() {
  $('#global-btn').classList.toggle('active', state.mode === 'global');
  $('#topic-btn').classList.toggle('active', state.mode === 'topic');
  $('#global-btn').setAttribute('aria-pressed', String(state.mode === 'global'));
  $('#topic-btn').setAttribute('aria-pressed', String(state.mode === 'topic'));
  $$('.domain').forEach(b => { const active = b.dataset.domain === state.domain; b.classList.toggle('active', active); b.setAttribute('aria-current', active ? 'true' : 'false'); });
}
function closeSidebar() { $('#sidebar').classList.remove('open'); $('#mobile-menu').setAttribute('aria-expanded', 'false'); }

/* ---------- 上下文感知学习指令 ---------- */
const DIRECTIONS = {
  system: { title: '系统讲解', mode: 'study', ask: '请按「它解决什么问题 → 核心机制 → 适用边界 → 常见误解」的结构系统讲解，并给出 2 个具体例子和 1 个反例。', fact: 'counterexamples' },
  principle: { title: '底层原理', mode: 'study', ask: '请讲清底层原理：从输入到输出的每一步、关键不变量、为什么这样设计、什么条件下会失效。', fact: 'constrainedBy' },
  derive: { title: '公式推导', mode: 'study', ask: '请逐步推导相关公式或结论：写出符号定义、假设、每一步依据，并指出常见误用条件。', fact: 'math' },
  read: { title: '原文精读与核验', mode: 'study', ask: '请基于我列出的参考资料核验并精读：区分哪些结论有原文支持、哪些仍需核验，并给出可检索的定位信息。', fact: 'sources' },
  algo: { title: '算法演示', mode: 'practice', ask: '请用带中间状态的逐步演示讲解该算法，每一步先让我预测下一步，再揭示结果。', fact: 'steps' },
  code: { title: '编程实践', mode: 'practice', ask: '请给我一个贴合该知识点的可独立完成的编程任务；我先写，你再评审，不要直接给参考实现。', fact: 'code' },
  compare: { title: '概念辨析', mode: 'practice', ask: '请构造 3 组易混淆情境让我判断，我作答后再指出判别依据；不要先给结论。', fact: 'contrasts' },
  interview: { title: '面试专项', mode: 'practice', ask: '请模拟一轮由浅入深的 3 问面试追问，我回答后再点评事实错误、表达结构与缺失点。', fact: 'jobs' },
  transfer: { title: '知识迁移', mode: 'practice', ask: '请设计一个我没见过的新场景，要求我迁移该知识点；我作答后再评估迁移质量与边界。', fact: 'dependents' },
  drill: { title: '实践训练', mode: 'practice', ask: '请按主动提取方式训练我：先出题并隐藏答案，我作答后再按要点评价，并记录我使用了几级提示。', fact: 'exercises' },
  qa: { title: '答疑（我的问题）', mode: 'practice', ask: '请针对我记录的问题逐条解答：先澄清我的具体卡点，再给最小必要解释。', fact: 'openQuestions' }
};
// 基础分：知识性质决定优先方向
const TYPE_BASE = {
  concept: { system: 3, compare: 2, interview: 1 },
  mechanism: { principle: 3, system: 2 },
  algorithm: { algo: 3, code: 2 },
  math: { derive: 3, system: 2 },
  comparison: { compare: 3, transfer: 2 },
  engineering: { code: 3, transfer: 2, interview: 1 },
  question: { interview: 3, compare: 2 },
  cause: { principle: 3, interview: 2 },
  skill: { interview: 3, code: 2 }
};
// 稳定排序用的固定次序，避免同分时顺序漂移
const DIRECTION_ORDER = ['system', 'principle', 'derive', 'read', 'algo', 'code', 'compare', 'interview', 'transfer', 'drill', 'qa'];

function nodeFacts(node) {
  const out = DATA.edges.filter(e => e.from === node.id || e.to === node.id);
  const titles = ids => [...new Set(ids.map(id => byId(id)?.title).filter(Boolean))];
  const notes = DATA.notes.filter(n => (n.node_ids || []).includes(node.id));
  const blocks = node.blocks || [];
  const sources = (node.source_refs || []).map(sid => DATA.sources.find(s => s.id === sid)).filter(Boolean);
  return {
    prereqs: titles(out.filter(e => e.to === node.id && e.type === 'prerequisite_for').map(e => e.from)),
    dependents: titles(out.filter(e => e.from === node.id && e.type === 'prerequisite_for').map(e => e.to)),
    contrasts: titles(out.filter(e => e.type === 'contrasts_with').map(e => (e.from === node.id ? e.to : e.from))),
    constrainedBy: titles(out.filter(e => e.from === node.id && e.type === 'constrained_by').map(e => e.to)),
    counterexamples: blocks.filter(b => b.kind === 'counterexample').map(b => b.heading || b.text.slice(0, 24)),
    math: blocks.filter(b => b.kind === 'math').map(b => b.heading || b.text.slice(0, 24)),
    code: blocks.filter(b => b.kind === 'code').map(b => b.heading || b.text.slice(0, 24)),
    steps: blocks.filter(b => b.kind === 'diagram').map(b => b.heading || b.text.slice(0, 24)),
    sources: sources.map(s => `${s.title}（${s.verification}）`),
    unverified: sources.some(s => s.verification !== 'verified_support'),
    notes: notes.map(n => n.title),
    openQuestions: notes.filter(n => n.scene === 'open_question').map(n => String(n.text).slice(0, 90)),
    exercises: DATA.exercises.filter(e => e.node_ids.includes(node.id)).map(e => e.title),
    jobs: DATA.job_requirements.filter(j => j.node_ids.includes(node.id)).map(j => j.quote.slice(0, 90)),
    reviews: DATA.review_state.filter(r => r.node_id === node.id),
    degree: out.length
  };
}
function scoreDirections(node, f) {
  const score = { ...(TYPE_BASE[node.type] || { system: 3, compare: 2 }) };
  const add = (k, v) => { score[k] = (score[k] || 0) + v; };
  if (f.unverified) add('read', 3);
  if (f.notes.length) add('qa', 3);
  if (f.openQuestions.length) add('qa', 2);
  if (f.reviews.some(r => r.state === 'needs_support')) add('drill', 3);
  if (f.reviews.some(r => r.state.startsWith('demonstrated'))) add('transfer', 3);
  if (f.exercises.length) add('drill', 2);
  if (f.math.length) add('derive', 2);
  if (f.code.length) add('code', 2);
  if (f.steps.length) add('algo', 2);
  if (f.counterexamples.length) add('compare', 2);
  if (f.contrasts.length) add('compare', 2);
  if (f.constrainedBy.length) add('principle', 2);
  if (f.dependents.length) add('transfer', 2);   // 是别人的前置 → 练迁移
  if (f.prereqs.length) add('system', 1);         // 自己有前置 → 先补整体
  if (f.jobs.length) add('interview', 3);
  if (f.degree >= 5) add('transfer', 1);         // 网络枢纽
  return score;
}
function factLine(key, f) {
  const pick = f[DIRECTIONS[key].fact];
  if (!Array.isArray(pick) || !pick.length) return '';
  const label = { counterexamples: '本节点已记录的反例', constrainedBy: '本节点记录的约束条件', math: '本节点已有公式块',
    sources: '本节点参考资料与核验状态', steps: '本节点已有流程/图示块', code: '本节点已有代码块', contrasts: '本节点已有对比关系',
    jobs: '与本节点相关的岗位要求原句', dependents: '把本节点当作前置的下游概念', exercises: '本节点已有练习',
    openQuestions: '我尚未解决的问题' }[DIRECTIONS[key].fact] || '本节点要点';
  return `\n\n【${label}】\n${pick.map(x => `· ${x}`).join('\n')}`;
}
function contextBlock(node) {
  const lines = [`知识空间：${DATA.title}（版本 r${DATA.revision}）`,
    `目标节点：${node.title}（类型 ${node.type}，领域 ${domainLabel(node.domain)}，稳定 ID ${node.id}）`];
  if (node.summary) lines.push(`一句话定义：${node.summary}`);
  const headings = (node.blocks || []).map(b => b.heading).filter(Boolean);
  if (headings.length) lines.push(`已整理内容块：${headings.join('、')}`);
  const pre = DATA.edges.filter(e => e.to === node.id && e.type === 'prerequisite_for').map(e => byId(e.from)?.title).filter(Boolean);
  if (pre.length) lines.push(`前置知识：${pre.join('、')}`);
  const rel = DATA.edges.filter(e => e.from === node.id || e.to === node.id).slice(0, 6)
    .map(e => `${byId(e.from)?.title} —${e.predicate}→ ${byId(e.to)?.title}`);
  if (rel.length) lines.push(`相关语义关系：${rel.join('；')}`);
  const src = (node.source_refs || []).map(sid => DATA.sources.find(s => s.id === sid)).filter(Boolean)
    .map(s => `${s.title}（${s.verification}）`);
  if (src.length) lines.push(`参考资料与核验状态：${src.join('；')}`);
  const notes = DATA.notes.filter(n => (n.node_ids || []).includes(node.id));
  if (notes.length) lines.push(`我的原始记录：${notes.map(n => `${n.title}：${String(n.text).slice(0, 140)}`).join('｜')}`);
  const rs = DATA.review_state.filter(r => r.node_id === node.id);
  if (rs.length) lines.push(`当前掌握证据：${rs.map(r => `${r.dimension}=${stateName(r.state)}`).join('，')}`);
  const ex = DATA.exercises.filter(e => e.node_ids.includes(node.id));
  if (ex.length) lines.push(`已有练习：${ex.map(e => e.title).join('、')}`);
  return lines.join('\n');
}
function buildPrompts(node) {
  const f = nodeFacts(node);
  const score = scoreDirections(node, f);
  const ranked = Object.keys(score)
    .filter(k => score[k] > 0 && DIRECTIONS[k])
    .sort((a, b) => (score[b] - score[a]) || (DIRECTION_ORDER.indexOf(a) - DIRECTION_ORDER.indexOf(b)))
    .slice(0, 5);
  const ctx = contextBlock(node);
  return ranked.map(key => {
    const d = DIRECTIONS[key];
    const mode = d.mode === 'study'
      ? '本轮为资料学习模式：可以给出完整讲解，但请明确标注哪些是通用结论、哪些依赖具体实现或版本。'
      : '本轮为实践训练模式：请先让我独立尝试，采用三级提示（方向 → 关键点 → 接近答案），我作答后再给完整反馈；不要一开始就给完整答案。';
    const text = `我在忆星图知识空间中学习「${node.title}」，请带我做一次「${d.title}」。\n\n【已有上下文】\n${ctx}\n\n【本轮任务】\n${d.ask}${factLine(key, f)}\n\n【模式要求】\n${mode}\n\n【结束时】\n请把本轮新增知识、新发现的关系、对原有知识的纠错、我自己的理解、尚未解决的问题和练习结果整理成一份学习回流，交给忆星图合并；不要替我声明已经掌握。`;
    return { key, title: d.title, mode: d.mode, text };
  });
}

/* ---------- 详情抽屉 ---------- */
let lastModalFocus = null;
function openModal(title, kicker, body) {
  lastModalFocus = document.activeElement;
  $('#modal-title').textContent = title;
  $('.modal-kicker').textContent = kicker || 'STARMAP · 知识空间';
  $('#modal-body').innerHTML = body;
  $('#modal').classList.add('open');
  $('#close-modal').focus();
}
function closeModal() { if (!$('#modal').classList.contains('open')) return; $('#modal').classList.remove('open'); if (lastModalFocus?.isConnected) lastModalFocus.focus(); }
function copyText(text) {
  window.__lastCopied = text;
  const fallback = () => {
    const ta = document.createElement('textarea');
    ta.value = text; ta.setAttribute('readonly', ''); ta.style.cssText = 'position:fixed;left:-9999px;top:0';
    document.body.appendChild(ta); ta.select();
    let ok = false;
    try { ok = document.execCommand('copy'); } catch { ok = false; }
    ta.remove();
    return ok;
  };
  if (navigator.clipboard && window.isSecureContext) {
    return navigator.clipboard.writeText(text).then(() => true).catch(() => fallback());
  }
  return Promise.resolve(fallback());
}
function showNode(id) {
  const n = byId(id);
  if (!n) return;
  const reviews = DATA.review_state.filter(r => r.node_id === id);
  const incoming = DATA.edges.filter(e => e.to === id), outgoing = DATA.edges.filter(e => e.from === id);
  const sources = (n.source_refs || []).map(sid => DATA.sources.find(s => s.id === sid)).filter(Boolean);
  const prompts = buildPrompts(n);
  $('#drawer').classList.add('open'); $('#drawer').setAttribute('aria-hidden', 'false'); $('#drawer-scrim').classList.add('open');
  state.drawerOpen = true;
  $('#drawer-head').innerHTML = `<button class="close" id="drawer-x" aria-label="关闭">×</button><div class="meta"><span class="tag">${esc(n.type)}</span><span class="tag">${esc(domainLabel(n.domain))}</span><span class="tag">${esc(n.status)}</span></div><h2>${esc(n.title)}</h2><div class="meta">稳定 ID · ${esc(n.id)}</div>`;
  $('#drawer-x').onclick = closeDrawer;
  const relations = [...outgoing.map(e => ({ arrow: '→', target: e.to, label: byId(e.to)?.title, predicate: e.predicate })),
    ...incoming.map(e => ({ arrow: '←', target: e.from, label: byId(e.from)?.title, predicate: e.predicate }))];
  $('#drawer-body').innerHTML = `<p class="drawer-lead">${esc(n.summary)}</p>${(n.blocks || []).map(b => `<section class="block"><h3>${esc(b.heading || b.kind)}</h3>${b.kind === 'code' ? `<pre>${esc(b.text)}</pre>` : b.kind === 'table' ? tableHTML(b.text) : `<p>${esc(b.text).replace(/\n/g, '<br>')}</p>`}</section>`).join('')}
    <section class="block"><h3>全部语义关系 · ${relations.length}</h3><div class="meta">${relations.map(r => `<button class="tag relation" data-target="${esc(r.target)}" title="打开 ${esc(r.label)}">${r.arrow} ${esc(r.label)} · ${esc(r.predicate)}</button>`).join('') || '<span class="empty">暂无关系</span>'}</div></section>
    <section class="evidence-box"><b>个人学习证据</b><br>${reviews.length ? reviews.map(r => `${esc(r.dimension)}：${esc(stateName(r.state))}${r.due ? ' · 到期 ' + esc(r.due) : ''}`).join('<br>') : '<span class="empty">未评估。浏览知识不等于已经掌握。</span>'}</section>
    <section class="deep-panel" aria-label="深入学习"><div class="deep-head"><h3>深入了解</h3></div>
      <p class="deep-guide">复制学习指令，在 TeleAgent 新建会话中继续学习。本页只提供学习指令预览与复制，不包含 AI 聊天面板。</p>
      <div class="prompt-list">${prompts.map((p, i) => `<article class="prompt-card"><div class="prompt-card-head"><b>${esc(p.title)}</b><span class="mode-badge ${p.mode}">${p.mode === 'study' ? '资料学习' : '实践训练'}</span></div>
        <textarea class="prompt-text" id="prompt-${i}" aria-label="${esc(p.title)} 学习指令">${esc(p.text)}</textarea>
        <div class="prompt-actions"><button class="btn small primary" data-copy="${i}">复制学习指令</button><button class="btn small" data-reset="${i}" data-default="${esc(p.text)}">恢复默认</button></div></article>`).join('')}</div>
      <div class="prompt-actions"><button class="btn small" id="copy-all-prompts">复制全部指令</button><button class="btn small" id="export-prompts">导出学习指令 (.md)</button></div>
      <p class="prompt-note">指令已携带本节点的前置知识、语义关系、来源状态与个人记录，可在新会话中独立使用。</p></section>
    <section class="return-panel"><h3>本轮学习回流</h3><p>学习结束后，把你的原话交给智能体整理回流；这里不代替 TeleAgent 生成总结。</p>
      <textarea id="return-understanding" class="answer" placeholder="我自己的理解（原话，不会被改写）" aria-label="我的理解"></textarea>
      <textarea id="return-questions" class="answer" style="min-height:90px" placeholder="尚未解决的问题" aria-label="尚未解决的问题"></textarea>
      <div class="row"><button class="btn primary" id="save-return">加入本地补丁</button><button class="btn" id="export-return">导出回流草稿</button></div></section>
    <div class="row"><button class="btn primary" id="node-practice">针对此节点练习</button><button class="btn" id="node-note">记录我的问题</button></div><div id="note-area"></div>
    <section class="sources"><h3>来源与核验状态</h3>${sources.map(s => `<div class="source-item"><b>${esc(s.title)}</b><br>${esc(s.kind)} · ${esc(s.verification)}${s.url ? ` · <a href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">主动打开原文 ↗</a>` : ''}<br>${esc(s.locator || '')} ${esc(s.note || '')}</div>`).join('')}</section>`;
  $('#drawer-body').querySelectorAll('[data-target]').forEach(b => b.onclick = () => { state.selected = b.dataset.target; showNode(b.dataset.target); renderSelection(); });
  $('#drawer-body').querySelectorAll('[data-copy]').forEach(b => b.onclick = () => {
    const text = $('#prompt-' + b.dataset.copy).value;
    copyText(text).then(ok => toast(ok ? '已复制学习指令，可在 TeleAgent 新建会话粘贴' : '浏览器禁止复制，请手动选中复制'));
  });
  $('#drawer-body').querySelectorAll('[data-reset]').forEach(b => b.onclick = () => { $('#prompt-' + b.dataset.reset).value = b.dataset.default; toast('已恢复默认指令'); });
  $('#copy-all-prompts').onclick = () => {
    const all = prompts.map((p, i) => `## ${p.title}（${p.mode === 'study' ? '资料学习' : '实践训练'}）\n\n${$('#prompt-' + i).value}`).join('\n\n---\n\n');
    copyText(all).then(ok => toast(ok ? '已复制全部学习指令' : '浏览器禁止复制，请使用导出'));
  };
  $('#export-prompts').onclick = () => {
    const md = `# ${n.title} · 学习指令\n\n> 复制学习指令，在 TeleAgent 新建会话中继续学习。\n\n` + prompts.map((p, i) => `## ${p.title}（${p.mode === 'study' ? '资料学习' : '实践训练'}）\n\n${$('#prompt-' + i).value}`).join('\n\n---\n\n');
    downloadText(`learning-prompts-${n.id}.md`, md, 'text/markdown');
    toast('已导出学习指令');
  };
  $('#node-practice').onclick = () => openExercises(id);
  $('#save-return').onclick = () => saveReturnDraft(n.id, false);
  $('#export-return').onclick = () => saveReturnDraft(n.id, true);
  $('#node-note').onclick = () => {
    $('#note-area').innerHTML = `<textarea id="note-text" class="answer" placeholder="你的原话，不会由 AI 自动改写" aria-label="记录我的问题"></textarea><div class="row"><button class="btn primary" id="save-note">加入本地补丁</button></div>`;
    $('#save-note').onclick = () => {
      const text = $('#note-text').value.trim();
      if (!text) { toast('请先写下你的问题'); return; }
      state.pending.push({ request_id: crypto.randomUUID(), base_revision: DATA.revision, event: { type: 'annotation', title: '个人问题' },
        operations: [{ op: 'add_note', value: { id: 'note-' + crypto.randomUUID(), title: '我的问题', text, node_ids: [id], scene: 'learning', origin: 'user_material' } }] });
      saveDraft(); toast('已加入未同步补丁；导出后交回智能体合并'); $('#note-area').innerHTML = '';
    };
    $('#note-text').focus();
  };
  focusNode(id, 0.85);
}
function closeDrawer() {
  $('#drawer').classList.remove('open'); $('#drawer').setAttribute('aria-hidden', 'true'); $('#drawer-scrim').classList.remove('open');
  state.drawerOpen = false;
  if (state.autoFit) fit();
}
function saveReturnDraft(nodeId, asFile) {
  const understanding = ($('#return-understanding')?.value || '').trim();
  const questions = ($('#return-questions')?.value || '').trim();
  if (!understanding && !questions) { toast('请先写下你的理解或未解决问题'); return; }
  const ops = [];
  if (understanding) ops.push({ op: 'add_note', value: { id: 'note-' + crypto.randomUUID(), title: '我的理解（学习回流）', text: understanding, node_ids: [nodeId], scene: 'learning_return', origin: 'user_material' } });
  if (questions) ops.push({ op: 'add_note', value: { id: 'note-' + crypto.randomUUID(), title: '尚未解决的问题', text: questions, node_ids: [nodeId], scene: 'open_question', origin: 'user_material' } });
  state.pending.push({ request_id: crypto.randomUUID(), base_revision: DATA.revision, event: { type: 'learning_return', title: '学习回流（用户原话）' }, operations: ops });
  saveDraft();
  if (asFile) {
    download('learning-return.draft.json', { schema: 'starmap.learning-return.v1', workspace_id: DATA.workspace_id, revision: DATA.revision,
      node_id: nodeId, created_at: new Date().toISOString(),
      user_understanding: understanding ? [{ node_id: nodeId, text: understanding }] : [],
      open_questions: questions ? [{ node_id: nodeId, text: questions }] : [],
      note: '本文件只包含用户原话。AI 总结需由 Skill 在 TeleAgent 会话结束时生成，并通过 return-patch 校验后合并。' });
    toast('已导出回流草稿与本地补丁');
  } else toast('已加入未同步补丁；导出后交回智能体合并');
}

/* ---------- 训练与复习 ---------- */
function openExercises(nodeId) {
  const exercises = DATA.exercises.filter(e => !nodeId || e.node_ids.includes(nodeId));
  openModal('主动提取训练', 'ACTIVE RECALL · 先答后看',
    `<p>先作答，再核对。离线自评只记为 self_report，不会自动变成独立能力证明；参考答案存在于文件中，不是防作弊环境。</p><div class="exercise-list">${exercises.map(e => `<article class="exercise-card"><div class="exercise-meta">${esc(e.dimension)}</div><b>${esc(e.title)}</b><div>${esc(e.prompt)}</div><button class="btn primary" data-ex="${esc(e.id)}">开始作答</button></article>`).join('')}</div>${exercises.length ? '' : '<p class="empty">此节点暂无练习。</p>'}<div class="row"><button class="btn" id="open-plan">查看复习计划</button></div>`);
  $('#modal-body').querySelectorAll('[data-ex]').forEach(b => b.onclick = () => startExercise(b.dataset.ex));
  $('#open-plan').onclick = showPlan;
}
function startExercise(id) {
  const e = DATA.exercises.find(x => x.id === id);
  state.currentExercise = e;
  state.hintLevel = 0; // 提示状态按题隔离，避免跨练习残留
  $('#modal-body').innerHTML = `<button class="control" id="back-ex">← 返回题目</button><h3 style="margin-top:18px">${esc(e.title)}</h3><p>${esc(e.prompt)}</p><textarea id="response" class="answer" placeholder="先独立写下答案；不要参考其他节点。"></textarea><div id="hint-box"></div><div class="row"><button class="btn" id="hint-btn">请求提示</button><button class="btn primary" id="submit-answer">提交自评</button></div><div id="feedback"></div>`;
  $('#back-ex').onclick = () => openExercises(e.node_ids[0]);
  $('#hint-btn').onclick = () => {
    const max = e.hints.length;
    if (state.hintLevel >= max) { toast(`本题只有 ${max} 级提示`); return; }
    state.hintLevel += 1;
    const hint = e.hints.find(h => h.level === state.hintLevel);
    $('#hint-box').innerHTML = `<div class="hint">提示 ${state.hintLevel} / ${max}：${esc(hint?.text || '')}</div>`;
  };
  $('#submit-answer').onclick = () => submitSelfAssessment(e);
  $('#response').focus();
}
function submitSelfAssessment(e) {
  const response = $('#response').value.trim();
  if (!response) { toast('请先写下作答'); return; }
  const choices = [['correct', '独立答对'], ['partial', '部分正确 / 提示后'], ['incorrect', '答错'], ['unverified', '未能可靠判断']];
  $('#feedback').innerHTML = `<div class="reference"><b>参考作答（提交后显示）</b><br>${esc(e.reference_answer)}</div><p>离线自评记录，不是模型评分或客观测试。</p><div class="row">${choices.map(([v, t]) => `<button class="btn" data-result="${v}">${t}</button>`).join('')}</div>`;
  $('#feedback').querySelectorAll('[data-result]').forEach(b => b.onclick = () => {
    const outcome = b.dataset.result;
    const value = { request_id: crypto.randomUUID(), exercise_id: e.id, node_id: e.node_ids[0], dimension: e.dimension,
      response, outcome, hint_level: state.hintLevel, evidence_type: 'self_report', assessor: 'user_self_report',
      criterion_results: [], feedback: '离线自评；需返回智能体复核', title: e.title };
    state.pending.push({ request_id: value.request_id, base_revision: DATA.revision, event: { type: 'practice', title: '离线主动提取自评' },
      operations: [{ op: 'record_attempt', value }] });
    state.hintLevel = 0;
    saveDraft(); toast('作答与提示已加入未同步补丁'); closeModal();
  });
}
function showPlan() {
  const items = DATA.review_state.filter(r => !r.due || new Date(r.due) <= new Date()).sort((a, b) => (a.due || '').localeCompare(b.due || ''));
  $('#modal-body').innerHTML = `<h3>到期复习</h3><p>确定性优先级：到期 → 需加强 → 节点 ID。浏览不升级。</p>${items.length ? items.map(r => `<article class="exercise-card"><b>${esc(byId(r.node_id)?.title || r.node_id)}</b> · ${esc(stateName(r.state))}<br>到期：${esc(r.due || '未安排')}</article>`).join('') : '<p class="empty">暂无到期项目；可以主动选择新变式。</p>'}<div class="row"><button class="btn" id="plan-back">返回训练</button></div>`;
  $('#plan-back').onclick = () => openExercises();
}

/* ---------- 邻接列表、导入导出 ---------- */
function renderList() {
  const el = $('#list-view');
  if (!layout) return;
  el.innerHTML = '<div class="list-view-head"><div><h2>结构化邻接列表</h2><p class="empty">每一条关系均可通过键盘与列表访问，不依赖画布缩放。</p></div><button class="btn" id="back-canvas">返回画布</button></div>' +
    layout.items.map(v => {
      const n = v.node;
      const es = layout.edges.filter(e => e.from === n.id || e.to === n.id);
      return `<article><h3><button class="btn subtle" data-list-node="${esc(n.id)}">${esc(n.title)} ↗</button></h3><p>${esc(n.summary)}</p><div class="meta">${es.map(e => `<span class="tag">${esc(byId(e.from)?.title)} —${esc(e.predicate)}→ ${esc(byId(e.to)?.title)}</span>`).join('') || '<span class="empty">暂无关系</span>'}</div></article>`;
    }).join('');
  $('#back-canvas').onclick = () => $('#list-btn').click();
  el.querySelectorAll('[data-list-node]').forEach(b => b.onclick = () => { state.selected = b.dataset.listNode; showNode(b.dataset.listNode); renderSelection(); });
}
function download(name, obj) { downloadText(name, JSON.stringify(obj, null, 2), 'application/json'); }
function downloadText(name, text, type) {
  const blob = new Blob([text], { type });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob); a.download = name; a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
function exportPatch() {
  if (!state.pending.length) { toast('暂无本地草稿'); return; }
  download('workspace.patch.json', state.pending[0]);
  toast('已导出第一个补丁；智能体合并后可继续导出其余草稿');
}
function exportSnapshot() { download('starmap.snapshot.json', DATA); toast('已导出完整快照；请勿把本地草稿当已保存'); }
function exportLayoutHints() {
  if (!layout) return;
  const positions = {};
  for (const v of layout.items) positions[v.id] = { x: Math.round(v.x * 100) / 100, y: Math.round(v.y * 100) / 100 };
  download('layout-hints.json', { algorithm: 'relation-cluster-force', footprint: layout.footprint, positions });
  toast('已导出布局锚点；合并后增量更新会尽量保持现有布局');
}
function importSnapshot() {
  const f = $('#import-input').files[0];
  if (!f) return;
  if (f.size > 24_000_000) { toast('文件超过 24 MB'); return; }
  const reader = new FileReader();
  reader.onload = () => {
    try {
      const d = JSON.parse(reader.result);
      if (d.schema_version !== 4 || !Array.isArray(d.nodes) || !Array.isArray(d.edges)) throw Error('schema');
      window.location.hash = 'imported';
      openModal('快照预检通过', 'IMPORT · 不覆盖真相源', '<p>浏览器只展示临时副本，不覆盖真相源。完整导入请使用 CLI：</p><pre>python scripts/workspace.py import --input 你的快照.json --workspace 新目录/workspace.json</pre>');
    } catch { toast('快照结构无效，未导入'); }
  };
  reader.readAsText(f);
  $('#import-input').value = '';
}
function restoreDraft() {
  try {
    const d = JSON.parse(localStorage.getItem(draftKey) || 'null');
    if (d) { state.pending = d.pending || []; saveDraft(); toast(`恢复 ${state.pending.length} 项未同步本地草稿`); }
  } catch { /* 忽略损坏草稿 */ }
}

/* ---------- 侧栏与事件 ---------- */
function buildSidebar() {
  const groups = {};
  DATA.nodes.forEach(n => (groups[n.domain] ??= []).push(n));
  const due = dueItems().length;
  $('#space-title').textContent = DATA.demo ? 'Python 后端 · 教学演示' : (DATA.title || '我的知识宇宙');
  $('#space-description').textContent = DATA.demo ? '虚构教学数据，用于体验完整学习闭环。' : '让每一次学习，都连接到更大的图景。';
  $('#metric-nodes').textContent = DATA.nodes.length;
  $('#metric-domains').textContent = Object.keys(groups).length;
  $('#metric-due').textContent = due;
  $('#due-title').textContent = due ? `${due} 项学习等待回忆` : '建立你的学习节奏';
  $('#due-copy').textContent = due ? '先独立作答，再核对参考。提示会被如实记录。' : '先独立回忆，再核对答案。每次作答都会留下证据。';
  $('#domains').innerHTML = Object.entries(groups).map(([d, ns], i) => `<button class="domain" data-domain="${esc(d)}" style="--domain-color:${color(i)}"><span class="dot"></span>${esc(domainLabel(d))}<span class="count">${ns.length}</span></button>`).join('');
  $('#domains').addEventListener('click', e => {
    const b = e.target.closest('[data-domain]');
    if (!b) return;
    state.domain = b.dataset.domain; state.mode = 'topic'; state.selected = null;
    closeDrawer(); closeSidebar(); setMode(); render(); fit();
  });
  $('#all-domains').onclick = () => { state.domain = null; state.mode = 'global'; state.selected = null; closeDrawer(); closeSidebar(); setMode(); render(); fit(); };
  $('#review-entry').onclick = () => { closeSidebar(); openExercises(); };
  $('#import-side').onclick = () => { closeSidebar(); $('#import-input').click(); };
  $('#export-hints').onclick = () => { closeSidebar(); exportLayoutHints(); };
}
function buildFilters() {
  const types = [...new Set(DATA.edges.map(e => e.type))];
  $('#edge-filter').innerHTML = '<option value="all">全部关系</option>' + types.map(t => `<option value="${esc(t)}">${esc(t)}</option>`).join('');
}
function bind() {
  $('#search').addEventListener('input', e => { state.search = e.target.value.trim().toLowerCase(); state.selected = null; render(); fit(); });
  $('#global-btn').onclick = () => { state.mode = 'global'; state.domain = null; setMode(); render(); fit(); };
  $('#topic-btn').onclick = () => { state.mode = 'topic'; if (state.domain && !DATA.nodes.some(n => n.domain === state.domain)) state.domain = null; setMode(); render(); fit(); };
  $('#list-btn').onclick = () => { state.list = !state.list; $('#list-view').style.display = state.list ? 'block' : 'none'; $('#list-btn').setAttribute('aria-pressed', String(state.list)); renderList(); };
  $('#edge-filter').onchange = e => { state.edgeFilter = e.target.value; renderEdges(); };
  $('#zoom-in').onclick = () => zoom(1.2);
  $('#zoom-out').onclick = () => zoom(1 / 1.2);
  $('#fit').onclick = fit;
  $('#export-patch').onclick = exportPatch;
  $('#export-snapshot').onclick = exportSnapshot;
  $('#import-input').onchange = importSnapshot;
  $('#import-file').onclick = () => $('#import-input').click();
  $('#mobile-menu').onclick = () => { const open = $('#sidebar').classList.toggle('open'); $('#mobile-menu').setAttribute('aria-expanded', String(open)); };
  $('#drawer-scrim').onclick = closeDrawer;
  $('#close-modal').onclick = closeModal;
  $('#modal').addEventListener('click', e => { if (e.target.id === 'modal') closeModal(); });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') { closeDrawer(); closeModal(); closeSidebar(); }
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') { e.preventDefault(); $('#search').focus(); }
    if (e.key === 'Tab' && $('#modal').classList.contains('open')) {
      const focusable = $$('#modal button, #modal textarea, #modal a[href], #modal input, #modal select, #modal [tabindex="0"]').filter(el => !el.disabled);
      if (!focusable.length) return;
      const first = focusable[0], last = focusable.at(-1);
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });
  const graph = $('#graph');
  graph.addEventListener('wheel', e => {
    e.preventDefault();
    const rect = graph.getBoundingClientRect(), mx = e.clientX - rect.left, my = e.clientY - rect.top;
    const old = state.scale, next = clamp(old * Math.exp(-e.deltaY * 0.0012), 0.18, 3.2);
    state.x = mx - (mx - state.x) * next / old; state.y = my - (my - state.y) * next / old;
    state.scale = next; state.autoFit = false;
    applyTransform(); syncLevel();
  }, { passive: false });
  const pointers = new Map();
  let lastDist = 0;
  graph.addEventListener('pointerdown', e => { if (e.target.closest('.node')) return; pointers.set(e.pointerId, { x: e.clientX, y: e.clientY }); graph.setPointerCapture(e.pointerId); graph.classList.add('dragging'); lastDist = 0; });
  graph.addEventListener('pointermove', e => {
    if (!pointers.has(e.pointerId)) return;
    const prev = pointers.get(e.pointerId);
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (pointers.size === 2) {
      const [a, b] = [...pointers.values()];
      const dist = Math.hypot(a.x - b.x, a.y - b.y);
      if (lastDist) { state.scale = clamp(state.scale * (dist / lastDist), 0.18, 3.2); state.autoFit = false; applyTransform(); syncLevel(); }
      lastDist = dist; return;
    }
    state.x += e.clientX - prev.x; state.y += e.clientY - prev.y; state.autoFit = false; applyTransform();
  });
  const up = e => { pointers.delete(e.pointerId); if (!pointers.size) graph.classList.remove('dragging'); lastDist = 0; };
  graph.addEventListener('pointerup', up);
  graph.addEventListener('pointercancel', up);
  graph.addEventListener('dblclick', e => {
    const g = e.target.closest('[data-node]');
    if (!g) return;
    const n = byId(g.dataset.node);
    state.selected = n.id; state.domain = n.domain; state.mode = 'topic';
    setMode(); render(); fit(); showNode(n.id);
  });
  if (window.ResizeObserver) {
    let raf = 0;
    new ResizeObserver(() => { cancelAnimationFrame(raf); raf = requestAnimationFrame(() => { if (state.autoFit) fit(); else applyTransform(); }); }).observe(graph);
  }
}
function init() {
  const focus = DATA.focus_questions?.[0]?.node_ids?.[0];
  state.domain = (byId(focus)?.domain) || DATA.nodes[0]?.domain || null;
  ensureStage();
  buildSidebar(); buildFilters(); setMode(); bind(); restoreDraft();
  render();
  requestAnimationFrame(fit);
  $('#sync').textContent = DATA.demo ? '教学演示数据 · 非真实用户经历' : '本地快照 · 尚未同步';
  $('#sync').classList.remove('pending');
  $('#empty-guide').onclick = () => openModal('从一次学习开始', '把材料交给智能体，不需要先学 JSON 或图谱语法。',
    '<div class="spec-note">“把今天的索引学习加入我的个人知识空间。”<br><br>“我正在准备 Python 后端岗位，先整理已有笔记，再告诉我缺什么。”</div><p>首次构建后，这个页面会从工作区重新生成。你的真实学习记录应保存在个人 workspace.json，而不是教学演示快照中。</p>');
}
init();
