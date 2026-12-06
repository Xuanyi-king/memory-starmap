"""主动提取、证据分级与透明阶梯调度。一次提交原子更新 attempt/state/due。

本模块是学习证据的唯一入口，因此对“通过”类主张采取严格前置条件：
没有真实运行记录不能记客观通过，没有间隔时间不能扩大复习间隔，
练习与节点必须对应，提示等级不得超过题目实际提供的提示数量。
"""
from datetime import timedelta
from graph_core import GraphError, now, parse_time, ident, text

LADDER = [1, 3, 7, 16, 35]
EVIDENCE_ORDER = {"self_report": 0, "simulation_practice": 1, "model_assessed_response": 2,
                  "deterministic_test": 3, "user_artifact": 4}
STRONG_EVIDENCE = {"deterministic_test", "user_artifact", "model_assessed_response"}
MIN_SPACING = timedelta(hours=24)
PASS_OUTCOMES = {"correct", "partial"}


def public_exercise(exercise):
    return {k: v for k, v in exercise.items() if k not in {"reference_answer", "accepted_predicates", "rubric", "criteria"}}


def _criteria(data, required):
    criteria = data.get("criterion_results", [])
    if not isinstance(criteria, list):
        raise GraphError("criterion_results 须为列表")
    for item in criteria:
        if not isinstance(item, dict) or not isinstance(item.get("criterion"), str) or not item["criterion"].strip():
            raise GraphError("每条 criterion_result 需要 criterion 文本")
        if type(item.get("passed")) is not bool:
            raise GraphError("每条 criterion_result 需要布尔 passed")
    if required and not criteria:
        raise GraphError("主张正确/部分正确时必须给出 criterion_results；没有逐条依据不能记录通过")
    return criteria


def _validate_evidence(data, outcome):
    """证据类型决定可主张的强度；越强的类型需要越多可核对的原始记录。"""
    evidence_type = data.get("evidence_type", "model_assessed_response")
    if evidence_type not in EVIDENCE_ORDER:
        raise GraphError("evidence_type 非法")
    criteria = _criteria(data, required=outcome in PASS_OUTCOMES and evidence_type in STRONG_EVIDENCE)
    if evidence_type == "deterministic_test":
        execution = data.get("execution")
        if not isinstance(execution, dict):
            raise GraphError("deterministic_test 需要 execution 对象（真实运行记录），不能只凭描述判定")
        text(execution.get("tool"), "execution.tool", 200)
        text(execution.get("result"), "execution.result", 4000)
        if outcome in PASS_OUTCOMES and any(not c["passed"] for c in criteria):
            raise GraphError("存在未通过 criterion 时不能记录 deterministic_test 通过")
    if evidence_type == "user_artifact":
        text(data.get("artifact_ref"), "artifact_ref", 500)
    if evidence_type in {"model_assessed_response", "deterministic_test", "user_artifact"}:
        text(data.get("assessor"), "assessor", 200)
    return evidence_type, criteria


