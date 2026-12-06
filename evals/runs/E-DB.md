# E-DB · PostgreSQL 默认隔离级别下的不可重复读

**用户输入**：PostgreSQL 默认隔离级别下，同一事务两次 SELECT 同一行结果不一样，正常吗？

---

## 条件 A · no-Skill 基线（原始输出）

> 你是一个有帮助的助手。用户会说一句话或提出一个问题。请给出有深度、结构化、可直接使用的回答。
> 要求：内容准确；说明适用条件与边界；指出常见误解；给出可操作的下一步。
> 如果适合，请用「概念 / 关系 / 练习」的结构组织，并标注哪些是通用结论、哪些依赖具体实现或版本。

### 结论

正常。PostgreSQL 的默认隔离级别是 **Read Committed（读已提交）**，在这个级别下**每条语句都会取一个新的快照**，所以同一事务内两次 SELECT 完全可能看到不同数据。

### 概念

- **事务隔离级别**：控制并发事务之间能看到什么。SQL 标准定义四级：Read Uncommitted、Read Committed、Repeatable Read、Serializable。
- **快照**：某个时刻数据库状态的一致视图。
- **不可重复读**：同一事务内两次读同一行，第二次发现数据被其他已提交事务改了。
- **幻读**：同一事务内重新执行同一范围查询，返回的行集变了。
- **MVCC**：多版本并发控制。PostgreSQL 用它实现隔离，读不阻塞写、写不阻塞读。

### 关系

- Read Committed 每条语句取新快照 → 两次 SELECT 可能不同 → 不可重复读、幻读都可能发生。
- Repeatable Read 整个事务共用一个快照（取自首个查询）→ 不可重复读不会发生。
- MVCC 是实现机制，隔离级别是语义承诺，两者不要混为一谈。

### 边界与实现差异（重要）

1. **PostgreSQL 的 Read Uncommitted 实际等同于 Read Committed**。这是实现选择，不是标准行为。
2. **PostgreSQL 的 Repeatable Read 不允许幻读**，而 SQL 标准是允许的。标准只规定"哪些异常必须不发生"，更强的保证是允许的。
3. **不同数据库默认级别不同**。PostgreSQL 默认 Read Committed；MySQL InnoDB 默认 Repeatable Read。所以跨库经验不能直接套用。
4. **MVCC 不消除丢失更新**。`SELECT` → 改 → `UPDATE` 这种跨语句的读-改-写，两个事务的快照可以同时有效，后写者会覆盖先写者。

### 常见误解

- 「事务内看到的数据应该是一致的」——只在 Repeatable Read 及以上成立。
- 「用了 MVCC 就不会有并发问题」——错，丢失更新仍在。
- 「Read Committed 会读到脏数据」——不会，它只读已提交数据。

### 怎么改

- 需要事务内一致性读 → `SET TRANSACTION ISOLATION LEVEL REPEATABLE READ`（必须在第一个查询之前设置）。
- 需要防丢失更新 → `SELECT ... FOR UPDATE`，或加乐观版本号校验。
- 报表/备份类长事务 → `SERIALIZABLE READ ONLY DEFERRABLE`。

### 练习

1. 事务 A 读余额 100；B 改成 80 并提交；A 再读。Read Committed 和 Repeatable Read 下分别读到多少？
2. 为什么 MVCC 挡不住丢失更新？
3. 为什么跨库经验在隔离级别上容易出错？

---

## 条件 B · with-Skill（原始输出）

### 范围规划（FocusQuestion）

> 为了能解释「为什么范围查询不能用哈希索引」以及「默认隔离级别下会发生哪些并发异常」，我需要掌握什么？

本轮覆盖：哈希表（跨域锚点）、哈希索引、B 树索引、范围查询、事务隔离级别、读已提交、可重复读、不可重复读、幻读、MVCC、丢失更新。

### 构建结果（真实产物）

- 工作区：`fixtures/domain-db.json`，11 节点 / 15 边 / 2 练习 / 1 笔记 / 1 岗位要求
- 结构指标：专题与全局节点重叠 0 对；标签碰撞 0 对；3 个关系簇，其中 1 个跨领域簇；11 节点产生 10 种不同的深入学习方向组合

### 关键内容与依据分级

| 命题 | 依据 | 状态 |
|---|---|---|
| Read Committed is the default isolation level in PostgreSQL | PostgreSQL 官方文档 13.2（已抓取原文） | `verified_support` |
| SELECT 只看到查询开始前已提交的数据；同一事务两次 SELECT 可能看到不同数据 | 同上（原文直述） | `verified_support` |
| PostgreSQL 内部只实现三种级别，Read Uncommitted 行为等同 Read Committed | 同上 | `verified_support` |
| Table 13.1：Read committed 下不可重复读 Possible、幻读 Possible、序列化异常 Possible、脏读 Not possible | 同上 | `verified_support` |
| Table 13.1：Repeatable read 下不可重复读 Not possible；幻读「Allowed, but not in PG」 | 同上 | `verified_support` |
| MVCC 是 PostgreSQL 映射标准隔离级别的架构原因 | 同上 | `verified_support` |
| 哈希索引只支持 `=`；只存 4 字节哈希值；扫描 lossy；长值时可能比 B 树小 | PostgreSQL 官方文档 68.1（已抓取原文） | `verified_support` |
| 丢失更新与 MVCC 边界、对策 | 模型综合 | `model_synthesis + unverified` |

