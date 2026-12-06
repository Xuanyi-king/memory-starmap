"""schema 2/3 → 4 非破坏迁移；保留完整 legacy_archive 与未迁移报告。"""
import copy
from pathlib import Path
from graph_core import GraphError, atomic_json, blank_workspace, now, read_json, validate_workspace


def migrate(old_path, new_path):
    old = read_json(old_path)
    if old.get("schema_version") not in (2, 3):
        raise GraphError("仅迁移 schema 2/3", "unsupported")
    if Path(new_path).exists():
        raise GraphError("迁移目标已存在；拒绝覆盖", "conflict")
    # 先备份原文件，原路径只读。
    backup = str(Path(old_path).with_suffix(Path(old_path).suffix + ".pre-v4-backup.json"))
    if not Path(backup).exists():
        atomic_json(backup, old)
    w = blank_workspace("migrated-starmap")
    w["title"] = "迁移的忆星图"
    w["migration"] = {"from": old["schema_version"], "at": now(), "original_path": str(old_path),
                      "backup": backup, "unmigrated": [], "mapping": {}}
    def source(sid, title):
        return {"id": sid, "title": title, "kind": "user_material", "verification": "unverified",
                "created_at": now(), "updated_at": now()}
    def add(collection, item):
        if item["id"] not in {x["id"] for x in w[collection]}:
            w[collection].append(item)
    add("sources", source("src-legacy-original", "迁移原始画像（完整内容见 legacy_archive）"))
    concept_map = {}
    concepts = old.get("concepts", {})
    if isinstance(concepts, dict):
        for key, c in concepts.items():
            nid = "legacy-" + key
            concept_map[key] = nid
            w["migration"]["mapping"][f"concept:{key}"] = nid
            blocks = []
            for field, heading in (("label", "概念"), ("relation", "规则"), ("condition", "适用条件")):
                if c.get(field):
                    blocks.append({"id": f"blk-{key}-{field}", "kind": "text", "heading": heading, "text": str(c[field]), "source_refs": ["src-legacy-original"]})
            add("nodes", {"id": nid, "type": "concept", "title": str(c.get("label") or key), "aliases": [key],
                          "domain": "legacy." + str(c.get("domain") or "general"), "summary": str(c.get("relation") or "迁移的旧知识条目"),
                          "blocks": blocks, "source_refs": ["src-legacy-original"], "status": "active"})
    # notes 可存 dict 或 list；原文独立保存，AI 不覆盖。
    notes = old.get("notes", {})
    note_values = list(notes.values()) if isinstance(notes, dict) else notes if isinstance(notes, list) else []
    for note in note_values:
        nid = str(note.get("id") or f"legacy-note-{len(w['notes']) + 1}")
        w["migration"]["mapping"][f"note:{note.get('id', nid)}"] = nid
        add("notes", {"id": nid, "title": note.get("title", "旧笔记"), "scene": note.get("scene", "learning"),
                      "text": note.get("source", ""), "raw": copy.deepcopy(note), "at": note.get("at", now()),
                      "node_ids": [concept_map[s["key"]] for s in note.get("sections", []) if s.get("key") in concept_map],
                      "origin": "user_material", "created_at": note.get("at", now()), "updated_at": note.get("at", now())})
        # 旧局部图关系缺少全局端点保证，只作为原笔记保存，不提升为新事实。
        if note.get("graph"):
            w["migration"]["unmigrated"].append({"item": f"note:{nid}:graph", "reason": "旧局部图保留在 notes.raw，需人工确认后再生成全局语义边"})
    for key in ("reviews", "attempts"):
        for item in old.get(key, []) if isinstance(old.get(key), list) else []:
            mapped = copy.deepcopy(item)
            if item.get("concept_key") in concept_map:
                mapped["node_id"] = concept_map[item["concept_key"]]
            add("evidence", {"id": f"legacy-evidence-{key}-{len(w['evidence']) + 1}", "type": item.get("evidence_type", "self_report"),
                             "title": f"迁移的 {key} 记录", "node_ids": [mapped["node_id"]] if mapped.get("node_id") in concept_map.values() else [],
                             "raw": mapped, "at": item.get("at", now()), "scope": "历史自评/旧版记录，不等同当前独立能力证据",
                             "limitations": "旧版调度与掌握状态未自动转换为 demonstrated"})
    for jid, job in (old.get("jobs") or {}).items():
        for i, mapping in enumerate(job.get("mappings", [])):
            add("job_requirements", {"id": f"legacy-job-{jid}-{i}", "title": job.get("title", "旧岗位"),
                                     "quote": mapping.get("quote", mapping.get("name", "旧版岗位映射；原文见 legacy_archive")),
                                     "node_ids": [concept_map[k] for k in mapping.get("concept_keys", []) if k in concept_map],
                                     "state": "thin", "source_refs": ["src-legacy-original"]})
    for key in ("mistakes", "gaps", "memory", "prompt_runs", "board"):
        if old.get(key):
            w["migration"]["unmigrated"].append({"item": key, "reason": "完整保留于 legacy_archive；不自动转换成当前事实或掌握状态"})
    w["legacy_archive"] = old
    w["revision"] = 1
    w["events"] = [{"id": "migration-v4", "type": "migration", "title": "从 schema 2/3 迁移", "at": now(), "base_revision": 0}]
    validate_workspace(w)
    atomic_json(new_path, w)
    report = {"status": "ok", "nodes": len(w["nodes"]), "notes": len(w["notes"]), "evidence": len(w["evidence"]),
              "backup": backup, "report": w["migration"], "revision": w["revision"]}
    atomic_json(str(Path(new_path).with_suffix(".migration-report.json")), report)
    return report
