# 忆星图 VNext

**Skill First · Graph Native · Evidence Driven**

面向大学生就业的语义知识网络与能力验证 Skill。一次输入形成有深度的专题；多次输入融合成跨主题网络；真实作答形成可追溯能力证据。不是固定卡片管理器，也不是自动简历造假工具。

对话即用：无论是否编译 HTML，回复最前面先给「一句话结论 + 30 秒脱口答法 + 坑点 + 图谱变更摘要 + 一个下一步」；单点提问默认收敛到 2–4 个核心节点，延伸只留 stub，不范围溢出。不区分专业：任何专业的课程知识与任何岗位的 JD 都走同一套建图、训练与就业协议；包内附计算机方向与通用求职方向两个示例演示（JD 映射、结构化面试、就业政策与合同合规）。

## 安装

将整个 `memory-starmap` 目录放入智能体的 Skills 目录（WorkBuddy 用户级：`~/.workbuddy/skills/memory-starmap/`），重新加载技能后即可用自然语言触发。TeleAgent 若使用其他目录，按其实际 Skill 安装规范放置；本轮未能在真实 TeleAgent 客户端内完成安装验收。

依赖：Python 3.11+ 标准库。无 npm、无 CDN、无服务器、无账户。浏览器测试使用 Playwright，仅开发验收需要。

## 30 秒演示

1. 打开 `demo/starmap.html`（计算机方向示例演示）或 `demo/career-general.html`（通用求职与就业合规示例演示，全专业适用，含试用期法条辨析、报到证/档案政策、STAR 表达）。默认进入专题；画布上直接显示定义、原理、代码、对比与坑点，滚轮放大进入更细的语义层级。点击节点展开右侧详情，展开后画布自动让位。
2. 在详情里找到「深入学习指令」：每条指令带完整上下文，可预览、编辑、复制。复制后在 TeleAgent 新建会话粘贴即可继续学习。
3. 学完在详情里写下「我的理解 / 尚未解决的问题」，导出 `learning-return.draft.json` 交回对话；Skill 在你显式结束会话时整理回流并合并。
4. 点"主动提取与到期复习"，先作答再核对；提示和自评进入未同步本地补丁，导出后可由智能体合并。
5. 在智能体中加载 Skill，说："把数据库索引加入我的 Python 后端学习空间。"Skill 应读取旧快照、复用哈希表、补充 B-tree/范围查询，并报告新增与待核验。

## 深入学习与跨会话回流

- **深入学习指令**：方向由知识性质决定，再按节点真实状态追加（未核验来源 → 原文精读；有用户笔记 → 答疑；`needs_support` → 实践训练；已 `demonstrated` → 知识迁移；有练习 → 实践训练；含公式块 → 公式推导；含代码块 → 编程实践）。**不同节点的方向组合不得机械雷同**；指令自带完整上下文，无聊天历史的新会话也能继续。协议见 `references/deep-learning-prompts.md`。
- **学习成果回流**：仅在用户显式结束会话时触发。硬约束（脚本强制）：不覆盖用户原始笔记、不重复已有 ID、AI 内容一律 `model_synthesis + unverified`、禁止任何掌握度/评分主张、纠错只允许追加修订块或撤回边、能力证据必须来自用户产物。协议见 `references/learning-return.md`。
- 静态 HTML 不具备经过验证的 TeleAgent 通信能力，因此**页面内没有 AI 对话面板、模型选择或 API Key 配置**。跨会话衔接靠"复制指令 → 新建会话"。

## 设计规范系统

- `DESIGN-SYSTEM.md`：设计原则、信息架构、令牌、组件状态、图谱编码、内容、无障碍、响应式与验收清单。
- `design-system.html`：可浏览的组件与令牌样例，和产品共用 `viewer.css`。
- `assets/design-tokens.json`：机器可读令牌镜像；运行时以 `viewer.css :root` 为准，修改需同步。
- 重新生成规范页：`python scripts/build_design_system.py`。

当前正式模式为 Light。深色模式尚未实现，不将简单反色视为完整主题。

## 能力档位

- **A：脚本 + 文件 + HTML**：完整 CLI、原子合并、学习排程、离线视图与补丁回传。
- **B：只能生成文件**：模型输出结构化数据；用户携带 JSON/快照，校验受限需说明。
- **C：仅文本**：仍执行范围规划、语义图、来源、训练与就业协议；输出表格/JSON，不伪造文件和同步。

