"""学习证据审计回归：覆盖五项已修复漏洞、跨会话回流与布局锚点。"""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from graph_core import GraphError, apply_patch, atomic_json, read_json, validate_workspace, parse_time, now
from learning_engine import compute_requirement, record_attempt
from learning_return import build_return_patch

FIXTURE = ROOT / "fixtures" / "demo-workspace.json"
CRITERIA = [{"criterion": "指出 TypeError", "passed": True}]
EXECUTION = {"tool": "python -c \"d[[1,2]]='x'\"", "result": "TypeError: unhashable type: 'list'"}


def base_attempt(**over):
    value = {"exercise_id": "ex-hashable", "node_id": "n-hashable", "dimension": "memory",
             "response": "TypeError，list 不可哈希", "outcome": "correct", "hint_level": 0,
             "evidence_type": "model_assessed_response", "assessor": "test", "criterion_results": CRITERIA}
    value.update(over)
    return value


class AuditFixTests(unittest.TestCase):
    def setUp(self):
        self.w = read_json(FIXTURE)
        self.w["attempts"] = []
        self.w["review_state"] = []
        self.w["evidence"] = []

    def test_evidence_must_belong_to_exercise_node(self):
        with self.assertRaises(GraphError) as ctx:
            record_attempt(self.w, base_attempt(node_id="n-dict"))
        self.assertIn("不属于该练习", str(ctx.exception))

    def test_dimension_must_match_exercise(self):
        with self.assertRaises(GraphError):
            record_attempt(self.w, base_attempt(dimension="application"))

    def test_objective_pass_requires_real_execution_record(self):
        with self.assertRaises(GraphError) as ctx:
            record_attempt(self.w, base_attempt(evidence_type="deterministic_test"))
        self.assertIn("execution", str(ctx.exception))

    def test_objective_pass_rejected_when_criterion_failed(self):
        with self.assertRaises(GraphError):
            record_attempt(self.w, base_attempt(evidence_type="deterministic_test", execution=EXECUTION,
                                                criterion_results=[{"criterion": "指出 TypeError", "passed": False}]))

    def test_model_pass_requires_criterion_results(self):
        with self.assertRaises(GraphError):
            record_attempt(self.w, base_attempt(criterion_results=[]))

    def test_user_artifact_requires_reference(self):
        with self.assertRaises(GraphError):
            record_attempt(self.w, base_attempt(evidence_type="user_artifact"))

    def test_hint_level_cannot_exceed_exercise_hints(self):
        with self.assertRaises(GraphError) as ctx:
            record_attempt(self.w, base_attempt(hint_level=3))
        self.assertIn("提示", str(ctx.exception))

    def test_repeat_within_24h_does_not_grow_interval(self):
        first = record_attempt(self.w, base_attempt())
        self.assertEqual(first["stage"], 0)
        second = record_attempt(self.w, base_attempt(attempt_id="attempt-second"))
        self.assertEqual(second["spacing_guard"], "blocked_recent_attempt")
        self.assertEqual(second["stage"], 0)
        self.assertIn("note", second)
        # 伪造两次 3 天前的成功记录后，间隔守卫放行，阶梯才允许上升。
        aged = (parse_time(now()) - timedelta(days=3)).isoformat().replace("+00:00", "Z")
        for attempt in self.w["attempts"]:
            attempt["at"] = aged
        third = record_attempt(self.w, base_attempt(attempt_id="attempt-third"))
        self.assertEqual(third["spacing_guard"], "clear")
        self.assertEqual(third["stage"], 1)

    def test_workspace_validation_rejects_mismatched_attempt(self):
        record_attempt(self.w, base_attempt())
        self.w["attempts"][0]["node_id"] = "n-dict"
        with self.assertRaises(GraphError):
            validate_workspace(self.w)

    def test_requirement_covered_requires_full_delayed_strong_application_evidence(self):
        req = copy.deepcopy(self.w["job_requirements"][0])
        node_ids = req["node_ids"]
        for nid in node_ids:
            self.w["review_state"].append({"id": f"review-{nid}", "node_id": nid, "dimension": "understanding",
                                           "state": "demonstrated", "stage": 0, "evidence_refs": [], "updated_at": now()})
        compute_requirement(req, self.w)
        self.assertEqual(req["state"], "thin")
        self.assertEqual(req["coverage"]["ratio"], 0.0)
        for nid in node_ids:
            for r in self.w["review_state"]:
                if r["node_id"] == nid:
                    r["state"] = "demonstrated_delayed"
        compute_requirement(req, self.w)
        self.assertEqual(req["state"], "thin")
        self.assertFalse(req["coverage"]["application_evidence"])
        self.w["review_state"].append({"id": "review-app", "node_id": node_ids[0], "dimension": "application",
                                       "state": "demonstrated_delayed", "stage": 1, "evidence_refs": [], "updated_at": now()})
        compute_requirement(req, self.w)
        self.assertEqual(req["state"], "covered")

    def test_requirement_never_covered_by_self_report(self):
        req = copy.deepcopy(self.w["job_requirements"][0])
        for nid in req["node_ids"]:
            self.w["review_state"].append({"id": f"review-{nid}", "node_id": nid, "dimension": "application",
                                           "state": "demonstrated_delayed", "stage": 1, "evidence_refs": [], "updated_at": now()})
            self.w["attempts"].append({"id": f"attempt-{nid}", "exercise_id": "ex-index", "node_id": nid,
                                       "dimension": "application", "response": "自评", "outcome": "correct",
                                       "hint_level": 0, "evidence_type": "self_report", "at": now(),
                                       "criterion_results": []})
        compute_requirement(req, self.w)
        self.assertEqual(req["state"], "thin")
        self.assertIn("self_report", req["coverage"]["weak_evidence"])

    def test_gap_when_no_mappable_knowledge(self):
        req = {"id": "job-x", "quote": "要求", "node_ids": [], "state": "thin"}
        compute_requirement(req, self.w)
        self.assertEqual(req["state"], "gap")


