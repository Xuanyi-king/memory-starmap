"""忆星图 VNext：版本化 property graph 内核。仅 Python 标准库。"""
from __future__ import annotations
import copy
import datetime as dt
import hashlib
import json
import os
import re
from pathlib import Path

SCHEMA_VERSION = 4
MAX_BYTES = 24_000_000
ID_RE = re.compile(r"[a-z0-9][a-z0-9_.-]{0,95}$")
RELATIONS = {"contains", "prerequisite_for", "implements", "explains", "causes", "contributes_to",
             "contrasts_with", "applies_to", "constrained_by", "resolves", "example_of", "tests",
             "supports", "refutes", "required_by"}
NODE_TYPES = {"concept", "mechanism", "algorithm", "comparison", "math", "engineering", "question", "cause", "skill"}
EDGE_STATUS = {"confirmed", "candidate", "refuted"}
SOURCE_KINDS = {"user_material", "primary_source", "secondary_source", "model_synthesis"}
VERIFICATIONS = {"verified_support", "reachable_only", "unverified", "contradicted"}
DIMENSIONS = {"memory", "understanding", "application"}

class GraphError(ValueError):
    def __init__(self, message, code="invalid", details=None):
        super().__init__(message)
        self.code, self.details = code, details or []

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

def parse_time(value):
    if not isinstance(value, str):
        raise GraphError("时间必须带时区")
    try:
        result = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise GraphError("无效 ISO 8601 时间") from None
    if result.tzinfo is None:
        raise GraphError("时间缺少时区")
    return result.astimezone(dt.timezone.utc)

def ident(value, label="ID"):
    if not isinstance(value, str) or not ID_RE.fullmatch(value):
        raise GraphError(f"{label} 须为 1–96 位小写字母/数字/._-")
    return value

def text(value, label, limit=20000, optional=False):
    if optional and value is None:
        return ""
    if not isinstance(value, str) or len(value) > limit or (not optional and not value.strip()):
        raise GraphError(f"{label} 须为不超过 {limit} 字符的文本")
    if any((ord(c) < 32 and c not in "\t\n\r") or 0xD800 <= ord(c) <= 0xDFFF for c in value):
        raise GraphError(f"{label} 含非法控制字符")
    return value

def unique(values, label):
    if not isinstance(values, list) or len(values) != len(set(map(str, values))):
        raise GraphError(f"{label} 须为不重复列表")
    return values

def read_json(path):
    p = Path(path)
    if p.stat().st_size > MAX_BYTES:
        raise GraphError("输入超过 24 MB 上限", "invalid")
    def pairs(items):
        out = {}
        for k, v in items:
            if k in out:
                raise GraphError("JSON 含重复字段")
            out[k] = v
        return out
    def constant(value):
        raise GraphError(f"非法 JSON 数值 {value}")
    try:
        return json.loads(p.read_text(encoding="utf-8-sig"), object_pairs_hook=pairs, parse_constant=constant)
    except (json.JSONDecodeError, UnicodeError) as exc:
        raise GraphError(f"JSON/UTF-8 无效: {exc}") from None

def atomic_json(path, data):
    payload = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    if len(payload.encode("utf-8")) > MAX_BYTES:
        raise GraphError("结果超过 24 MB，旧文件未修改")
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(f".{p.name}.{os.getpid()}.tmp")
    try:
        with open(tmp, "x", encoding="utf-8", newline="\n") as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, p)
    finally:
        if tmp.exists():
            tmp.unlink()

def blank_workspace(workspace_id="starmap"):
    stamp = now()
    return {"schema_version": SCHEMA_VERSION, "workspace_id": ident(workspace_id, "workspace_id"),
            "title": "我的忆星图", "revision": 0, "created_at": stamp, "updated_at": stamp,
            "nodes": [], "edges": [], "sources": [], "notes": [], "events": [], "exercises": [],
            "attempts": [], "review_state": [], "job_requirements": [], "evidence": [], "conflicts": [],
            "focus_questions": [], "layout": {}, "request_log": {}}

def index(items, label):
    if not isinstance(items, list):
        raise GraphError(f"{label} 须为列表")
    out = {}
    for item in items:
        if not isinstance(item, dict):
            raise GraphError(f"{label} 项须为对象")
        key = ident(item.get("id"), f"{label}.id")
        if key in out:
            raise GraphError(f"{label} 存在重复 ID: {key}")
        out[key] = item
    return out

def validate_source(s):
    if s.get("kind") not in SOURCE_KINDS or s.get("verification") not in VERIFICATIONS:
        raise GraphError("来源 kind/verification 非法")
    text(s.get("title"), "source.title", 500)
    url = s.get("url")
    if url is not None and (not isinstance(url, str) or not url.startswith("https://") or len(url) > 2000):
        raise GraphError("来源 URL 仅允许 https")
    if s.get("verification") == "verified_support":
        if s.get("kind") == "model_synthesis":
            raise GraphError("模型综合不能标为 verified_support")
        text(s.get("support") or s.get("locator"), "已核验来源需要 support/locator", 10000)

