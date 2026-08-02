"""Production gate and visual review for the three-phase final boss."""
from pathlib import Path
import hashlib
import json

from PIL import Image, ImageDraw
from minecraft_asset_studio import turntable_preview

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "resource_pack/models/entity/fallen_beholder.geo.json"
TEXTURES = ROOT / "resource_pack/textures/entity"
RUNTIME = ROOT / "scripts/fallen_beholder.js"
EXPECTED = {
    "phase1": "geometry.cursefall.fallen_beholder_phase1",
    "phase2": "geometry.cursefall.fallen_beholder_phase2",
    "phase3": "geometry.cursefall.fallen_beholder_phase3",
}

data = json.loads(MODEL.read_text(encoding="utf-8-sig"))
geometries = {item["description"]["identifier"]: item for item in data["minecraft:geometry"]}
errors = []
report = {"phases": {}, "runtime": {}}
review_paths = []


def bounds(geometry):
    cubes = [cube for bone in geometry["bones"] for cube in bone.get("cubes", [])]
    minimum = [min(cube["origin"][axis] - cube.get("inflate", 0) for cube in cubes) for axis in range(3)]
    maximum = [max(cube["origin"][axis] + cube["size"][axis] + cube.get("inflate", 0) for cube in cubes) for axis in range(3)]
    return minimum, maximum, [maximum[axis] - minimum[axis] for axis in range(3)]


for phase, identifier in EXPECTED.items():
    geometry = geometries.get(identifier)
    if not geometry:
        errors.append(f"Missing {identifier}")
        continue
    minimum, maximum, size = bounds(geometry)
    texture_path = TEXTURES / f"fallen_beholder_{phase}.png"
    texture = Image.open(texture_path).convert("RGBA")
    visible = [pixel for pixel in texture.get_flattened_data() if pixel[3]]
    bones = {bone["name"] for bone in geometry["bones"]}
    checks = {
        "detailed_texture": len({pixel[:3] for pixel in visible}) >= 24,
        "fully_opaque_faces": all(pixel[3] == 255 for pixel in visible),
        "has_head_body_arms": {"head", "body", "rightArm", "leftArm"}.issubset(bones),
    }
    if phase == "phase1":
        checks["player_height"] = 31.5 <= size[1] <= 36.5
        checks["black_blade"] = "black_blade" in bones
    elif phase == "phase2":
        checks["five_blocks_tall"] = 79 <= size[1] <= 86
        checks["three_blocks_wide"] = 47 <= size[0] <= 52
        checks["power_core"] = any(
            bone["name"] == "body" and len(bone.get("cubes", [])) >= 5 for bone in geometry["bones"]
        )
    else:
        checks["no_legs"] = "rightLeg" not in bones and "leftLeg" not in bones
        checks["emerges_from_ground"] = minimum[1] <= 0
        checks["three_times_taller"] = size[1] >= 200
        checks["twice_as_wide"] = size[0] >= 165
        checks["giant_upper_half"] = size[0] >= 165 and size[1] >= 200
    if not all(checks.values()):
        errors.append(f"{phase}: " + ", ".join(key for key, passed in checks.items() if not passed))
    report["phases"][phase] = {
        "checks": checks,
        "bounds": {"minimum": minimum, "maximum": maximum, "size": [round(value, 2) for value in size]},
        "texture_colors": len({pixel[:3] for pixel in visible}),
        "texture_sha256": hashlib.sha256(texture_path.read_bytes()).hexdigest(),
    }
    review_path = ROOT / f"build/fallen-beholder-{phase}-turntable.png"
    turntable_preview(MODEL, texture_path, review_path, identifier, 4)
    review_paths.append((phase, review_path))

runtime = RUNTIME.read_text(encoding="utf-8")
runtime_checks = {
    "three_phase_death_chain": "transition(dead, P2, 60" in runtime and "transition(dead, P3, 80" in runtime,
    "phase1_three_attacks": all(name in runtime for name in ("phase1Daggers", "phase1Dash", "phase1Jump")),
    "phase2_four_attacks": all(name in runtime for name in ("phase2Dragon", "startCoreBeam", "phase2Slam", "phase2Block")),
    "beam_60_to_90_seconds": "randomInt(1200, 1800)" in runtime,
    "two_mutants_at_half_health": 'healthRatio(boss) <= .5' in runtime and 'for (const side of [-1, 1])' in runtime,
    "phase3_attack_set": all(name in runtime for name in ("phase3ArmSlam", "startEyeLasers", "phase3Planets", "phase3Storm", "summonRandomBoss")),
    "boss_every_two_minutes": "current.nextSummon = now() + 2400" in runtime,
    "planets_deal_100": "hurtPlayers(current.owner, current.impact, 5.2, 100" in runtime,
    "arena_is_65_blocks": "x - 32" in runtime and "x + 32" in runtime and "buildArena(player)" in runtime,
    "phase3_returns_to_arena_center": "nextType === P3 && center ? center" in runtime and "cursefall:center:" in runtime,
    "stunning_thrown_block": 'typeId !== "cursefall:fallen_beholder_block"' in runtime and '"slowness", 70' in runtime,
}
if not all(runtime_checks.values()):
    errors.append("runtime: " + ", ".join(key for key, passed in runtime_checks.items() if not passed))
report["runtime"] = runtime_checks

item = json.loads((ROOT / "items/fallen_beholder_sigil.json").read_text(encoding="utf-8-sig"))
atlas = json.loads((ROOT / "resource_pack/textures/item_texture.json").read_text(encoding="utf-8-sig"))
item_checks = {
    "item_identifier": item["minecraft:item"]["description"]["identifier"] == "cursefall:fallen_beholder_sigil",
    "item_icon": item["minecraft:item"]["components"]["minecraft:icon"]["textures"]["default"] == "fallen_beholder_sigil",
    "atlas_binding": atlas["texture_data"]["fallen_beholder_sigil"]["textures"] == "textures/items/fallen_beholder_sigil",
    "recipe_exists": (ROOT / "recipes/fallen_beholder_sigil.json").is_file(),
}
if not all(item_checks.values()):
    errors.append("sigil: " + ", ".join(key for key, passed in item_checks.items() if not passed))
report["sigil"] = item_checks

sheet = Image.new("RGBA", (1200, 410), (16, 17, 21, 255))
draw = ImageDraw.Draw(sheet)
draw.text((24, 16), "CURSEFALL, THE FALLEN BEHOLDER - THREE-PHASE MODEL REVIEW", fill=(238, 232, 229, 255))
for index, (phase, path) in enumerate(review_paths):
    image = Image.open(path).convert("RGBA")
    image.thumbnail((360, 320), Image.Resampling.NEAREST)
    x = 20 + index * 395 + (360 - image.width) // 2
    y = 50 + (320 - image.height) // 2
    sheet.alpha_composite(image, (x, y))
    draw.text((28 + index * 395, 380), phase.upper(), fill=(224, 65, 74, 255))
sheet.save(ROOT / "build/fallen-beholder-review.png")
(ROOT / "build/fallen-beholder-quality.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

if errors:
    raise SystemExit("Fallen Beholder validation failed:\n" + "\n".join(errors))
print("Validated all Fallen Beholder models, silhouettes, textures, attacks, timings, transitions, and arena sigil.")
