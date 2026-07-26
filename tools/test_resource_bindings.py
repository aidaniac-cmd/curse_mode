import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "tools/validate_resource_bindings.py"


def load_validator():
    spec = importlib.util.spec_from_file_location("validate_resource_bindings", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ResourceBindingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.validator = load_validator()

    def test_custom_references_exist(self):
        self.validator.main()

    def test_boon_master_uses_distinct_model_and_texture(self):
        entity = self.validator.load_json(ROOT / "resource_pack/entity/boon_master.entity.json")
        description = entity["minecraft:client_entity"]["description"]
        self.assertEqual(description["geometry"]["default"], "geometry.cursefall.boon_master")
        self.assertEqual(description["textures"]["default"], "textures/entity/boon_master")


if __name__ == "__main__":
    unittest.main()