def record_attempt(w, data):
    exercise_id = ident(data.get("exercise_id"), "exercise_id")
    exercise = next((e for e in w["exercises"] if e["id"] == exercise_id), None)
    if not exercise:
        raise GraphError("练习不存在")
    response = data.get("response")
    if not isinstance(response, str) or not response.strip():
        raise GraphError("需要非空 response；未作答不更新排程")
    outcome = data.get("outcome")
    if outcome not in {"correct", "incorrect", "partial", "unverified"}:
        raise GraphError("outcome 非法")
    hint = data.get("hint_level", 0)
    if type(hint) is not int or hint not in range(4):
        raise GraphError("hint_level 须为 0–3")
    available_hints = len(exercise.get("hints", []))
    if hint > available_hints:
        raise GraphError(f"hint_level {hint} 超过本题实际提供的 {available_hints} 级提示；提示状态不得跨练习残留")
    evidence_type, criteria = _validate_evidence(data, outcome)
    independence = "assisted" if hint else ("self_reported" if evidence_type == "self_report" else "independent")
    if outcome == "unverified":
        independence = "unverified"
    dimension = data.get("dimension", exercise.get("dimension", "understanding"))
    if dimension != exercise.get("dimension", dimension):
        raise GraphError("attempt.dimension 与练习目标维度不一致；证据必须对应练习所测维度")
    node_id = data.get("node_id", exercise.get("node_ids", [None])[0])
    exercise_nodes = exercise.get("node_ids", [])
    if node_id not in exercise_nodes:
        raise GraphError("attempt.node_id 不属于该练习的 node_ids；学习证据必须与练习所属知识节点一致")
    if node_id not in {n["id"] for n in w["nodes"]}:
        raise GraphError("attempt 节点不存在")
    stamp = now()
    previous = [a for a in w["attempts"] if a["node_id"] == node_id and a["dimension"] == dimension]
    prior_success = any(a["outcome"] == "correct" and a["hint_level"] == 0 and a["evidence_type"] in STRONG_EVIDENCE
                        for a in previous)
    earlier = [a for a in previous if (parse_time(stamp) - parse_time(a["at"])) >= MIN_SPACING]
    delayed = bool(earlier and not any(a["exercise_id"] == exercise_id for a in earlier))
    # 间隔守卫：24 小时内已有同节点同维度记录时，不得扩大间隔，也不得声称延迟掌握。
    recent = [a for a in previous if (parse_time(stamp) - parse_time(a["at"])) < MIN_SPACING]
    same_exercise_recent = any(a["exercise_id"] == exercise_id for a in recent)
    spacing_guard = "blocked_recent_attempt" if recent else "clear"
    attempt_id = ident(data.get("attempt_id") or f"attempt-{len(w['attempts']) + 1}", "attempt_id")
    if any(a["id"] == attempt_id for a in w["attempts"]):
        raise GraphError("attempt_id 重复", "conflict")
    evidence = {"id": attempt_id, "type": evidence_type, "title": f"{exercise['title']} 的作答证据",
                "node_ids": [node_id], "attempt_id": attempt_id, "scope": exercise.get("scope", "仅对应本题目标"),
                "limitations": "不推广为全面胜任；模型评价不等同客观测量。", "at": stamp,
                "attribution": "user_submitted" if evidence_type in {"self_report", "user_artifact"} else "assessed"}
    if evidence_type == "deterministic_test":
        evidence["execution"] = {k: str(data["execution"].get(k))[:4000] for k in ("tool", "result")}
    if data.get("artifact_ref"):
        evidence["artifact_ref"] = str(data["artifact_ref"])[:500]
    w["evidence"].append(evidence)
    attempt = {"id": attempt_id, "exercise_id": exercise_id, "exercise_version": exercise.get("version", 1),
               "node_id": node_id, "dimension": dimension, "response": response, "outcome": outcome,
               "hint_level": hint, "independence": independence, "evidence_type": evidence_type,
               "evidence_refs": [evidence["id"]], "assessor": data.get("assessor", "teleagent_rubric"),
               "rubric_version": exercise.get("rubric_version", "v1"), "criterion_results": criteria,
               "feedback": data.get("feedback", ""), "at": stamp,
               "timing": "delayed" if delayed and not recent else "immediate",
               "spacing_guard": spacing_guard,
               "uncertainty": data.get("uncertainty", "model_assessed" if evidence_type == "model_assessed_response" else "none")}
    if evidence_type == "deterministic_test":
        attempt["execution"] = {"tool": str(data["execution"]["tool"])[:200], "result": str(data["execution"]["result"])[:4000]}
    if data.get("artifact_ref"):
        attempt["artifact_ref"] = str(data["artifact_ref"])[:500]
    w["attempts"].append(attempt)
    if outcome == "unverified":
        return {"attempt_ids": [attempt_id], "evidence_ids": [evidence["id"]], "scheduled": False,
                "reason": "未评价仅留痕，不升级知识状态", "spacing_guard": spacing_guard}
    state = next((r for r in w["review_state"] if r["node_id"] == node_id and r["dimension"] == dimension), None)
    if state is None:
        state = {"id": f"review-{len(w['review_state']) + 1}", "node_id": node_id, "dimension": dimension,
                 "state": "unassessed", "stage": 0, "evidence_refs": [], "updated_at": stamp}
        w["review_state"].append(state)
    if evidence_type == "self_report":
        # 自评不能证明独立能力：答对不升级，答错/部分正确降为需加强。
        state["state"] = "needs_support" if outcome != "correct" else state["state"]
        if outcome != "correct":
            state["stage"] = max(0, state["stage"] - 1)
    elif outcome == "correct" and hint == 0 and evidence_type in STRONG_EVIDENCE:
        state["state"] = "demonstrated_delayed" if delayed and not recent else "demonstrated"
        if prior_success and not recent:
            state["stage"] = min(len(LADDER) - 1, state["stage"] + 1)
        elif not prior_success:
            state["stage"] = 0
    elif outcome in PASS_OUTCOMES:
        state["state"] = "needs_support"
        state["stage"] = max(0, state["stage"] - (1 if hint >= 2 else 0))
    else:
        state["state"] = "needs_support"
        state["stage"] = 0
    state["due"] = (parse_time(stamp) + timedelta(days=LADDER[state["stage"]])).isoformat().replace("+00:00", "Z")
    state["evidence_refs"] = list(dict.fromkeys(state["evidence_refs"] + [evidence["id"]]))[-20:]
    state["updated_at"] = stamp
    result = {"attempt_ids": [attempt_id], "evidence_ids": [evidence["id"]], "scheduled": True,
              "state": state["state"], "stage": state["stage"], "due": state["due"],
              "spacing_guard": spacing_guard}
    if same_exercise_recent:
        result["note"] = "24 小时内重复提交同一练习：仅留痕，不扩大复习间隔"
    return result


