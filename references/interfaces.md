# CLI 与数据接口

统一入口：`python scripts/workspace.py <command>`。参数使用独立 JSON 文件/标准输入，不拼接用户文本到 shell。

```text
init --workspace <path> [--workspace-id starmap]
inspect --workspace <path> [--query <query.json>]
validate --workspace <path> --patch <patch.json>
apply --workspace <path> --patch <patch.json>
undo --workspace <path> --request-id <id>
exercise --workspace <path> --exercise-id <id>
record-attempt --workspace <path> --input <attempt.json>
review-plan --workspace <path> --budget 15
requirements --workspace <path>
return-patch --workspace <path> --input <return-summary.json> --out <patch.json>
layout-hints --workspace <path> --input <layout-hints.json>
normalize --workspace <path>
export --workspace <path> --out <snapshot.json>
import --workspace <new_path> --input <snapshot.json>
migrate --old <v2_or_v3.json> --new <new_path>
render --workspace <path> --out <dir> [--view <domain>]
audit --workspace <path>
```

返回 JSON：`status=ok|needs_input|conflict|invalid|unsupported|error`、`revision`、`changed`、`warnings`、`output_paths`。只有成功落盘才标 ok。

- `requirements`：输出每个岗位要求的 `coverage{ratio, delayed_nodes, missing, weak_evidence, application_evidence, practice_required, reason}` 与 `covered/thin/gap/unmapped` 判定。
- `return-patch`：把学习会话总结转成可校验补丁，同时返回 `accepted / rejected / warnings` 报告。规则见 `learning-return.md`。
- `layout-hints`：写入视图布局锚点，**不改变 `revision`**（布局只影响视图稳定性，不是知识版本）。
- `normalize`：为缺少 `created_at / updated_at` 的旧实体补时间戳，使并发安全的 `base_updated_at` 追加成为可能。
- `undo`：按 `request_id` 撤销一次已合并的补丁。

## query.json

```json
{"query":"索引","domains":["cs.database"],"node_ids":[],"hops":1,"limit":80}
```

## patch.json

见 `graph-semantics.md`。完整示例：`fixtures/incremental-index.patch.json`。

## attempt.json

```json
{
  "request_id": "req-attempt-unique",
  "exercise_id": "ex-index",
  "node_id": "n-hash-index",
  "dimension": "understanding",
  "response": "用户真实作答",
  "outcome": "correct",
  "hint_level": 0,
  "evidence_type": "model_assessed_response",
  "assessor": "teleagent_rubric",
  "criterion_results": [{"criterion":"索引边界","passed":true,"reason":"…"}],
  "feedback": "具体反馈"
}
```

`outcome`：correct/incorrect/partial/unverified。`hint_level`：0–3，且不得超过该练习的 `hints` 数量。浏览器自评固定 self_report，不能冒充模型评价。

### 记录证据的强制校验

- `node_id` 必须属于该练习的 `node_ids`；`dimension` 必须等于练习维度。
- 声明 `outcome=correct` 必须带非空 `criterion_results`。
- `evidence_type=deterministic_test` 必须带 `execution{tool, result}`，且全部 criterion 通过。
- `evidence_type=user_artifact` 必须带 `artifact_ref`。
- 强证据（`deterministic_test / user_artifact / model_assessed_response`）之外不得把状态推到 `demonstrated`。
- 24 小时内重复提交标记 `blocked_recent_attempt`，不拉长复习间隔。

## return-summary.json

顶层字段：`request_id`、`title`、`session`、`new_knowledge[]`、`supplements[]`、`new_relations[]`、`corrections[]`、`user_understanding[]`、`open_questions[]`、`practice_results[]`、`capability_evidence[]`，可选 `synthesis_source_id` / `synthesis_title`。完整规则见 `learning-return.md`。

## layout-hints.json

由页面「导出布局锚点」生成，含 `algorithm`、`version`、`positions`（节点 ID → 坐标）、`updated_at`。用于增量更新时保持视图稳定。

## learning-return.draft.json

页面导出的回流草稿，`schema: starmap.learning-return.v1`，**只包含用户原话**（`user_understanding` / `open_questions`）。AI 总结由 Skill 在会话结束时另行生成。

## 工作区集合

`nodes / edges / sources / notes / events / exercises / attempts / review_state / job_requirements / evidence / conflicts / focus_questions`。节点含 type、title、aliases、domain、summary、blocks、source_refs、status。学习状态只在 review_state/evidence，不由知识构建器写入。

## 限制

24 MB 文件；1000 操作；严格 ID；UTF-8；无重复 JSON 字段；无悬挂引用。超限拒绝并保留旧数据。完整 schema 见 `assets/schema.json`。
