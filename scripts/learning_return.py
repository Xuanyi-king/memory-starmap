"""跨会话学习成果回流：把一次 TeleAgent 深入学习会话的结构化总结转换为可校验 GraphPatch。

设计约束（任何一条被违反都直接拒绝，而不是静默修正）：
- 不覆盖用户原始笔记：用户原话只会以新 note 追加，永不修改既有 note。
- 不重复创建已有知识：ID 已存在且未显式声明 supplement 时拒绝。
- 不把 AI 生成答案记为用户能力：能力证据必须带 artifact_ref 且来源为用户产物；
  任何 mastery/已掌握 之类的主张字段都会被拒绝。
- 纠错只追加修订块或撤回边，不改写原块文本。
- 没有来源的新知识自动标记 model_synthesis + unverified，不会伪装成已核验。
"""
from __future__ import annotations
import copy
from graph_core import GraphError, ident, now, text

BLOCK_KINDS = {"text", "code", "math", "table", "diagram", "example", "counterexample", "question"}
FORBIDDEN_CLAIMS = {"mastery", "mastered", "demonstrated", "proficiency", "score", "level", "已掌握", "掌握度"}


def _check_no_claims(value, path):
    if isinstance(value, dict):
        for key, item in value.items():
            if str(key).lower() in FORBIDDEN_CLAIMS:
                raise GraphError(f"{path}.{key} 不允许：回流不能直接声明掌握度或评分", "invalid")
            _check_no_claims(item, f"{path}.{key}")
    elif isinstance(value, list):
        for i, item in enumerate(value):
            _check_no_claims(item, f"{path}[{i}]")


def _synthesis_source(summary):
    sid = ident(summary.get("synthesis_source_id", "src-return-synthesis"), "synthesis_source_id")
    return {"id": sid, "title": text(summary.get("synthesis_title", "本轮深入学习会话综合"), "synthesis_title", 500),
            "kind": "model_synthesis", "verification": "unverified",
            "note": "由 Skill 在学习会话结束后整理，未经原文逐条核验", "retrieved_at": now()[:10]}


