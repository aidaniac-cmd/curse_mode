import importlib.util
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "tools/boss_attack_studio.py"


def load_studio():
    spec = importlib.util.spec_from_file_location("boss_attack_studio", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class BossAttackStudioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.studio = load_studio()

    def test_pattern_library_is_large_and_diverse(self):
        patterns = self.studio.PATTERNS
        self.assertGreaterEqual(len(patterns), 24)
        self.assertGreaterEqual(len({pattern["boss"] for pattern in patterns}), 8)
        self.assertGreaterEqual(len({step["op"] for pattern in patterns for step in pattern["steps"]}), 10)

    def test_patterns_validate(self):
        self.studio.validate()

    def test_hulkguard_bulwark_is_close_range_only(self):
        pattern = next(pattern for pattern in self.studio.PATTERNS if pattern["id"] == "pillager_hulkguard_bulwark")
        self.assertLessEqual(pattern.get("max_distance", 999), 1.75)
        self.assertEqual(pattern["animation"], "earthbreaker_slam")

    def test_generated_outputs_exist_and_parse(self):
        self.studio.main([])
        script = self.studio.SCRIPT_OUT.read_text(encoding="utf-8")
        animations = json.loads(self.studio.ANIM_OUT.read_text(encoding="utf-8"))
        report = json.loads(self.studio.REPORT_OUT.read_text(encoding="utf-8"))
        self.assertIn("installBossAttackStudio", script)
        self.assertEqual(report["pattern_count"], len(self.studio.PATTERNS))
        self.assertEqual(report["animation_count"], len(animations["animations"]))
        self.assertTrue(self.studio.TIMELINE_OUT.exists())


if __name__ == "__main__":
    unittest.main()