def validate_block(b):
    if b.get("kind") not in {"text", "code", "math", "table", "diagram", "example", "counterexample", "question"}:
        raise GraphError("内容块 kind 非法")
    text(b.get("text", ""), "block.text", 100000, optional=True)
    text(b.get("heading", ""), "block.heading", 500, optional=True)

def validate_node(n):
    if n.get("type") not in NODE_TYPES or n.get("status") not in {"active", "stub", "tombstone"}:
        raise GraphError("节点 type/status 非法")
    text(n.get("title"), "node.title", 500)
    text(n.get("summary", ""), "node.summary", 10000, optional=True)
    if not isinstance(n.get("domain"), str) or not n["domain"].strip():
        raise GraphError("node.domain 不能为空")
    aliases = n.get("aliases", [])
    if not isinstance(aliases, list) or not all(isinstance(a, str) for a in aliases):
        raise GraphError("aliases 须为字符串列表")
    blocks = n.get("blocks", [])
    if not isinstance(blocks, list):
        raise GraphError("blocks 须为列表")
    for b in blocks:
        validate_block(b)
        ident(b.get("id"), "block.id")

def validate_workspace(w):
    if w.get("schema_version") != SCHEMA_VERSION:
        raise GraphError("仅支持 schema 4", "unsupported")
    ident(w.get("workspace_id"), "workspace_id")
    if type(w.get("revision")) is not int or w["revision"] < 0:
        raise GraphError("revision 非法")
    required = ["nodes", "edges", "sources", "notes", "events", "exercises", "attempts", "review_state",
                "job_requirements", "evidence", "conflicts", "focus_questions"]
    for key in required:
        if not isinstance(w.get(key), list):
            raise GraphError(f"{key} 须为列表")
    nodes, sources = index(w["nodes"], "nodes"), index(w["sources"], "sources")
    for s in sources.values():
        validate_source(s)
    for n in nodes.values():
        validate_node(n)
        if any(r not in sources for r in n.get("source_refs", [])):
            raise GraphError(f"节点 {n['id']} 引用不存在来源")
    edges = index(w["edges"], "edges")
    for e in edges.values():
        if e.get("from") not in nodes or e.get("to") not in nodes:
            raise GraphError(f"边 {e['id']} 端点不存在")
        if e.get("type") not in RELATIONS or e.get("status") not in EDGE_STATUS:
            raise GraphError(f"边 {e['id']} 类型/状态非法")
        text(e.get("predicate"), "edge.predicate", 500)
        text(e.get("reason", ""), "edge.reason", 10000, optional=True)
        if any(r not in sources for r in e.get("source_refs", [])):
            raise GraphError(f"边 {e['id']} 来源不存在")
    semantic_keys = set()
    for e in edges.values():
        key = (e["from"], e["type"], e["to"], e.get("conditions", ""))
        if key in semantic_keys:
            raise GraphError("存在重复语义关系；请复用原边 ID", "conflict")
        semantic_keys.add(key)
    # 仅严格前置子图禁止有向环；一般语义图允许多父与横向环。
    adj = {}
    for e in edges.values():
        if e["type"] == "prerequisite_for" and e["status"] == "confirmed":
            adj.setdefault(e["from"], []).append(e["to"])
    visiting, done = set(), set()
    def visit(node):
        if node in visiting:
            raise GraphError("confirmed prerequisite_for 存在严格前置环", "conflict")
        if node in done:
            return
        visiting.add(node)
        for nxt in adj.get(node, []):
            visit(nxt)
        visiting.remove(node)
        done.add(node)
    for node in adj:
        visit(node)
    for collection in ("notes", "exercises", "attempts", "evidence", "job_requirements"):
        index(w[collection], collection)
    exercises = index(w["exercises"], "exercises")
    for ex in exercises.values():
        if ex.get("dimension") not in DIMENSIONS:
            raise GraphError(f"练习 {ex['id']} dimension 非法")
        if not isinstance(ex.get("node_ids"), list) or not ex["node_ids"]:
            raise GraphError(f"练习 {ex['id']} 必须绑定至少一个知识节点")
        if any(n not in nodes for n in ex["node_ids"]):
            raise GraphError(f"练习 {ex['id']} 引用不存在节点")
        levels = [h.get("level") for h in ex.get("hints", []) if isinstance(h, dict)]
        if len(levels) != len(set(levels)) or any(type(l) is not int or l not in range(1, 4) for l in levels):
            raise GraphError(f"练习 {ex['id']} 提示等级须为 1–3 且不重复")
    for a in w["attempts"]:
        exercise = exercises.get(a.get("exercise_id"))
        if exercise is None:
            raise GraphError("attempt 引用不存在练习")
        if a.get("node_id") not in exercise["node_ids"]:
            raise GraphError("attempt.node_id 不属于该练习的 node_ids；学习证据必须与练习所属节点一致")
        if a.get("dimension") != exercise["dimension"]:
            raise GraphError("attempt.dimension 与练习目标维度不一致")
        if a.get("outcome") not in {"correct", "incorrect", "partial", "unverified"}:
            raise GraphError("attempt.outcome 非法")
        if a.get("hint_level") not in {0, 1, 2, 3} or a["hint_level"] > len(exercise.get("hints", [])):
            raise GraphError("hint_level 非法或超过本题提示数量")
        if a.get("evidence_type") not in {"self_report", "simulation_practice", "model_assessed_response",
                                         "deterministic_test", "user_artifact"}:
            raise GraphError("attempt.evidence_type 非法")
        criteria = a.get("criterion_results", [])
        if not isinstance(criteria, list) or any(
                not isinstance(c, dict) or not isinstance(c.get("criterion"), str) or type(c.get("passed")) is not bool
                for c in criteria):
            raise GraphError("criterion_results 结构非法")
        if a["evidence_type"] == "deterministic_test":
            execution = a.get("execution")
            if not isinstance(execution, dict) or not str(execution.get("tool", "")).strip() or not str(execution.get("result", "")).strip():
                raise GraphError("deterministic_test 需要 execution.tool 与 execution.result 真实运行记录")
        if a["evidence_type"] == "user_artifact" and not str(a.get("artifact_ref", "")).strip():
            raise GraphError("user_artifact 需要 artifact_ref")
    evidence_index = index(w["evidence"], "evidence")
    for ev in evidence_index.values():
        if ev.get("type") not in {"self_report", "simulation_practice", "model_assessed_response",
                                  "deterministic_test", "user_artifact"}:
            raise GraphError("evidence.type 非法")
        if any(n not in nodes for n in ev.get("node_ids", [])):
            raise GraphError("evidence 引用不存在节点")
    for note in w["notes"]:
        for field in ("title", "text", "scene", "origin"):
            if field in note and not isinstance(note[field], str):
                raise GraphError(f"note.{field} 须为字符串")
        if any(n not in nodes for n in note.get("node_ids", [])):
            raise GraphError("note 引用不存在节点")
    for r in w["review_state"]:
        if r.get("dimension") not in DIMENSIONS or r.get("state") not in {"unassessed", "needs_support", "demonstrated", "demonstrated_delayed"}:
            raise GraphError("review_state 非法")
        if r.get("node_id") not in nodes:
            raise GraphError("review_state 节点不存在")
    for req in w["job_requirements"]:
        text(req.get("quote"), "job requirement quote", 4000)
        if req.get("state") not in {"covered", "thin", "gap", "unmapped"}:
            raise GraphError("岗位要求状态非法")
        if any(n not in nodes for n in req.get("node_ids", [])):
            raise GraphError("岗位要求节点不存在")
    return True