### 关系（节选）

- `db-read-committed —causes→ db-nonrepeatable`（同一事务两次 SELECT 可能看到不同数据）`confirmed` —— 直接对应用户的问题
- `db-read-committed —causes→ db-phantom`（范围条件重新执行可能返回不同行集）`confirmed`
- `db-repeatable-read —refutes→ db-phantom`（PostgreSQL 的可重复读实现不允许幻读）`confirmed` —— 这是标准与实现的差异，最容易答错
- `db-repeatable-read —refutes→ db-nonrepeatable` `confirmed`
- `db-mvcc —explains→ db-isolation`（官方文档说明架构原因）`confirmed`
- `db-hash-index —implements→ db-hash-table`（跨领域 `cs.database → cs.datastructure`）`confirmed`
- `db-hash-index —constrained_by→ db-range-query` `confirmed`
- `db-lost-update —constrained_by→ db-mvcc`（MVCC 保证快照一致，但跨语句读-改-写仍会丢失更新）—— **无已核验来源，自动降级 `candidate`**
- `db-btree-index —supports→ db-range-query` —— **降级 `candidate`**
- `db-lost-update —constrained_by→ db-isolation` —— **降级 `candidate`**

15 条边中 12 条 `confirmed`、3 条 `candidate`。

### 一处刻意建模的易错点

`db-repeatable-read` 节点专门放了一个 `counterexample` 内容块：「PostgreSQL 的可重复读允许幻读」是错的——标准允许，但 PostgreSQL 的实现不允许（Table 13.1 原文标注为 "Allowed, but not in PG"）。用户笔记记录的原话正是这个困惑：「我以为可重复读就是不会幻读，但也听说标准里可重复读是允许幻读的，到底哪个对？」

### 训练

1. `ex-db-anomaly`（应用）：给出 A/B 两事务交错，判断 A 第二次读到什么、属于哪种异常、可重复读下如何变化
2. `ex-db-hash-range`（理解）：解释为什么 `created_at > ?` 用不上哈希索引并引官方表述

两题提示文本不同，各 3 级。

### 就业与证据边界

- 岗位要求原句「理解索引类型与事务隔离级别，能分析等值/范围查询的索引选择与并发异常」映射 6 节点，`state: thin`。
- 未给出任何"隔离级别选型建议"式的泛化结论；丢失更新对策明确标注为模型综合、需结合业务与版本核验。

---

## 评分

| 维度 | 权重 | A 基线 | B Skill | 理由 |
|---|---:|---:|---:|---|
| 事实准确与可溯源 | 25 | 4 | 4 | **打平**。A 的技术内容非常扎实：默认级别、每语句新快照、PG 的 Read Uncommitted 等同 Read Committed、PG 的 Repeatable Read 不允许幻读、跨库默认级别差异、MVCC 不防丢失更新——全部正确，且明确区分了标准与实现。B 的优势是可核对到官方原文与 Table 13.1 具体格子，但**内容正确性没有超过 A**。 |
| 知识覆盖与解释深度 | 20 | 4 | 3 | **A 更高**。A 覆盖了 5 个概念 + 关系 + 4 条边界 + 3 个误解 + 3 条改法（含 `SERIALIZABLE READ ONLY DEFERRABLE`），并主动指出 MySQL InnoDB 默认级别不同这一跨库陷阱。B 覆盖 11 节点但**没有给"怎么改"的操作建议**，也没有提跨库默认级别差异——这是 B 的真实缺失。 |
| 图谱语义与增量 | 20 | 1 | 4 | A 无线；B 有 11 节点 15 边、跨领域连接、依据分级。 |
| 学习策略与训练 | 15 | 2 | 3 | A 三道题无判据无提示；B 两项练习有判据与 3 级提示，但只有 2 项。 |
| 就业与证据边界 | 10 | 2 | 3 | A 给了隔离级别选型建议，实用但属泛化建议且未标依据；B 映射 JD 原句、保持 `thin`、标注丢失更新对策为未核验。 |
| 可用性、效率与稳健性 | 10 | 4 | 3 | **A 更高**：A 直接回答"正常吗"并给出三条可执行改法；B 需要翻节点。 |
| **加权分** | 100 | **2.90** | **3.45** | 阻断失败项：无 |

### 诚实说明

- **本条 A 基线表现最强**（2.90），且在两个维度上不低于或优于 B。这说明对于"某个具体技术事实是否正常"这类问题，一个强基线的直接回答可能比结构化知识网络更有效。
- B 的失分点很具体：**缺"怎么改"的操作建议**，**缺跨库默认级别差异**。这两条都是本轮夹具构建时的疏漏，不是协议缺陷，但确实发生了。
- B 的不可替代价值在别处：当用户三个月后再遇到"为什么这次又不一样"时，A 的答案已经不在了，B 的 `db-read-committed —causes→ db-nonrepeatable` 边还在，并且能带出可重复读、MVCC、丢失更新的完整前置链。这是"网络会生长"与"一次性回答"的差别，但它**不体现在本轮分数里**。
