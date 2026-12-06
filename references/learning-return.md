# 跨会话学习成果回流协议

闭环：发现卡点 → 生成深入学习指令 → 在 TeleAgent 新会话中学习与练习 → **用户显式结束会话** → Skill 整理回流 → 校验合并 → 网络生长。

## 1. 触发条件

**仅在以下情况回流**：

- 用户显式结束学习会话（"今天先到这""结束""整理一下""帮我记下来"）。
- 用户显式要求把本轮学习成果并入知识空间。

**不回流**：每轮对话结束自动触发、用户只是短暂离开、用户未确认结束。擅自回流会把半成品和 AI 讲解写进个人空间。

## 2. 采集七类成果

| 类别 | 字段 | 要求 |
|---|---|---|
| 新增知识 | `new_knowledge[]` | 稳定 ID、类型、领域、定义、内容块、来源 |
| 新关系 | `new_relations[]` | 合法类型、完整谓词、依据、状态（模型推断默认 `candidate`） |
| 补充已有知识 | `supplements[]` | 目标节点 + 匹配 `base_updated_at` + 追加内容块 |
| 纠错 | `corrections[]` | `add_block`（追加修订块）或 `retract_edge`（撤回错误关系） |
| 用户自己的理解 | `user_understanding[]` | **用户原话**，关联已有节点 |
| 尚未解决的问题 | `open_questions[]` | **用户原话**，关联已有节点 |
| 练习结果 | `practice_results[]` | 必须有用户真实 `response`；证据强度由学习引擎二次校验 |
| 能力产物 | `capability_evidence[]` | `origin ∈ {user_artifact, user_submitted}` 且有 `artifact_ref` |

## 3. 命令

```bash
python <SKILL_ROOT>/scripts/workspace.py return-patch \
  --workspace <workspace.json> --input <return-summary.json> --out <patch.json>
python <SKILL_ROOT>/scripts/workspace.py validate --workspace <workspace.json> --patch <patch.json>
python <SKILL_ROOT>/scripts/workspace.py apply    --workspace <workspace.json> --patch <patch.json>
```

`return-summary.json` 顶层字段：`request_id`（唯一）、`title`、`session`、`new_knowledge`、`supplements`、`new_relations`、`corrections`、`user_understanding`、`open_questions`、`practice_results`、`capability_evidence`，可选 `synthesis_source_id` / `synthesis_title`。

## 4. 硬约束（脚本强制，违反即拒绝）

1. **不覆盖用户原始笔记**：用户原话只以新 note 追加，永不修改既有 note；同 ID 笔记直接拒绝。
2. **不重复已有知识**：节点/边/笔记 ID 已存在即拒绝，必须改为 `supplement` 或复用原对象。
3. **不把 AI 生成答案记为用户掌握**：任何 `mastery / mastered / demonstrated / proficiency / score / level / 已掌握 / 掌握度` 字段直接拒绝。
4. **无来源内容自动降级**：没有可引用来源时统一挂到 `model_synthesis + unverified` 来源，不伪装成已核验。
5. **纠错只追加或撤回**：不允许改写原块文本；其他 kind 一律拒绝。
6. **客观证据必须有执行记录**：`deterministic_test` 缺 `execution`、`user_artifact` 缺 `artifact_ref` 一律拒绝。
7. **练习结果必须有用户真实作答**：缺 `response` 即拒绝（AI 讲解不是作答）。
8. **能力证据必须来自用户产物**：模型来源或缺 `artifact_ref` 一律拒绝。
9. **并发安全**：`supplement` / `correction` 的 `base_updated_at` 必须与当前节点版本一致，否则拒绝并要求重新读取；节点缺 `updated_at` 时先运行 `workspace.py normalize`。

## 5. 冲突、幂等与撤销

- `base_revision` 过期 → 返回 `conflict`，保留旧数据；重新 `inspect` 相关子图后重新生成，不自动 rebase。
- 同一 `request_id` + 同语义载荷重复提交幂等；不同载荷报冲突。
- 合并成功后如发现整理有误，使用 `workspace.py undo` 撤销该 request_id，再重新生成。
- 有学习记录的实体不物理删除，使用 tombstone / redirect。

## 6. 平台无法直接更新时

静态 HTML 不能写回用户空间。此时：

1. 页面导出 `learning-return.draft.json`（`schema: starmap.learning-return.v1`），**只包含用户原话**（我的理解 / 尚未解决的问题），并同时写入本地未同步补丁。
2. 用户把该文件交回对话；Skill 读取后与本轮 AI 总结合并成 `return-summary.json`。
3. Skill 走第 3 节命令校验合并；合并成功后页面重新 `render`，用户导入新快照。

任何环节未完成都必须明确告知"尚未保存"，不得声称已同步。

## 7. 必须向用户报告

合并后逐条报告：

- `accepted`：接受了哪些（kind + id + 备注）
- `rejected`：拒绝了哪些及**具体原因**
- `warnings`：需要用户注意的事项（例如能力产物仅登记引用，需绑定练习后才计入覆盖判断）

**禁止**静默丢弃被拒绝项，**禁止**把被拒绝项悄悄改写后重试，**禁止**在报告里把 AI 讲解描述成用户已掌握。
