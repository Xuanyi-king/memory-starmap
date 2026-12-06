"""多领域验收夹具：数学 / 数据结构 / 编程语言 / 数据库 / 工程项目 / 面试复盘 / 跨专业通用求职与就业合规。

内容说明
- 标 verified_support 的来源都是本轮真实抓取并逐条核对过原文的（URL 与原文摘录见 source.support）。
- 标 model_synthesis + unverified 的是模型补充知识，没有可引用原文，**不得**当作已核验事实。
- 用户笔记全部是虚构教学数据（demo=True），不是任何真实用户的经历。
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "fixtures"))
from kit import Kit  # noqa: E402
from graph_core import validate_workspace, atomic_json  # noqa: E402

OUT = ROOT / "fixtures"

# ---------------------------------------------------------------- 已核验来源
VERIFIED = [
    ("src-pg-hash", "PostgreSQL 13 官方文档 · 68.1 Hash Indexes Overview", "primary_source", "verified_support",
     "68.1 Overview", "https://www.postgresql.org/docs/13/hash-intro.html",
     "Hash indexes support only the = operator, so WHERE clauses that specify range operations will not be able to take advantage of hash indexes. "
     "Each hash index tuple stores just the 4-byte hash value, not the actual column value. As a result, the absence of the column value also makes all hash index scans lossy. "
     "Hash indexes may be much smaller than B-trees when indexing longer data items such as UUIDs, URLs, etc."),
    ("src-pg-iso", "PostgreSQL 官方文档 · 13.2 Transaction Isolation", "primary_source", "verified_support",
     "13.2 Transaction Isolation / Table 13.1", "https://www.postgresql.org/docs/current/transaction-iso.html",
     "Read Committed is the default isolation level in PostgreSQL. "
     "In PostgreSQL, you can request any of the four standard transaction isolation levels, but internally only three distinct isolation levels are implemented, i.e., PostgreSQL's Read Uncommitted mode behaves like Read Committed. "
     "Table 13.1: Read committed — Dirty Read: Not possible; Nonrepeatable Read: Possible; Phantom Read: Possible; Serialization Anomaly: Possible. "
     "Repeatable read — Nonrepeatable Read: Not possible; Phantom Read: Allowed, but not in PG; Serialization Anomaly: Possible."),
    ("src-py-copy", "Python 官方文档 · copy — 浅层及深层拷贝操作", "primary_source", "verified_support",
     "copy — Shallow and deep copy operations", "https://docs.python.org/zh-cn/3/library/copy.html",
     "Python 的赋值语句不复制对象，而是创建目标和对象的绑定关系。 "
     "浅层复制构造一个新的复合对象，然后（在尽可能的范围内）将原始对象中找到的对象的引用插入其中。 "
     "深层复制构造一个新的复合对象，然后，递归地将在原始对象里找到的对象的副本插入其中。 "
     "deepcopy() 通过保留已复制对象的 memo 字典避免递归循环。"),
    ("src-py-thread", "Python 官方文档 · threading — Thread-based parallelism", "primary_source", "verified_support",
     "threading / CPython implementation detail / GIL and performance considerations",
     "https://docs.python.org/3/library/threading.html",
     "In CPython, due to the Global Interpreter Lock, only one thread can execute Python code at once (even though certain performance-oriented libraries might overcome this limitation). "
     "The GIL limits the performance gains of threading when it comes to CPU-bound tasks, as only one thread can execute Python bytecode at a time. "
     "As of Python 3.13, free-threaded builds can disable the GIL, enabling true parallel execution of threads, but this feature is not available by default (see PEP 703)."),
    ("src-py-capi", "Python 官方文档 · C API — Thread states and the global interpreter lock", "primary_source", "verified_support",
     "Thread states and the global interpreter lock", "https://docs.python.org/3/c-api/threads.html",
     "There's a global lock, called the global interpreter lock or GIL, that must be held by a thread before accessing Python objects. "
     "Without the lock, even the simplest operations could cause problems in a multi-threaded program: for example, when two threads simultaneously increment the reference count of the same object, the reference count could end up being incremented only once instead of twice. "
     "Additionally, the global interpreter lock is released around blocking I/O operations."),
    ("src-py-datamodel", "Python 官方文档 · 3. 数据模型（3.9 中文版）", "primary_source", "verified_support",
     "3. 数据模型 / 映射 / 字典", "https://docs.python.org/zh-cn/3.9/reference/datamodel.html",
     "字典会保留插入顺序，这意味着键将以它们被添加的顺序在字典中依次产生。替换某个现有的键不会改变其顺序，但是移除某个键再重新插入则会将其添加到末尾而不会保留其原有位置。 "
     "在 3.7 版更改：在 Python 3.6 版之前字典不会保留插入顺序。在 CPython 3.6 中插入顺序会被保留，但这在当时被当作是一个实现细节而非确定的语言特性。"),
    ("src-rfc9110", "RFC 9110 · HTTP Semantics · 9.2.2 Idempotent Methods", "primary_source", "verified_support",
     "Section 9.2.2 Idempotent Methods", "https://www.rfc-editor.org/rfc/rfc9110.txt",
     "A request method is considered \"idempotent\" if the intended effect on the server of multiple identical requests with that method is the same as the effect for a single such request. "
     "Like the definition of safe, the idempotent property only applies to what has been explicitly requested by the user; a server is free to log each request separately, retain a revision history for each modification, or implement other non-idempotent actions for each idempotent request. "
     "Of the request methods defined by this specification, PUT, DELETE, and safe request methods are idempotent. "
     "本轮已直接核对原文：RFC 9110 全文未定义 Idempotency-Key 请求头。"),
    ("src-mysql-rowformat", "MySQL 官方文档 · 17.10 InnoDB Row Formats", "primary_source", "verified_support",
     "17.10 InnoDB Row Formats / 开头段落", "https://dev.mysql.com/doc/en/innodb-row-format.html",
     "The pages that make up each table are arranged in a tree data structure called a B-tree index. Table data and secondary indexes both use this type of structure. "
     "The B-tree index that represents an entire table is known as the clustered index, which is organized according to the primary key columns. "
     "The nodes of a clustered index data structure contain the values of all columns in the row. "
     "The nodes of a secondary index structure contain the values of index columns and primary key columns."),
    ("src-sd-lln", "ScienceDirect Topics · Limit Theorem（弱大数定律与切比雪夫证明）", "secondary_source", "verified_support",
     "Limit Theorem / Theorem 3.5.2", "https://www.sciencedirect.com/topics/mathematics/limit-theorem",
     "By Chebyshev's theorem, for any ε > 0, P(|Sn/n − μ| ≥ ε) ≤ σ²/(nε²). Thus, for any fixed ε, P(|Sn/n − μ| ≥ ε) → 0 as n → ∞. "
     "Equivalently, P(|Sn/n − μ| < ε) → 1 as n → ∞. "
     "A stronger version of this result is called the strong law of large numbers in which convergence is with probability 1."),
    ("src-lancs-clt", "Lancaster University MATH230 · 25 The Central Limit Theorem", "secondary_source", "verified_support",
     "Theorem 25.1 (The Central Limit Theorem)", "https://www.maths.lancs.ac.uk/~titman/MATH230/clt.html",
     "Theorem 25.1 (The Central Limit Theorem) Suppose X1,X2,… is a sequence of iid random variables with expectation μ and finite variance σ², "
     "then for any number −∞<x<∞, Pr(√n(X̄n−μ)/σ ≤ x) → Φ(x), n→∞, where X̄n=(1/n)ΣXi and Φ is the cdf of N(0,1). "
     "Whereas the WLLN only tells us that X̄n converges to μ the CLT gives us the stronger information that the deviations of X̄n from μ "
     "scaled by √n follow a N(0,σ²) distribution in the limit."),
    ("src-cauchy-qa", "Cross Validated / Math StackExchange · 柯西分布期望不存在与样本均值不收敛", "secondary_source", "verified_support",
     "Why does the Cauchy distribution have no mean?（含 E[X⁺]=+∞ 的显式推导）",
     "https://stats.stackexchange.com/a/43306",
     "If you average n independent Cauchy random variables, the result does not converge to 0 as n→∞ with probability 1. "
     "It stays a Cauchy distribution of the same size. "
     "显式推导：E[X⁺·1_(0,L]] = ∫₀ᴸ x/(π(1+x²))dx = log(1+L²)/(2π) → +∞，故 E[X⁺]=+∞、E[X⁻]=−∞，E[X] 无定义。"),
]

SYNTH = ("src-synthesis", "模型综合（本轮未核验）", "model_synthesis", "unverified", "", None,
         "由 Skill 在本轮构建中补充，没有可引用原文；使用前必须自行核验。")


def add_sources(k):
    for sid, title, kind, ver, locator, url, support in VERIFIED:
        k.source(sid, title, kind, ver, locator=locator, url=url, support=support, retrieved="2026-12-04")
    k.source(SYNTH[0], SYNTH[1], SYNTH[2], SYNTH[3], locator=SYNTH[4], url=SYNTH[5], note=SYNTH[6], retrieved="2026-12-04")
    return SYNTH[0]


# ================================================================ 1 数学
def build_math():
    k = Kit("starmap-domain-math", "概率与统计核心（多领域验收夹具）")
    S = add_sources(k)
    SD = "src-sd-lln"
    CLT = "src-lancs-clt"
    CA = "src-cauchy-qa"
    D = "math.probability"

    k.node("m-expectation", "期望（数学期望）", D, "concept",
           "随机变量按概率加权的平均值；只有当该加权平均绝对收敛（期望存在且有限）时才有定义。",
           [("定义", "E[X] = Σ_x x·P(X=x)（离散）；E[X] = ∫ x·f(x) dx（连续）", "math", [SD]),
            ("线性性", "对任意有限个可积随机变量与常数：E[aX+bY] = a·E[X] + b·E[Y]。"
                       "线性性不要求 X 与 Y 独立，这是它最常被用到的性质。", "text", [SD]),
            ("反例：期望可以不存在", "柯西分布的 E|X| = ∫|x|·f(x)dx 发散，因此不能谈 E[X]，"
                                     "更不能对它套用大数定律。「期望」不是自动存在的。", "counterexample", [SD]),
            ("常见误用", "「E[X] 是最可能出现的值」是错的。期望是加权平均，不一定是取值，"
                         "甚至可能不是任何可能取值（例如两点分布的期望 0.5）。", "text", [S])],
           refs=[SD, S], aliases=["数学期望", "均值"])

    k.node("m-variance", "方差", D, "concept",
           "衡量随机变量围绕其期望的离散程度；Var(X)=E[(X−μ)²]。",
           [("定义与性质", "Var(X) = E[(X−μ)²] = E[X²] − (E[X])²；Var(aX+b) = a²·Var(X)；"
                          "Var(X+Y) = Var(X)+Var(Y)+2·Cov(X,Y)", "math", [SD]),
            ("要点", "平移 b 不改变方差（离散程度不变），缩放 a 要平方。"
                     "独立时 Cov=0，所以独立可加；不独立时必须保留协方差项。", "text", [SD]),
            ("误用", "「方差越大分布越分散」只在同一量纲下成立；比较单位不同的量（如身高与体重）必须先标准化。",
             "counterexample", [S])],
           refs=[SD, S])

    k.node("m-sample-mean", "样本均值", D, "concept",
           "n 个样本的算术平均；它的期望等于总体均值，方差是总体方差的 1/n。",
           [("定义与性质", "x̄ = (1/n)·Σ_{i=1..n} x_i；E[x̄] = μ；Var[x̄] = σ²/n", "math", [SD]),
            ("直观", "样本量越大，x̄ 的波动越小（标准差按 1/√n 缩小），但 x̄ 始终是随机变量，它不是 μ。",
             "text", [SD]),
            ("例子", "抛硬币 n 次，正面比例 x̄ 的期望是 0.5，标准差是 0.5/√n；n=100 时约 0.05。",
             "example", [S])],
           refs=[SD, S])

    k.node("m-chebyshev", "切比雪夫不等式", D, "math",
           "对任意有限方差的随机变量，偏离期望超过 ε 的概率被 σ²/ε² 限制；不需要知道分布形状。",
           [("不等式", "P(|X−μ| ≥ ε) ≤ Var(X)/ε²", "math", [SD]),
            ("意义与代价", "它对任何分布都成立，代价是界很松：ε=2σ 时只给出 ≤25%，而正态实际约 4.6%。",
             "text", [SD]),
            ("与大数定律的关系", "把 X 换成样本均值 x̄（Var=σ²/n），得到 P(|x̄−μ|≥ε) ≤ σ²/(nε²) → 0，"
                                "这就是弱大数定律的证明骨架。", "text", [SD])],
           refs=[SD])

    k.node("m-wlln", "弱大数定律", D, "math",
           "独立同分布且期望有限时，样本均值依概率收敛于期望。",
           [("定理陈述", "设 X₁,X₂,… 独立同分布，E[Xᵢ]=μ<∞。则对任意 ε>0：lim_{n→∞} P(|x̄ₙ−μ| > ε) = 0",
             "math", [SD]),
            ("证明骨架", "由 E[x̄]=μ、Var[x̄]=σ²/n 与切比雪夫不等式：P(|x̄−μ|>ε) ≤ σ²/(nε²) → 0。"
                         "（此证明需要有限方差；更一般版本用截断法去掉方差条件，本轮未核验该推广。）",
             "math", [SD]),
            ("适用条件清单", "① 独立同分布（或更弱的独立 + 相同均值方差条件）；② 期望有限；"
                             "③ 若用切比雪夫证明，还需方差有限。用之前逐条检查。", "text", [SD]),
            ("反例：条件不满足时失效", "柯西分布期望不存在，样本均值不收敛，n 越大波动并不变小。"
                                     "「样本越多越准」这句话有前提。", "counterexample", [S])],
           refs=[SD, S])

    k.node("m-slln", "强大数定律", D, "math",
           "样本均值以概率 1 收敛于期望；结论比弱大数定律更强。",
           [("定理陈述", "P( lim_{n→∞} x̄ₙ = μ ) = 1", "math", [SD]),
            ("与弱大数定律的区别", "弱大数定律说「偏离超过 ε 的概率趋于 0」（依概率收敛）；"
                                  "强大数定律说「几乎必然最终一直贴住 μ」（几乎必然收敛）。强 ⇒ 弱，反之不成立。",
             "text", [SD]),
            ("实践含义", "两者都只保证 n→∞ 的长期行为，不对任何有限 n 的具体偏差给出保证。", "text", [S])],
           refs=[SD, S])

    k.node("m-clt", "中心极限定理", D, "math",
           "独立同分布且方差有限时，标准化后的样本均值依分布收敛于标准正态。",
           [("定理陈述", "设 Xᵢ i.i.d.，E=μ，Var=σ²（0<σ²<∞）。则 (x̄ₙ−μ)/(σ/√n) →d N(0,1)",
             "math", [CLT]),
            ("用途", "它解释了为什么大量统计量近似正态，并给出 x̄ 的近似置信区间：x̄ ± 1.96·σ/√n。",
             "text", [CLT]),
            ("失效情形", "方差无限时不成立（柯西）；n 不够大时近似可能很差，"
                         "尤其当总体分布严重偏斜或有重尾时。", "counterexample", [CA, S]),
            ("与大数定律的分工", "Lancaster 讲义原文：Whereas the WLLN only tells us that X̄n converges to μ "
                                "the CLT gives us the stronger information that the deviations of X̄n from μ "
                                "scaled by √n follow a N(0,σ²) distribution in the limit. "
                                "两者回答不同问题，不可互相替代。", "text", [CLT])],
           refs=[CLT, S])

    k.node("m-cauchy", "柯西分布（标准反例）", D, "comparison",
           "期望与方差都不存在的连续分布；是检验大数定律适用条件的标准反例。",
           [("密度与发散", "f(x) = 1/(π(1+x²))；E[X⁺·1_(0,L]] = log(1+L²)/(2π) → +∞，"
                           "故 E[X⁺]=+∞、E[X⁻]=−∞，E[X] 无定义。", "math", [CA]),
            ("后果", "If you average n independent Cauchy random variables, the result does not converge to 0 "
                     "as n→∞ with probability 1. It stays a Cauchy distribution of the same size. "
                     "即 x̄ₙ 与单个柯西样本同分布，波动不会随 n 减小。", "text", [CA]),
            ("教学价值", "它是提醒你「先检查前提」的反例，而不是一个可以忽略的边角情形。"
                         "注意：本条来源为数学问答站点的高赞回答（含显式推导），非教材；"
                         "正式引用建议再以教材核对。", "text", [CA, S])],
           refs=[CA, S])

    k.node("m-gambler-fallacy", "赌徒谬误（大数定律误用）", D, "cause",
           "把「长期收敛」误读成「短期自动补偿」，从而认为连续失败之后成功概率上升。",
           [("错误说法", "「已经连输 5 次了，下一次赢的概率更高，因为长期看会回到 50%。」", "text", [S]),
            ("为什么错", "大数定律说的是样本均值在 n→∞ 时趋于 μ，它完全不约束第 n+1 次的结果。"
                         "独立事件没有记忆；所谓「补偿」是通过后续大量样本把总体比例稀释回去实现的，"
                         "不是通过「下一次更可能反向」实现的。", "text", [S]),
            ("正确理解举例", "n=1000 后比例 0.52，n=10000 后比例 0.5002——差别来自后面 9000 次的稀释，"
                             "而不是前面 1000 次被「补偿」。", "example", [S]),
            ("前提提醒", "若事件不独立（例如抽牌不放回），结论会变；所以判断前必须先确认独立性。",
             "counterexample", [S])],
           refs=[S])

    k.node("m-mle", "最大似然估计", "cs.ml", "math",
           "选择使观测数据出现概率最大的参数值作为估计；其目标函数与期望紧密相关。",
           [("定义", "θ̂ = argmax_θ L(θ; x) = argmax_θ Σ log p(xᵢ|θ)", "math", [S]),
            ("与期望的关系", "对数似然的梯度（score）在真实参数处的期望为 0，"
                             "这把「最大似然」与「期望」联系起来，是面试常问的一条。", "text", [S]),
            ("待核验", "MLE 的渐近正态性依赖正则条件（可微、支撑集不依赖参数等），"
                       "具体条件需核对教材；本轮未核验，不得当作已确认事实。", "text", [S])],
           refs=[S])

    E = [
        ("e-m01", "m-expectation", "m-variance", "prerequisite_for", "是方差的定义基础", "方差定义为 E[(X−μ)²]，必须先有期望", "confirmed", [SD]),
        ("e-m02", "m-expectation", "m-sample-mean", "prerequisite_for", "用于推导 E[x̄]=μ", "线性性使 E[x̄]=(1/n)ΣE[xᵢ]=μ", "confirmed", [SD]),
        ("e-m03", "m-variance", "m-sample-mean", "prerequisite_for", "用于推导 Var[x̄]=σ²/n", "独立可加性给出 Var[x̄]=σ²/n", "confirmed", [SD]),
        ("e-m04", "m-variance", "m-chebyshev", "prerequisite_for", "不等式右端就是方差", "切比雪夫不等式的界由方差给出", "confirmed", [SD]),
        ("e-m05", "m-sample-mean", "m-wlln", "prerequisite_for", "是定理的研究对象", "弱大数定律陈述的是样本均值的收敛", "confirmed", [SD]),
        ("e-m06", "m-chebyshev", "m-wlln", "prerequisite_for", "提供概率上界", "用 σ²/(nε²)→0 证明依概率收敛", "confirmed", [SD]),
        ("e-m07", "m-chebyshev", "m-wlln", "explains", "给出无需分布假设的概率上界，是弱大数定律的证明工具", "把 x̄ 代入不等式即得定理", "confirmed", [SD]),
        ("e-m08", "m-sample-mean", "m-slln", "prerequisite_for", "是定理的研究对象", "强大数定律同样陈述样本均值", "confirmed", [SD]),
        ("e-m09", "m-sample-mean", "m-clt", "prerequisite_for", "是标准化对象", "中心极限定理研究 (x̄−μ)/(σ/√n)", "confirmed", [CLT]),
        ("e-m10", "m-variance", "m-clt", "prerequisite_for", "标准化分母用到 σ", "定理要求 0<σ²<∞", "confirmed", [CLT]),
        ("e-m11", "m-wlln", "m-slln", "contrasts_with", "依概率收敛 vs 几乎必然收敛，后者更强", "强弱之分是常见考点", "confirmed", [SD]),
        ("e-m12", "m-wlln", "m-clt", "contrasts_with", "一个说收敛到哪个值，一个说误差的分布形状", "讲义原文直接对照", "confirmed", [CLT]),
        ("e-m13", "m-wlln", "m-cauchy", "constrained_by", "期望有限是前提；柯西分布无期望，故定理不适用", "前提不满足即失效", "confirmed", [CA]),
        ("e-m14", "m-cauchy", "m-expectation", "contrasts_with", "存在分布合法但期望不存在的情形，说明期望不是自动存在的", "提醒先检查可积性", "confirmed", [CA]),
        ("e-m15", "m-gambler-fallacy", "m-wlln", "contrasts_with", "把长期收敛误读为短期补偿；大数定律不约束下一次结果", "典型误用", "confirmed", [S]),
        ("e-m16", "m-mle", "m-expectation", "applies_to", "score 在真参数处期望为 0，把最大似然与期望联系起来", "模型推断的跨域连接，未经原文核验", "candidate", [S]),
        ("e-m17", "m-mle", "m-clt", "applies_to", "MLE 的渐近正态性依赖中心极限定理一类工具；具体正则条件未核验", "模型推断的跨域连接", "candidate", [S]),
    ]
    for eid, a, b, typ, pred, reason, status, refs in E:
        k.edge(eid, a, b, typ, pred, reason, refs=refs, status=status)

    k.exercise("ex-wlln-conditions", "样本量与结论强度", "m-wlln", "understanding",
               "有人用 n=10000 次抛硬币得到正面比例 0.48，就断言「这枚硬币不公平」。"
               "请指出这个结论缺少哪些前提判断，并说明大数定律在这里能说明什么、不能说明什么。",
               "需检查：①是否独立同分布；②0.48 与 0.5 的差距是否在 σ/√n 量级内"
               "（0.5/√10000=0.005，差距 0.02 约 4 个标准差，偏大）；"
               "③大数定律只保证 n→∞ 收敛，不对有限 n 的偏差给出判定。"
               "结论：不能仅凭 0.48 断言不公平，需要做假设检验。",
               ["指出独立性/同分布前提", "用 σ/√n 量级评估偏差大小", "说明大数定律不判定有限样本偏差"],
               ["先把大数定律的三个适用条件列出来，再看这个实验满足哪些。",
                "算一下 x̄ 的标准差：σ/√n，σ≈0.5，n=10000。",
                "关键在于：定理保证的是 n→∞ 的极限行为，不是「n=10000 时偏差一定小于某值」。"],
               kind="relation_rebuild")

    k.exercise("ex-cauchy-counter", "找出失效前提", "m-cauchy", "understanding",
               "有人对柯西分布样本说「样本量足够大时样本均值就会稳定下来」。"
               "请判断这句话对不对，并给出理由。",
               "不对。柯西分布的 E|X| 发散，期望不存在，弱/强大数定律的前提不满足；"
               "n 个柯西样本的均值与单个柯西样本同分布，波动不会随 n 减小。",
               ["指出期望不存在", "说明定理前提不满足", "给出「均值同分布」这一后果"],
               ["先问：这条定理的前提是什么？其中哪一条和期望有关？",
                "柯西分布的 E|X] 是收敛还是发散？",
                "结论是：前提不满足时，n 增大并不会让均值稳定。"],
               kind="node_occlusion")

    k.exercise("ex-gambler-transfer", "迁移到新情境", "m-gambler-fallacy", "application",
               "某抽奖活动声称中奖率 50%，一位用户连续 10 次未中奖后认为「下一次中奖概率一定更高」。"
               "请说明这个判断是否成立，并给出一个用数字说明的正确解释。",
               "不成立（前提是每次独立）。独立事件没有记忆，第 11 次的中奖率仍是 50%。"
               "长期比例回到 50% 是靠后续大量样本稀释实现的，不是靠下一次反向。"
               "若抽奖不放回或奖池动态变化，则需重新分析。",
               ["指出独立性前提", "说明下一次概率不变", "给出稀释式解释"],
               ["先确认：每次抽奖是否独立？",
                "如果独立，第 11 次的概率和第 1 次有区别吗？",
                "长期比例回到 50% 是靠什么机制？"],
               kind="transfer")

    k.note("note-m-user-misread", "用户原话（虚构演示）：我对大数定律的误解",
           "我之前一直以为大数定律的意思是「输多了总会赢回来」，所以连输的时候就想加注。",
           ["m-gambler-fallacy", "m-wlln"], scene="learning", origin="user_material")
    k.note("note-m-open", "尚未解决的问题（虚构演示）",
           "弱大数定律的证明里用到了方差有限，但课本说只需要期望有限。截断法到底怎么去掉方差条件的？",
           ["m-wlln", "m-chebyshev"], scene="open_question", origin="user_material")

    k.job("job-m-analyst", "数据分析实习（虚构教学 JD，不对应真实公司）",
          "理解期望、方差、大数定律与中心极限定理，能解释样本量与估计精度的关系。",
          ["m-expectation", "m-variance", "m-sample-mean", "m-wlln", "m-clt"])
    k.focus("focus-m", "为了能解释「样本越多越准」成立的前提与失效情形，我需要掌握什么？",
            ["m-expectation", "m-variance", "m-sample-mean", "m-wlln", "m-clt", "m-cauchy"])

    return k.finish(OUT / "domain-math.json")


# ================================================================ 2 数据结构
def build_ds():
    k = Kit("starmap-domain-ds", "数据结构与索引结构（多领域验收夹具）")
    S = add_sources(k)
    MY = "src-mysql-rowformat"
    PG = "src-pg-hash"
    D, DB = "cs.datastructure", "cs.database"

    k.node("d-hash-table", "哈希表", D, "concept",
           "通过哈希函数把键映射到槽位以获得平均 O(1) 查找的表结构。",
           [("核心机制", "hash(key) → 槽位下标；查找时重算哈希并比较键，不必逐个比较。", "text", [S]),
            ("复杂度条件", "平均 O(1) 成立的前提是哈希分布均匀且装载因子受控；"
                           "最坏情况退化为 O(n)。写成「哈希表查找一定是 O(1)」是错的。", "text", [S]),
            ("实现依赖", "冲突解决有开放寻址与链地址两大类；具体语言/库用哪一种属于实现细节，需核对。",
             "text", [S])],
           refs=[S], aliases=["散列表", "hash map"])

    k.node("d-load-factor", "装载因子", D, "concept",
           "已存元素数与槽位数之比；它同时决定冲突概率与扩容时机。",
           [("定义", "α = n / m（n 为元素数，m 为槽位数）", "math", [S]),
            ("影响", "α 越高冲突概率越大、探测链越长；α 超过阈值通常触发扩容（rehash）。",
             "text", [S]),
            ("权衡", "扩容换来的低冲突率要付出一次全量 rehash 的代价；阈值取值属于实现细节。",
             "text", [S])],
           refs=[S])

    k.node("d-collision", "哈希冲突", D, "mechanism",
           "不同键映射到同一槽位的情况；冲突处理方式决定最坏性能与内存开销。",
           [("成因", "键空间远大于槽位空间，鸽巢原理保证冲突必然存在。", "text", [S]),
            ("两类处理", "开放寻址：沿探测序列找下一个空槽；链地址：同一槽位挂一条链。"
                         "两者在缓存友好性、删除难度、内存占用上各有取舍。", "text", [S]),
            ("与装载因子的关系", "冲突概率随 α 上升；因此装载因子是冲突的约束条件。", "text", [S])],
           refs=[S])

    k.node("d-btree", "B 树", D, "concept",
           "多路平衡搜索树；内部节点与叶子节点都可以存放数据，所有叶子在同一层。",
           [("结构", "m 阶 B 树：每个节点最多 m−1 个键与 m 个子指针；除根外每个节点至少 ⌈m/2⌉−1 个键。",
             "text", [S]),
            ("为什么适合磁盘", "节点大小对齐磁盘页，一次 I/O 读入多个键，降低树高。", "text", [S]),
            ("范围查询的短板", "数据可能存放在内部节点，范围扫描需要跨层跳跃，不如叶子链表顺序。",
             "text", [S])],
           refs=[S])

    k.node("d-bplus", "B+ 树", D, "concept",
           "B 树的变体：数据只存放在叶子节点，叶子之间按顺序链接，范围扫描只需顺序遍历。",
           [("与 B 树的差异", "内部节点只存键与子指针用于导航；全部记录在叶子层；叶子按序链接。",
             "text", [S]),
            ("带来的好处", "内部节点更小 → 扇出更大 → 树更矮 → I/O 次数更少；"
                           "范围查询定位起点后顺序扫叶子即可。", "text", [S]),
            ("待核验", "「叶子之间用双向链表还是单向链表」取决于具体存储引擎实现，本轮未核验，"
                       "不要当成通用结论。", "text", [S])],
           refs=[S])

    k.node("d-clustered-index", "聚簇索引", DB, "concept",
           "按主键组织整张表数据的索引；其节点包含该行的全部列值。",
           [("官方定义", "The B-tree index that represents an entire table is known as the clustered index, "
                         "which is organized according to the primary key columns. "
                         "The nodes of a clustered index data structure contain the values of all columns in the row.",
             "text", [MY]),
            ("含义", "表本身就是一棵按主键组织的树；因此一张表只能有一个聚簇索引。", "text", [MY]),
            ("措辞注意", "MySQL 官方文档用词是「B-tree index」，社区与教材普遍称 InnoDB 使用 B+ 树。"
                         "面试作答时应说明这是措辞差异，而不是把两者说成不同结构。", "text", [MY, S])],
           refs=[MY, S])

    k.node("d-secondary-index", "二级索引", DB, "concept",
           "非主键列上的索引；其节点只包含索引列值与主键列值。",
           [("官方定义", "The nodes of a secondary index structure contain the values of index columns "
                         "and primary key columns.", "text", [MY]),
            ("推论", "通过二级索引查到主键后，若还需要其他列，必须回到聚簇索引再查一次。", "text", [MY, S])],
           refs=[MY, S], aliases=["非聚簇索引", "辅助索引"])

    k.node("d-bookmark-lookup", "回表", DB, "mechanism",
           "通过二级索引拿到主键后，再回到聚簇索引读取完整行的一次额外查找。",
           [("机制", "二级索引节点不含全部列值 → 需要完整行时必须再查聚簇索引。", "text", [MY, S]),
            ("代价", "多一次树查找与可能的额外 I/O；这是二级索引查询的主要额外成本。", "text", [S])],
           refs=[MY, S])

    k.node("d-cover-index", "覆盖索引", DB, "concept",
           "查询所需的列全部包含在二级索引中，因此无需回表。",
           [("判定", "若查询涉及的所有列都在二级索引节点里（索引列 + 主键列），则不需要回表。",
             "text", [MY, S]),
            ("价值", "把「一次二级索引查找 + 一次回表」压缩成一次查找。", "text", [S]),
            ("边界", "索引列过长会降低扇出、增大索引体积；覆盖索引不是越宽越好。", "counterexample", [S])],
           refs=[MY, S])

    k.node("d-hash-vs-btree", "哈希索引与 B 树索引的选择", DB, "comparison",
           "按查询模式选择：等值为主的场景适合哈希索引，需要范围/排序时必须用 B 树索引。",
           [("官方依据", "Hash indexes support only the = operator, so WHERE clauses that specify range operations "
                         "will not be able to take advantage of hash indexes.", "text", [PG]),
            ("哈希索引的额外特性", "Each hash index tuple stores just the 4-byte hash value, not the actual column value. "
                                   "As a result, the absence of the column value also makes all hash index scans lossy. "
                                   "对长值（如 UUID、URL）哈希索引可能比 B 树小很多。", "text", [PG]),
            ("选择条件", "等值查询为主 → 哈希索引可用；需要范围、排序、LIKE 前缀匹配 → B 树索引。", "text", [PG, S]),
            ("误用纠正", "「B+ 树比哈希索引好」缺少查询模式条件，是错误表述；正确说法是按访问模式选择。",
             "counterexample", [S])],
           refs=[PG, S])

    E = [
        ("e-d01", "d-load-factor", "d-hash-table", "explains", "决定冲突率与扩容时机，是哈希表性能的关键参数", "性能分析必谈", "confirmed", [S]),
        ("e-d02", "d-hash-table", "d-collision", "causes", "不同键映射到同一槽位时产生冲突", "鸽巢原理", "confirmed", [S]),
        ("e-d03", "d-collision", "d-load-factor", "constrained_by", "装载因子越高冲突概率越大", "两者是同一性能权衡的两面", "confirmed", [S]),
        ("e-d04", "d-btree", "d-bplus", "prerequisite_for", "B+ 树是 B 树的变体，先理解 B 树才能理解差异", "结构继承关系", "confirmed", [S]),
        ("e-d05", "d-bplus", "d-clustered-index", "implements", "InnoDB 用树结构组织聚簇索引；官方文档措辞为 B-tree index", "跨领域：数据结构 → 数据库", "confirmed", [MY]),
        ("e-d06", "d-bplus", "d-secondary-index", "implements", "二级索引同样是树结构，但节点只含索引列与主键列", "跨领域：数据结构 → 数据库", "confirmed", [MY]),
        ("e-d07", "d-clustered-index", "d-secondary-index", "contrasts_with", "前者节点含全部列值，后者只含索引列与主键列", "官方文档直接对照", "confirmed", [MY]),
        ("e-d08", "d-secondary-index", "d-bookmark-lookup", "causes", "节点不含全部列值，需要完整行时必须再查聚簇索引", "回表的直接成因", "confirmed", [MY, S]),
        ("e-d09", "d-cover-index", "d-bookmark-lookup", "resolves", "查询列全部在二级索引中时无需回表", "覆盖索引消除回表", "confirmed", [MY, S]),
        ("e-d10", "d-hash-table", "d-hash-vs-btree", "applies_to", "哈希索引以哈希表为底层结构，桶页对应哈希表的桶", "跨领域：数据结构 → 数据库", "confirmed", [PG, S]),
        ("e-d11", "d-bplus", "d-hash-vs-btree", "applies_to", "B 树索引支撑范围与排序，是与哈希索引分工的另一半", "跨领域：数据结构 → 数据库", "confirmed", [PG, S]),
        ("e-d12", "d-hash-table", "d-bplus", "contrasts_with", "等值优先 vs 范围优先；结构差异决定适用查询模式", "选择依据", "confirmed", [PG, S]),
    ]
    for eid, a, b, typ, pred, reason, status, refs in E:
        k.edge(eid, a, b, typ, pred, reason, refs=refs, status=status)

    k.exercise("ex-ds-index-choice", "按查询模式选索引", "d-hash-vs-btree", "application",
               "一张订单表有如下两类查询：① WHERE order_no = ?；② WHERE created_at BETWEEN ? AND ? ORDER BY created_at。"
               "请说明各自能否用哈希索引，为什么，并指出依据。",
               "①可以用哈希索引，因为只涉及 = 运算符；②不能用哈希索引，"
               "因为哈希索引只支持 = 运算符，范围条件无法利用它，需要 B 树索引（可按顺序取回数据）。",
               ["指出哈希索引只支持 = 运算符", "说明范围查询需要 B 树索引", "给出依据（官方文档表述或等价理由）"],
               ["先想：哈希索引节点里存的是什么？它保留顺序吗？",
                "范围查询需要按顺序访问，哈希索引能提供顺序吗？",
                "结论：等值用哈希，范围/排序用 B 树。"],
               kind="relation_rebuild")

    k.exercise("ex-ds-cover", "判断是否回表", "d-cover-index", "application",
               "表有主键 id、二级索引 idx_user(user_id)，查询 SELECT user_id, id FROM orders WHERE user_id = 1001。"
               "请判断是否需要回表并说明理由；如果换成 SELECT user_id, amount 则结论如何变化？",
               "第一个查询不需要回表：所需列 user_id 与 id 都在二级索引节点中（索引列 + 主键列）。"
               "第二个查询需要回表：amount 不在二级索引节点中，必须回到聚簇索引读取。",
               ["指出二级索引节点包含索引列与主键列", "判断第一个查询无需回表", "判断第二个查询需要回表"],
               ["先回忆：二级索引节点里存了哪些列？",
                "id 是主键列，它会不会出现在二级索引节点里？",
                "amount 不在索引里，所以必须再查一次聚簇索引。"],
               kind="transfer")

    k.note("note-d-user", "用户原话（虚构演示）",
           "我以前一直以为 B+ 树就是 B 树，两个是一回事，面试官问我区别我直接卡住了。",
           ["d-btree", "d-bplus"], scene="learning", origin="user_material")

    k.job("job-ds-backend", "后端开发实习（虚构教学 JD，不对应真实公司）",
          "熟悉常见数据结构与 MySQL 索引原理，能解释聚簇索引、二级索引与回表。",
          ["d-hash-table", "d-bplus", "d-clustered-index", "d-secondary-index", "d-bookmark-lookup"])
    k.focus("focus-ds", "为了能解释「为什么范围查询要用 B 树索引而不用哈希索引」，我需要掌握什么？",
            ["d-hash-table", "d-btree", "d-bplus", "d-hash-vs-btree", "d-clustered-index"])

    return k.finish(OUT / "domain-ds.json")


# ================================================================ 3 编程语言
def build_pl():
    k = Kit("starmap-domain-pl", "Python 语言与并发（多领域验收夹具）")
    S = add_sources(k)
    CP, TH, CA, DM = "src-py-copy", "src-py-thread", "src-py-capi", "src-py-datamodel"
    D, C = "cs.python", "cs.concurrency"

    k.node("p-dict", "Python dict 的顺序保证", D, "concept",
           "dict 保留插入顺序；这是自 3.7 起的语言保证，而非实现细节。",
           [("官方表述", "字典会保留插入顺序，这意味着键将以它们被添加的顺序在字典中依次产生。"
                         "替换某个现有的键不会改变其顺序，但是移除某个键再重新插入则会将其添加到末尾而不会保留其原有位置。",
             "text", [DM]),
            ("版本边界", "在 3.7 版更改：在 Python 3.6 版之前字典不会保留插入顺序。"
                         "在 CPython 3.6 中插入顺序会被保留，但这在当时被当作是一个实现细节而非确定的语言特性。",
             "text", [DM]),
            ("常见误用", "「dict 有序是 CPython 的实现细节，不能依赖」——在 3.7 及以后这句话是错的，"
                         "它已经是语言保证。", "counterexample", [DM])],
           refs=[DM], aliases=["字典"])

    k.node("p-dict-impl", "CPython dict 的实现细节", D, "mechanism",
           "紧凑字典把稀疏索引数组与紧凑条目数组分离；这是实现细节，不是语言保证。",
           [("结构", "indices：稀疏数组，只存指向 entries 的小整数下标；"
                     "entries：紧凑数组，按插入顺序存放 (hash, key, value)。", "text", [S]),
            ("推论", "查找走 indices（哈希定位），迭代走 entries（插入顺序），"
                     "这解释了顺序保证的来源，也解释了内存节省。", "text", [S]),
            ("核验状态", "上述结构描述来自二手资料与源码分析，本轮未核验官方文档原文；"
                         "它属于 CPython 实现细节，其他实现（如 PyPy）不保证一致。", "text", [S])],
           refs=[S])

    k.node("p-hashable", "可哈希性", D, "concept",
           "对象能否作为 dict 键或 set 成员，取决于它是否提供稳定的哈希值。",
           [("规则", "不可变内建类型（int、str、tuple、frozenset）可哈希；"
                     "可变内建类型（list、dict、set）不可哈希。", "text", [S]),
            ("原因", "若键可变，其哈希值会变，查找时会算到不同槽位，条目等于「消失」。"
                     "因此可变类型被排除在键之外。", "text", [S]),
            ("推论", "d[[1,2]] = 'x' 抛 TypeError（键类型非法），而不是 KeyError（键不存在）。",
             "example", [S])],
           refs=[S])

    k.node("p-assign", "赋值即绑定", D, "concept",
           "Python 的赋值语句不复制对象，只在名字与对象之间建立绑定。",
           [("官方表述", "Python 的赋值语句不复制对象，而是创建目标和对象的绑定关系。", "text", [CP]),
            ("推论", "b = a 之后 a 与 b 指向同一对象；对可变对象原地修改会同时影响两个名字。",
             "text", [CP, S]),
            ("常见误用", "把 b = a 说成「把 a 复制给 b」是错的；这是理解拷贝语义的前提。",
             "counterexample", [CP])],
           refs=[CP])

    k.node("p-shallow-copy", "浅拷贝", D, "concept",
           "构造新的复合对象，但把原对象中找到的子对象以引用方式插入。",
           [("官方表述", "浅层复制构造一个新的复合对象，然后（在尽可能的范围内）"
                         "将原始对象中找到的对象的引用插入其中。", "text", [CP]),
            ("后果", "顶层容器是新的，但内部子对象仍共享；修改子对象会同时影响两个容器。",
             "text", [CP, S]),
            ("等价写法", "list.copy()、dict.copy()、set.copy()、sequence[:] 可生成浅拷贝；"
                         "但这些方法在拷贝子类实例时可能创建基类型实例。", "text", [CP])],
           refs=[CP])

    k.node("p-deep-copy", "深拷贝", D, "concept",
           "构造新的复合对象，并递归插入原对象中子对象的副本。",
           [("官方表述", "深层复制构造一个新的复合对象，然后，递归地将在原始对象里找到的对象的副本插入其中。",
             "text", [CP]),
            ("两个已知问题", "① 递归对象可能导致递归循环；② 可能复制过多本应共享的数据。", "text", [CP]),
            ("memo 机制", "deepcopy() 通过保留已复制对象的 memo 字典避免递归循环，"
                          "并允许用户自定义类重写复制行为。", "text", [CP]),
            ("边界", "copy 模块不会复制模块、方法、栈追踪、栈帧、文件、套接字等类型，"
                     "而是原样返回。", "text", [CP])],
           refs=[CP])

    k.node("p-mutable-default", "可变默认参数陷阱", D, "cause",
           "函数默认参数在定义时求值一次并绑定，之后每次调用共享同一个对象。",
           [("机制", "def f(x, acc=[]) 定义时创建一次列表；后续所有未传 acc 的调用共享它。", "code", [S]),
            ("后果", "跨调用累积状态，导致「上一次调用的结果影响这一次」的隐蔽 bug。", "text", [S]),
            ("与赋值即绑定的关系", "这正是「赋值即绑定」的直接后果：默认值是一次绑定，不是每次调用重新创建。",
             "text", [S]),
            ("核验状态", "Python 官方教程 Function Definitions 一节有明确警告，但本轮未抓取原文核对，"
                         "故标为未核验；使用前建议核对官方教程。", "text", [S])],
           refs=[S])

    k.node("p-refcount", "引用计数与内存管理", D, "concept",
           "CPython 为每个对象维护引用计数，计数归零即回收；这使并发修改引用计数需要保护。",
           [("官方依据", "when two threads simultaneously increment the reference count of the same object, "
                         "the reference count could end up being incremented only once instead of twice.",
             "text", [CA]),
            ("含义", "没有保护时引用计数会算错，可能提前释放仍在使用的对象。", "text", [CA, S])],
           refs=[CA])

    k.node("p-gil", "全局解释器锁（GIL）", C, "mechanism",
           "CPython 中线程访问 Python 对象前必须持有的全局锁；同一时刻只有一个线程执行 Python 代码。",
           [("官方表述", "In CPython, due to the Global Interpreter Lock, only one thread can execute Python code at once "
                         "(even though certain performance-oriented libraries might overcome this limitation).",
             "text", [TH]),
            ("为什么需要它", "There's a global lock, called the global interpreter lock or GIL, that must be held by a thread "
                             "before accessing Python objects. 官方文档举的例子正是引用计数的并发修改。", "text", [CA]),
            ("何时释放", "Additionally, the global interpreter lock is released around blocking I/O operations. "
                         "解释器也会在字节码指令之间尝试切换线程。", "text", [CA]),
            ("边界", "GIL 是 CPython 的实现细节，不是 Python 语言规范；其他实现可能没有。", "text", [TH, S])],
           refs=[TH, CA])

    k.node("p-cpu-bound", "CPU 密集与多线程", C, "concept",
           "纯 Python 计算任务无法靠多线程加速，因为同一时刻只有一个线程执行字节码。",
           [("官方表述", "The GIL limits the performance gains of threading when it comes to CPU-bound tasks, "
                         "as only one thread can execute Python bytecode at a time.", "text", [TH]),
            ("官方建议", "If you want your application to make better use of the computational resources of multi-core machines, "
                         "you are advised to use multiprocessing or concurrent.futures.ProcessPoolExecutor.",
             "text", [TH]),
            ("误用纠正", "「Python 多线程完全没用」是错的——它对 I/O 密集任务仍然合适。", "counterexample", [TH])],
           refs=[TH])

    k.node("p-thread-io", "线程与 I/O 密集任务", C, "concept",
           "线程在阻塞 I/O 期间会释放 GIL，因此多线程适合重叠 I/O 等待。",
           [("官方表述", "However, threading is still an appropriate model if you want to run multiple I/O-bound tasks simultaneously.",
             "text", [TH]),
            ("机制", "GIL 在阻塞 I/O 操作期间被释放，等待中的线程不占用执行权。", "text", [CA]),
            ("注意", "GIL 不会让你的代码线程安全；共享状态仍需显式锁。", "text", [CA, S])],
           refs=[TH, CA])

    k.node("p-free-threaded", "自由线程构建（无 GIL）", C, "concept",
           "Python 3.13 起提供可禁用 GIL 的构建，使线程能真正并行；但这不是默认构建。",
           [("官方表述", "As of Python 3.13, free-threaded builds can disable the GIL, enabling true parallel execution of threads, "
                         "but this feature is not available by default (see PEP 703).", "text", [TH]),
            ("边界", "它是单独的构建而非默认行为；部分扩展仍需适配。本轮未核验具体版本的支持范围。",
             "text", [TH, S])],
           refs=[TH])

    E = [
        ("e-p01", "p-hashable", "p-dict", "prerequisite_for", "键必须可哈希，否则抛出 TypeError", "dict 键的契约", "confirmed", [S]),
        ("e-p02", "p-dict-impl", "p-dict", "explains", "entries 数组按插入顺序追加，解释了顺序保证的来源", "实现解释语言保证", "candidate", [S]),
        ("e-p03", "p-assign", "p-shallow-copy", "prerequisite_for", "先理解赋值不复制，才能理解拷贝复制到什么程度", "概念前提", "confirmed", [CP]),
        ("e-p04", "p-assign", "p-deep-copy", "prerequisite_for", "同上", "概念前提", "confirmed", [CP]),
        ("e-p05", "p-shallow-copy", "p-deep-copy", "contrasts_with", "子对象是共享引用 vs 递归副本", "官方文档直接对照", "confirmed", [CP]),
        ("e-p06", "p-mutable-default", "p-assign", "constrained_by", "默认参数在定义时求值一次并绑定，同一列表被多次调用共享", "赋值即绑定的直接后果", "candidate", [S]),
        ("e-p07", "p-refcount", "p-gil", "causes", "引用计数的并发修改需要全局锁保护，是 GIL 存在的主要理由之一", "跨领域：语言 → 并发", "confirmed", [CA]),
        ("e-p08", "p-gil", "p-cpu-bound", "explains", "同一时刻只有一个线程执行字节码，故纯 Python 计算无法并行", "机制解释现象", "confirmed", [TH]),
        ("e-p09", "p-thread-io", "p-cpu-bound", "contrasts_with", "I/O 等待释放 GIL 可重叠，纯计算不行", "官方文档区分两类任务", "confirmed", [TH]),
        ("e-p10", "p-free-threaded", "p-cpu-bound", "resolves", "自由线程构建可真正并行执行线程，但非默认构建", "官方文档提及 PEP 703", "confirmed", [TH]),
        ("e-p11", "p-gil", "p-thread-io", "explains", "GIL 在阻塞 I/O 期间释放，因此等待可以重叠", "机制解释现象", "confirmed", [CA]),
        ("e-p12", "p-hashable", "p-dict-impl", "prerequisite_for", "实现必须保证键哈希稳定，否则条目会「消失」", "实现约束", "candidate", [S]),
    ]
    for eid, a, b, typ, pred, reason, status, refs in E:
        k.edge(eid, a, b, typ, pred, reason, refs=refs, status=status)

    k.exercise("ex-pl-copy", "预测输出", "p-shallow-copy", "application",
               "不运行代码：a = [[1,2],[3,4]]；b = copy.copy(a)；b[0].append(9)；"
               "请给出 a 的值并说明为什么。",
               "a 变为 [[1,2,9],[3,4]]。copy.copy 只构造新的顶层列表，"
               "内部子列表仍以引用方式插入，因此 b[0] 与 a[0] 是同一个列表对象。",
               ["指出浅拷贝只复制顶层", "说明子列表是共享引用", "给出正确的 a 值"],
               ["先问：copy.copy 复制到哪一层？",
                "b[0] 和 a[0] 是同一个对象吗？",
                "原地修改子列表会同时影响两个容器。"],
               kind="relation_rebuild")

    k.exercise("ex-pl-gil", "判断能否加速", "p-cpu-bound", "application",
               "一个纯 Python 的图像像素循环很慢，同事建议「开 8 个线程就能快 8 倍」。"
               "请判断这个建议是否成立，说明原因，并给出官方文档建议的替代方案。",
               "不成立。GIL 使同一时刻只有一个线程执行 Python 字节码，CPU 密集任务无法靠线程并行。"
               "官方建议使用 multiprocessing 或 concurrent.futures.ProcessPoolExecutor。"
               "若任务含大量阻塞 I/O，线程仍可重叠等待。",
               ["指出 GIL 限制字节码并行", "说明这是 CPU 密集而非 I/O 密集", "给出多进程方案"],
               ["先区分：这是 CPU 密集还是 I/O 密集？",
                "GIL 在什么情况下会被释放？",
                "官方文档推荐用什么绕过 GIL？"],
               kind="transfer")

    k.exercise("ex-pl-default", "定位隐蔽 bug", "p-mutable-default", "understanding",
               "def add(x, acc=[]): acc.append(x); return acc。"
               "连续调用 add(1)、add(2) 后第二次返回什么？说明原因与修法。",
               "第二次返回 [1, 2]。默认列表在函数定义时只创建一次，被所有未传 acc 的调用共享。"
               "修法：默认参数用 None，在函数体内创建新列表。",
               ["指出默认值只求值一次", "给出第二次返回值 [1,2]", "给出 None 兜底修法"],
               ["默认参数是在什么时候求值的？",
                "两次调用拿到的是同一个列表对象吗？",
                "把默认值改成 None 再在函数里新建列表。"],
               kind="relation_rebuild")

    k.note("note-p-user", "用户原话（虚构演示）",
           "我一直以为 b = a 是把 a 复制一份给 b，所以改 b 的时候 a 变了让我很困惑。",
           ["p-assign", "p-shallow-copy"], scene="learning", origin="user_material")
    k.note("note-p-open", "尚未解决的问题（虚构演示）",
           "free-threaded 构建在 3.13 之后到底哪些版本算正式支持？扩展生态适配情况怎么样？",
           ["p-free-threaded"], scene="open_question", origin="user_material")

    k.job("job-pl-backend", "Python 后端实习（虚构教学 JD，不对应真实公司）",
          "理解 Python 对象模型与拷贝语义，了解 GIL 对并发的影响并能选择合适的并发方案。",
          ["p-assign", "p-shallow-copy", "p-deep-copy", "p-gil", "p-cpu-bound"])
    k.focus("focus-pl", "为了能解释 Python 拷贝语义与 GIL 对并发方案选择的影响，我需要掌握什么？",
            ["p-assign", "p-shallow-copy", "p-deep-copy", "p-gil", "p-cpu-bound", "p-thread-io"])

    return k.finish(OUT / "domain-pl.json")


# ================================================================ 4 数据库
def build_db():
    k = Kit("starmap-domain-db", "数据库索引与事务隔离（多领域验收夹具）")
    S = add_sources(k)
    PG, ISO = "src-pg-hash", "src-pg-iso"
    D, DS = "cs.database", "cs.datastructure"

    k.node("db-hash-table", "哈希表", DS, "concept",
           "通过哈希函数把键映射到槽位的表结构；数据库哈希索引以它为底层结构。",
           [("核心", "hash(key) → 槽位；等值查找不需要逐个比较。", "text", [S]),
            ("在索引中的对应", "哈希索引的「桶页」对应哈希表的桶；桶满时追加溢出页。", "text", [PG, S])],
           refs=[S, PG])

    k.node("db-hash-index", "哈希索引", D, "concept",
           "只支持等值比较的索引类型；范围条件无法利用它。",
           [("官方依据", "Hash indexes support only the = operator, so WHERE clauses that specify range operations "
                         "will not be able to take advantage of hash indexes.", "text", [PG]),
            ("lossy 特性", "Each hash index tuple stores just the 4-byte hash value, not the actual column value. "
                           "As a result, the absence of the column value also makes all hash index scans lossy. "
                           "索引里不存原值，扫描后需要回表核对。", "text", [PG]),
            ("体积优势", "Hash indexes may be much smaller than B-trees when indexing longer data items such as UUIDs, URLs, etc.",
             "text", [PG]),
            ("限制", "只支持单列索引，不允许唯一性检查。", "text", [PG])],
           refs=[PG])

    k.node("db-btree-index", "B 树索引", D, "concept",
           "能处理等值与范围查询、并可按顺序取回数据的索引类型；是默认索引类型。",
           [("能力", "可处理可排序数据上的等值查询与范围查询；BETWEEN、IN、IS NULL 等也可通过它实现。",
             "text", [S]),
            ("排序取回", "B 树索引也可用于按排序顺序取回数据；这不总比扫描加排序快，但常常有帮助。",
             "text", [S]),
            ("前缀匹配", "模式为常量且锚定在字符串起始位置时，LIKE 'foo%' 可用索引；LIKE '%bar' 不能。",
             "text", [S])],
           refs=[S])

    k.node("db-range-query", "范围查询", D, "concept",
           "按区间条件筛选行的查询；它要求索引保留键的顺序。",
           [("形式", "WHERE col BETWEEN a AND b、col > a、col < b、ORDER BY col 等。", "text", [S]),
            ("对索引的要求", "必须能按顺序访问键；哈希结构不保留顺序，因此无法支撑。", "text", [PG, S])],
           refs=[PG, S])

    k.node("db-isolation", "事务隔离级别", D, "concept",
           "控制并发事务之间可见性的级别；SQL 标准定义四级，PostgreSQL 内部只实现三种。",
           [("标准四级", "SQL 标准定义四个隔离级别；最严格的是 Serializable。", "text", [ISO]),
            ("PostgreSQL 的实现", "In PostgreSQL, you can request any of the four standard transaction isolation levels, "
                                  "but internally only three distinct isolation levels are implemented, i.e., PostgreSQL's "
                                  "Read Uncommitted mode behaves like Read Committed.", "text", [ISO]),
            ("默认级别", "Read Committed is the default isolation level in PostgreSQL.", "text", [ISO])],
           refs=[ISO])

    k.node("db-read-committed", "读已提交（Read Committed）", D, "concept",
           "PostgreSQL 默认级别；语句只能看到它开始前已提交的数据。",
           [("官方表述", "When a transaction uses this isolation level, a SELECT query (without a FOR UPDATE/SHARE clause) "
                         "sees only data committed before the query began; it never sees either uncommitted data or changes "
                         "committed by concurrent transactions during the query's execution.", "text", [ISO]),
            ("关键后果", "Also note that two successive SELECT commands can see different data, even though they are within "
                         "a single transaction, if other transactions commit changes after the first SELECT starts and before "
                         "the second SELECT starts.", "text", [ISO]),
            ("允许的异常", "Table 13.1：Read committed 下不可重复读 Possible、幻读 Possible、序列化异常 Possible；"
                           "脏读 Not possible。", "text", [ISO])],
           refs=[ISO])

    k.node("db-repeatable-read", "可重复读（Repeatable Read）", D, "concept",
           "事务内所有语句只能看到首个查询或数据修改语句执行前已提交的数据。",
           [("官方表述", "REPEATABLE READ: All statements of the current transaction can only see rows committed before "
                         "the first query or data-modification statement was executed in this transaction.", "text", [ISO]),
            ("与标准的关系", "Table 13.1：Repeatable read 下不可重复读 Not possible；"
                             "幻读标注为「Allowed, but not in PG」；序列化异常 Possible。", "text", [ISO]),
            ("易错点", "「PostgreSQL 的可重复读允许幻读」是错的——标准允许，但 PostgreSQL 的实现不允许。",
             "counterexample", [ISO])],
           refs=[ISO])

    k.node("db-nonrepeatable", "不可重复读", D, "concept",
           "同一事务内两次读取同一行，第二次发现数据已被其他已提交事务修改。",
           [("定义", "A transaction re-reads data it has previously read and finds that data has been modified by another "
                     "transaction (that committed since the initial read).", "text", [ISO]),
            ("在 PostgreSQL 中", "读已提交下可能发生；可重复读下不会发生。", "text", [ISO])],
           refs=[ISO])

    k.node("db-phantom", "幻读", D, "concept",
           "同一事务重新执行同一范围查询，返回的行集因其他已提交事务而改变。",
           [("定义", "A transaction re-executes a query returning a set of rows that satisfy a search condition and finds "
                     "that the set of rows satisfying the condition has changed due to another recently-committed transaction.",
             "text", [ISO]),
            ("在 PostgreSQL 中", "读已提交下可能发生；可重复读的实现不允许幻读（标准允许）。", "text", [ISO])],
           refs=[ISO])

    k.node("db-mvcc", "多版本并发控制（MVCC）", D, "mechanism",
           "通过保存行的多个版本实现隔离；PostgreSQL 的隔离级别建立在它之上。",
           [("官方依据", "PostgreSQL's Read Uncommitted mode behaves like Read Committed. This is because it is the only "
                         "sensible way to map the standard isolation levels to PostgreSQL's multiversion concurrency control "
                         "architecture.", "text", [ISO]),
            ("含义", "读操作看到的是某一时刻的快照版本，因此读不阻塞写、写不阻塞读。", "text", [ISO, S]),
            ("边界", "MVCC 不自动消除所有并发异常；丢失更新仍需显式锁、版本校验或更高隔离级别。",
             "text", [S])],
           refs=[ISO, S])

    k.node("db-lost-update", "丢失更新", D, "cause",
           "两个事务各自读-改-写同一行，后提交者覆盖先提交者的修改。",
           [("典型场景", "SELECT 余额 → 计算新值 → UPDATE；两个事务都基于旧值计算，后写者覆盖前写者。",
             "text", [S]),
            ("为什么 MVCC 不够", "MVCC 保证读到一致快照，但「读-改-写」跨越多个语句，"
                                 "两个事务的快照可以同时有效，因此仍会丢失更新。", "text", [S]),
            ("对策", "SELECT ... FOR UPDATE、乐观版本号校验、或提高到可重复读/串行化；"
                     "本条对策为模型综合，具体效果需结合业务与数据库版本核验。", "text", [S])],
           refs=[S])

    E = [
        ("e-db01", "db-hash-index", "db-hash-table", "implements", "哈希索引以哈希表为底层结构，桶页对应哈希表的桶", "跨领域：数据库 → 数据结构", "confirmed", [PG, S]),
        ("e-db02", "db-hash-index", "db-range-query", "constrained_by", "只支持 = 运算符，范围条件无法利用哈希索引", "官方文档直接表述", "confirmed", [PG]),
        ("e-db03", "db-btree-index", "db-range-query", "supports", "可按顺序存储键，等值与范围查询都能使用", "与哈希索引形成分工", "confirmed", [S]),
        ("e-db04", "db-hash-index", "db-btree-index", "contrasts_with", "等值专用 vs 等值与范围兼顾；体积与能力各有取舍", "索引选择的核心对照", "confirmed", [PG, S]),
        ("e-db05", "db-isolation", "db-read-committed", "contains", "是标准四级之一，也是 PostgreSQL 默认级别", "层级包含", "confirmed", [ISO]),
        ("e-db06", "db-isolation", "db-repeatable-read", "contains", "是标准四级之一", "层级包含", "confirmed", [ISO]),
        ("e-db07", "db-read-committed", "db-nonrepeatable", "causes", "同一事务两次 SELECT 可能看到不同数据", "官方文档明确说明", "confirmed", [ISO]),
        ("e-db08", "db-read-committed", "db-phantom", "causes", "范围条件重新执行可能返回不同行集", "Table 13.1 标注 Possible", "confirmed", [ISO]),
        ("e-db09", "db-repeatable-read", "db-nonrepeatable", "refutes", "可重复读下不可重复读 Not possible", "Table 13.1 直接标注", "confirmed", [ISO]),
        ("e-db10", "db-repeatable-read", "db-phantom", "refutes", "PostgreSQL 的可重复读实现不允许幻读（标准允许）", "Table 13.1「Allowed, but not in PG」", "confirmed", [ISO]),
        ("e-db11", "db-mvcc", "db-isolation", "explains", "PostgreSQL 用多版本并发控制实现隔离级别", "官方文档说明架构原因", "confirmed", [ISO]),
        ("e-db12", "db-mvcc", "db-read-committed", "explains", "读已提交下每条语句取新快照，因此两次 SELECT 可能不同", "机制解释现象", "confirmed", [ISO]),
        ("e-db13", "db-nonrepeatable", "db-phantom", "contrasts_with", "前者是同一行两次读不同，后者是同一范围行集变化", "两者常被混淆", "confirmed", [ISO]),
        ("e-db14", "db-lost-update", "db-mvcc", "constrained_by", "MVCC 保证快照一致，但跨语句的读-改-写仍会丢失更新", "MVCC 的边界", "confirmed", [S]),
        ("e-db15", "db-lost-update", "db-isolation", "constrained_by", "是否发生取决于隔离级别与是否使用显式锁/版本校验", "对策需结合业务", "candidate", [S]),
    ]
    for eid, a, b, typ, pred, reason, status, refs in E:
        k.edge(eid, a, b, typ, pred, reason, refs=refs, status=status)

    k.exercise("ex-db-anomaly", "判断并发异常", "db-read-committed", "application",
               "PostgreSQL 默认隔离级别下，事务 A 先 SELECT 某账户余额为 100；"
               "事务 B 把余额改为 80 并提交；事务 A 再次 SELECT 同一行。"
               "请判断 A 第二次读到什么，这属于哪种异常，以及在可重复读下结果如何变化。",
               "读已提交下 A 第二次读到 80，属于不可重复读（同一行两次读不同）。"
               "可重复读下 A 第二次仍读到 100，因为事务内所有语句只看首个查询前已提交的数据。",
               ["指出默认级别是读已提交", "判断第二次读到 80 并命名为不可重复读", "说明可重复读下仍为 100"],
               ["PostgreSQL 的默认隔离级别是什么？",
                "读已提交下每条语句用的是同一个快照还是新快照？",
                "可重复读下快照取自什么时候？"],
               kind="relation_rebuild")

    k.exercise("ex-db-hash-range", "解释索引失效", "db-hash-index", "understanding",
               "某表在 created_at 上建了哈希索引，查询 WHERE created_at > '2026-01-01' 仍然很慢。"
               "请解释原因，并指出官方文档的表述。",
               "哈希索引只支持 = 运算符，范围条件无法利用哈希索引；"
               "且哈希索引元组只存 4 字节哈希值不存原值，扫描是 lossy 的。"
               "范围查询应使用 B 树索引。",
               ["指出哈希索引只支持 = 运算符", "说明范围条件无法利用哈希索引", "给出 B 树索引的替代"],
               ["先想：哈希索引保留了键的顺序吗？",
                "官方文档怎么描述哈希索引支持的运算符？",
                "哪种索引能按顺序取回数据？"],
               kind="relation_rebuild")

    k.note("note-db-user", "用户原话（虚构演示）",
           "我以为可重复读就是「不会幻读」，但也听说标准里可重复读是允许幻读的，到底哪个对？",
           ["db-repeatable-read", "db-phantom"], scene="learning", origin="user_material")

    k.job("job-db-dba", "数据库开发实习（虚构教学 JD，不对应真实公司）",
          "理解索引类型与事务隔离级别，能分析等值/范围查询的索引选择与并发异常。",
          ["db-hash-index", "db-btree-index", "db-isolation", "db-read-committed", "db-repeatable-read", "db-mvcc"])
    k.focus("focus-db", "为了能解释「为什么范围查询不能用哈希索引」以及「默认隔离级别下会发生哪些并发异常」，我需要掌握什么？",
            ["db-hash-index", "db-btree-index", "db-range-query", "db-isolation", "db-read-committed", "db-mvcc"])

    return k.finish(OUT / "domain-db.json")


# ================================================================ 5 工程项目
def build_eng():
    k = Kit("starmap-domain-eng", "订单系统可靠性设计（多领域验收夹具）")
    S = add_sources(k)
    RFC = "src-rfc9110"
    D, DB = "se.system", "cs.database"

    k.node("eng-idempotency", "接口幂等", D, "concept",
           "多次相同请求对服务端产生的「预期效果」与单次相同；它只约束用户请求的那件事。",
           [("RFC 定义", "A request method is considered \"idempotent\" if the intended effect on the server of multiple "
                         "identical requests with that method is the same as the effect for a single such request.",
             "text", [RFC]),
            ("重要边界", "Like the definition of safe, the idempotent property only applies to what has been explicitly "
                         "requested by the user; a server is free to log each request separately, retain a revision history "
                         "for each modification, or implement other non-idempotent actions for each idempotent request.",
             "text", [RFC]),
            ("哪些方法幂等", "Of the request methods defined by this specification, PUT, DELETE, and safe request methods "
                             "are idempotent.（safe 方法为 GET、HEAD、OPTIONS、TRACE）POST 不在其列。", "text", [RFC]),
            ("常见误解纠正", "「幂等 = 只执行一次」是错的。服务端完全可以执行多次、多写日志、多存版本，"
                             "只要用户请求的预期效果相同。", "counterexample", [RFC])],
           refs=[RFC])

    k.node("eng-idempotency-key", "幂等键（Idempotency-Key）", D, "concept",
           "应用层用于识别重复请求的键；它不是 RFC 9110 定义的请求头。",
           [("已核对事实", "本轮直接核对 RFC 9110 全文：该文档没有定义 Idempotency-Key 请求头。", "text", [RFC]),
            ("来源状态", "该头来自 IETF 草案；草案当前状态与各 API 的具体规则本轮未核验，"
                         "使用前必须查目标 API 的官方文档。", "text", [S]),
            ("作用", "客户端为一次预期变更生成唯一值，服务端记录该键与结果；同键再次到达时返回已存结果而不重复执行。",
             "text", [S]),
            ("易错点", "「RFC 定义了 Idempotency-Key 头」是错误说法；"
                       "「加了 UUID 就自动幂等」也不成立——服务端必须真的实现去重。", "counterexample", [RFC, S])],
           refs=[RFC, S])

    k.node("eng-timeout", "超时", D, "concept",
           "调用方在限定时间内未收到响应而放弃等待；此时服务端可能已提交也可能未提交。",
           [("核心不确定性", "超时只说明「没等到响应」，不能推出「服务端没执行」。", "text", [S]),
            ("后果", "调用方面对二义状态：请求到底落没落地？是否应该重试？", "text", [S])],
           refs=[S])

    k.node("eng-retry", "重试", D, "concept",
           "在不确定结果时重新发起请求；无幂等保证的重试会产生重复副作用。",
           [("与超时的关系", "超时造成二义状态，重试是常见的应对方式。", "text", [S]),
            ("风险", "对 POST 这类非幂等方法盲目重试，可能创建重复订单、重复扣款。", "text", [RFC, S]),
            ("约束", "重试次数、退避策略与是否允许自动重试必须显式设计，不能依赖默认行为。", "text", [S])],
           refs=[RFC, S])

    k.node("eng-backoff", "退避与抖动", D, "concept",
           "重试之间拉长等待并加入随机抖动，避免大量客户端同时重试造成二次冲击。",
           [("为什么需要", "固定间隔重试会让失败后的大量请求在同一时刻再次到达，放大故障。", "text", [S]),
            ("抖动的作用", "随机化等待时间，把重试时刻打散，降低峰值。", "text", [S]),
            ("核验状态", "具体退避公式与抖动实现属工程约定，本轮未核验特定来源；应结合所用 SDK 文档确认。",
             "text", [S])],
           refs=[S])

    k.node("eng-order-dedup", "订单去重", D, "engineering",
           "防止同一笔业务意图产生多条订单记录；是幂等设计的具体落地。",
           [("目标", "同一业务意图（同一用户 + 同一商品 + 同一业务单号）只生成一条订单。", "text", [S]),
            ("实现要点", "去重记录与订单写入必须在同一事务内；否则并发下两个请求都可能通过检查。", "text", [S]),
            ("唯一约束", "数据库唯一索引是最终兜底；仅靠应用层「先查后插」在并发下不可靠。", "text", [S])],
           refs=[S])

    k.node("eng-cache-aside", "旁路缓存", D, "mechanism",
           "读时先查缓存，未命中则回源并写入缓存；写时直接写库并使缓存失效。",
           [("读路径", "cache → miss → DB → 写回 cache → 返回。", "text", [S]),
            ("写路径", "先更新数据库，再删除缓存条目（而非更新缓存），避免并发写入顺序问题。", "text", [S]),
            ("权衡", "缓存与数据库之间存在不一致窗口；窗口长度取决于失效策略与并发时序。", "text", [S])],
           refs=[S])

    k.node("eng-cache-stampede", "缓存击穿与雪崩", D, "cause",
           "热点键失效瞬间大量请求同时回源，或大量键同时失效，导致数据库被打满。",
           [("成因", "旁路缓存的读路径在 miss 时会回源；同一热点键失效会让并发请求同时回源。", "text", [S]),
            ("常见对策", "互斥锁/单飞、逻辑过期、随机 TTL 打散失效时刻、限流与熔断。", "text", [S]),
            ("核验状态", "各项对策的适用场景与副作用需结合具体系统核验；本条为模型综合。", "text", [S])],
           refs=[S])

    k.node("eng-tx", "事务边界", DB, "concept",
           "一组要么全部生效要么全部回滚的数据库操作；它决定并发下的原子性保证。",
           [("作用", "把多个写操作绑定为原子单元，避免部分成功。", "text", [S]),
            ("边界要明确", "事务内不应包含长时间外部调用（RPC、发消息），否则持锁时间过长。", "text", [S]),
            ("与并发", "事务范围决定并发冲突窗口；范围过大则锁竞争与回滚代价上升。", "text", [S])],
           refs=[S])

    k.node("eng-outbox", "事务发件箱", D, "engineering",
           "把「写业务数据」与「记录待发消息」放进同一事务，再由独立进程投递消息。",
           [("解决的问题", "「写库成功但消息没发出去」或「消息发出去了但库回滚了」的不一致。", "text", [S]),
            ("做法", "业务写入与消息记录同一事务提交；投递进程读发件箱表并标记已投递。", "text", [S]),
            ("代价", "投递是至少一次语义，接收方需要幂等；发件箱表需要清理策略。", "text", [S])],
           refs=[S])

    E = [
        ("e-en01", "eng-timeout", "eng-retry", "causes", "超时造成二义状态，触发重试", "因果链起点", "confirmed", [S]),
        ("e-en02", "eng-retry", "eng-order-dedup", "causes", "无幂等保证的重试会产生重复订单", "风险落地", "confirmed", [RFC, S]),
        ("e-en03", "eng-idempotency", "eng-order-dedup", "resolves", "幂等使多次相同请求的预期效果等于一次", "设计目标", "confirmed", [RFC]),
        ("e-en04", "eng-idempotency", "eng-idempotency-key", "constrained_by", "POST 本身不幂等，需要应用层提供幂等键等机制；RFC 9110 未定义该请求头", "边界说明", "confirmed", [RFC]),
        ("e-en05", "eng-idempotency-key", "eng-idempotency", "implements", "服务端按幂等键返回已存结果，是实现幂等的一种方式", "实现手段", "confirmed", [S]),
        ("e-en06", "eng-backoff", "eng-retry", "applies_to", "退避与抖动降低重试洪峰", "工程实践", "confirmed", [S]),
        ("e-en07", "eng-cache-aside", "eng-cache-stampede", "causes", "缓存失效瞬间大量请求同时回源", "机制导致问题", "confirmed", [S]),
        ("e-en08", "eng-tx", "eng-order-dedup", "prerequisite_for", "去重记录与订单写入必须在同一事务内，否则并发下仍会重复", "跨领域：数据库 → 系统设计", "confirmed", [S]),
        ("e-en09", "eng-tx", "eng-outbox", "prerequisite_for", "发件箱依赖事务把业务写入与消息记录绑定为原子单元", "跨领域：数据库 → 系统设计", "confirmed", [S]),
        ("e-en10", "eng-outbox", "eng-tx", "implements", "把消息记录与业务写库放进同一事务，保证原子性", "实现手段", "confirmed", [S]),
        ("e-en11", "eng-outbox", "eng-idempotency", "required_by", "发件箱投递是至少一次语义，接收方必须幂等", "语义约束", "confirmed", [S]),
        ("e-en12", "eng-idempotency-key", "eng-retry", "resolves", "幂等键让重试不会重复执行写入", "风险缓解", "confirmed", [S]),
    ]
    for eid, a, b, typ, pred, reason, status, refs in E:
        k.edge(eid, a, b, typ, pred, reason, refs=refs, status=status)

    k.exercise("ex-eng-idempotent-scope", "判断幂等范围", "eng-idempotency", "understanding",
               "一个 PUT 接口更新订单备注。服务端每次都写一条审计日志、保留修订历史。"
               "请判断这个接口是否幂等，并说明理由与依据。",
               "幂等。RFC 9110 明确规定：幂等属性只适用于用户显式请求的内容，"
               "服务端可以为每个幂等请求单独记日志、保留修订历史或实现其他非幂等动作。"
               "只要用户请求的预期效果（备注内容）相同即可。",
               ["指出幂等只约束用户请求的预期效果", "说明日志与修订历史不破坏幂等", "引用 RFC 的限定条款"],
               ["先问：幂等比较的是「什么」和「什么」？",
                "RFC 里对日志、修订历史这类副作用是怎么说的？",
                "结论：只要用户请求的预期效果相同就幂等。"],
               kind="relation_rebuild")

    k.exercise("ex-eng-dedup-race", "找出并发漏洞", "eng-order-dedup", "application",
               "下单接口先 SELECT 检查 business_no 是否已存在，不存在则 INSERT。"
               "两个相同 business_no 的请求几乎同时到达。请说明会发生什么，并给出修复方向。",
               "两个请求都可能通过 SELECT 检查，然后各自 INSERT，产生两条订单（先查后插在并发下不可靠）。"
               "修复方向：去重记录与订单写入放进同一事务，并加数据库唯一索引作为兜底；"
               "或先写入去重表并依靠唯一约束冲突来拒绝重复。",
               ["指出先查后插的竞态", "给出同事务 + 唯一索引方案", "说明为什么应用层检查不够"],
               ["两个请求的 SELECT 会不会互相看到对方还没提交的数据？",
                "如果都通过了检查，接下来会发生什么？",
                "数据库层面有什么机制能兜底？"],
               kind="transfer")

    k.exercise("ex-eng-key-header", "纠正错误认知", "eng-idempotency-key", "understanding",
               "同事说「Idempotency-Key 是 RFC 9110 定义的标准请求头，加上它接口就自动幂等了」。"
               "请指出这句话里的两处问题。",
               "① RFC 9110 全文没有定义 Idempotency-Key 请求头（本轮已直接核对原文）；"
               "② 加请求头本身不产生幂等，服务端必须真的实现按键去重与结果复用。",
               ["指出 RFC 9110 未定义该请求头", "指出加头不等于幂等，需服务端实现"],
               ["RFC 9110 的 9.2.2 节定义了哪些方法幂等？有没有提到这个头？",
                "如果服务端忽略这个头，客户端发它有用吗？",
                "结论：头只是约定，去重逻辑必须服务端实现。"],
               kind="relation_rebuild")

    k.note("note-en-user", "用户原话（虚构演示）",
           "我一直以为幂等就是「同一个请求只会执行一次」，所以觉得记日志会破坏幂等。",
           ["eng-idempotency"], scene="learning", origin="user_material")

    k.job("job-eng-backend", "后端开发实习（虚构教学 JD，不对应真实公司）",
          "理解接口幂等、重试与退避、缓存一致性与事务边界，能设计防重复下单方案。",
          ["eng-idempotency", "eng-retry", "eng-order-dedup", "eng-cache-aside", "eng-tx"])
    k.focus("focus-eng", "为了能设计一个「超时重试也不会重复下单」的接口，我需要掌握什么？",
            ["eng-timeout", "eng-retry", "eng-idempotency", "eng-idempotency-key", "eng-order-dedup", "eng-tx"])

    return k.finish(OUT / "domain-eng.json")


# ================================================================ 6 面试复盘
def build_interview():
    k = Kit("starmap-domain-interview", "面试复盘：哈希索引与 B+ 树（多领域验收夹具）")
    S = add_sources(k)
    PG, MY = "src-pg-hash", "src-mysql-rowformat"
    D, DB, DS = "career.interview", "cs.database", "cs.datastructure"

    k.node("iv-question", "面试问题：哈希索引和 B+ 树有什么区别？", D, "question",
           "原始面试问题（虚构演示）：请说明哈希索引与 B+ 树的区别，以及各自适用场景。",
           [("原始问法", "「说说 MySQL 里哈希索引和 B+ 树的区别，什么场景用哪个？」", "text", [S]),
            ("考察点", "是否理解索引结构与查询模式的关系，而非只背结论。", "text", [S])],
           refs=[S])

    k.node("iv-cause-impl", "候选归因：混淆「索引类型」与「存储引擎实现」", D, "cause",
           "把 MySQL 官方文档的 B-tree 措辞与社区 B+ 树说法当成两个不同结构，导致答错。",
           [("候选证据", "用户原答中出现「B+ 树和 B 树是两种不同的索引」这类表述（见用户原话笔记）。",
             "text", [S]),
            ("事实核对", "MySQL 官方文档用词是 B-tree index；社区与教材普遍称 InnoDB 使用 B+ 树。"
                         "这是措辞差异，不是两种并列的索引类型。", "text", [MY, S]),
            ("状态", "归因候选，尚未经用户确认；不得直接写成结论。", "text", [S])],
           refs=[MY, S])

    k.node("iv-cause-expr", "候选归因：表达结构缺失", D, "cause",
           "没有先给结论再给条件，答案停留在零散事实，面试官无法判断是否真正理解。",
           [("表现", "先讲了一堆实现细节，没有回答「什么场景用哪个」。", "text", [S]),
            ("建议结构", "结论（按查询模式选）→ 依据（哈希只支持等值 / B 树支持范围与排序）→ 边界（实现细节待核验）。",
             "text", [S]),
            ("状态", "归因候选，需与用户确认。", "text", [S])],
           refs=[S])

    k.node("iv-external", "候选外部因素（与能力无关）", D, "cause",
           "岗位竞争强度、HC 变化、面试官偏好等外部因素；本轮无证据，不得推断为失败原因。",
           [("说明", "一次面试失败不能自动归因于能力不足；外部因素候选必须保留。", "text", [S]),
            ("状态", "无证据，仅作为候选保留；结果归因默认 undetermined。", "text", [S])],
           refs=[S])

    k.node("iv-gap-node", "知识缺口：聚簇索引与二级索引", DB, "concept",
           "要答好该题需要掌握：聚簇索引节点含全部列值，二级索引节点只含索引列与主键列。",
           [("官方定义", "The B-tree index that represents an entire table is known as the clustered index... "
                         "The nodes of a clustered index data structure contain the values of all columns in the row. "
                         "The nodes of a secondary index structure contain the values of index columns and primary key columns.",
             "text", [MY]),
            ("为什么是缺口", "用户原答完全没有提到二级索引与回表，无法回答「为什么范围查询要回表」这类追问。",
             "text", [S])],
           refs=[MY, S])

    k.node("iv-gap-hash", "知识缺口：哈希索引的 lossy 与能力边界", DB, "concept",
           "哈希索引只支持 = 运算符、只存哈希值不存原值，因此扫描是 lossy 的。",
           [("官方依据", "Hash indexes support only the = operator, so WHERE clauses that specify range operations will "
                         "not be able to take advantage of hash indexes. Each hash index tuple stores just the 4-byte hash "
                         "value, not the actual column value. As a result, the absence of the column value also makes all "
                         "hash index scans lossy.", "text", [PG]),
            ("为什么是缺口", "用户原答只说「哈希快」，没有说出「只支持等值」这一决定性限制。", "text", [S])],
           refs=[PG, S])

    k.node("iv-bplus", "B+ 树", DS, "concept",
           "数据只在叶子、叶子按序链接的多路平衡搜索树；是理解索引结构的基础。",
           [("结构", "内部节点只存键与子指针用于导航；全部记录在叶子层；叶子按序链接。", "text", [S]),
            ("与索引的关系", "范围查询定位起点后顺序扫叶子即可，这是 B 树索引支持范围查询的结构原因。",
             "text", [S]),
            ("待核验", "叶子之间是单向还是双向链表取决于具体存储引擎，本轮未核验。", "text", [S])],
           refs=[S])

    k.node("iv-hash-table", "哈希表", DS, "concept",
           "通过哈希函数把键映射到槽位的表结构；是理解哈希索引的基础。",
           [("核心", "hash(key) → 槽位；等值查找不需要逐个比较。", "text", [S]),
            ("在索引中的对应", "哈希索引的桶页对应哈希表的桶；桶满时追加溢出页。", "text", [PG, S])],
           refs=[S, PG])

    k.node("iv-followup", "预测追问（基于岗位推断，非真题）", D, "question",
           "基于 JD 与项目推断的可能追问；不是真实面试题。",
           [("推断追问 1", "为什么二级索引查询需要回表？什么情况下不需要？", "text", [S]),
            ("推断追问 2", "哈希索引为什么不能用于 ORDER BY？", "text", [S]),
            ("推断追问 3", "如果字段是 UUID，哈希索引和 B 树索引哪个更省空间？", "text", [PG, S]),
            ("状态", "以上均为基于岗位与项目的推断，非真题；不得表述为「面试官会问」。", "text", [S])],
           refs=[PG, S])

    E = [
        ("e-iv01", "iv-gap-node", "iv-question", "prerequisite_for", "要答好该题需要先掌握聚簇索引与二级索引", "缺口映射到问题", "confirmed", [MY, S]),
        ("e-iv02", "iv-gap-hash", "iv-question", "prerequisite_for", "要答好该题需要先掌握哈希索引的能力边界", "缺口映射到问题", "confirmed", [PG, S]),
        ("e-iv03", "iv-bplus", "iv-gap-node", "prerequisite_for", "理解 B+ 树结构是理解聚簇/二级索引的前提", "跨领域：数据结构 → 数据库", "confirmed", [MY, S]),
        ("e-iv04", "iv-hash-table", "iv-gap-hash", "prerequisite_for", "理解哈希表是理解哈希索引 lossy 特性的前提", "跨领域：数据结构 → 数据库", "confirmed", [PG, S]),
        ("e-iv05", "iv-cause-impl", "iv-question", "explains", "候选归因：把官方 B-tree 措辞与社区 B+ 树说法当成两种结构", "归因候选，未确认", "candidate", [MY, S]),
        ("e-iv06", "iv-cause-expr", "iv-question", "explains", "候选归因：表达结构缺失，未先给结论再给条件", "归因候选，未确认", "candidate", [S]),
        ("e-iv07", "iv-external", "iv-question", "explains", "候选外部因素：岗位竞争与 HC 变化，与能力无关，本轮无证据", "外部候选必须保留", "candidate", [S]),
        ("e-iv08", "iv-cause-impl", "iv-cause-expr", "contrasts_with", "前者是知识缺口，后者是表达组织问题，补强方式不同", "两类缺口需分开处理", "confirmed", [S]),
        ("e-iv09", "iv-cause-impl", "iv-external", "contrasts_with", "前者可补知识，后者不可通过学习改变", "避免把外部因素当能力问题", "confirmed", [S]),
        ("e-iv10", "iv-followup", "iv-gap-node", "tests", "预测追问（非真题）：为什么二级索引要回表", "追问检验缺口", "candidate", [S]),
        ("e-iv11", "iv-followup", "iv-gap-hash", "tests", "预测追问（非真题）：哈希索引为什么不能用于 ORDER BY", "追问检验缺口", "candidate", [S]),
        ("e-iv12", "iv-gap-hash", "iv-gap-node", "contrasts_with", "一个讲哈希索引能力边界，一个讲聚簇/二级索引结构", "两个缺口需分别补", "confirmed", [PG, MY]),
    ]
    for eid, a, b, typ, pred, reason, status, refs in E:
        k.edge(eid, a, b, typ, pred, reason, refs=refs, status=status)

    k.exercise("ex-iv-answer", "重答面试题", "iv-question", "application",
               "请重新回答「MySQL 里哈希索引和 B+ 树的区别，什么场景用哪个？」。"
               "要求：先给结论，再给依据，最后说明哪些细节需要核对具体实现。",
               "结论：按查询模式选。等值查询为主可用哈希索引；需要范围、排序、前缀匹配必须用 B 树索引。"
               "依据：哈希索引只支持 = 运算符，且只存 4 字节哈希值不存原值，扫描是 lossy 的；"
               "B 树索引可按顺序取回数据。待核对：InnoDB 叶子链表方向等实现细节。",
               ["先给按查询模式选择的结论", "说明哈希索引只支持 = 运算符", "提到 lossy 特性或需回表核对", "标注实现细节待核验"],
               ["先给一句结论：按什么选？",
                "哈希索引支持哪些运算符？官方文档怎么说？",
                "哪些细节属于实现相关、不能当通用结论？"],
               kind="interview_probe")

    k.exercise("ex-iv-followup", "应对追问", "iv-gap-node", "understanding",
               "追问：为什么二级索引查询需要回表？什么情况下不需要？"
               "请用官方文档对二级索引节点内容的描述来回答。",
               "二级索引节点只包含索引列值与主键列值，不含该行全部列；"
               "需要其他列时必须回到聚簇索引再查一次，这就是回表。"
               "当查询所需的列全部在二级索引节点中（索引列 + 主键列）时不需要回表，即覆盖索引。",
               ["指出二级索引节点只含索引列与主键列", "解释回表的必要性", "说明覆盖索引可避免回表"],
               ["二级索引节点里到底存了哪些列？",
                "如果查询需要的列不在里面，会发生什么？",
                "什么情况下所有需要的列都在索引里？"],
               kind="relation_rebuild")

    k.note("note-iv-question", "原始面试问题（虚构演示，用户原话）",
           "面试官问：说说 MySQL 里哈希索引和 B+ 树的区别，什么场景用哪个？",
           ["iv-question"], scene="interview", origin="user_material")
    k.note("note-iv-answer", "我的原答（虚构演示，用户原话）",
           "我说哈希索引快，是通过哈希函数直接定位，B+ 树要一层一层查，所以哈希索引更好。"
           "B+ 树和 B 树是两种不同的索引，MySQL 用的是 B+ 树。",
           ["iv-question", "iv-cause-impl", "iv-gap-hash"], scene="interview", origin="user_material")
    k.note("note-iv-stuck", "明确卡点（虚构演示，用户原话）",
           "被追问「那范围查询用什么」的时候我说不出来，面试官就没再问了。",
           ["iv-gap-hash", "iv-cause-expr"], scene="interview", origin="user_material")
    k.note("note-iv-open", "尚未解决的问题（虚构演示）",
           "InnoDB 的 B+ 树叶子之间到底是双向链表还是单向链表？这个我还没确认。",
           ["iv-bplus"], scene="open_question", origin="user_material")

    k.job("job-iv-backend", "后端开发实习（虚构教学 JD，不对应真实公司）",
          "熟悉 MySQL 索引原理，能解释聚簇索引、二级索引与回表，并说明哈希索引的适用边界。",
          ["iv-gap-node", "iv-gap-hash", "iv-bplus"])
    k.focus("focus-iv", "为了能在面试中清晰回答「哈希索引与 B+ 树差别」并应对追问，我需要补什么？",
            ["iv-question", "iv-gap-hash", "iv-gap-node", "iv-bplus", "iv-hash-table"])

    return k.finish(OUT / "domain-interview.json")


# ================================================================ 7 跨专业通用求职与就业合规
# 本轮（2026-12-05）真实抓取并逐条核对的权威来源：
# - 劳动合同法（2012修正）全文：江苏省国资委政府门户转载（人社部官网页面本轮抓取返回空，故用政府门户全文转载核对）
# - 国办发〔2022〕13号：中国政府网原文
# - 人社部办公厅/教育部办公厅档案转递接收通知（2023-06-13）：中国政府网原文
CAREER_VERIFIED = [
    ("src-lcl-2012", "中华人民共和国劳动合同法（2012修正）· 第十九条、第二十条、第八十三条", "primary_source", "verified_support",
     "第十九条（试用期上限与次数）、第二十条（试用期工资）、第八十三条（违法约定试用期的赔偿金）；江苏省国资委政府门户全文转载",
     "https://jsgzw.jiangsu.gov.cn/art/2017/12/29/art_61380_7706032.html",
     "第十九条 劳动合同期限三个月以上不满一年的，试用期不得超过一个月；劳动合同期限一年以上不满三年的，试用期不得超过二个月；"
     "三年以上固定期限和无固定期限的劳动合同，试用期不得超过六个月。同一用人单位与同一劳动者只能约定一次试用期。"
     "以完成一定工作任务为期限的劳动合同或者劳动合同期限不满三个月的，不得约定试用期。"
     "试用期包含在劳动合同期限内。劳动合同仅约定试用期的，试用期不成立，该期限为劳动合同期限。"
     "第二十条 劳动者在试用期的工资不得低于本单位相同岗位最低档工资或者劳动合同约定工资的百分之八十，并不得低于用人单位所在地的最低工资标准。"
     "第八十三条 用人单位违反本法规定与劳动者约定试用期的，由劳动行政部门责令改正；违法约定的试用期已经履行的，"
     "由用人单位以劳动者试用期满月工资为标准，按已经履行的超过法定试用期的期间向劳动者支付赔偿金。"),
    ("src-gov-2022-13", "国务院办公厅关于进一步做好高校毕业生等青年就业创业工作的通知（国办发〔2022〕13号）", "primary_source", "verified_support",
     "（十）稳妥有序推动取消就业报到证；（十二）积极稳妥转递档案",
     "https://www.gov.cn/zhengce/content/2022-05/13/content_5690111.htm",
     "（十）从2023年起，不再发放《全国普通高等学校本专科毕业生就业报到证》和《全国毕业研究生就业报到证》（以下统称就业报到证），"
     "取消就业报到证补办、改派手续，不再将就业报到证作为办理高校毕业生招聘录用、落户、档案接收转递等手续的必需材料。"
     "（十二）到机关、国有企事业单位就业或定向招生就业的，转递至就业单位或定向单位；到非公单位就业的，转递至就业地或户籍地公共就业人才服务机构；"
     "暂未就业的，转递至户籍地公共就业人才服务机构。档案涉密的应通过机要通信或派专人转递。"),
    ("src-archive-2023", "人力资源社会保障部办公厅 教育部办公厅关于积极稳妥做好高校毕业生档案转递接收工作的通知（2023-06-13）", "primary_source", "verified_support",
     "二、规范档案转出手续；一、全面落实取消就业报到证政策要求",
     "https://app.www.gov.cn/govdata/gov/202306/16/504303/article.html",
     "根据毕业去向登记信息，认真填写《高等学校毕业生档案转递单》，明确就业单位名称、转递编号等信息，随档案材料密封后，"
     "按规定通过机要通信或邮政特快专递渠道转出档案。严禁个人自带档案。"
     "之前档案材料中的就业报到证应继续保存，缺失的无需补办。"
     "档案管理服务机构在办理档案接收手续时，可根据高校毕业生姓名和转递编号，在全国高校毕业生毕业去向登记系统查询核验毕业去向登记信息。"),
]


def build_career_general():
    k = Kit("starmap-domain-career-general", "通用求职与就业合规（全专业示例）")
    for sid, title, kind, ver, locator, url, support in CAREER_VERIFIED:
        k.source(sid, title, kind, ver, locator=locator, url=url, support=support, retrieved="2026-12-05")
    S = "src-synthesis"
    k.source(S, SYNTH[1], SYNTH[2], SYNTH[3], locator=SYNTH[4], url=SYNTH[5], note=SYNTH[6], retrieved="2026-12-05")
    LCL, GOV, ARC = "src-lcl-2012", "src-gov-2022-13", "src-archive-2023"
    G, C, X = "career.general", "career.compliance", "career.expression"

    k.node("cg-jd-decompose", "JD 要求拆解与三态映射", G, "mechanism",
           "把岗位 JD 原句拆成可学习、可验证的要求，逐条映射到知识空间并标记 covered/thin/gap/unmapped。",
           [("拆解方法", "保存 JD 原句与日期 → 逐条拆出知识要求（可补课）与非知识要求（经验年限、证书、到岗时间）→ "
                          "每条连接概念节点或实践任务。", "text", [S]),
            ("三态判定", "covered：有证据且显示类型与局限；thin：有知识但证据不足或只有即时表现；"
                          "gap：空间缺可映射知识；unmapped：歧义或非知识要求，待人工核对。", "text", [S]),
            ("边界", "「3 年经验」等非知识要求不得虚构可补课解决；禁止录取概率、胜任评分与无依据百分比。",
             "counterexample", [S]),
            ("核验状态", "本方法为 Skill 协议综合，无单一权威原文；判定规则见 references/career-protocol.md。",
             "text", [S])],
           refs=[S])

    k.node("cg-star", "STAR 结构化表达", X, "concept",
           "用情境（S）、任务（T）、行动（A）、结果（R）四要素组织经历叙述，让面试官能复核你做了什么。",
           [("四要素", "S/T：背景与要解决的问题；A：你本人的具体行动（不是团队笼统动作）；"
                        "R：可核验的结果与数据。", "text", [S]),
            ("常见错误", "只罗列职责（「负责公众号运营」）而没有行动与结果；把团队成果写成个人贡献；"
                          "用形容词代替事实（「效果很好」）。", "counterexample", [S]),
            ("证据边界", "结果未知或无数据时标 evidence_gaps，不编数字；模拟练习不包装成工作成果。",
             "text", [S]),
            ("非技术岗适用", "师范、机械、经管、高职等专业的实习、社团、课程项目同样可用 STAR；"
                              "行动与结果换成教学、工艺改进、活动组织等本专业事实。", "text", [S])],
           refs=[S], aliases=["STAR法则", "结构化面试表达"])

    k.node("cg-evidence-gaps", "经历证据缺口（evidence_gaps）", X, "concept",
           "简历与面试叙述中缺少可核验事实的位置；必须显式标记，而不是用编造补齐。",
           [("定义", "结果数据缺失、个人贡献不明、时间线对不上、只有自述没有产物，都属于证据缺口。",
             "text", [S]),
            ("处理规则", "未知进 evidence_gaps；用户确认的自述仍是自述，不是独立验证；"
                          "补齐靠真实材料（作品、记录、证明），不靠措辞包装。", "text", [S]),
            ("与 JD 映射的关系", "只有自述的经历在 JD 映射中最多记 thin，不得升 covered。", "text", [S])],
           refs=[S])

    k.node("cg-probation-law", "试用期法定上限", C, "concept",
           "试用期时长由劳动合同期限分档决定，全国统一的强制性规定；口头承诺不能突破。",
           [("法条原文（第十九条）", "劳动合同期限三个月以上不满一年的，试用期不得超过一个月；"
                                     "劳动合同期限一年以上不满三年的，试用期不得超过二个月；"
                                     "三年以上固定期限和无固定期限的劳动合同，试用期不得超过六个月。", "text", [LCL]),
            ("次数与包含关系", "同一用人单位与同一劳动者只能约定一次试用期；试用期包含在劳动合同期限内；"
                                "劳动合同仅约定试用期的，试用期不成立，该期限为劳动合同期限。", "text", [LCL]),
            ("不得约定试用期的情形", "以完成一定工作任务为期限的劳动合同或者劳动合同期限不满三个月的，不得约定试用期。",
             "text", [LCL]),
            ("试用期工资（第二十条）", "不得低于本单位相同岗位最低档工资或者劳动合同约定工资的百分之八十，"
                                        "并不得低于用人单位所在地的最低工资标准。", "text", [LCL])],
           refs=[LCL], aliases=["试用期规定", "劳动合同法第十九条"])

    k.node("cg-probation-trap", "辨析「试用期 6 个月但先签 1 年合同」", C, "cause",
           "HR 口头承诺「试用期 6 个月，先签 1 年合同，转正再重签」——该安排违反第十九条分档上限与次数限制。",
           [("案例（虚构演示）", "某公司口头承诺试用期 6 个月，但先签 1 年期劳动合同，声称转正后再重签长期合同。",
             "example", [S]),
            ("法律三段论", "大前提：1 年期合同属「一年以上不满三年」，试用期不得超过二个月（第十九条）。"
                            "小前提：约定 6 个月试用期。结论：超出法定上限，违法。"
                            "「先签短合同再重签」不能规避：试用期包含在合同期限内，且同一单位只能约定一次试用期。",
             "text", [LCL, S]),
            ("救济（第八十三条）", "依据第八十三条：违法约定的试用期由劳动行政部门责令改正；已经履行的，"
                                    "以试用期满月工资为标准，按已经履行的超过法定试用期的期间支付赔偿金。", "text", [LCL]),
            ("边界", "本节点是学习用途的法条辨析，不构成个案法律意见；具体争议咨询当地人社部门或申请劳动仲裁。",
             "text", [S])],
           refs=[LCL, S])

    k.node("cg-report-cert", "就业报到证取消", C, "concept",
           "2023 年起不再发放就业报到证，补办、改派手续取消，不再是招聘录用、落户、档案转递的必需材料。",
           [("政策原文", "从2023年起，不再发放《全国普通高等学校本专科毕业生就业报到证》和《全国毕业研究生就业报到证》，"
                          "取消就业报到证补办、改派手续，不再将就业报到证作为办理高校毕业生招聘录用、落户、"
                          "档案接收转递等手续的必需材料。（国办发〔2022〕13号 第（十）条）", "text", [GOV]),
            ("旧证处理", "之前档案材料中的就业报到证应继续保存，缺失的无需补办。（2023 档案转递通知 第一条）",
             "text", [ARC]),
            ("常见误解纠正", "「毕业必须办报到证」「报到证丢了要补办」在 2023 年起均已不成立；"
                              "替代环节是毕业去向登记制度。", "counterexample", [GOV, ARC])],
           refs=[GOV, ARC], aliases=["报到证", "取消报到证"])

    k.node("cg-archive-transfer", "毕业生档案转递规则", C, "mechanism",
           "档案按毕业去向转递到对应机构，通过机要通信或邮政特快专递转出，严禁个人自带。",
           [("转递去向", "到机关、国有企事业单位就业或定向招生就业的，转递至就业单位或定向单位；"
                          "到非公单位就业的，转递至就业地或户籍地公共就业人才服务机构；"
                          "暂未就业的，转递至户籍地公共就业人才服务机构。（国办发〔2022〕13号 第（十二）条）",
             "text", [GOV]),
            ("转递渠道（硬约束）", "高校填写《高等学校毕业生档案转递单》，明确就业单位名称、转递编号等信息，"
                                    "随档案材料密封后，按规定通过机要通信或邮政特快专递渠道转出档案。严禁个人自带档案。",
             "text", [ARC]),
            ("接收核验", "档案管理服务机构可根据毕业生姓名和转递编号，在全国高校毕业生毕业去向登记系统查询核验；"
                          "缺少关键材料的按告知承诺制处理。", "text", [ARC]),
            ("常见误解纠正", "「档案可以自己拿着去人才市场」是错的；个人自带档案违反转递规定，"
                              "接收机构可拒收，且影响后续政审、职称、落户等手续。", "counterexample", [ARC, S])],
           refs=[GOV, ARC], aliases=["档案转递", "毕业生档案"])

    k.node("cg-local-policy", "地方人才补贴与企业隐性要求", G, "concept",
           "各地当年的人才补贴、落户细则与企业隐性筛选条件；时效性强、地区差异大，本轮未核验。",
           [("信息性质", "唐山（或任何目标城市）当年的生活补贴、租房补贴、落户条件以当地最新官方公告为准；"
                          "企业隐性要求（如院校层次、实习时长偏好）多来自经验总结，不是公开规则。", "text", [S]),
            ("核验状态", "本节点全部内容为 model_synthesis + unverified，不得当作已确认事实；"
                          "使用前检索「唐山市 人力资源和社会保障局 高校毕业生 补贴 公告」等关键词核对当年文件。",
             "text", [S]),
            ("与法定规则的区别", "试用期上限、档案转递是全国统一的强制性规定，可核验；"
                                  "地方补贴是时效性政策，必须查当年原文。两类信息的证据强度不同。", "text", [S])],
           refs=[S])

    k.node("cg-interview-q", "面试问题：请讲一段你推动事情落地的实习经历", X, "question",
           "原始面试问题（虚构演示，非技术岗）：请举一个你在实习中通过沟通协调推动事情落地的例子。",
           [("原始问法", "「请举一个你在实习中通过沟通协调推动事情落地的例子，说说你具体做了什么、结果如何。」",
             "text", [S]),
            ("考察点", "经历真实性、个人贡献边界、结构化表达与结果证据；不是技术知识。", "text", [S]),
            ("追问（虚构演示）", "HR 追问「你觉得试用期应该多久」，考察对劳动就业基本规定的了解。", "text", [S])],
           refs=[S])

    k.node("cg-cause-expr", "候选归因：经历罗列而无 STAR 结构", X, "cause",
           "原答只罗列职责，没有行动与结果，面试官无法判断真实贡献；属表达组织问题。",
           [("候选证据", "用户原答「负责公众号运营、写文章、组织活动」，被追问结果时答不出（见用户原话笔记）。",
             "text", [S]),
            ("对应训练", "用 STAR 重写该段经历，未知结果标 evidence_gaps；属表达缺口，不补新知识。",
             "text", [S]),
            ("状态", "归因候选，尚未经用户确认；不得直接写成结论。", "text", [S])],
           refs=[S])

    k.node("cg-cause-legal", "候选归因：不熟悉试用期法定上限", C, "cause",
           "被问「试用期应该多久」时回答「6 个月很正常」，暴露对第十九条分档上限的知识缺口。",
           [("候选证据", "用户原话：HR 问试用期多久，我说 6 个月很正常（见卡点笔记）。", "text", [S]),
            ("缺口映射", "卡点映射到 cg-probation-law（试用期法定上限）；属知识缺口，需补法条原文与分档条件。",
             "text", [LCL, S]),
            ("状态", "归因候选，尚未经用户确认。", "text", [S])],
           refs=[LCL, S])

    k.node("cg-external", "候选外部因素（与能力无关）", G, "cause",
           "岗位竞争强度、招聘计划变化、面试官偏好等外部因素；本轮无证据，不得推断为失败原因。",
           [("说明", "一次面试失利不能自动归因于能力不足；外部因素候选必须保留，结果归因默认 undetermined。",
             "text", [S]),
            ("状态", "无证据，仅作为候选保留。", "text", [S])],
           refs=[S])

    E = [
        ("e-cg01", "cg-star", "cg-evidence-gaps", "constrained_by", "STAR 的 R（结果）必须用可核验事实；结果未知标 evidence_gaps，不编数字", "表达结构的证据约束", "candidate", [S]),
        ("e-cg02", "cg-jd-decompose", "cg-star", "applies_to", "JD 的「沟通表达」要求拆解后，用 STAR 结构准备经历证据与答法", "跨领域：通用求职 → 结构化表达", "candidate", [S]),
        ("e-cg03", "cg-probation-law", "cg-probation-trap", "prerequisite_for", "第十九条分档上限是判定该约定违法的大前提", "由法条原文直接推出：1 年期合同试用期不得超过二个月", "confirmed", [LCL]),
        ("e-cg04", "cg-probation-law", "cg-interview-q", "prerequisite_for", "回答 HR 的试用期追问需要先掌握法定分档上限", "缺口映射到问题", "confirmed", [LCL, S]),
        ("e-cg05", "cg-cause-legal", "cg-interview-q", "explains", "候选归因：卡点源于不熟悉试用期法定上限", "归因候选，未确认", "candidate", [S]),
        ("e-cg06", "cg-cause-expr", "cg-interview-q", "explains", "候选归因：经历罗列而无 STAR 结构，结果证据缺失", "归因候选，未确认", "candidate", [S]),
        ("e-cg07", "cg-external", "cg-interview-q", "explains", "候选外部因素：岗位竞争与招聘计划变化，与能力无关，本轮无证据", "外部候选必须保留", "candidate", [S]),
        ("e-cg08", "cg-star", "cg-cause-expr", "resolves", "STAR 重写是对应表达缺口的训练方式", "表达问题不补新知识", "candidate", [S]),
        ("e-cg09", "cg-cause-expr", "cg-cause-legal", "contrasts_with", "前者是表达组织问题，后者是知识缺口，补强方式不同", "两类缺口需分开处理", "candidate", [S]),
        ("e-cg10", "cg-report-cert", "cg-archive-transfer", "causes", "取消报到证后，档案转递不再以它为必需材料，改凭转递单与去向登记核验", "跨领域：政策 → 手续；两份原文直接衔接", "confirmed", [GOV, ARC]),
        ("e-cg11", "cg-local-policy", "cg-jd-decompose", "applies_to", "JD 映射时地方补贴与企业隐性要求属未核验信息，标 candidate 并提示查当年官方公告", "证据强度约束映射", "candidate", [S]),
        ("e-cg12", "cg-evidence-gaps", "cg-jd-decompose", "constrained_by", "只有自述的经历在 JD 映射中最多记 thin，不得升 covered", "证据边界约束三态判定", "candidate", [S]),
        ("e-cg13", "cg-star", "cg-interview-q", "prerequisite_for", "答好该题需要用 STAR 组织经历并给出结果证据", "缺口映射到问题", "candidate", [S]),
        ("e-cg14", "cg-local-policy", "cg-probation-law", "contrasts_with", "法定上限全国统一、可核验；地方补贴随地区与年份变化、本轮未核验——两类信息证据强度不同", "跨领域：通用求职 → 就业合规", "candidate", [S]),
    ]
    for eid, a, b, typ, pred, reason, status, refs in E:
        k.edge(eid, a, b, typ, pred, reason, refs=refs, status=status)

    k.exercise("ex-cg-probation-hr", "辨析 HR 口头承诺", "cg-probation-trap", "application",
               "HR 口头承诺「试用期 6 个月，但先签 1 年合同，转正后再重签长期合同」。"
               "请用《劳动合同法》逐条判断该安排是否合法，并给出你当场可以说的回应。",
               "① 1 年期合同属「一年以上不满三年」，试用期不得超过二个月，约定 6 个月违法（第十九条）；"
               "② 试用期包含在劳动合同期限内，「先签短合同再重签」不能规避上限；"
               "③ 同一用人单位与同一劳动者只能约定一次试用期，重签后再约定试用期也违法；"
               "④ 违法约定的试用期已经履行的，可按第八十三条以试用期满月工资为标准，"
               "就超过法定试用期的已履行期间主张赔偿金。当场回应：礼貌指出法定上限并要求书面更正。",
               ["指出 1 年期合同试用期上限为二个月", "说明试用期包含在合同期内且只能约定一次", "给出第八十三条救济或当场回应"],
               ["先查第十九条：合同期限「一年以上不满三年」对应哪一档上限？",
                "「先签 1 年再重签」能绕开上限吗？想想试用期与合同期限的包含关系和次数限制。",
                "违法约定已经履行了怎么办？第八十三条给了什么救济？"],
               kind="relation_rebuild")

    k.exercise("ex-cg-star-rewrite", "用 STAR 重写非技术岗实习经历", "cg-star", "application",
               "简历原句（虚构演示）：「负责学生会公众号运营，写过文章，帮忙组织过活动。」"
               "请用 STAR 重写这段经历，并把无法核验的事实显式标为 evidence_gaps。",
               "S/T：交代学期背景与要解决的问题（如公众号阅读量停滞——若用户未提供则标 gap，不虚构背景）；"
               "A：只写用户本人做过的具体行动（选题、排版、宣传渠道等，以用户提供事实为准）；"
               "R：可核验结果（阅读量、粉丝数等）——没有数据就标 evidence_gaps，不编数字。"
               "重写示例必须附缺口清单：结果数据缺失、个人贡献边界待确认。",
               ["S/T/A/R 四要素齐全", "只使用已提供事实，未知结果标 evidence_gaps", "不编造数据、不把模拟任务包装成工作成果"],
               ["先分清：这句话里哪些是职责罗列，哪些是你本人的具体行动？",
                "结果（R）有可核验的数据吗？没有就该标 evidence_gaps，而不是写「效果很好」。",
                "检查每一句：事实是用户提供的，还是你替他补的？补的必须标出来。"],
               kind="transfer")

    k.exercise("ex-cg-archive-judge", "档案与报到证常识辨析", "cg-archive-transfer", "understanding",
               "同学说：「毕业后我自己把档案拿去就业地人才市场，顺便把报到证补办一下。」"
               "请指出这句话的两处错误，并给出正确流程。",
               "错误①：严禁个人自带档案，应由高校按毕业去向登记信息填写《高等学校毕业生档案转递单》，"
               "密封后通过机要通信或邮政特快专递渠道转出；"
               "错误②：2023 年起不再发放就业报到证，补办、改派手续已取消，它不再是档案转递的必需材料，"
               "档案中旧证继续保存、缺失无需补办。正确流程：毕业去向登记 → 高校填转递单密封转出 → "
               "按就业情况转至对应机构 → 接收机构凭姓名与转递编号在全国登记系统核验。",
               ["指出严禁个人自带档案", "指出报到证已取消且不再补办", "给出正确转递渠道或接收核验方式"],
               ["档案转递的法定渠道是什么？个人能自己拿吗？",
                "2023 年起报到证政策发生了什么变化？",
                "接收机构靠什么核验档案归属？"],
               kind="node_occlusion")

    k.note("note-cg-answer", "我的原答（虚构演示，用户原话）",
           "我说我负责公众号运营、写文章、组织活动，面试官问「具体拿到了什么结果」，我答不上来。",
           ["cg-interview-q", "cg-cause-expr", "cg-evidence-gaps"], scene="interview", origin="user_material")
    k.note("note-cg-stuck", "明确卡点（虚构演示，用户原话）",
           "HR 问「你觉得试用期应该多久」，我说 6 个月很正常，对方笑了笑没接话。",
           ["cg-probation-law", "cg-cause-legal"], scene="interview", origin="user_material")
    k.note("note-cg-user-learning", "用户原话（虚构演示）",
           "我一直以为报到证是毕业必须办的，档案也可以自己拿着走，今天才知道都不对。",
           ["cg-report-cert", "cg-archive-transfer"], scene="learning", origin="user_material")
    k.note("note-cg-open", "尚未解决的问题（虚构演示）",
           "唐山今年的人才补贴和落户细则具体是什么？我还没查最新官方公告，不敢写进简历材料。",
           ["cg-local-policy"], scene="open_question", origin="user_material")

    k.job("job-cg-operations", "运营管理培训生（虚构教学 JD，不对应真实公司）",
          "具备良好的沟通表达与跨部门协调能力；能在结构化面试中清晰描述实习经历；了解劳动用工与高校毕业生就业基本政策。",
          ["cg-star", "cg-evidence-gaps", "cg-jd-decompose", "cg-probation-law", "cg-report-cert", "cg-archive-transfer"])
    k.focus("focus-cg", "为了在非技术岗面试中讲清实习经历并正确回答试用期与档案政策问题，我需要补什么？",
            ["cg-star", "cg-evidence-gaps", "cg-probation-law", "cg-probation-trap", "cg-report-cert",
             "cg-archive-transfer", "cg-interview-q"])

    return k.finish(OUT / "domain-career_general.json")


def enforce_evidence_tiers(w):
    """把「已确认」严格绑定到已核验来源。

    任何 confirmed 边若其 source_refs 中没有 verified_support 来源，就降级为 candidate，
    并把降级理由写进 reason。这样「已确认」在数据层永远意味着「有可核对的原文支持」，
    而不是「模型觉得对」。返回降级清单供报告使用。
    """
    verified = {s["id"] for s in w["sources"] if s["verification"] == "verified_support"}
    demoted = []
    for e in w["edges"]:
        if e["status"] != "confirmed":
            continue
        if any(r in verified for r in e.get("source_refs", [])):
            continue
        e["status"] = "candidate"
        e["reason"] = (e.get("reason", "") + " ｜ 无已核验来源支持，按依据分级降级为候选关系").strip()
        demoted.append(e["id"])
    return demoted


BUILDERS = {
    "math": build_math,
    "ds": build_ds,
    "pl": build_pl,
    "db": build_db,
    "eng": build_eng,
    "interview": build_interview,
    "career_general": build_career_general,
}

if __name__ == "__main__":
    import json
    report = {}
    for name, fn in BUILDERS.items():
        w = fn()
        demoted = enforce_evidence_tiers(w)
        validate_workspace(w)
        atomic_json(OUT / f"domain-{name}.json", w)
        cross = sum(1 for e in w["edges"]
                    if next(n for n in w["nodes"] if n["id"] == e["from"])["domain"]
                    != next(n for n in w["nodes"] if n["id"] == e["to"])["domain"])
        report[name] = {
            "nodes": len(w["nodes"]), "edges": len(w["edges"]),
            "confirmed_edges": sum(1 for e in w["edges"] if e["status"] == "confirmed"),
            "candidate_edges": sum(1 for e in w["edges"] if e["status"] == "candidate"),
            "demoted_to_candidate": demoted,
            "cross_domain_edges": cross,
            "domains": sorted({n["domain"] for n in w["nodes"]}),
            "exercises": len(w["exercises"]), "notes": len(w["notes"]),
            "verified_sources": sum(1 for s in w["sources"] if s["verification"] == "verified_support"),
        }
    print(json.dumps(report, ensure_ascii=False, indent=2))