def public_workspace(w):
    return {**w, "request_log": {}}

def apply_patch(w, patch):
    """纯函数补丁合并；调用方负责锁、原子落盘和 request 幂等。"""
    if patch.get("base_revision") != w["revision"]:
        raise GraphError(f"基础版本 {patch.get('base_revision')} 与当前 {w['revision']} 不一致；请重新读取相关子图", "conflict")
    if not isinstance(patch.get("operations"), list) or len(patch["operations"]) > 1000:
        raise GraphError("operations 须为不超过 1000 项的列表")
    result = copy.deepcopy(w)
    idx = {k: index(result[k], k) for k in ("nodes", "edges", "sources", "notes", "exercises", "job_requirements")}
    previous = {}
    touched_ids = []
    changed = {"added": 0, "updated": 0, "reused": 0, "retracted": 0}
    for operation in patch["operations"]:
        op = operation.get("op")
        value = operation.get("value")
        if isinstance(value, dict) and isinstance(value.get("id"), str):
            touched_ids.append(value["id"])
        if op in {"upsert_node", "add_node", "upsert_edge", "add_edge", "upsert_source", "upsert_exercise", "add_note", "add_job_requirement"}:
            if not isinstance(value, dict):
                raise GraphError(f"{op}.value 须为对象")
            key = {"upsert_node": "nodes", "add_node": "nodes", "upsert_edge": "edges", "add_edge": "edges",
                   "upsert_source": "sources", "upsert_exercise": "exercises", "add_note": "notes",
                   "add_job_requirement": "job_requirements"}[op]
            item_id = ident(value.get("id"), f"{op}.id")
            old = idx[key].get(item_id)
            if old is not None and op in {"add_node", "add_edge", "add_note", "add_job_requirement"}:
                if old == value:
                    changed["reused"] += 1
                    continue
                raise GraphError(f"add 操作 ID 已存在且内容不同: {item_id}", "conflict")
            if op in {"upsert_edge", "add_edge"}:
                if old == value:
                    changed["reused"] += 1
                    continue
                # 同语义键复用；限定条件不同应另建 ID。
                semantic = lambda e: (e["from"], e["type"], e["to"], e.get("conditions", ""))
                candidates = [e for e in result["edges"] if semantic(e) == semantic(value)]
                if candidates:
                    changed["reused"] += 1
                    continue
            if old is not None:
                expected = operation.get("base_updated_at")
                if expected != old.get("updated_at"):
                    raise GraphError(f"对象 {item_id} 已被修改，拒绝覆盖；请先解决冲突", "conflict")
                text(operation.get("update_reason"), "update_reason", 2000)
                previous.setdefault(key, {})[item_id] = copy.deepcopy(old)
                value = {**copy.deepcopy(value), "updated_at": now()}
                changed["updated"] += 1
            else:
                value = {**copy.deepcopy(value), "created_at": value.get("created_at") or now(), "updated_at": value.get("updated_at") or now()}
                changed["added"] += 1
            result[key] = [x for x in result[key] if x["id"] != item_id] + [value]
            idx[key][item_id] = value
        elif op in {"retract_edge", "retract_node"}:
            key = "edges" if op == "retract_edge" else "nodes"
            item_id = ident(value if isinstance(value, str) else value.get("id"), "id")
            old = idx[key].get(item_id)
            if old is None:
                changed["reused"] += 1
                continue
            previous.setdefault(key, {})[item_id] = copy.deepcopy(old)
            result[key] = [x for x in result[key] if x["id"] != item_id]
            changed["retracted"] += 1
        elif op == "add_focus":
            item = copy.deepcopy(value)
            ident(item.get("id"), "focus.id")
            if item["id"] not in index(result["focus_questions"], "focus"):
                result["focus_questions"].append(item)
                changed["added"] += 1
        elif op == "add_conflict":
            result["conflicts"].append(copy.deepcopy(value))
            changed["added"] += 1
        elif op == "record_attempt":
            from learning_engine import record_attempt
            outcome = record_attempt(result, value)
            changed["added"] += len(outcome["attempt_ids"])
        else:
            raise GraphError(f"未知补丁操作: {op}")
    event = {"id": ident(patch.get("request_id"), "request_id"), "type": patch.get("event", {}).get("type", "learning"),
             "title": text(patch.get("event", {}).get("title", "知识更新"), "event.title", 500),
             "at": now(), "base_revision": w["revision"], "node_ids": sorted(set(touched_ids))}
    result["events"].append(event)
    result["revision"] += 1
    result["updated_at"] = now()
    result["_undo"] = previous
    validate_workspace(result)
    return result, changed

