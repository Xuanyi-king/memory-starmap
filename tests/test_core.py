import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from graph_core import GraphError, apply_patch, atomic_json, blank_workspace, digest, read_json, validate_workspace
from learning_engine import review_plan

FIXTURE = ROOT / "fixtures" / "demo-workspace.json"

class GraphTests(unittest.TestCase):
    def setUp(self):
        self.w = read_json(FIXTURE)
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "workspace.json"
        atomic_json(self.path, self.w)
    def tearDown(self):
        self.tmp.cleanup()
    def cli(self, *args):
        p = subprocess.run([sys.executable, str(ROOT/"scripts"/"workspace.py"), *args], capture_output=True, text=True, encoding="utf-8")
        return p.returncode, json.loads(p.stdout)
    def patch(self, operations, rid="req-test", base=None):
        p = Path(self.tmp.name)/"patch.json"
        atomic_json(p, {"request_id":rid,"base_revision":self.w["revision"] if base is None else base,"event":{"type":"learning","title":"测试"},"operations":operations})
        return p
    def test_t01_fixture_is_deep_semantic_network(self):
        validate_workspace(self.w)
        self.assertGreaterEqual(len(self.w["nodes"]), 25)
        self.assertGreaterEqual(len(self.w["edges"]), 30)
        self.assertTrue(any(n["domain"] == "cs.database" for n in self.w["nodes"]))
        self.assertTrue(any(e["from"] == "n-hash-table" and e["to"] == "n-btree" for e in self.w["edges"]))
    def test_t03_incremental_reuses_id_and_atomic_apply(self):
        new_node={"id":"n-json","type":"concept","title":"JSON 映射","domain":"cs.python","summary":"JSON object 在 Python 中可映射为 dict。","blocks":[],"source_refs":["src-demo"],"status":"active"}
        p=self.patch([{"op":"upsert_node","value":new_node},{"op":"add_edge","value":{"id":"e-json-dict","from":"n-json","to":"n-dict","type":"applies_to","predicate":"可解码为","reason":"JSON 对象与 Python 映射的接口关系","status":"confirmed","source_refs":["src-demo"]}}])
        code,result=self.cli("apply","--workspace",str(self.path),"--patch",str(p))
        self.assertEqual(code,0,result);self.assertEqual(result["revision"],2)
        code,result=self.cli("apply","--workspace",str(self.path),"--patch",str(p))
        self.assertTrue(result["replayed"]);self.assertEqual(result["current_revision"],2)
        w=read_json(self.path);self.assertEqual(sum(n["id"]=="n-json" for n in w["nodes"]),1)
    def test_t04_cross_domain_edge_is_specific(self):
        edge=next(e for e in self.w["edges"] if e["id"]=="e-25")
        self.assertEqual((edge["from"],edge["to"]),("n-hash-index","n-range-query"))
        self.assertEqual(edge["predicate"],"不能提供高效…")
    def test_t05_multi_parent_and_general_cycle_allowed_prereq_cycle_rejected(self):
        cycle=self.patch([{"op":"add_edge","value":{"id":"e-cycle-a","from":"n-dict","to":"n-hash-function","type":"prerequisite_for","predicate":"环","reason":"测试","status":"confirmed"}},{"op":"add_edge","value":{"id":"e-cycle-b","from":"n-hash-function","to":"n-dict","type":"prerequisite_for","predicate":"环","reason":"测试","status":"confirmed"}}])
        code,result=self.cli("validate","--workspace",str(self.path),"--patch",str(cycle))
        self.assertNotEqual(code,0);self.assertEqual(result["status"],"conflict")
        general=self.patch([{"op":"add_edge","value":{"id":"e-general-cycle","from":"n-dict","to":"n-hash-table","type":"contrasts_with","predicate":"对比","reason":"测试","status":"confirmed"}}],rid="req-general")
        code,result=self.cli("validate","--workspace",str(self.path),"--patch",str(general))
        self.assertEqual(code,0,result)
    def test_t07_same_title_different_meaning_not_auto_merged(self):
        node={"id":"n-math-mapping","type":"concept","title":"映射","domain":"math.function","summary":"数学函数关系，不是哈希映射。","blocks":[],"source_refs":["src-demo"],"status":"active"}
        result,_=apply_patch(self.w,{"request_id":"req-homonym","base_revision":self.w["revision"],"operations":[{"op":"upsert_node","value":node}]})
        self.assertEqual(sum(n["id"]=="n-math-mapping" for n in result["nodes"]),1)
        self.assertEqual(sum(n["id"]=="n-dict" for n in result["nodes"]),1)
    def test_t08_malicious_html_is_data_and_bad_endpoint_rejected(self):
        result,_=apply_patch(self.w,{"request_id":"req-xss","base_revision":self.w["revision"],"operations":[{"op":"upsert_node","value":{"id":"n-xss","type":"concept","title":"<img src=x onerror=alert(1)>","domain":"test","summary":"<script>alert(1)</script>","blocks":[],"source_refs":[],"status":"active"}}]})
        self.assertIn("<script>",result["nodes"][-1]["summary"])
        bad=self.patch([{"op":"add_edge","value":{"id":"e-bad","from":"missing","to":"n-dict","type":"explains","predicate":"坏","reason":"","status":"confirmed"}}])
        before=self.path.read_bytes();code,result=self.cli("apply","--workspace",str(self.path),"--patch",str(bad))
        self.assertNotEqual(code,0);self.assertEqual(self.path.read_bytes(),before)
    def test_t09_request_id_different_payload_conflict(self):
        p=self.patch([],rid="req-replay");code,_=self.cli("apply","--workspace",str(self.path),"--patch",str(p));self.assertEqual(code,0)
        before=self.path.read_bytes();p2=self.patch([{"op":"add_focus","value":{"id":"focus-other","question":"另一个目标"}}],rid="req-replay",base=0);code,result=self.cli("apply","--workspace",str(self.path),"--patch",str(p2))
        self.assertNotEqual(code,0);self.assertEqual(result["status"],"conflict");self.assertEqual(self.path.read_bytes(),before)
    def test_t09_stale_revision_conflict(self):
        p=self.patch([],base=0);before=self.path.read_bytes();code,result=self.cli("apply","--workspace",str(self.path),"--patch",str(p))
        self.assertNotEqual(code,0);self.assertEqual(result["status"],"conflict");self.assertEqual(self.path.read_bytes(),before)
    def test_t10_export_import_roundtrip(self):
        out=Path(self.tmp.name)/"export.json";target=Path(self.tmp.name)/"import.json"
        code,_=self.cli("export","--workspace",str(self.path),"--out",str(out));self.assertEqual(code,0)
        code,_=self.cli("import","--workspace",str(target),"--input",str(out));self.assertEqual(code,0)
        self.assertEqual(read_json(out),read_json(target))
    def test_t10_migration_preserves_original_and_notes(self):
        old={"schema_version":3,"revision":7,"concepts":{"hash":{"label":"哈希","relation":"定位","condition":"可哈希"}},"notes":{"n1":{"id":"n1","title":"课堂笔记","source":"我的原文","sections":[{"key":"hash"}],"graph":{"nodes":[]}}},"reviews":[{"concept_key":"hash","status":"self_report_without_hint","at":"2026-12-01T00:00:00Z"}],"attempts":[],"mistakes":{"m1":{"question":"原题"}}}
        op=Path(self.tmp.name)/"old.json";np=Path(self.tmp.name)/"new.json";atomic_json(op,old)
        from migrate_v3 import migrate
        report=migrate(op,np);new=read_json(np)
        self.assertEqual(report["status"],"ok");self.assertEqual(new["legacy_archive"],old)
        self.assertEqual(new["notes"][0]["text"],"我的原文");self.assertEqual(new["nodes"][0]["title"],"哈希")
        self.assertTrue(new["migration"]["unmigrated"]);self.assertTrue(Path(report["backup"]).exists())
        self.assertEqual(new["review_state"],[])
    def test_t11_exercise_public_hides_reference(self):
        code,result=self.cli("exercise","--workspace",str(self.path),"--exercise-id","ex-index")
        self.assertEqual(code,0);self.assertNotIn("reference_answer",result["exercise"]);self.assertIn("prompt",result["exercise"])
    def test_t12_atomic_attempt_and_schedule(self):
        data={"request_id":"req-attempt","exercise_id":"ex-hashable","node_id":"n-hashable","dimension":"memory","response":"TypeError，因为 list 不可哈希","outcome":"correct","hint_level":0,"evidence_type":"deterministic_test","assessor":"pytest-runner","execution":{"tool":"python -c \"d[[1,2]]='x'\"","result":"TypeError: unhashable type: 'list' (exit 1)"},"criterion_results":[{"criterion":"异常","passed":True}]}
        p=Path(self.tmp.name)/"attempt.json";atomic_json(p,data)
        code,result=self.cli("record-attempt","--workspace",str(self.path),"--input",str(p));self.assertEqual(code,0,result)
        w=read_json(self.path);self.assertEqual(len(w["attempts"]),1);self.assertEqual(len(w["review_state"]),1)
        self.assertTrue(w["review_state"][0]["due"].endswith("Z"));self.assertEqual(w["review_state"][0]["stage"],0)
        from datetime import datetime
        due=datetime.fromisoformat(w["review_state"][0]["due"].replace("Z","+00:00"))
        at=datetime.fromisoformat(w["attempts"][0]["at"].replace("Z","+00:00"))
        self.assertEqual((due-at).days,1)
        code,result=self.cli("record-attempt","--workspace",str(self.path),"--input",str(p));self.assertTrue(result["replayed"])
        self.assertEqual(len(read_json(self.path)["attempts"]),1)
    def test_t12_hint_and_unverified_do_not_claim_delayed_mastery(self):
        for i,(outcome,hint,etype) in enumerate([("correct",2,"model_assessed_response"),("unverified",0,"self_report")]):
            w=copy.deepcopy(self.w);w["attempts"]=[];w["review_state"]=[]
            value={"exercise_id":"ex-hashable","node_id":"n-hashable","dimension":"memory","response":"回答","outcome":outcome,"hint_level":hint,"evidence_type":etype,"assessor":"test","criterion_results":[{"criterion":"指出 TypeError","passed":outcome=="correct"}]}
            from learning_engine import record_attempt
            result=record_attempt(w,value)
            if outcome=="unverified":
                self.assertFalse(result["scheduled"]);self.assertEqual(w["review_state"],[])
            else:
                self.assertNotEqual(w["review_state"][0]["state"],"demonstrated_delayed")
    def test_t12_review_plan_respects_budget(self):
        w=copy.deepcopy(self.w)
        from learning_engine import record_attempt
        record_attempt(w,{"exercise_id":"ex-hashable","node_id":"n-hashable","dimension":"memory","response":"回答","outcome":"correct","hint_level":0,"evidence_type":"model_assessed_response","assessor":"test","criterion_results":[{"criterion":"指出 TypeError","passed":True}]})
        plan=review_plan(w,5);self.assertLessEqual(plan["used_minutes"],5);self.assertEqual(len(plan["items"]),1)
    def test_t13_jd_evidence_stays_thin_after_self_report(self):
        from learning_engine import record_attempt,compute_requirement
        w=copy.deepcopy(self.w)
        record_attempt(w,{"exercise_id":"ex-index","node_id":"n-hash-index","dimension":"understanding","response":"回答","outcome":"correct","hint_level":0,"evidence_type":"self_report"})
        compute_requirement(w["job_requirements"][0],w)
        self.assertEqual(w["job_requirements"][0]["state"],"thin")
    def test_t06_no_18_edge_limit(self):
        self.assertGreater(len(self.w["edges"]),18);self.assertGreater(len(self.w["nodes"]),18)
        edges=[e for e in self.w["edges"] if e["from"]=="n-hash-table" or e["to"]=="n-hash-table"]
        self.assertGreater(len(edges),4)
    def test_duplicate_semantic_edge_reused(self):
        original=next(e for e in self.w["edges"] if e["id"]=="e-01")
        duplicate={**original,"id":"e-duplicate"}
        result,changed=apply_patch(self.w,{"request_id":"req-dup-edge","base_revision":self.w["revision"],"operations":[{"op":"add_edge","value":duplicate}]})
        self.assertEqual(changed["reused"],1);self.assertEqual(len(result["edges"]),len(self.w["edges"]))
    def test_undo_restores_previous_snapshot(self):
        p=self.patch([{"op":"add_focus","value":{"id":"focus-undo","question":"测试撤销"}}])
        code,result=self.cli("apply","--workspace",str(self.path),"--patch",str(p));self.assertEqual(code,0,result)
        self.assertEqual(result["revision"],2)
        code,result=self.cli("undo","--workspace",str(self.path));self.assertEqual(code,0,result)
        w=read_json(self.path);self.assertEqual(w["revision"],1);self.assertFalse(any(f["id"]=="focus-undo" for f in w["focus_questions"]))
    def test_t19_compiled_html_escapes_script_data(self):
        from compile_view import safe_json,compile_workspace
        self.assertNotIn("<script>",safe_json({"x":"</script><script>alert(1)</script>"}))
        out=Path(self.tmp.name)/"html";result=compile_workspace(self.path,out)
        html=(out/"starmap.html").read_text(encoding="utf-8")
        self.assertIn("workspace-data",html);self.assertNotIn("https://unpkg",html);self.assertNotIn("fetch(",html)

if __name__ == "__main__": unittest.main()