平台实测记录见 `references/platform-adapter.md` 与 `demo/evidence/`。本地 Chromium 测试不等于 TeleAgent 验收。

## 常用命令

```bash
python scripts/workspace.py init --workspace ./my-space/workspace.json
python scripts/workspace.py inspect --workspace ./my-space/workspace.json --query ./query.json
python scripts/workspace.py validate --workspace ./my-space/workspace.json --patch ./patch.json
python scripts/workspace.py apply --workspace ./my-space/workspace.json --patch ./patch.json
python scripts/workspace.py render --workspace ./my-space/workspace.json --out ./output
python scripts/workspace.py record-attempt --workspace ./my-space/workspace.json --input ./attempt.json
python scripts/workspace.py review-plan --workspace ./my-space/workspace.json --budget 15
python scripts/workspace.py requirements --workspace ./my-space/workspace.json
python scripts/workspace.py return-patch --workspace ./my-space/workspace.json --input ./return-summary.json --out ./patch.json
python scripts/workspace.py layout-hints --workspace ./my-space/workspace.json --input ./layout-hints.json
python scripts/workspace.py normalize --workspace ./my-space/workspace.json
python scripts/workspace.py export --workspace ./my-space/workspace.json --out ./snapshot.json
python scripts/workspace.py import --workspace ./restored/workspace.json --input ./snapshot.json
python scripts/workspace.py migrate --old ./old-persona.json --new ./migrated/workspace.json
python scripts/workspace.py undo --workspace ./my-space/workspace.json
```

`undo` 恢复最近一次提交前的本地历史快照。每次 apply 在 `.starmap-history/` 保存上一版本；完整快照仍是最可靠备份。
`layout-hints` 只写视图锚点，**不改变 `revision`**（布局不是知识版本）。
`normalize` 为缺少时间戳的旧实体补 `created_at / updated_at`，使并发安全的 `base_updated_at` 追加成为可能。

## 数据与安全

- 唯一真相源：schema 4 `workspace.json`；布局与浏览器草稿分离。
- GraphPatch：稳定实体 ID、语义命题边、版本、幂等、冲突、锁、原子替换。
- 内容来源与核验状态分离；HTTP 可达不等于支持陈述；模型综合不标 verified。
- 24 MB 上限；1000 操作；拒绝重复 JSON 字段、悬挂引用、前置环、恶意结构。
- HTML 文本转义，无外部请求；外链仅主动点击。离线参考答案可见，不是防作弊环境。
- 浏览器草稿显示“未同步”，导出补丁并成功合并后才标已保存。

## 测试

```bash
python -m unittest discover -s tests -v
python tests/browser_e2e.py
python tests/browser_design.py
python tests/browser_layout.py
python tests/browser_domains.py
python tests/browser_perf.py
```

浏览器测试需安装 Playwright 与 Chromium。报告和截图位于 `demo/evidence/`。结果以报告为准，不预填通过数。

**本轮实测结果（2026-12-05，第 7 领域与协议修订后全量复测）**：

| 套件 | 内容 | 结果 |
|---|---|---|
| `unittest` | 核心、审计修复、回流、领域夹具、设计令牌、打包卫生 | **66 通过 / 0 失败** |
| `browser_layout.py` | 布局引擎、语义缩放、指令差异化、增量稳定 | **14 / 14** |
| `browser_design.py` | 视觉令牌、移动端、真实快照下载 | **9 / 9** |
| `browser_e2e.py` | 端到端交互、训练、补丁导出、390/320px | **16 / 16** |
| `browser_domains.py` | 七个领域夹具的渲染、布局、指令、可达性 | **84 / 84** |

全部套件 `console_errors = 0`、`external_requests = 0`。每个 Python 测试模块都可单独运行（无隐式顺序依赖）。

## 演示与迁移

- `fixtures/demo-workspace.json`：28 实体 / 38 边的初始教学网络（revision 1）。
- `fixtures/demo-installed.json`：融合数据库索引后的 30 实体 / 42 边网络（revision 2）。
- `fixtures/incremental-index.patch.json`：第二次学习融合补丁（基于 revision 1）。
- `fixtures/domain-{math,ds,pl,db,eng,interview,career_general}.json`：七个必测领域夹具，由 `fixtures/build_domains.py` 生成。前六个含 11 个已核验来源（8 个 `primary_source` + 3 个 `secondary_source`）；`career_general` 另含 3 个本轮（2026-12-05）真实抓取核对的权威来源：《劳动合同法（2012修正）》第十九/二十/八十三条、国办发〔2022〕13号、人社部办公厅/教育部办公厅档案转递接收通知，全部带 URL 与原文摘录。
- `demo/`：`starmap.html`（计算机方向示例演示）与 `career-general.html`（通用求职与就业合规示例演示）双入口，及完整快照。
- 所有演示内容明示虚构，不对应真实用户经历或真实 JD。

