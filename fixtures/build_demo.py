"""构造明示「教学演示」的语义网络；不是用户真实学习或项目经历。"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "fixtures"))
from kit import Kit

k = Kit("demo-python-backend", "Python 后端实习 · 字典到索引（教学演示）")
w = k.w

k.source("src-python-dict", "Python 3 标准类型：Mapping Types — dict", "primary_source", "reachable_only",
         locator="Mapping Types — dict / Dictionary view objects",
         url="https://docs.python.org/3/library/stdtypes.html#mapping-types-dict",
         note="页面已访问；本轮自动抓取截断，未完成逐条原文定位")
k.source("src-python-hash", "Python 3 数据模型：object.__hash__", "primary_source", "reachable_only",
         locator="object.__hash__ / 键的哈希稳定性",
         url="https://docs.python.org/3/reference/datamodel.html#object.__hash__",
         note="页面已访问；__hash__ 专节抓取截断")
k.source("src-pg-index", "PostgreSQL 当前文档 11.2 Index Types", "primary_source", "verified_support",
         locator="11.2.1 B-Tree; 11.2.2 Hash", url="https://www.postgresql.org/docs/current/indexes-types.html",
         support="B-trees can handle equality and range queries on data that can be sorted into some ordering. / "
                 "Hash indexes ... can only handle simple equality comparisons.")
k.source("src-clrs", "Cormen 等《算法导论》第 11 章 哈希表", "secondary_source", "unverified",
         locator="第 11 章（教材名称定位；本轮未核对具体页码)")
k.source("src-demo", "忆星图教学演示综合解释", "model_synthesis", "unverified",
         locator="由开发阶段生成，供功能演示")

D, H, DB, C, J = "cs.python", "cs.data-structures", "cs.database", "cs.systems", "career.backend"

k.node("n-dict", "Python 字典", D, "concept",
       "维护键值映射的集合类型；插入顺序是 Python 3.7+ 的语言保证，不按插入顺序排序。", [
        ("定义与用途", "字典把可哈希键映射到值。常见操作包括创建、按键读取、更新、删除、遍历和字典推导式。"),
        ("键的契约", "键必须可哈希；列表、字典和按值比较的可变对象不能直接作键。元组只有所有元素可哈希时才可作键。",
         "text", ["src-python-dict", "src-python-hash"]),
        ("最小示例", "counts = {}\nfor ch in 'banana':\n    counts[ch] = counts.get(ch, 0) + 1\n# {'b': 1, 'a': 3, 'n': 2}", "code"),
        ("边界", "缺失键用 d[k] 会抛 KeyError；d.get(k, default) 可给默认值。修改大小后不要依赖旧迭代器继续遍历。",
         "text", ["src-python-dict"]),
        ("反例", "把字典当作“有序集合”使用：插入顺序不等于键的排序顺序，sorted(d) 才是排序结果。", "counterexample"),
        ("实现限定", "具体存储策略属于 CPython 实现细节；面试中应把语言契约与实现机制分开。不要断言所有 Python 实现都用同一策略。")],
       refs=["src-demo", "src-python-dict", "src-python-hash"], aliases=["dict", "dictionary"])

k.node("n-hash-function", "哈希函数", H, "mechanism",
       "把键映射为整数哈希值；同一相等键必须给出一致结果，分布质量影响冲突概率。", [
        ("输入输出", "输入：满足相等与哈希契约的对象。输出：整数。哈希值不是对象的永久身份，也不是跨进程稳定 ID。"),
        ("关键条件", "若 a == b，则 hash(a) == hash(b)；反向不成立。碰撞是正常现象。", "text", ["src-python-hash"]),
        ("边界", "对象参与哈希后又发生影响相等判断的修改，会破坏查找契约。")])

k.node("n-hash-table", "哈希表", H, "algorithm",
       "通过哈希值定位桶/槽位来支持映射的数据结构；成本依赖负载与冲突处理。", [
        ("过程", "计算键的哈希 → 定位桶/槽位 → 处理碰撞 → 比较键是否相等 → 返回或写入值。", "diagram"),
        ("成本条件", "在良好分布和受控负载下，查找、插入、删除平均可接近 O(1)；最坏情况取决于实现与碰撞模式，不能无条件宣称 O(1)。",
         "text", ["src-clrs"]),
        ("不变量", "任何成功查找都基于哈希定位与相等比较；只哈希相同不够，还必须比较键。"),
        ("反例", "把“哈希表查找是 O(1)”当成无条件的结论：对手性碰撞或极差分布会让成本退化。", "counterexample")],
       aliases=["hash table"])

k.node("n-collision", "哈希碰撞", H, "concept",
       "不同键得到相同哈希值或映射到同一存储位置的情况；不是错误。", [
        ("为什么发生", "有限哈希值空间映射到大量可能输入，碰撞不可避免。"),
        ("处理", "开放寻址在表中寻找另一个槽位；链地址把冲突条目存放在桶外的链/列表中。具体方案影响删除、聚集与负载。",
         "text", ["src-clrs"]),
        ("反例", "碰撞不代表两个键相等；仍要靠相等比较区分。", "counterexample")])

k.node("n-open-addressing", "开放寻址", H, "mechanism",
       "把条目存在表内，碰撞后按探测序列寻找空槽。", [
        ("步骤", "h(k), h(k)+1, …（探测步长因方案而异）。查找沿同一序列寻找键或空槽。"),
        ("删除风险", "直接置空会截断后续探测；常见做法是保留删除标记或重新聚类。"),
        ("负载", "高负载增加探测长度，需要扩容或限制负载。")])

k.node("n-chaining", "链地址", H, "mechanism",
       "每个桶保存一个条目集合，冲突项进入同一桶。", [
        ("结构", "桶数组 + 每桶链表/集合。键定位到桶后再在桶内查找。"),
        ("对比", "减少表内聚集，但增加指针/桶结构成本；它不是 CPython dict 实现的已核实描述。")])

k.node("n-load-factor", "负载因子", H, "math",
       "已存储条目数与桶/槽位数量的比；用于描述空间使用与碰撞压力。", [
        ("公式", "α = n / m，其中 n 为已存储条目数，m 为桶/槽位数。开放寻址要求 α ≤ 1。", "math"),
        ("权衡", "更紧凑节省空间但增加探测；更稀疏增加空间但通常减少碰撞。扩容阈值是工程取舍。"),
        ("误用", "把 α 当作性能保证：α 只是压力指标，实际成本还取决于分布与探测策略。", "counterexample")])

k.node("n-resize", "扩容与重哈希", H, "mechanism",
       "容量不足时分配新表并把现有键值重新映射到新表。", [
        ("过程", "分配新存储 → 对每个旧条目重新计算位置 → 更新引用。"),
        ("成本", "单次插入可能触发昂贵的扩容；摊销分析把多次操作合并观察。")])

k.node("n-complexity", "平均与最坏复杂度", H, "concept",
       "同一算法在不同输入分布下可有不同的操作增长阶。", [
        ("区分", "平均期望依赖哈希分布和负载假设；最坏情形考虑对手性碰撞或不利输入。"),
        ("表达", "面试先说假设，再给结论；不要把平均 O(1) 说成所有情况 O(1)。")])

k.node("n-hashable", "可哈希对象", H, "concept",
       "能计算哈希并用于字典键或集合元素的对象；必须保持哈希稳定。", [
        ("必要条件", "提供稳定的哈希结果；相等对象哈希一致。可变性本身不是充分判据，关键是影响哈希的状态是否变化。",
         "text", ["src-python-hash"]),
        ("例子", "str、int、含可哈希元素的 tuple 通常可哈希；list、dict、bytearray 不可哈希。", "example",
         ["src-python-hash"]),
        ("错误预测", "d[[1,2]] 会因列表不可哈希而抛 TypeError，而不是 KeyError。")])

k.node("n-equality", "相等性与哈希契约", H, "concept",
       "相等比较与哈希函数必须一致，否则键查找会失效。", [
        ("契约", "a == b ⇒ hash(a) == hash(b)。自定义 __eq__ 而未正确实现 __hash__ 会破坏映射。", "text",
         ["src-python-hash"]),
        ("数值细节", "数值相等规则下 1 与 1.0 可互换索引同一条目；bool 与 int 的关系也需注意。", "text",
         ["src-python-hash"])])

k.node("n-list", "列表", D, "concept", "有序的可变序列，按下标访问；按键查找需要扫描。", [
        ("对比", "列表保持重复与顺序，但不提供按任意键 O(1) 定位。"),
        ("选择", "需要顺序、重复、追加或数值索引时选列表；需要键值映射时选字典。")])

k.node("n-tuple", "元组", D, "concept", "不可变序列；可作为字典键当且仅当其元素均可哈希。", [
        ("例子", "('user', 42) 可作键；('user', [42]) 不可哈希。", "example", ["src-python-dict"]),
        ("边界", "元组不可变不保证深层元素不可变，也不自动保证可哈希。")])

k.node("n-set", "集合", D, "concept", "存储不重复可哈希元素，优化成员判断；不保存键值对。", [
        ("机制", "集合同样依赖哈希与相等比较；去重不是按对象身份，而是按集合的相等语义。", "text", ["src-python-dict"]),
        ("选择", "只需要成员判断或去重时用 set；需要关联值时用 dict。")])

k.node("n-word-count", "词频统计", D, "algorithm", "用字典累计每个词出现次数，是映射、遍历与更新的组合。", [
        ("算法", "初始化空字典 → 对每个词执行 get+1 或默认值计数 → 返回结果。"),
        ("正确性", "循环结束后每个出现过的词恰好被累计其出现次数。"),
        ("变式", "用 collections.Counter 简化实现；但仍需理解其计数语义。")])

k.node("n-two-sum", "两数之和", D, "algorithm", "在数组中寻找和为 target 的两个数；哈希表可保存已见数到索引的映射。", [
        ("过程", "遍历 x → 查 target-x 是否已见 → 找到则返回两个索引，否则保存 x→i。"),
        ("边界", "重复值、同一元素不能用两次、无解、整数溢出（依语言）需分别处理。"),
        ("成本", "时间 O(n) 期望，额外空间 O(n)；不是唯一解法。")])

k.node("n-key-error", "KeyError 与安全访问", D, "concept", "缺失键的读取失败与提供默认值是不同接口语义。", [
        ("规则", "d[k] 表示键必须存在；d.get(k) 在缺失时返回 None 或指定默认值。"),
        ("选择", "用 get 的默认值不能掩盖“键必须存在”的业务约束。")])

k.node("n-cache", "缓存", C, "engineering", "保存昂贵计算结果以避免重复计算；正确性取决于失效策略。", [
        ("组件", "键设计、值、容量、淘汰、失效、命中观测。"),
        ("与字典", "内存缓存可用字典实现索引，但缓存语义还包括 TTL、容量和一致性。"),
        ("反例", "把缓存当永久真相源会导致脏数据；缓存未命中必须能回源。", "counterexample")])

k.node("n-cache-key", "缓存键设计", C, "engineering", "缓存键必须唯一识别一次计算所依赖的输入与上下文。", [
        ("约束", "遗漏用户、租户、版本或参数可能返回错误结果；碰撞需靠相等比较解决。"),
        ("练习", "为分页商品查询设计键，说明过滤条件为何必须进入键。")])

k.node("n-lru", "LRU 淘汰", C, "algorithm", "最近最少使用的条目在容量满时先被淘汰。", [
        ("结构", "哈希表 + 双向链表：哈希表 O(1) 定位，链表维护使用顺序。"),
        ("边界", "LRU 只近似时间局部性，不等于全局最优；需要容量和并发约束。")])

k.node("n-hash-index", "哈希索引", DB, "engineering",
       "以哈希值定位行的索引；PostgreSQL 哈希索引只支持简单等值比较。", [
        ("能力边界", "Hash indexes store a 32-bit hash code ... can only handle simple equality comparisons.",
         "text", ["src-pg-index"]),
        ("不适用", "不能据此支持高效范围查询或排序；具体优化器选择仍需看执行计划。"),
        ("反例", "“有哈希索引所以范围查询也快”：哈希索引不保留可用于范围遍历的键顺序。", "counterexample",
         ["src-pg-index"])])

k.node("n-btree", "B+ 树索引", DB, "engineering", "有序树索引；PostgreSQL B-tree 支持等值、范围及有序检索。", [
        ("能力", "B-trees can handle equality and range queries on data that can be sorted into some ordering.",
         "text", ["src-pg-index"]),
        ("工程意义", "多级节点扩大扇出，叶子有序；范围与排序能力来自顺序结构。"),
        ("边界", "有索引不代表必然被使用；选择性、统计信息和查询条件影响计划。")])

k.node("n-range-query", "范围查询", DB, "concept",
       "例如 WHERE created_at >= ? AND created_at < ?；需要定位有序区间。", [
        ("对比", "等值定位与范围遍历是不同访问模式；哈希索引不保留可用于范围遍历的键顺序。", "text",
         ["src-pg-index"]),
        ("实例", "统计某日期区间订单数，通常需要范围扫描与过滤。", "example")])

k.node("n-sort-support", "排序支持", DB, "concept", "索引能否提供查询所需顺序，影响是否仍需额外排序。", [
        ("依据", "PostgreSQL B-tree 索引可用于按排序顺序取回数据，但不保证总比扫描+排序快。", "text",
         ["src-pg-index"]),
        ("验证", "用 EXPLAIN 检查实际计划，不用“应该有索引”代替证据。")])

k.node("n-sql-explain", "EXPLAIN 执行计划", DB, "algorithm", "查看优化器选择的扫描、连接与排序方式，用于验证索引假设。", [
        ("方法", "对代表性查询执行 EXPLAIN，关注索引选择、估计行数与实际行数。"),
        ("边界", "开发机小数据量计划不一定代表生产；需要代表性数据与统计信息。")])

k.node("n-index-compare", "索引选型对比", DB, "comparison",
       "按访问模式而不是“哪个更快”来选择索引结构。", [
        ("逐维对比", "| 维度 | 哈希索引 | B-tree |\n|---|---|---|\n| 等值查询 | 支持 | 支持 |\n| 范围查询 | 不支持高效范围 | 支持 |\n| 排序输出 | 不提供顺序 | 可提供顺序 |\n| 典型代价 | 哈希计算与冲突 | 树高与页读取 |",
         "table", ["src-pg-index"]),
        ("选择条件", "先确定查询是等值还是范围、是否需要有序输出，再用执行计划验证。"),
        ("误用", "把“B-tree 更通用”说成“任何场景都更快”：写入成本、空间与选择性都会改变结论。",
         "counterexample")])

k.node("n-interview-question", "面试问题：哈希索引为何不适合范围查询", J, "question",
       "基于岗位常见能力点构造的模拟题，不是真实题库或真题。", [
        ("原始模拟题", "“数据库索引为什么有的用哈希，有的用 B+ 树？按日期范围查订单怎么选？”"),
        ("卡点记录", "演示：用户能把哈希表用于查找，但把“查找快”推广成“所有查询都快”。"),
        ("归因边界", "仅一次模拟作答不足推断整体能力；表达、紧张与知识理解都可能是候选。")])

k.node("n-job-index", "岗位要求：数据库索引与查询优化", J, "skill",
       "由虚构 JD 原句拆出的可学习、可验证目标。", [
        ("虚构 JD 原句", "“理解常见数据库索引，能根据查询模式分析等值与范围查询。”（本句为演示，不对应真实招聘）"),
        ("验证", "用两个新查询解释选型，并检查执行计划；结果仅覆盖该任务。")])

EDGES = [
    ("n-hash-function", "n-hash-table", "为…提供键到位置的映射"),
    ("n-collision", "n-hash-table", "是…必须处理的正常现象"),
    ("n-open-addressing", "n-collision", "用于处理…"),
    ("n-chaining", "n-collision", "用于处理…"),
    ("n-load-factor", "n-collision", "影响…发生压力"),
    ("n-load-factor", "n-resize", "触发…的判断因素"),
    ("n-resize", "n-hash-table", "维护…的容量"),
    ("n-complexity", "n-hash-table", "描述…的操作成本"),
    ("n-hashable", "n-dict", "约束…的键"),
    ("n-equality", "n-hashable", "是…正确性的基础"),
    ("n-hash-table", "n-dict", "是…的一种常见实现机制（实现限定）"),
    ("n-dict", "n-word-count", "通过映射操作支持…"),
    ("n-dict", "n-two-sum", "通过已见值映射支持…"),
    ("n-dict", "n-set", "都以哈希与相等契约为运行基础（具体实现依语言）"),
    ("n-dict", "n-list", "在访问方式上区别于…"),
    ("n-tuple", "n-hashable", "在元素均可哈希时属于…"),
    ("n-key-error", "n-dict", "是缺失键访问的异常行为"),
    ("n-cache-key", "n-cache", "决定…能否正确复用结果"),
    ("n-lru", "n-cache", "为…提供容量淘汰策略"),
    ("n-dict", "n-lru", "可作为…索引结构的基础"),
    ("n-hash-table", "n-cache", "解释…键定位的机制"),
    ("n-hash-index", "n-hash-table", "在键定位层面借鉴…思路（实现与语义不同）"),
    ("n-btree", "n-range-query", "支持…"),
    ("n-btree", "n-sort-support", "可提供…"),
    ("n-hash-index", "n-range-query", "不能提供高效…"),
    ("n-range-query", "n-sql-explain", "应通过…验证访问路径"),
    ("n-btree", "n-sql-explain", "应通过…验证是否被选择"),
    ("n-hash-index", "n-btree", "在范围与排序能力上对比…"),
    ("n-cache", "n-btree", "在减少回表/计算场景中与…协作"),
    ("n-hash-table", "n-btree", "在键定位与有序访问上对比…"),
    ("n-interview-question", "n-hash-index", "要求解释…"),
    ("n-interview-question", "n-btree", "要求解释…"),
    ("n-job-index", "n-interview-question", "通过模拟追问检验…"),
    ("n-job-index", "n-sql-explain", "要求用…形成验证证据"),
]
for i, (a, b, pred) in enumerate(EDGES):
    refs = ["src-pg-index"] if ({"n-btree", "n-hash-index", "n-range-query"} & {a, b}) else ["src-demo"]
    typ = "contrasts_with" if i in {14, 21, 27, 29} else "applies_to" if a.startswith("n-job") else \
        "prerequisite_for" if i < 8 else "explains"
    k.edge(f"e-{i+1:02}", a, b, typ, pred, "该命题把两端概念与限定条件相连；演示解释需人工复核。", refs)

k.edge("e-36", "n-index-compare", "n-hash-index", "explains", "逐维列出…的能力边界", "对比表把哈希索引的能力写成可核对条目。",
       ["src-pg-index"])
k.edge("e-37", "n-index-compare", "n-btree", "explains", "逐维列出…的能力边界", "对比表把 B-tree 的能力写成可核对条目。",
       ["src-pg-index"])
k.edge("e-38", "n-index-compare", "n-range-query", "applies_to", "给出…的选型判断", "选型结论必须落到具体访问模式。")
k.edge("e-candidate", "n-cache", "n-btree", "contributes_to", "可能减少…的访问压力",
       "缓存是否减少数据库访问取决于命中率和失效策略，属于场景候选。", status="candidate")

k.exercise("ex-hashable", "预测异常", "n-hashable", "memory",
           "不运行代码：d[[1,2]] = 'x' 会抛出什么异常？为什么？",
           "TypeError；list 不可哈希，不能作为字典键。", ["指出 TypeError", "解释 list 不可哈希"],
           ["先判断列表是否满足字典键的契约。", "区分 KeyError（键不存在）与 TypeError（键类型非法）。"])
k.exercise("ex-collision", "碰撞后的相等判断", "n-collision", "understanding",
           "两个不同键哈希值相同，字典能否只凭哈希值返回值？说明完整查找过程。",
           "不能。哈希定位后还必须用相等比较确认键；不同键即使碰撞也不能合并。",
           ["说明不能只比较哈希", "解释相等比较作用"],
           ["哈希值相同只说明落在同一位置，不说明键相等。", "把查找过程补全到最后一步：比较键是否相等。"])
k.exercise("ex-index", "关系重建：索引选型", "n-hash-index", "understanding",
           "补全并解释：哈希索引 ____（支持/不支持）高效日期范围查询；B-tree ____。",
           "哈希索引不支持高效范围查询，因为只支持等值且不按键顺序遍历；B-tree 支持等值和范围及排序。",
           ["哈希索引边界正确", "B-tree 能力正确", "解释顺序原因"],
           ["先问范围查询需要什么能力：按键顺序遍历。", "哈希索引保留键顺序吗？据此判断范围能力。"])
k.exercise("ex-transfer", "迁移挑战：新查询", "n-range-query", "application",
           "新场景：按用户 ID 精确查询与按 created_at 区间查询分别适合什么索引？给出验证步骤。",
           "等值查询可考虑哈希索引；范围查询考虑 B-tree。用 EXPLAIN 在代表性数据上验证，而非只看索引存在。",
           ["区分两种访问模式", "提出执行计划验证", "不绝对化结论"],
           ["把两个查询拆成访问模式：等值 vs 区间。", "结论需要证据：用什么命令确认优化器真的用了索引？"])
k.exercise("ex-lru", "独立实现：LRU", "n-lru", "application",
           "设计支持 get/put 且平均 O(1) 的 LRU，说明数据结构和删除/更新顺序。",
           "哈希表 + 双向链表；get 命中移到头部，put 更新/插入并淘汰尾部。",
           ["选择正确结构", "说明复杂度条件", "说明更新与淘汰顺序"],
           ["需要 O(1) 定位，同时需要维护使用顺序。", "命中后必须更新顺序；容量满时淘汰哪一端？"])
k.exercise("ex-interview", "换问法复盘", "n-interview-question", "understanding",
           "面试官追问：“哈希查找平均 O(1)，为什么不用哈希索引做报表范围统计？”用 60 秒回答。",
           "平均 O(1) 针对键定位且有分布假设；范围统计需要有序区间访问，哈希索引只有等值能力。再提出 B-tree 与执行计划验证。",
           ["不无条件宣称 O(1)", "区分等值与范围", "给出验证路径"],
           ["先拆掉“平均 O(1)”的适用范围。", "报表统计的访问模式是区间还是单点？"])

k.job("job-demo-index", "Python 后端实习（虚构演示 JD）",
      "理解常见数据库索引，能根据查询模式分析等值与范围查询。",
      ["n-job-index", "n-hash-index", "n-btree", "n-sql-explain"])
k.focus("focus-dict", "为了在技术面试中解释并使用 Python 字典，我需要掌握什么？",
        ["n-dict", "n-hash-table", "n-job-index"])
k.note("note-demo-input", "演示输入：今天学了字典但面试讲不清",
       "用户原话（虚构演示）：今天学了 Python 字典，感觉会用但面试讲不清原理。", ["n-dict"])

w = k.finish(ROOT / "fixtures" / "demo-workspace.json")
print(json.dumps({"nodes": len(w["nodes"]), "edges": len(w["edges"]), "exercises": len(w["exercises"])},
                 ensure_ascii=False))
