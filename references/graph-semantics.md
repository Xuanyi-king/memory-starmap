# 语义图与合并协议

## 唯一主结构

全局实体和语义边是唯一知识主结构。学习事件、专题、时间线只是来源与查询视图。禁止以日期卡片或 related 记录冒充知识网络。

节点使用全局稳定 ID；同概念复用 ID，不按笔记创建局部 root。布局与内容分离。

## 关系字典

`contains / prerequisite_for / implements / explains / causes / contributes_to / contrasts_with / applies_to / constrained_by / resolves / example_of / tests / supports / refutes / required_by`

每条边：`from`、`to`、`type`、`predicate`、`reason`、`status`、`source_refs`。谓词应读成完整命题，如“哈希索引 —不能提供高效→ 日期范围查询”。条件不同用 `conditions` 区分。

- 互逆关系只存规范方向，反向查询由 UI 生成。
- 多父节点、跨群关系、横向环允许。
- 仅 `prerequisite_for + confirmed` 子图必须无环。
- 候选边用虚线，不参与事实推断。
- 不得为了视觉丰富凑边。

## 去重

1. 领域 + 规范术语 + 别名生成候选。
2. 模型比较定义、适用范围、版本、上下文。
3. 完全相同复用 ID；同名异义拆分；相似概念保留对比。
4. 别名规范化仅用于候选检索，不是事实判定。
5. 新边按 `(from,type,to,conditions)` 去重。

## GraphPatch

```json
{
  "request_id": "req-unique",
  "base_revision": 12,
  "event": {"type": "learning", "title": "数据库索引"},
  "operations": [
    {"op": "upsert_node", "value": {"id": "concept-hash-index", "type": "concept", "title": "哈希索引", "domain": "cs.database", "summary": "…", "blocks": [], "source_refs": ["s1"], "status": "active"}},
    {"op": "add_edge", "value": {"id": "e-hash-range", "from": "concept-hash-index", "to": "concept-range-query", "type": "constrained_by", "predicate": "不能高效支持", "reason": "哈希索引只有等值能力", "status": "confirmed", "source_refs": ["s1"]}}
  ]
}
```

端点必须已存在或由同一补丁创建。允许 `upsert_node / add_node / upsert_edge / add_edge / upsert_source / upsert_exercise / add_note / add_job_requirement / retract_edge / retract_node / add_focus / add_conflict / record_attempt`。

- `upsert` 更新已有对象必须带匹配的 `base_updated_at` 和 `update_reason`。
- `add` 用于新对象；同 ID 同内容复用，不同内容报冲突。
- 重复 request_id 同语义载荷幂等；不同载荷报冲突。
- 旧 base_revision 不自动 rebase，返回 conflict 保留旧数据。
- 校验、合并、原子替换在锁内完成；失败不覆盖。

## 撤销与历史

事件保存变更对象 ID。更新保留旧版本时可生成反向补丁；有学习记录的节点不物理删除，使用 tombstone/redirect。完整快照是最可靠的恢复点，导入必须使用新路径。
