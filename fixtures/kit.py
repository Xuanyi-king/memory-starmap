"""教学与验收夹具的共用构造器。所有内容都是虚构教学数据，不是用户真实经历。"""
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from graph_core import blank_workspace, validate_workspace, atomic_json  # noqa: E402

STAMP = "2026-12-04T03:00:00Z"


class Kit:
    def __init__(self, workspace_id, title, demo=True):
        self.w = blank_workspace(workspace_id)
        self.w["title"] = title
        self.w["demo"] = demo
        self.w["created_at"] = STAMP
        self.w["updated_at"] = STAMP

    def source(self, sid, title, kind, verification, locator="", url=None, note="", support="", retrieved="2026-12-04"):
        item = {"id": sid, "title": title, "kind": kind, "verification": verification,
                "created_at": STAMP, "updated_at": STAMP}
        if locator:
            item["locator"] = locator
        if url:
            item["url"] = url
        if note:
            item["note"] = note
        if support:
            item["support"] = support
        if retrieved:
            item["retrieved_at"] = retrieved
        self.w["sources"].append(item)
        return sid

    def block(self, heading, text, kind="text", refs=None):
        return {"id": "b-" + hashlib.sha1((heading + text[:40]).encode("utf-8")).hexdigest()[:12],
                "kind": kind, "heading": heading, "text": text, "source_refs": refs or ["src-demo"]}

    def node(self, nid, title, domain, typ, summary, blocks, refs=None, aliases=None, status="active"):
        self.w["nodes"].append({
            "id": nid, "type": typ, "title": title, "aliases": aliases or [], "domain": domain,
            "summary": summary, "blocks": [self.block(*b) if isinstance(b, tuple) else b for b in blocks],
            "source_refs": refs or ["src-demo"], "status": status,
            "created_at": STAMP, "updated_at": STAMP})
        return nid

    def edge(self, eid, a, b, typ, predicate, reason, refs=None, status="confirmed", conditions=""):
        item = {"id": eid, "from": a, "to": b, "type": typ, "predicate": predicate, "reason": reason,
                "status": status, "source_refs": refs or ["src-demo"], "created_at": STAMP, "updated_at": STAMP}
        if conditions:
            item["conditions"] = conditions
        self.w["edges"].append(item)
        return eid

    def exercise(self, eid, title, node_id, dimension, prompt, reference, criteria, hints, kind="relation_rebuild"):
        if len(hints) < 1 or len(hints) > 3:
            raise ValueError("每题需要 1–3 级本题专属提示")
        self.w["exercises"].append({
            "id": eid, "title": title, "kind": kind, "node_ids": [node_id], "dimension": dimension,
            "prompt": prompt, "reference_answer": reference, "accepted_predicates": [], "criteria": criteria,
            "rubric_version": "v1", "scope": "仅评价本题对应维度", "version": 1,
            "hints": [{"level": i + 1, "text": h} for i, h in enumerate(hints)],
            "created_at": STAMP, "updated_at": STAMP})

    def note(self, nid, title, text, node_ids, scene="learning", origin="user_material"):
        self.w["notes"].append({"id": nid, "title": title, "text": text, "node_ids": node_ids,
                                "scene": scene, "origin": origin, "at": STAMP})

    def job(self, jid, title, quote, node_ids, scope="虚构教学 JD，不对应真实公司", practice_required=True):
        self.w["job_requirements"].append({"id": jid, "title": title, "quote": quote, "node_ids": node_ids,
                                           "state": "thin", "source_refs": ["src-demo"], "scope": scope,
                                           "practice_required": practice_required})

    def focus(self, fid, question, node_ids):
        self.w["focus_questions"].append({"id": fid, "question": question, "node_ids": node_ids, "status": "active"})

    def finish(self, out_path, revision=1, events=None):
        self.w["events"] = events or [{"id": "event-build", "type": "learning", "title": "构建教学演示网络",
                                       "at": STAMP, "base_revision": 0}]
        self.w["revision"] = revision
        validate_workspace(self.w)
        atomic_json(out_path, self.w)
        return self.w