def build_return_patch(workspace, summary):
    _check_no_claims(summary, "summary")
    request_id = ident(summary.get("request_id"), "request_id")
    nodes = {n["id"]: n for n in workspace["nodes"]}
    sources = {s["id"]: s for s in workspace["sources"]}
    edges = {e["id"]: e for e in workspace["edges"]}
    notes = {n["id"]: n for n in workspace["notes"]}
    operations, report = [], {"accepted": [], "rejected": [], "warnings": []}

    def reject(kind, item, reason):
        report["rejected"].append({"kind": kind, "id": item.get("id") if isinstance(item, dict) else str(item), "reason": reason})

    synthesis_added = False

    def ensure_source(refs):
        nonlocal synthesis_added
        refs = [r for r in (refs or []) if r in sources]
        if refs:
            return refs
        if not synthesis_added:
            operations.append({"op": "upsert_source", "value": _synthesis_source(summary)})
            report["accepted"].append({"kind": "source", "id": "src-return-synthesis",
                                       "note": "无来源内容统一标记 model_synthesis + unverified"})
            synthesis_added = True
        return ["src-return-synthesis"]

    for item in summary.get("new_knowledge", []):
        try:
            nid = ident(item.get("id"), "new_knowledge.id")
        except GraphError as exc:
            reject("new_knowledge", item, str(exc))
            continue
        if nid in nodes:
            reject("new_knowledge", item, "ID 已存在；请改为 supplement 补充内容块，或复用原节点")
            continue
        value = {"id": nid, "type": item.get("type", "concept"), "title": text(item.get("title"), "title", 500),
                 "domain": text(item.get("domain"), "domain", 200), "summary": item.get("summary", ""),
                 "aliases": item.get("aliases", []), "blocks": [], "status": item.get("status", "active"),
                 "source_refs": ensure_source(item.get("source_refs"))}
        for block in item.get("blocks", []):
            if block.get("kind") not in BLOCK_KINDS:
                reject("block", block, "内容块 kind 非法")
                continue
            value["blocks"].append({"id": ident(block.get("id"), "block.id"), "kind": block["kind"],
                                    "heading": block.get("heading", ""), "text": block.get("text", ""),
                                    "source_refs": ensure_source(block.get("source_refs"))})
        operations.append({"op": "add_node", "value": value})
        report["accepted"].append({"kind": "new_knowledge", "id": nid})

    for item in summary.get("supplements", []):
        nid = item.get("node_id")
        if nid not in nodes:
            reject("supplement", item, "目标节点不存在")
            continue
        old = nodes[nid]
        if not old.get("updated_at"):
            reject("supplement", item, "目标节点缺少 updated_at，无法安全并发追加；请先运行 workspace.py normalize")
            continue
        if item.get("base_updated_at") != old.get("updated_at"):
            reject("supplement", item, "base_updated_at 与当前节点版本不一致；请重新读取后提交")
            continue
        new_blocks = []
        for block in item.get("blocks", []):
            if block.get("kind") not in BLOCK_KINDS:
                reject("block", block, "内容块 kind 非法")
                continue
            new_blocks.append({"id": ident(block.get("id"), "block.id"), "kind": block["kind"],
                               "heading": block.get("heading", ""), "text": block.get("text", ""),
                               "source_refs": ensure_source(block.get("source_refs"))})
        if not new_blocks:
            continue
        value = copy.deepcopy(old)
        value["blocks"] = value.get("blocks", []) + new_blocks
        operations.append({"op": "upsert_node", "value": value, "base_updated_at": old.get("updated_at"),
                           "update_reason": text(item.get("reason", "学习会话补充内容"), "reason", 2000)})
        report["accepted"].append({"kind": "supplement", "id": nid, "added_blocks": len(new_blocks)})

    for item in summary.get("new_relations", []):
        eid = item.get("id")
        try:
            ident(eid, "new_relations.id")
        except GraphError as exc:
            reject("new_relations", item, str(exc))
            continue
        if eid in edges:
            reject("new_relations", item, "边 ID 已存在；请复用原边")
            continue
        if item.get("from") not in nodes and not any(o["value"].get("id") == item.get("from") for o in operations if o["op"] == "add_node"):
            reject("new_relations", item, "起点不存在且未在本补丁创建")
            continue
        if item.get("to") not in nodes and not any(o["value"].get("id") == item.get("to") for o in operations if o["op"] == "add_node"):
            reject("new_relations", item, "终点不存在且未在本补丁创建")
            continue
        if item.get("type") not in {"contains", "prerequisite_for", "implements", "explains", "causes", "contributes_to",
                                    "contrasts_with", "applies_to", "constrained_by", "resolves", "example_of", "tests",
                                    "supports", "refutes", "required_by"}:
            reject("new_relations", item, "关系类型非法")
            continue
        value = {"id": eid, "from": item["from"], "to": item["to"], "type": item["type"],
                 "predicate": text(item.get("predicate"), "predicate", 500), "reason": item.get("reason", ""),
                 "status": item.get("status", "candidate"), "source_refs": ensure_source(item.get("source_refs"))}
        operations.append({"op": "add_edge", "value": value})
        report["accepted"].append({"kind": "new_relations", "id": eid,
                                   "note": "模型推断关系默认 candidate，不参与事实推断" if value["status"] == "candidate" else ""})

    for item in summary.get("corrections", []):
        nid = item.get("node_id")
        if nid not in nodes:
            reject("correction", item, "目标节点不存在")
            continue
        kind = item.get("kind", "add_block")
        if kind == "retract_edge":
            eid = item.get("edge_id")
            if eid not in edges:
                reject("correction", item, "待撤回边不存在")
                continue
            operations.append({"op": "retract_edge", "value": eid})
            report["accepted"].append({"kind": "correction", "id": eid, "note": "撤回错误关系，保留历史事件"})
            continue
        if kind != "add_block":
            reject("correction", item, "纠错只允许 add_block 或 retract_edge；不得改写原块或用户笔记")
            continue
        old = nodes[nid]
        if not old.get("updated_at"):
            reject("correction", item, "目标节点缺少 updated_at，无法安全并发追加；请先运行 workspace.py normalize")
            continue
        if item.get("base_updated_at") != old.get("updated_at"):
            reject("correction", item, "base_updated_at 与当前节点版本不一致")
            continue
        block = {"id": ident(item.get("block_id"), "block_id"), "kind": item.get("block_kind", "text"),
                 "heading": text(item.get("heading", "修订"), "heading", 500),
                 "text": text(item.get("text"), "text", 100000),
                 "source_refs": ensure_source(item.get("source_refs"))}
        if block["kind"] not in BLOCK_KINDS:
            reject("correction", item, "内容块 kind 非法")
            continue
        value = copy.deepcopy(old)
        value["blocks"] = value.get("blocks", []) + [block]
        operations.append({"op": "upsert_node", "value": value, "base_updated_at": old.get("updated_at"),
                           "update_reason": text(item.get("reason", "纠正原有表述"), "reason", 2000)})
        report["accepted"].append({"kind": "correction", "id": nid, "note": "以修订块追加，原块保留"})

    def add_note(item, scene, origin, title):
        nid = item.get("id")
        try:
            ident(nid, "note.id")
        except GraphError as exc:
            reject("note", item, str(exc))
            return
        if nid in notes:
            reject("note", item, "笔记 ID 已存在；用户原话不得覆盖")
            return
        node_ids = [n for n in item.get("node_ids", []) if n in nodes]
        if not node_ids and item.get("node_id") in nodes:
            node_ids = [item["node_id"]]
        if not node_ids:
            reject("note", item, "笔记必须关联至少一个已有节点")
            return
        operations.append({"op": "add_note", "value": {
            "id": nid, "title": text(title, "note.title", 500),
            "text": text(item.get("text"), "note.text", 100000), "node_ids": node_ids,
            "scene": scene, "origin": origin, "at": item.get("at") or now(),
            "session": summary.get("session", {})}})
        report["accepted"].append({"kind": "note", "id": nid, "scene": scene})

    for item in summary.get("user_understanding", []):
        add_note(item, "learning_return", "user_material", item.get("title", "我的理解（用户原话）"))
    for item in summary.get("open_questions", []):
        add_note(item, "open_question", "user_material", item.get("title", "尚未解决的问题"))

    for item in summary.get("practice_results", []):
        value = {k: item.get(k) for k in ("exercise_id", "node_id", "dimension", "response", "outcome", "hint_level",
                                          "evidence_type", "assessor", "criterion_results", "execution",
                                          "artifact_ref", "feedback", "uncertainty") if item.get(k) is not None}
        if not value.get("response"):
            reject("practice_result", item, "缺少用户真实作答；AI 讲解不能作为作答记录")
            continue
        if value.get("evidence_type") in {"deterministic_test", "user_artifact"} and not (
                value.get("execution") or value.get("artifact_ref")):
            reject("practice_result", item, "客观证据缺少 execution 或 artifact_ref")
            continue
        value.setdefault("attempt_id", item.get("attempt_id") or f"attempt-{request_id}-{len(operations)}")
        operations.append({"op": "record_attempt", "value": value})
        report["accepted"].append({"kind": "practice_result", "id": value["attempt_id"],
                                   "note": "证据强度由 learning_engine 二次校验"})

    for item in summary.get("capability_evidence", []):
        if item.get("origin") not in {"user_artifact", "user_submitted"}:
            reject("capability_evidence", item, "能力证据必须来自用户产物；AI 生成内容不能记为用户能力")
            continue
        if not str(item.get("artifact_ref", "")).strip():
            reject("capability_evidence", item, "缺少 artifact_ref；没有可核对产物不能记能力证据")
            continue
        if item.get("node_id") not in nodes:
            reject("capability_evidence", item, "节点不存在")
            continue
        report["warnings"].append("能力证据需通过 record_attempt 与练习绑定后才计入覆盖判断；本条仅登记产物引用")
        operations.append({"op": "add_note", "value": {
            "id": ident(item.get("id"), "capability_evidence.id"),
            "title": text(item.get("title", "能力产物登记"), "title", 500),
            "text": text(item.get("summary", ""), "summary", 20000),
            "node_ids": [item["node_id"]], "scene": "capability_artifact", "origin": "user_artifact",
            "artifact_ref": str(item["artifact_ref"])[:500], "at": item.get("at") or now()}})
        report["accepted"].append({"kind": "capability_evidence", "id": item.get("id")})

    patch = {"request_id": request_id, "base_revision": workspace["revision"],
             "event": {"type": "learning_return", "title": text(summary.get("title", "学习成果回流"), "title", 500),
                       "session": summary.get("session", {})},
             "operations": operations}
    report["operation_count"] = len(operations)
    report["note"] = "回流只追加与撤回，不覆盖用户原话；AI 内容默认 unverified，能力证据必须有用户产物"
    return patch, report
