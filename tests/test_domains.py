"""多领域夹具质量断言：结构、来源分层、关系依据、练习差异。

这些断言检查「知识质量」而不是节点数量。任何一条失败都必须修夹具或修实现，
不允许通过放宽断言让测试变绿。
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from graph_core import validate_workspace  # noqa: E402

FIXTURES = ROOT / "fixtures"
DOMAINS = ["math", "ds", "pl", "db", "eng", "interview", "career_general"]
FORBIDDEN_CLAIM_KEYS = {"mastery", "mastered", "demonstrated", "proficiency", "score", "level", "已掌握", "掌握度"}


def load(name):
    return json.loads((FIXTURES / f"domain-{name}.json").read_text(encoding="utf-8"))


def walk_keys(value, path="root"):
    if isinstance(value, dict):
        for k, v in value.items():
            yield path + "." + str(k), str(k)
            yield from walk_keys(v, path + "." + str(k))
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from walk_keys(v, f"{path}[{i}]")


class DomainFixtureTests(unittest.TestCase):
    def test_all_domains_validate(self):
        for name in DOMAINS:
            with self.subTest(domain=name):
                validate_workspace(load(name))

    def test_every_node_has_source_and_summary(self):
        for name in DOMAINS:
            w = load(name)
            for n in w["nodes"]:
                with self.subTest(domain=name, node=n["id"]):
                    self.assertTrue(n.get("source_refs"), "节点没有来源")
                    self.assertTrue(n["summary"].strip(), "节点没有一句话定义")
                    self.assertTrue(n.get("blocks"), "节点没有内容块")

    def test_no_orphan_nodes(self):
        """每个节点都必须参与至少一条语义关系，或被 focus/job 引用。"""
        for name in DOMAINS:
            w = load(name)
            touched = set()
            for e in w["edges"]:
                touched.add(e["from"]); touched.add(e["to"])
            for j in w["job_requirements"]:
                touched.update(j["node_ids"])
            for f in w["focus_questions"]:
                touched.update(f["node_ids"])
            orphans = {n["id"] for n in w["nodes"]} - touched
            with self.subTest(domain=name):
                self.assertEqual(orphans, set(), f"孤立节点：{sorted(orphans)}")

    def test_every_workspace_has_cross_domain_edges(self):
        """跨领域连接必须真实存在；否则跨主题融合能力无从验证。"""
        for name in DOMAINS:
            w = load(name)
            domain_of = {n["id"]: n["domain"] for n in w["nodes"]}
            cross = [e for e in w["edges"] if domain_of[e["from"]] != domain_of[e["to"]]]
            with self.subTest(domain=name):
                self.assertGreaterEqual(len(cross), 1, "缺少跨领域关系")

    def test_relation_evidence_tiers_are_real(self):
        """模型推断的关系必须标 candidate，不能与有依据的关系混为一谈。"""
        for name in DOMAINS:
            w = load(name)
            statuses = {e["status"] for e in w["edges"]}
            with self.subTest(domain=name):
                self.assertIn("confirmed", statuses)
                self.assertIn("candidate", statuses, "没有任何候选边，说明依据分级没有真正使用")
            for e in w["edges"]:
                if e["status"] == "candidate":
                    self.assertTrue(e["reason"].strip(), f"{e['id']} 候选边缺少推断理由")

    def test_every_edge_predicate_is_a_statement(self):
        """谓词必须能读成命题；'相关' 这类空洞谓词不允许。"""
        banned = {"相关", "有关", "关联", "related", "relates"}
        for name in DOMAINS:
            w = load(name)
            for e in w["edges"]:
                with self.subTest(domain=name, edge=e["id"]):
                    self.assertTrue(e["predicate"].strip())
                    self.assertNotIn(e["predicate"].strip().lower(), banned, "空洞谓词")

    def test_verified_sources_carry_url_and_quote(self):
        for name in DOMAINS:
            w = load(name)
            for s in w["sources"]:
                if s["verification"] == "verified_support":
                    with self.subTest(domain=name, source=s["id"]):
                        self.assertTrue(s.get("url", "").startswith("http"), "已核验来源缺少可核对 URL")
                        self.assertTrue(s.get("support", "").strip(), "已核验来源缺少原文摘录")

    def test_unverified_content_is_not_presented_as_verified(self):
        """模型综合来源必须明确标 unverified，且不得作为 verified_support 使用。"""
        for name in DOMAINS:
            w = load(name)
            for s in w["sources"]:
                if s["kind"] == "model_synthesis":
                    with self.subTest(domain=name, source=s["id"]):
                        self.assertEqual(s["verification"], "unverified")

    def test_exercises_are_bound_and_differentiated(self):
        """练习必须绑定节点、有 1–3 级提示、有判据，且各题提示不得雷同。"""
        for name in DOMAINS:
            w = load(name)
            nodes = {n["id"] for n in w["nodes"]}
            seen_hints = {}
            for ex in w["exercises"]:
                with self.subTest(domain=name, exercise=ex["id"]):
                    self.assertTrue(set(ex["node_ids"]) <= nodes, "练习引用了不存在的节点")
                    self.assertTrue(ex["criteria"], "练习没有判据")
                    self.assertTrue(1 <= len(ex["hints"]) <= 3, "提示必须是 1–3 级")
                    self.assertEqual([h["level"] for h in ex["hints"]], list(range(1, len(ex["hints"]) + 1)))
                    key = tuple(h["text"] for h in ex["hints"])
                    self.assertNotIn(key, seen_hints, f"提示与 {seen_hints.get(key)} 完全相同")
                    seen_hints[key] = ex["id"]

    def test_notes_are_user_words_and_reference_real_nodes(self):
        for name in DOMAINS:
            w = load(name)
            nodes = {n["id"] for n in w["nodes"]}
            for note in w["notes"]:
                with self.subTest(domain=name, note=note["id"]):
                    self.assertEqual(note["origin"], "user_material")
                    self.assertTrue(set(note["node_ids"]) <= nodes)
                    self.assertTrue(note["text"].strip())

    def test_job_requirements_map_to_existing_nodes(self):
        for name in DOMAINS:
            w = load(name)
            nodes = {n["id"] for n in w["nodes"]}
            for j in w["job_requirements"]:
                with self.subTest(domain=name, job=j["id"]):
                    self.assertTrue(set(j["node_ids"]) <= nodes)
                    self.assertTrue(j["quote"].strip(), "JD 必须保存原句")
                    self.assertIn("虚构", j["scope"], "演示 JD 必须标明虚构")

    def test_no_mastery_claims_anywhere(self):
        """不得出现掌握度/评分主张字段。

        例外：exercises[].hints[].level 是提示等级，是 schema 必需字段，与「掌握度」无关。
        """
        for name in DOMAINS:
            w = load(name)
            for path, key in walk_keys(w):
                if ".hints[" in path and key == "level":
                    continue
                with self.subTest(domain=name, path=path):
                    self.assertNotIn(key.lower(), FORBIDDEN_CLAIM_KEYS, f"出现掌握度/评分主张字段：{path}")

    def test_confirmed_edges_require_verified_source(self):
        """「已确认」必须意味着有可核对的原文支持，而不是模型觉得对。"""
        for name in DOMAINS:
            w = load(name)
            verified = {s["id"] for s in w["sources"] if s["verification"] == "verified_support"}
            for e in w["edges"]:
                if e["status"] != "confirmed":
                    continue
                with self.subTest(domain=name, edge=e["id"]):
                    self.assertTrue(
                        any(r in verified for r in e.get("source_refs", [])),
                        f"{e['id']} 标为 confirmed 但没有 verified_support 来源")

    def test_interview_fixture_keeps_external_attribution_candidate(self):
        """面试复盘必须保留外部归因候选，且不得把候选写成结论。"""
        w = load("interview")
        external = [n for n in w["nodes"] if n["id"] == "iv-external"]
        self.assertEqual(len(external), 1)
        text = " ".join(b["text"] for b in external[0]["blocks"])
        self.assertIn("无证据", text)
        causes = [e for e in w["edges"] if e["from"].startswith("iv-cause") or e["from"] == "iv-external"]
        self.assertTrue(causes)
        for e in causes:
            if e["from"] == "iv-external":
                self.assertEqual(e["status"], "candidate", "外部因素不得标为已确认")

    def test_error_correction_pattern_preserves_original(self):
        """纠错不得覆盖原文：用户错误原话与模型纠正必须能同时存在。"""
        w = load("interview")
        original = [n for n in w["notes"] if n["id"] == "note-iv-answer"]
        self.assertEqual(len(original), 1, "用户原始错误作答必须保留")
        self.assertIn("B 树是两种不同的索引", original[0]["text"])
        correction = [n for n in w["nodes"] if n["id"] == "iv-cause-impl"]
        self.assertEqual(len(correction), 1)
        text = " ".join(b["text"] for b in correction[0]["blocks"])
        self.assertIn("措辞差异", text)

    def test_math_fixture_has_real_derivation_and_counterexample(self):
        w = load("math")
        kinds = {b["kind"] for n in w["nodes"] for b in n["blocks"]}
        self.assertIn("math", kinds, "数学夹具必须有公式块")
        self.assertIn("counterexample", kinds, "数学夹具必须有反例块")
        cauchy = next(n for n in w["nodes"] if n["id"] == "m-cauchy")
        text = " ".join(b["text"] for b in cauchy["blocks"])
        self.assertIn("无定义", text, "柯西节点必须说明期望无定义")
        self.assertIn("同分布", text, "柯西节点必须说明样本均值与单个样本同分布")

    def test_engineering_fixture_corrects_rfc_misconception(self):
        """RFC 9110 未定义 Idempotency-Key 这一纠正必须真实存在于夹具中。"""
        w = load("eng")
        node = next(n for n in w["nodes"] if n["id"] == "eng-idempotency-key")
        text = " ".join(b["text"] for b in node["blocks"])
        self.assertIn("没有定义 Idempotency-Key", text)
        sources = {s["id"]: s for s in w["sources"]}
        self.assertEqual(sources["src-rfc9110"]["verification"], "verified_support")

    def test_career_general_legal_basis_is_verified(self):
        """跨专业夹具的法条节点必须绑定已核验原文，分档上限与次数限制不得缺失。"""
        w = load("career_general")
        sources = {s["id"]: s for s in w["sources"]}
        self.assertEqual(sources["src-lcl-2012"]["verification"], "verified_support")
        self.assertIn("试用期不得超过二个月", sources["src-lcl-2012"]["support"])
        node = next(n for n in w["nodes"] if n["id"] == "cg-probation-law")
        self.assertIn("src-lcl-2012", node["source_refs"])
        text = " ".join(b["text"] for b in node["blocks"])
        self.assertIn("只能约定一次试用期", text)
        self.assertIn("试用期包含在劳动合同期限内", text)
        trap = next(n for n in w["nodes"] if n["id"] == "cg-probation-trap")
        trap_text = " ".join(b["text"] for b in trap["blocks"])
        self.assertIn("第八十三条", trap_text, "违法试用期救济必须落到具体法条")

    def test_career_general_archive_and_report_cert_verified(self):
        """报到证取消与严禁个人自带档案必须有政府原文支持。"""
        w = load("career_general")
        sources = {s["id"]: s for s in w["sources"]}
        self.assertIn("不再发放", sources["src-gov-2022-13"]["support"])
        self.assertIn("严禁个人自带档案", sources["src-archive-2023"]["support"])
        archive = next(n for n in w["nodes"] if n["id"] == "cg-archive-transfer")
        text = " ".join(b["text"] for b in archive["blocks"])
        self.assertIn("严禁个人自带档案", text)
        self.assertIn("机要通信或邮政特快专递", text)

    def test_career_general_local_policy_stays_unverified(self):
        """地方补贴/企业隐性要求必须保持 unverified，相关边不得 confirmed。"""
        w = load("career_general")
        node = next(n for n in w["nodes"] if n["id"] == "cg-local-policy")
        sources = {s["id"]: s for s in w["sources"]}
        for r in node["source_refs"]:
            self.assertEqual(sources[r]["kind"], "model_synthesis")
            self.assertEqual(sources[r]["verification"], "unverified")
        text = " ".join(b["text"] for b in node["blocks"])
        self.assertIn("最新官方公告", text)
        for e in w["edges"]:
            if "cg-local-policy" in (e["from"], e["to"]):
                self.assertEqual(e["status"], "candidate", f"{e['id']} 未核验信息不得 confirmed")

    def test_career_general_keeps_external_attribution_candidate(self):
        """非技术岗复盘同样必须保留外部归因候选。"""
        w = load("career_general")
        external = [n for n in w["nodes"] if n["id"] == "cg-external"]
        self.assertEqual(len(external), 1)
        text = " ".join(b["text"] for b in external[0]["blocks"])
        self.assertIn("无证据", text)
        for e in w["edges"]:
            if e["from"] == "cg-external":
                self.assertEqual(e["status"], "candidate")

    def test_career_general_star_exercise_requires_evidence_gaps(self):
        """STAR 重写练习必须把 evidence_gaps 写进判据，不得鼓励编造结果。"""
        w = load("career_general")
        ex = next(e for e in w["exercises"] if e["id"] == "ex-cg-star-rewrite")
        joined = " ".join(ex["criteria"]) + ex["reference_answer"]
        self.assertIn("evidence_gaps", joined)
        self.assertIn("不编", ex["reference_answer"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