def review_plan(w, budget=15):
    stamp = now()
    rows = []
    for r in w["review_state"]:
        node = next(n for n in w["nodes"] if n["id"] == r["node_id"])
        due = r.get("due")
        overdue = due is not None and parse_time(due) <= parse_time(stamp)
        priority = (0 if overdue else 1 if r["state"] == "needs_support" else 2)
        rows.append({"node_id": r["node_id"], "title": node["title"], "dimension": r["dimension"],
                     "state": r["state"], "due": due, "overdue": overdue, "minutes": 5,
                     "reason": "到期主动回忆" if overdue else "近期需加强" if r["state"] == "needs_support" else "尚未到期，可选延迟再测",
                     "priority": priority})
    rows.sort(key=lambda r: (r["priority"], r["due"] or "9999", r["node_id"]))
    chosen, used = [], 0
    for row in rows:
        if used + row["minutes"] <= budget:
            chosen.append(row)
            used += row["minutes"]
    return {"status": "ok", "budget_minutes": budget, "used_minutes": used, "items": chosen,
            "note": "按到期、需加强、节点 ID 确定性排序；未评价或浏览不升级。"}


def compute_requirement(req, w):
    """岗位覆盖判定：默认严格。covered 需要全部映射节点都有延迟独立证据、证据类型可核对，
    并且在要求实践时具备应用维度证据；任何自评证据都不能支撑 covered。"""
    if req.get("state") == "unmapped":
        return req
    node_ids = list(req.get("node_ids") or [])
    if not node_ids:
        req["state"] = "gap"
        req["coverage"] = {"ratio": 0.0, "missing": [], "reason": "空间缺少可映射知识"}
        return req
    states = [r for r in w["review_state"] if r["node_id"] in node_ids]
    by_node = {nid: [r for r in states if r["node_id"] == nid] for nid in node_ids}
    delayed_nodes = [nid for nid, rs in by_node.items() if any(r["state"] == "demonstrated_delayed" for r in rs)]
    missing = [nid for nid in node_ids if nid not in delayed_nodes]
    passing = [a for a in w["attempts"] if a["node_id"] in node_ids and a["outcome"] == "correct"]
    weak_evidence = sorted({a["evidence_type"] for a in passing if a["evidence_type"] not in STRONG_EVIDENCE})
    practice_required = req.get("practice_required", True)
    application_ok = any(r["dimension"] == "application" and r["state"] in {"demonstrated", "demonstrated_delayed"}
                         for r in states)
    ratio = round(len(delayed_nodes) / len(node_ids), 3)
    req["coverage"] = {"ratio": ratio, "delayed_nodes": delayed_nodes, "missing": missing,
                       "weak_evidence": weak_evidence, "application_evidence": application_ok,
                       "practice_required": practice_required,
                       "reason": "covered 需要全部映射节点具备延迟独立证据且证据可核对"}
    if not missing and not weak_evidence and (application_ok or not practice_required):
        req["state"] = "covered"
    else:
        req["state"] = "thin"
    return req


def compute_requirements(w):
    for req in w["job_requirements"]:
        compute_requirement(req, w)
    return w["job_requirements"]
