"""设计令牌一致性与离线设计规范页验收。"""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# 显式加入 scripts，避免依赖其他测试模块先执行带来的隐式顺序依赖
sys.path.insert(0, str(ROOT / "scripts"))


def kebab(name):
    return re.sub(r"([a-z0-9])([A-Z])", r"\1-\2", name).lower()


class DesignSystemTests(unittest.TestCase):
    def test_runtime_tokens_match_machine_readable_mirror(self):
        css = (ROOT / "assets" / "viewer.css").read_text(encoding="utf-8")
        tokens = json.loads((ROOT / "assets" / "design-tokens.json").read_text(encoding="utf-8"))
        mapping = {
            "color": ("color", ""),
            "fontSize": ("text", ""),
            "space": ("space", ""),
            "radius": ("radius", ""),
            "motion": ("duration", ""),
            "layout": ("", ""),
        }
        checked = 0
        for group, (prefix, _) in mapping.items():
            for key, expected in tokens[group].items():
                if group == "motion" and key == "easing":
                    variable = "--ease-standard"
                elif group == "color" and key.startswith("domain"):
                    variable = "--color-domain-" + key.removeprefix("domain")
                elif group == "layout":
                    variable = "--topbar-height" if key == "mobileTopbarHeight" else "--" + kebab(key)
                else:
                    variable = f"--{prefix}-{kebab(key)}"
                values = [m.strip() for m in re.findall(re.escape(variable) + r":\s*([^;]+);", css)]
                self.assertIn(expected, values, variable)
                checked += 1
        self.assertGreaterEqual(checked, 45)

    def test_design_doc_matches_runtime_tokens(self):
        """DESIGN-SYSTEM.md 必须记录当前运行时令牌值，防止文档与实现悄悄漂移。"""
        doc = (ROOT / "DESIGN-SYSTEM.md").read_text(encoding="utf-8")
        tokens = json.loads((ROOT / "assets" / "design-tokens.json").read_text(encoding="utf-8"))
        self.assertIn(f"版本：{tokens['version']}", doc, "设计规范文档版本号与令牌文件不一致")
        for key in ("bg", "canvas", "surface", "ink", "accent", "inkSecondary", "border"):
            value = tokens["color"][key]
            self.assertIn(value, doc, f"设计规范文档缺少颜色令牌 {key}={value}")
        for key in ("structure", "concepts", "rich"):
            self.assertIn(str(tokens["semanticZoom"][key]), doc,
                          f"设计规范文档缺少语义缩放阈值 {key}={tokens['semanticZoom'][key]}")

    def test_design_doc_forbids_fake_ai_panels(self):
        """静态 HTML 不得内嵌 AI 对话面板；规范必须写明这条边界。"""
        doc = (ROOT / "DESIGN-SYSTEM.md").read_text(encoding="utf-8")
        self.assertIn("禁止", doc)
        self.assertIn("AI 对话面板", doc)
        self.assertIn("TeleAgent", doc)

    def test_design_page_is_self_contained(self):
        from build_design_system import build
        page = Path(build()[0]).read_text(encoding="utf-8")
        self.assertIn("STARMAP DESIGN SYSTEM", page)
        self.assertIn("颜色令牌", page)
        self.assertIn("组件状态", page)
        self.assertNotRegex(page, r'<(?:script|link|img)[^>]+(?:src|href)=["\']https?://')


if __name__ == "__main__":
    unittest.main()
