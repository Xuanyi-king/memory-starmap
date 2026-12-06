#!/usr/bin/env python3
"""忆星图统一 CLI：所有参数通过独立 JSON 文件/标准输入，不拼接用户文本到 shell。"""
from __future__ import annotations
import argparse
import copy
import json
import os
import sys
from pathlib import Path
from graph_core import (GraphError, apply_patch, atomic_json, blank_workspace, digest, now,
                        public_workspace, read_json, subgraph, validate_workspace)
from learning_engine import compute_requirements, public_exercise, review_plan

class Lock:
    def __init__(self, path):
        self.path = Path(str(path) + ".lock")
    def __enter__(self):
        try:
            self.path.mkdir()
        except FileExistsError:
            raise GraphError("工作区正在写入；请稍后重试", "conflict") from None
        return self
    def __exit__(self, *args):
        self.path.rmdir()

def load(path):
    w = read_json(path)
    validate_workspace(w)
    return w

def output(data):
    print(json.dumps(data, ensure_ascii=False, allow_nan=False))

def write_patch(path, patch):
    atomic_json(path, patch)

def run(args):
    if args.command == "init":
        p = Path(args.workspace)
        with Lock(p):
            if p.exists():
                w = load(p)
                return {"status": "ok", "existing": True, "revision": w["revision"]}
            w = blank_workspace(args.workspace_id)
            atomic_json(p, w)
            return {"status": "ok", "revision": 0, "workspace": str(p)}
    if args.command == "inspect":
        q = read_json(args.query) if args.query else {}
        return subgraph(load(args.workspace), q)
    if args.command == "validate":
        patch = read_json(args.patch)
        w = load(args.workspace)
        candidate, _ = apply_patch(w, patch)
        return {"status": "ok", "validated_revision": candidate["revision"], "warnings": []}
    if args.command == "apply":
        patch = read_json(args.patch)
        path = Path(args.workspace)
        with Lock(path):
            w = load(path)
            request_id = patch.get("request_id")
            prior = w.get("request_log", {}).get(request_id)
            fingerprint = digest({k: patch.get(k) for k in ("request_id", "event", "operations")})
            if prior:
                if prior["digest"] != fingerprint:
                    raise GraphError("request_id 已用于不同补丁", "conflict")
                return {**prior["result"], "replayed": True, "current_revision": w["revision"]}
            result, changed = apply_patch(w, patch)
            result.pop("_undo", None)
            result.setdefault("request_log", {})[request_id] = {"digest": fingerprint, "result": {"status": "ok", "revision": result["revision"], "changed": changed}}
            history = path.parent / ".starmap-history"
            history.mkdir(exist_ok=True)
            atomic_json(history / f"{w['revision']}.json", w)
            atomic_json(path, result)
            return {"status": "ok", "revision": result["revision"], "request_id": request_id, "changed": changed,
                    "warnings": ["模型综合内容仍需用户核对来源状态"] if any(s.get("kind") == "model_synthesis" for s in w["sources"]) else []}
    if args.command == "undo":
        path = Path(args.workspace)
        with Lock(path):
            current = load(path)
            backup = path.parent / ".starmap-history" / f"{current['revision'] - 1}.json"
            if current["revision"] == 0 or not backup.exists():
                raise GraphError("没有可撤销的上一版本；请使用已导出的完整快照恢复", "conflict")
            restored = read_json(backup)
            validate_workspace(restored)
            restored["events"].append({"id": f"undo-{current['revision']}", "type": "undo", "title": "撤销最近一次提交", "at": now(), "base_revision": current["revision"]})
            atomic_json(path, restored)
            return {"status": "ok", "revision": restored["revision"], "restored_from": str(backup), "note": "已恢复上一版本；浏览器草稿不会自动改变"}
    if args.command == "record-attempt":
        data = read_json(args.input)
        w = load(args.workspace)
        patch = {"request_id": data["request_id"], "base_revision": w["revision"],
                 "event": {"type": "practice", "title": data.get("title", "主动提取练习")},
                 "operations": [{"op": "record_attempt", "value": data}]}
        p = Path(args.workspace).with_name("attempt-patch.tmp.json")
        write_patch(p, patch)
        try:
            args.command, args.patch = "apply", str(p)
            return run(args)
        finally:
            p.unlink(missing_ok=True)
    if args.command == "exercise":
        w = load(args.workspace)
        exercise = next((e for e in w["exercises"] if e["id"] == args.exercise_id), None)
        if not exercise:
            raise GraphError("练习不存在")
        return {"status": "ok", "exercise": public_exercise(exercise),
                "instruction": "先作答，不查看参考；提示需主动请求并记录 hint_level。离线 HTML 参考答案可见，不是防作弊环境。"}
    if args.command == "review-plan":
        return review_plan(load(args.workspace), args.budget)
    if args.command == "requirements":
        w = load(args.workspace)
        return {"status": "ok", "revision": w["revision"],
                "requirements": [dict(r) for r in compute_requirements(w)],
                "note": "covered 需要全部映射节点具备延迟独立证据、证据类型可核对，并在要求实践时具备应用维度证据"}
    if args.command == "return-patch":
        from learning_return import build_return_patch
        w = load(args.workspace)
        patch, report = build_return_patch(w, read_json(args.input))
        candidate, _ = apply_patch(w, patch)
        atomic_json(args.out, patch)
        return {"status": "ok", "revision": w["revision"], "validated_revision": candidate["revision"],
                "output_paths": [str(Path(args.out).resolve())], "report": report}
    if args.command == "normalize":
        path = Path(args.workspace)
        with Lock(path):
            w = load(path)
            stamp = now()
            touched = 0
            for key in ("nodes", "edges", "sources", "notes", "exercises", "job_requirements"):
                for item in w[key]:
                    if not item.get("created_at"):
                        item["created_at"] = stamp
                        touched += 1
                    if not item.get("updated_at"):
                        item["updated_at"] = stamp
                        touched += 1
            atomic_json(path, w)
            return {"status": "ok", "revision": w["revision"], "stamped_fields": touched,
                    "note": "只补齐缺失时间戳，不改变知识版本号；用于迁移数据后启用乐观并发"}
    if args.command == "layout-hints":
        path = Path(args.workspace)
        with Lock(path):
            w = load(path)
            hints = read_json(args.input)
            positions = hints.get("positions") if isinstance(hints, dict) else None
            if not isinstance(positions, dict) or not positions:
                raise GraphError("布局锚点需要非空 positions 对象", "invalid")
            known = {n["id"] for n in w["nodes"]}
            clean = {}
            for nid, pos in positions.items():
                if nid not in known or not isinstance(pos, dict):
                    continue
                x, y = pos.get("x"), pos.get("y")
                if isinstance(x, (int, float)) and isinstance(y, (int, float)) and abs(x) < 1e6 and abs(y) < 1e6:
                    clean[nid] = {"x": round(float(x), 2), "y": round(float(y), 2)}
            if len(clean) > 5000:
                raise GraphError("布局锚点数量超过上限", "invalid")
            w["layout"] = {"algorithm": hints.get("algorithm", "relation-cluster-force"),
                           "version": 1, "positions": clean, "updated_at": now()}
            atomic_json(path, w)
            return {"status": "ok", "revision": w["revision"], "anchors": len(clean),
                    "note": "布局锚点只影响视图稳定性，不改变知识版本号"}
    if args.command == "export":
        w = load(args.workspace)
        atomic_json(args.out, public_workspace(w))
        return {"status": "ok", "revision": w["revision"], "output_paths": [str(Path(args.out).resolve())]}
    if args.command == "import":
        target = Path(args.workspace)
        if target.exists():
            raise GraphError("导入目标已存在；请指定新路径以保留旧数据", "conflict")
        w = read_json(args.input)
        validate_workspace(w)
        atomic_json(target, public_workspace(w))
        return {"status": "ok", "revision": w["revision"], "output_paths": [str(target.resolve())]}
    if args.command == "migrate":
        from migrate_v3 import migrate
        return migrate(args.old, args.new)
    if args.command == "render":
        from compile_view import compile_workspace
        return compile_workspace(args.workspace, args.out, args.view)
    if args.command == "audit":
        w = load(args.workspace)
        edges = w["edges"]
        cross = [e for e in edges if next(n for n in w["nodes"] if n["id"] == e["from"])["domain"] != next(n for n in w["nodes"] if n["id"] == e["to"])["domain"]]
        return {"status": "ok", "revision": w["revision"], "nodes": len(w["nodes"]), "edges": len(edges),
                "domains": sorted({n["domain"] for n in w["nodes"]}), "cross_domain_edges": len(cross),
                "candidate_edges": sum(e["status"] == "candidate" for e in edges),
                "unassessed_nodes": sum(not any(r["node_id"] == n["id"] for r in w["review_state"]) for n in w["nodes"]),
                "unverified_sources": sum(s["verification"] == "unverified" for s in w["sources"])}
    raise GraphError("未知命令", "unsupported")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("init"); p.add_argument("--workspace", required=True); p.add_argument("--workspace-id", default="starmap")
    p = sub.add_parser("inspect"); p.add_argument("--workspace", required=True); p.add_argument("--query")
    p = sub.add_parser("validate"); p.add_argument("--workspace", required=True); p.add_argument("--patch", required=True)
    p = sub.add_parser("apply"); p.add_argument("--workspace", required=True); p.add_argument("--patch", required=True)
    p = sub.add_parser("undo"); p.add_argument("--workspace", required=True)
    p = sub.add_parser("record-attempt"); p.add_argument("--workspace", required=True); p.add_argument("--input", required=True)
    p = sub.add_parser("exercise"); p.add_argument("--workspace", required=True); p.add_argument("--exercise-id", required=True)
    p = sub.add_parser("review-plan"); p.add_argument("--workspace", required=True); p.add_argument("--budget", type=int, default=15)
    p = sub.add_parser("requirements"); p.add_argument("--workspace", required=True)
    p = sub.add_parser("return-patch"); p.add_argument("--workspace", required=True); p.add_argument("--input", required=True); p.add_argument("--out", required=True)
    p = sub.add_parser("layout-hints"); p.add_argument("--workspace", required=True); p.add_argument("--input", required=True)
    p = sub.add_parser("normalize"); p.add_argument("--workspace", required=True)
    p = sub.add_parser("export"); p.add_argument("--workspace", required=True); p.add_argument("--out", required=True)
    p = sub.add_parser("import"); p.add_argument("--workspace", required=True); p.add_argument("--input", required=True)
    p = sub.add_parser("migrate"); p.add_argument("--old", required=True); p.add_argument("--new", required=True)
    p = sub.add_parser("render"); p.add_argument("--workspace", required=True); p.add_argument("--out", required=True); p.add_argument("--view")
    p = sub.add_parser("audit"); p.add_argument("--workspace", required=True)
    args = parser.parse_args()
    try:
        result = run(args)
        output(result)
    except GraphError as exc:
        output({"status": exc.code, "message": str(exc), "details": exc.details})
        sys.exit(1)
    except (OSError, KeyError, TypeError, RecursionError) as exc:
        output({"status": "error", "message": str(exc), "hint": "旧数据未修改；检查路径、权限和输入结构"})
        sys.exit(1)

if __name__ == "__main__":
    main()