### 依据分级是强制的

`fixtures/build_domains.py` 中的 `enforce_evidence_tiers` 规定：**任何 `confirmed` 边若其来源中没有 `verified_support`，自动降级为 `candidate`。** 实测结果暴露了真实差异：

| 领域 | confirmed 边 | candidate 边 |
|---|---:|---:|
| 数学 | 14 | 3 |
| 数据库 | 12 | 3 |
| 数据结构 | 8 | 4 |
| 编程语言 | 8 | 4 |
| 面试复盘 | 5 | 7 |
| **工程项目** | **3** | **9** |
| 通用求职与就业合规 | 3 | 11 |

工程项目只有 RFC 9110 可核验，其余工程实践均为模型综合，因此 9 条边被如实降级。通用求职与就业合规夹具中，法条与政策边（试用期上限、报到证取消、档案转递）有政府原文支持记 confirmed；STAR 方法、归因候选、地方补贴等 11 条边为模型综合或候选，如实记 candidate。**Skill 的知识质量下界取决于领域是否有可核验来源。**

## 学习科学与限制

主动提取、关系重建、分散练习来自学习研究；产品动作与限制见 `references/learning-science.md`。固定 1/3/7/16/35 天是透明工程取舍，不称最优算法。自评、模型评价、客观测试、真实作品分别记录。没有真人试用和延迟测验，不声称学习效果或长期掌握。

## 文件结构

- `SKILL.md`：总控路由、九步工作流（含 deep_learn 与 return）、质量门 G0–G8 与降级。
- `references/`：知识构建、图语义、学习科学、就业、来源、呈现、平台、接口、**深入学习指令协议**、**学习回流协议**。
- `scripts/`：图校验/合并、学习引擎、学习回流、统一 CLI、迁移、离线编译、设计规范页生成。
- `assets/`：正式 schema、设计令牌、无依赖 SVG/DOM 视图。
- `DESIGN-SYSTEM.md` / `design-system.html`：完整设计规范（2.0.0）与可浏览样例。
- `fixtures/`：教学与多领域数据。**压力夹具不随包分发**，见下方说明。
- `tests/`：单元、审计、回流、领域夹具、设计系统、E2E、布局、领域浏览器、性能。
- `evals/`：同模型 Skill/no-Skill 评测。**本轮已执行 6 条任务 × 2 条件**，见 `evals/REPORT.md`。

## 压力夹具不随包分发

`fixtures/build_stress.py` 会生成 500 个节点 / 800 条边的合成压测数据（标题形如 `压力实体 0` … `压力实体 499`）。这些数据**只用于本地性能测量，不随技能包分发**。

原因：它们是结构完全相同、仅编号递增的重复实体，对技能使用者没有任何价值，却会让包体积增加约 1.15 MB，并且首次提交 TeleAgent 审核时正是因此被判定为「超长无意义重复文本」而拒审。

- 需要复现性能数据时，直接运行 `tests/browser_perf.py`；它在夹具缺失时会自动调用 `fixtures/build_stress.py` 现场生成。
- `tests/test_package_hygiene.py` 把该结论固化为不变量：包内不得出现压力数据文件，也不得出现任何「标题去编号后重复 ≥50 次」的 JSON。

## 未验证与限制（必须如实说明）

- **TeleAgent 平台**：本机 TeleAgent 安装与注册已完成（技能列表可见，name=memory-starmap）；公开分享链接、公共调用、内嵌 HTML 预览与平台侧跨会话持久化**未验证**。工程验收在本地执行器 + 真实 Chromium 完成。
- **跨会话自动同步**：未验证。静态 HTML 无法写回用户空间，回流依赖用户导出 `learning-return.draft.json` 后交回对话。
- **真人学习效果**：无任何真人试用数据。学习科学机制只有设计依据，没有效果证据。
- **延迟掌握**：无真实 24 小时以上的延迟测验，`demonstrated_delayed` 未在真实使用中产生过。
- **同模型评测**：基线被污染（偏强）、评审不独立（偏袒 Skill）、无重复、无平台验证。分数不是效应量估计，不能表述为"提升 X%"。
- **深色模式**：未实现。浅色是唯一正式模式。