def subgraph(w, query):
    """只返回与查询相关的实体、邻接边和状态，供 Skill 按需读取。"""
    terms = str(query.get("query", "")).casefold().split()
    domains = set(query.get("domains", []))
    node_ids = set(query.get("node_ids", []))
    candidates = w["nodes"]
    if node_ids:
        candidates = [n for n in candidates if n["id"] in node_ids]
    elif terms or domains:
        candidates = [n for n in candidates if (not domains or n["domain"] in domains) and
                      (not terms or all(t in (n["id"] + " " + n["title"] + " " + " ".join(n.get("aliases", []))).casefold() for t in terms))]
    selected = {n["id"] for n in candidates[:query.get("limit", 80)]}
    hops = query.get("hops", 1)
    frontier = set(selected)
    for _ in range(hops):
        extra = set()
        for e in w["edges"]:
            if e["from"] in frontier:
                extra.add(e["to"])
            if e["to"] in frontier:
                extra.add(e["from"])
        frontier = extra - selected
        selected |= frontier
    ids = set(selected)
    return {"status": "ok", "revision": w["revision"], "total_nodes": len(w["nodes"]), "total_edges": len(w["edges"]),
            "nodes": [n for n in w["nodes"] if n["id"] in ids],
            "edges": [e for e in w["edges"] if e["from"] in ids and e["to"] in ids],
            "sources": [s for s in w["sources"] if s["id"] in {r for n in w["nodes"] if n["id"] in ids for r in n.get("source_refs", [])}],
            "review_state": [r for r in w["review_state"] if r["node_id"] in ids],
            "truncated": len(selected) > len(candidates[:query.get("limit", 80)])}

def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
