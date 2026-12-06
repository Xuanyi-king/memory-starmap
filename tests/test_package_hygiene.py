"""打包卫生：禁止把大量结构相同、仅编号递增的合成实体打进技能包。

背景：首次提交 TeleAgent 审核被拒，原因正是随包分发了 500 节点压力夹具
（`压力实体 0` … `压力实体 499`）及其渲染产物，属于「超长无意义重复文本」。
本测试把该结论固化为不变量，防止回归。

压力夹具本身是合法的开发工具，但**只能现场生成，不随包分发**：
`tests/browser_perf.py` 在缺失时会调用 `fixtures/build_stress.py` 生成。
"""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# 必须现场生成、不得随包分发的合成产物
GENERATED_ONLY = [
    "fixtures/stress-500.json",
    "fixtures/stress-100.json",
    "demo/evidence/100_150",
    "demo/evidence/500_800",
]

# 标题去编号后重复达到该次数即判定为合成填充
TITLE_REPEAT_LIMIT = 50

SKIP_DIRS = {"__pycache__", ".starmap-history"}
SKIP_SUFFIX = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4", ".zip", ".pyc"}


def iter_files():
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT).as_posix()
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.suffix.lower() in SKIP_SUFFIX:
            continue
        yield p, rel


def collect_titles(obj, out):
    """递归收集所有 title / name 字段的字符串值。"""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("title", "name") and isinstance(v, str):
                out.append(v)
            else:
                collect_titles(v, out)
    elif isinstance(obj, list):
        for item in obj:
            collect_titles(item, out)


class PackageHygieneTests(unittest.TestCase):
    def test_synthetic_fixtures_are_not_shipped(self):
        present = [g for g in GENERATED_ONLY if (ROOT / g).exists()]
        self.assertEqual(
            present,
            [],
            f"以下合成压测产物不得随包分发（应由 build_stress.py 现场生成）：{present}",
        )

    def test_no_bulk_numbered_repeated_titles(self):
        offenders = []
        for path, rel in iter_files():
            if path.suffix.lower() != ".json":
                continue
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                continue
            titles = []
            collect_titles(data, titles)
            if len(titles) < TITLE_REPEAT_LIMIT:
                continue
            counts = {}
            for t in titles:
                key = re.sub(r"\d+", "#", t.strip())
                counts[key] = counts.get(key, 0) + 1
            worst_key, worst = max(counts.items(), key=lambda kv: kv[1])
            if worst >= TITLE_REPEAT_LIMIT:
                offenders.append((rel, worst_key, worst))
        self.assertEqual(
            offenders,
            [],
            "发现大量仅编号递增的重复标题，疑似合成填充内容："
            + "; ".join(f"{r}（{k!r} ×{n}）" for r, k, n in offenders),
        )

    def test_generator_still_present_so_perf_test_is_reproducible(self):
        self.assertTrue(
            (ROOT / "fixtures" / "build_stress.py").exists(),
            "压力夹具生成器缺失，browser_perf.py 将无法现场生成夹具",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
