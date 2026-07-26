"""Fail the addon build when a custom cube samples outside its texture atlas."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGETS = {
    "resource_pack/models/entity/mutant.geo.json": {"geometry.cursefall.mutant"},
    "resource_pack/models/entity/boon_master.geo.json": {"geometry.cursefall.boon_master"},
    "resource_pack/models/entity/void_skeleton.geo.json": {"geometry.cursefall.void_skeleton"},
    "resource_pack/models/entity/possessed_armor.geo.json": {"geometry.cursefall.possessed_armor"},
    "resource_pack/models/entity/celestial_boss.geo.json": {"geometry.cursefall.astraeus", "geometry.cursefall.helion", "geometry.cursefall.lunaris"},
    "resource_pack/models/entity/held_weapons.geo.json": {
        "geometry.cursefall.wither_cannon", "geometry.cursefall.dragon_cannon", "geometry.cursefall.mutant_mace",
        "geometry.cursefall.mutants_blade", "geometry.cursefall.helions_blade", "geometry.cursefall.space_gun",
        "geometry.cursefall.shield_of_the_cosmos"
    },
    "resource_pack/models/entity/pillager_xbowman.geo.json": {"geometry.cursefall.pillager_xbowman"},
    "resource_pack/models/entity/pillager_hulkguard.geo.json": {"geometry.cursefall.pillager_hulkguard"},
    "resource_pack/models/entity/pillager_healer.geo.json": {"geometry.cursefall.pillager_healer"},
    "resource_pack/models/entity/pillager_commando.geo.json": {"geometry.cursefall.pillager_commando"},
    "resource_pack/models/entity/pillager_king.geo.json": {"geometry.cursefall.pillager_king"},
    "resource_pack/models/entity/fallen_beholder.geo.json": {
        "geometry.cursefall.fallen_beholder_phase1", "geometry.cursefall.fallen_beholder_phase2",
        "geometry.cursefall.fallen_beholder_phase3", "geometry.cursefall.fallen_beholder_dagger",
        "geometry.cursefall.fallen_beholder_block",
    },
}

errors = []
count = 0
for relative, identifiers in TARGETS.items():
    data = json.loads((ROOT / relative).read_text(encoding="utf-8-sig"))
    for geometry in data["minecraft:geometry"]:
        desc = geometry["description"]
        if desc["identifier"] not in identifiers:
            continue
        width, height = desc["texture_width"], desc["texture_height"]
        for bone in geometry["bones"]:
            for index, cube in enumerate(bone.get("cubes", [])):
                count += 1
                uv = cube.get("uv", [0, 0])
                if isinstance(uv, dict):
                    for face, mapping in uv.items():
                        u, v = mapping["uv"]
                        fw, fh = mapping["uv_size"]
                        if u < 0 or v < 0 or u + abs(fw) > width or v + abs(fh) > height:
                            errors.append(f"{desc['identifier']} {bone['name']} cube {index} {face}: "
                                          f"UV outside {width}x{height}")
                    continue
                x, y, z = cube["size"]
                right = uv[0] + 2 * (x + z)
                bottom = uv[1] + y + z
                if uv[0] < 0 or uv[1] < 0 or right > width or bottom > height:
                    errors.append(f"{desc['identifier']} {bone['name']} cube {index}: "
                                  f"UV ends at {right:g},{bottom:g} outside {width}x{height}")

if errors:
    raise SystemExit("Entity UV validation failed:\n" + "\n".join(errors))
print(f"Validated {count} custom entity cubes against their texture atlases.")
