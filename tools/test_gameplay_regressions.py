import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class GameplayRegressionTests(unittest.TestCase):
    def test_raid_spawns_require_clear_feet_head_and_safe_ground(self):
        script = (ROOT / "scripts/ascended_raids.js").read_text(encoding="utf-8")
        self.assertIn("safeGround(ground)&&clearForRaider(feet)&&clearForRaider(head)", script)
        self.assertIn("raidSpawn(raid.dimension", script)
        self.assertIn("getTopmostBlock", script)

    def test_hulkguard_only_attacks_at_contact_range(self):
        entity = json.loads((ROOT / "entities/pillager_hulkguard.json").read_text(encoding="utf-8"))
        melee = entity["minecraft:entity"]["components"]["minecraft:behavior.melee_attack"]
        self.assertLessEqual(melee["reach_multiplier"], 0.75)
        self.assertGreaterEqual(melee["cooldown_time"], 1.0)
        from boss_attack_studio import PATTERNS

        bulwark = next(pattern for pattern in PATTERNS if pattern["id"] == "pillager_hulkguard_bulwark")
        self.assertLessEqual(bulwark["max_distance"], 1.75)

    def test_sprint_is_not_overwritten_every_accessory_tick(self):
        script = (ROOT / "scripts/rings.js").read_text(encoding="utf-8")
        self.assertIn("previousHermes!==wearingHermes", script)
        self.assertEqual(script.count("movement.setCurrentValue"), 1)

    def test_jungle_detection_uses_script_api_not_invalid_command(self):
        script = (ROOT / "scripts/jungle_dungeons.js").read_text(encoding="utf-8")
        self.assertIn("getBiome(player.location)", script)
        self.assertNotIn("execute if biome", script)

    def test_illager_walk_animation_does_not_override_weapon_arms(self):
        animations = json.loads((ROOT / "resource_pack/animations/pillagers.animation.json").read_text(encoding="utf-8"))
        walk_bones = animations["animations"]["animation.cursefall.pillager.walk"]["bones"]
        self.assertNotIn("rightArm", walk_bones)
        self.assertNotIn("leftArm", walk_bones)
        self.assertIn("q.modified_distance_moved", json.dumps(walk_bones))

    def test_boonmaster_has_unique_three_pattern_combat_identity(self):
        from boss_attack_studio import PATTERNS

        patterns = [pattern for pattern in PATTERNS if pattern["boss"] == "cursefall:boon_master"]
        self.assertEqual({pattern["id"] for pattern in patterns}, {
            "boon_master_tithe_cage",
            "boon_master_emerald_audit",
            "boon_master_balance_due",
        })
        self.assertTrue(any(pattern["phase"] == "enraged" for pattern in patterns))
        self.assertEqual(len({pattern["animation"] for pattern in patterns}), 3)

    def test_new_pillagers_are_amphibious(self):
        for name in (
            "pillager_xbowman", "pillager_hulkguard", "pillager_healer",
            "pillager_commando", "pillager_king",
        ):
            entity = json.loads((ROOT / f"entities/{name}.json").read_text(encoding="utf-8"))
            components = entity["minecraft:entity"]["components"]
            navigation = components["minecraft:navigation.generic"]
            self.assertIn("minecraft:movement.amphibious", components, name)
            self.assertTrue(navigation["can_swim"], name)
            self.assertTrue(navigation["can_breach"], name)
            self.assertTrue(navigation["is_amphibious"], name)
            self.assertFalse(navigation["avoid_water"], name)

    def test_hulkguard_equipment_is_anchored_to_arms(self):
        model = json.loads((ROOT / "resource_pack/models/entity/pillager_hulkguard.geo.json").read_text(encoding="utf-8"))
        geometry = model["minecraft:geometry"][0]
        bones = {bone["name"]: bone for bone in geometry["bones"]}
        self.assertEqual(bones["tower_shield"]["parent"], "leftArm")
        self.assertEqual(bones["heavy_mace"]["parent"], "rightArm")

    def test_boonmaster_split_phase_has_lasers_and_telegraphed_jumps(self):
        runtime = (ROOT / "scripts/boon_master.js").read_text(encoding="utf-8")
        animations = json.loads((ROOT / "resource_pack/animations/boon_master.animation.json").read_text(encoding="utf-8"))
        self.assertIn("healthRatio(boss) <= .5", runtime)
        self.assertIn("telegraphLaser", runtime)
        self.assertIn("jumpWarning", runtime)
        self.assertIn("animation.cursefall.boon_master.detached_head", animations["animations"])
        self.assertIn("animation.cursefall.boon_master.jump_charge", animations["animations"])

    def test_ten_boons_use_persistent_three_choice_progression(self):
        runtime = (ROOT / "scripts/boons.js").read_text(encoding="utf-8")
        self.assertIn("while (pool.length && offer.length < 3)", runtime)
        self.assertIn("active.size >= BOONS.length", runtime)
        self.assertIn("allCursesActive()", runtime)
        self.assertIn('event.deadEntity.typeId !== "cursefall:boon_master"', runtime)
        self.assertEqual(len(re.findall(r"^\s+\[\d+,\s+\"", runtime, re.MULTILINE)), 10)

    def test_fallen_beholder_is_a_complete_three_phase_final_boss(self):
        runtime = (ROOT / "scripts/fallen_beholder.js").read_text(encoding="utf-8")
        self.assertIn("transition(dead, P2, 60", runtime)
        self.assertIn("transition(dead, P3, 80", runtime)
        for attack in (
            "phase1Daggers", "phase1Dash", "phase1Jump", "phase2Dragon",
            "startCoreBeam", "phase2Slam", "phase2Block", "phase3ArmSlam",
            "startEyeLasers", "phase3Planets", "phase3Storm", "summonRandomBoss",
        ):
            self.assertIn(attack, runtime)
        self.assertIn("randomInt(1200, 1800)", runtime)
        self.assertIn("current.nextSummon = now() + 2400", runtime)
        self.assertIn("hurtPlayers(current.owner, current.impact, 5.2, 100", runtime)

    def test_fallen_beholder_phase_shapes_and_stationary_final_form(self):
        model = json.loads((ROOT / "resource_pack/models/entity/fallen_beholder.geo.json").read_text(encoding="utf-8"))
        geometries = {geometry["description"]["identifier"]: geometry for geometry in model["minecraft:geometry"]}
        phase1 = geometries["geometry.cursefall.fallen_beholder_phase1"]
        phase2 = geometries["geometry.cursefall.fallen_beholder_phase2"]
        phase3 = geometries["geometry.cursefall.fallen_beholder_phase3"]
        self.assertIn("black_blade", {bone["name"] for bone in phase1["bones"]})
        self.assertIn("back_spines", {bone["name"] for bone in phase2["bones"]})
        self.assertNotIn("rightLeg", {bone["name"] for bone in phase3["bones"]})
        entity = json.loads((ROOT / "entities/fallen_beholder_phase3.json").read_text(encoding="utf-8"))
        components = entity["minecraft:entity"]["components"]
        self.assertEqual(components["minecraft:movement"]["value"], 0.0)
        self.assertFalse(components["minecraft:pushable"]["is_pushable"])

    def test_fallen_beholder_sigil_builds_the_arena(self):
        item = json.loads((ROOT / "items/fallen_beholder_sigil.json").read_text(encoding="utf-8"))
        self.assertEqual(item["minecraft:item"]["description"]["identifier"], "cursefall:fallen_beholder_sigil")
        self.assertTrue((ROOT / "recipes/fallen_beholder_sigil.json").is_file())
        runtime = (ROOT / "scripts/fallen_beholder.js").read_text(encoding="utf-8")
        self.assertIn("function buildArena(player)", runtime)
        self.assertIn("minecraft:polished_blackstone_bricks", runtime)
        self.assertIn("dimension.spawnEntity(P1", runtime)


if __name__ == "__main__":
    unittest.main()