class ReturnFlowTests(unittest.TestCase):
    def setUp(self):
        self.w = read_json(FIXTURE)

    def test_return_rejects_duplicate_node_and_mastery_claim(self):
        summary = {"request_id": "return-dup", "title": "回流",
                   "new_knowledge": [{"id": "n-dict", "type": "concept", "title": "重复", "domain": "cs.python"}]}
        patch, report = build_return_patch(self.w, summary)
        self.assertEqual(patch["operations"], [])
        self.assertTrue(report["rejected"])
        with self.assertRaises(GraphError):
            build_return_patch(self.w, {"request_id": "return-claim", "title": "回流", "mastery": True})

    def test_return_marks_ai_content_unverified_and_keeps_user_words(self):
        summary = {"request_id": "return-new", "title": "索引深入学习",
                   "new_knowledge": [{"id": "n-btree-height", "type": "mechanism", "title": "B+ 树高度",
                                      "domain": "cs.database", "summary": "树高决定磁盘 IO 次数。"}],
                   "new_relations": [{"id": "e-btree-height", "from": "n-btree-height", "to": "n-btree",
                                      "type": "explains", "predicate": "决定…的 IO 次数", "reason": "推导"}],
                   "user_understanding": [{"id": "note-return-1", "node_id": "n-btree", "text": "我自己总结：范围查询靠叶子链表。"}],
                   "open_questions": [{"id": "note-return-2", "node_id": "n-btree", "text": "页大小变化会怎样影响高度？"}]}
        patch, report = build_return_patch(self.w, summary)
        ops = {o["op"]: o for o in patch["operations"]}
        self.assertIn("upsert_source", ops)
        self.assertEqual(ops["upsert_source"]["value"]["kind"], "model_synthesis")
        self.assertEqual(ops["upsert_source"]["value"]["verification"], "unverified")
        self.assertEqual(ops["add_edge"]["value"]["status"], "candidate")
        notes = [o["value"] for o in patch["operations"] if o["op"] == "add_note"]
        self.assertEqual({n["origin"] for n in notes}, {"user_material"})
        result, _ = apply_patch(self.w, patch)
        self.assertEqual(len(result["notes"]), len(self.w["notes"]) + 2)
        self.assertTrue(any(n["text"] == "我自己总结：范围查询靠叶子链表。" for n in result["notes"]))

    def test_return_correction_appends_block_without_rewriting_original(self):
        node = next(n for n in self.w["nodes"] if n["id"] == "n-hash-index")
        original_blocks = [b["id"] for b in node["blocks"]]
        summary = {"request_id": "return-fix", "title": "纠错",
                   "corrections": [{"node_id": "n-hash-index", "kind": "add_block", "block_id": "b-fix-1",
                                    "heading": "修订：等值与范围", "text": "哈希索引不能高效支持范围查询。",
                                    "base_updated_at": node["updated_at"], "reason": "原表述缺少条件"}]}
        patch, _ = build_return_patch(self.w, summary)
        result, _ = apply_patch(self.w, patch)
        fixed = next(n for n in result["nodes"] if n["id"] == "n-hash-index")
        self.assertEqual([b["id"] for b in fixed["blocks"]][:len(original_blocks)], original_blocks)
        self.assertEqual(fixed["blocks"][-1]["heading"], "修订：等值与范围")

    def test_return_rejects_capability_evidence_from_model(self):
        summary = {"request_id": "return-cap", "title": "能力登记",
                   "capability_evidence": [{"id": "note-cap-1", "node_id": "n-btree", "origin": "model_synthesis",
                                            "artifact_ref": "repo/x", "summary": "AI 生成的答案"}]}
        patch, report = build_return_patch(self.w, summary)
        self.assertEqual(patch["operations"], [])
        self.assertTrue(any(r["kind"] == "capability_evidence" for r in report["rejected"]))

    def test_return_rejects_objective_evidence_without_execution(self):
        summary = {"request_id": "return-practice", "title": "练习回流",
                   "practice_results": [{"exercise_id": "ex-hashable", "node_id": "n-hashable", "dimension": "memory",
                                         "response": "TypeError", "outcome": "correct", "hint_level": 0,
                                         "evidence_type": "deterministic_test", "assessor": "pytest",
                                         "criterion_results": CRITERIA}]}
        patch, report = build_return_patch(self.w, summary)
        self.assertEqual(patch["operations"], [])
        self.assertTrue(report["rejected"])


class LayoutHintTests(unittest.TestCase):
    def test_layout_hints_do_not_change_revision(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "workspace.json"
            atomic_json(path, read_json(FIXTURE))
            hints = Path(tmp) / "hints.json"
            atomic_json(hints, {"algorithm": "relation-cluster-force", "positions": {"n-dict": {"x": 10, "y": 20},
                                                                                    "missing": {"x": 1, "y": 2},
                                                                                    "n-btree": {"x": "bad", "y": 3}}})
            proc = subprocess.run([sys.executable, str(ROOT / "scripts" / "workspace.py"), "layout-hints",
                                   "--workspace", str(path), "--input", str(hints)],
                                  capture_output=True, text=True, encoding="utf-8")
            result = json.loads(proc.stdout)
            self.assertEqual(proc.returncode, 0, result)
            self.assertEqual(result["anchors"], 1)
            w = read_json(path)
            self.assertEqual(w["revision"], read_json(FIXTURE)["revision"])
            self.assertEqual(w["layout"]["positions"], {"n-dict": {"x": 10.0, "y": 20.0}})


if __name__ == "__main__":
    unittest.main()
