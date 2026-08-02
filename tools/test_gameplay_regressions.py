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

    def test_boon_dungeon_has_large_rooms_surface_entrance_and_connected_stairs(self):
        script = (ROOT / "scripts/jungle_dungeons.js").read_text(encoding="utf-8")
        self.assertIn("const radius = 24", script)
        self.assertIn("function entranceTemple(", script)
        self.assertIn("function stairFlight(", script)
        self.assertIn("for (let level = 1; level < 5; level++)", script)
        self.assertIn('"minecraft:mossy_stone_brick_stairs"', script)
        self.assertNotIn('"minecraft:ladder"', script)
        self.assertIn("tickingarea add circle", script)
        self.assertIn("const facing = descendingSouth ? 3 : 2", script)
        self.assertIn('"weirdo_direction"=3', script)
        self.assertIn("const chestPositions = [", script)
        self.assertGreaterEqual(script.count("[-20,"), 3)

    def test_boon_dungeon_chests_roll_every_new_item_at_twenty_five_percent(self):
        script = (ROOT / "scripts/jungle_dungeons.js").read_text(encoding="utf-8")
        for item in ("cursefall:rubber_duck", "cursefall:chaotic_gloves", "cursefall:ancient_bow"):
            self.assertIn(f'"{item}"', script)
        self.assertIn("for (const item of rareDungeonLoot)", script)
        self.assertIn("Math.random() < .25", script)
        self.assertIn("8 + tier * 3", script)

    def test_boon_dungeon_is_heavily_populated_on_every_floor(self):
        script = (ROOT / "scripts/jungle_dungeons.js").read_text(encoding="utf-8")
        self.assertIn("const count = [12,18,26,34,18][level-1]", script)
        self.assertIn("system.runTimeout(() => populate(", script)
        self.assertIn('"cursefall:boon_master"', script)

    def test_dungeon_accessories_and_ancient_bow_have_requested_powers(self):
        rings = (ROOT / "scripts/rings.js").read_text(encoding="utf-8")
        weapons = (ROOT / "scripts/weapons.js").read_text(encoding="utf-8")
        self.assertIn('hasAccessory(event.hurtEntity,"cursefall:rubber_duck") && Math.random() < .05', rings)
        self.assertIn('hasAccessory(attacker,"cursefall:chaotic_gloves")', rings)
        self.assertIn("createExplosion(victim.location,2.6", rings)
        self.assertIn('held(attacker)!=="cursefall:ancient_bow"', weapons)
        self.assertIn("victim.applyDamage(event.damage", weapons)

    def test_cosmic_heart_and_boonmaster_sigil_recipes_are_exact(self):
        heart = json.loads((ROOT / "recipes/cosmic_heart.json").read_text(encoding="utf-8"))
        sigil = json.loads((ROOT / "recipes/boonmaster_sigil.json").read_text(encoding="utf-8"))
        heart_recipe = heart["minecraft:recipe_shaped"]
        sigil_recipe = sigil["minecraft:recipe_shaped"]
        self.assertEqual(heart_recipe["pattern"], ["CCC","CIC","CCC"])
        self.assertEqual(heart_recipe["key"]["C"]["item"], "cursefall:cosmic_crystal")
        self.assertEqual(heart_recipe["key"]["I"]["item"], "cursefall:iron_heart")
        self.assertEqual(sigil_recipe["pattern"], ["DDD","DMD","DDD"])
        self.assertEqual(sigil_recipe["key"]["D"]["item"], "cursefall:doubloon")
        self.assertEqual(sigil_recipe["key"]["M"]["item"], "cursefall:mutant_core")
        rings = (ROOT / "scripts/rings.js").read_text(encoding="utf-8")
        dungeon = (ROOT / "scripts/jungle_dungeons.js").read_text(encoding="utf-8")
        self.assertIn('hasAccessory(player,"cursefall:cosmic_heart")', rings)
        self.assertIn('amplifier:1', rings)
        self.assertIn("function summonBoonmaster(player)", dungeon)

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
        cubes = [cube for bone in phase3["bones"] for cube in bone.get("cubes", [])]
        minimum = [min(cube["origin"][axis] - cube.get("inflate", 0) for cube in cubes) for axis in range(3)]
        maximum = [max(cube["origin"][axis] + cube["size"][axis] + cube.get("inflate", 0) for cube in cubes) for axis in range(3)]
        size = [maximum[axis] - minimum[axis] for axis in range(3)]
        self.assertGreaterEqual(size[1], 200)
        self.assertGreaterEqual(size[0], 165)

    def test_fallen_beholder_sigil_builds_the_arena(self):
        item = json.loads((ROOT / "items/fallen_beholder_sigil.json").read_text(encoding="utf-8"))
        self.assertEqual(item["minecraft:item"]["description"]["identifier"], "cursefall:fallen_beholder_sigil")
        self.assertTrue((ROOT / "recipes/fallen_beholder_sigil.json").is_file())
        runtime = (ROOT / "scripts/fallen_beholder.js").read_text(encoding="utf-8")
        self.assertIn("function buildArena(player)", runtime)
        self.assertIn("minecraft:polished_blackstone_bricks", runtime)
        self.assertIn("dimension.spawnEntity(P1", runtime)
        self.assertIn("nextType === P3 && center ? center", runtime)
        recipe = json.loads((ROOT / "recipes/fallen_beholder_sigil.json").read_text(encoding="utf-8"))
        shaped = recipe["minecraft:recipe_shaped"]
        self.assertEqual(shaped["pattern"], ["NNN", "DMC", "NNN"])
        self.assertEqual(shaped["key"]["N"]["item"], "minecraft:netherite_ingot")
        self.assertEqual(shaped["key"]["D"]["item"], "cursefall:doubloon")
        self.assertEqual(shaped["key"]["M"]["item"], "cursefall:mutant_core")
        self.assertEqual(shaped["key"]["C"]["item"], "cursefall:cosmic_crystal")

    def test_boss_music_was_fully_removed(self):
        self.assertFalse((ROOT / "scripts/boss_music.js").exists())
        definitions = json.loads((ROOT / "resource_pack/sounds/sound_definitions.json").read_text(encoding="utf-8"))
        self.assertFalse(any(name.startswith("cursefall.music.") for name in definitions["sound_definitions"]))
        self.assertFalse(any((ROOT / "resource_pack/sounds/cursefall").glob("music_*")))

    def test_epic_weapons_and_ancient_bow_have_animated_attachables(self):
        model = json.loads((ROOT / "resource_pack/models/entity/held_weapons.geo.json").read_text(encoding="utf-8"))
        ids = {entry["description"]["identifier"]: entry for entry in model["minecraft:geometry"]}
        for name in ("cursed_cannon", "cursefalls_blade", "ancient_bow",
                     "boonmaster_head", "throwing_dagger", "cosmic_crystal"):
            self.assertIn(f"geometry.cursefall.{name}", ids)
            attachable = (ROOT / f"resource_pack/attachables/{name}.attachable.json").read_text(encoding="utf-8")
            self.assertIn('"scripts"', attachable)
        bow_bones = {bone["name"] for bone in ids["geometry.cursefall.ancient_bow"]["bones"]}
        self.assertTrue({"upper_limb", "lower_limb", "upper_string", "lower_string"}.issubset(bow_bones))
        bow_attachable = (ROOT / "resource_pack/attachables/ancient_bow.attachable.json").read_text(encoding="utf-8")
        self.assertIn("q.is_using_item", bow_attachable)

    def test_goodie_bags_are_awarded_once_per_online_player(self):
        runtime = (ROOT / "scripts/rewards.js").read_text(encoding="utf-8")
        self.assertIn("const players = world.getAllPlayers()", runtime)
        self.assertIn("for (const player of players)", runtime)
        for boss in (
            "minecraft:wither", "minecraft:ender_dragon", "cursefall:mutant",
            "cursefall:astraeus", "cursefall:boon_master", "cursefall:fallen_beholder_phase3",
        ):
            self.assertIn(f'"{boss}"', runtime)

    def test_goodie_bags_contain_all_requested_rewards(self):
        runtime = (ROOT / "scripts/rewards.js").read_text(encoding="utf-8")
        for reward in (
            "minecraft:netherite_ingot", "cursefall:wither_cannon", "cursefall:wither_emblem",
            "cursefall:dragon_cannon", "minecraft:diamond", "cursefall:ender_dragon_emblem",
            "cursefall:mutant_core", "cursefall:mutants_blade", "cursefall:mutant_mace",
            "minecraft:enchanted_golden_apple", "cursefall:helions_blade",
            "cursefall:shield_of_the_cosmos", "cursefall:space_gun", "cursefall:cosmic_crystal",
            "cursefall:boonmaster_head", "cursefall:boonmaster_hat", "cursefall:doubloon",
            "cursefall:cursefalls_blade", "cursefall:cursed_cannon",
            "cursefall:throwing_dagger", "cursefall:cursed_apple",
        ):
            self.assertIn(f'"{reward}"', runtime)
        self.assertIn("roll(10, 15)", runtime)
        self.assertIn("roll(10, 12)", runtime)

    def test_final_reward_abilities_match_design_damage_and_timing(self):
        runtime = (ROOT / "scripts/rewards.js").read_text(encoding="utf-8")
        blade = json.loads((ROOT / "items/cursefalls_blade.json").read_text(encoding="utf-8"))
        laser = json.loads((ROOT / "entities/boonmaster_head_laser.json").read_text(encoding="utf-8"))
        dagger = json.loads((ROOT / "entities/cursed_dagger_projectile.json").read_text(encoding="utf-8"))
        self.assertEqual(blade["minecraft:item"]["components"]["minecraft:damage"]["value"], 100)
        self.assertEqual(laser["minecraft:entity"]["components"]["minecraft:projectile"]["on_hit"]["impact_damage"]["damage"], 15)
        self.assertEqual(dagger["minecraft:entity"]["components"]["minecraft:projectile"]["on_hit"]["impact_damage"]["damage"], 50)
        self.assertIn('ready(player, "cursed_cannon", 10)', runtime)
        self.assertIn("attackLine(player, 200)", runtime)
        self.assertIn("entity.applyDamage(100", runtime)
        self.assertIn("36000", runtime)


if __name__ == "__main__":
    unittest.main()
