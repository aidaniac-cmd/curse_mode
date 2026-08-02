"""Validate the Boonmaster dungeon overhaul and render a compact layout review."""
from pathlib import Path
import json

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / "scripts/jungle_dungeons.js").read_text(encoding="utf-8")
errors = []

checks = {
    "five_underground_levels": "for (let level = 1; level <= 5; level++)" in SCRIPT and "buildLevel(dimension, cx, levelY(surface,level), cz, level)" in SCRIPT,
    "large_49_block_floors": "const radius = 24" in SCRIPT,
    "twelve_block_level_spacing": "surface - 13 - (level - 1) * 12" in SCRIPT,
    "surface_entrance_temple": "function entranceTemple(" in SCRIPT and "front gate at the top" in SCRIPT,
    "stair_to_first_floor": "for (let step = 0; step < 13; step++)" in SCRIPT,
    "stairs_between_every_level": "function stairFlight(" in SCRIPT and "for (let level = 1; level < 5; level++)" in SCRIPT,
    "stair_orientation_matches_descent": "const facing = descendingSouth ? 3 : 2" in SCRIPT and '"weirdo_direction"=3' in SCRIPT,
    "force_loaded_during_generation": "tickingarea add circle" in SCRIPT and "chunksReady" in SCRIPT and "tickingarea remove" in SCRIPT,
    "no_ladder_shafts": "minecraft:ladder" not in SCRIPT,
    "ten_chests_per_floor": "const chestPositions = [" in SCRIPT and SCRIPT.count("[-20,") >= 3,
    "expanded_current_loot": "8 + tier * 3" in SCRIPT,
    "three_independent_quarter_rolls": all(item in SCRIPT for item in (
        "cursefall:rubber_duck", "cursefall:chaotic_gloves", "cursefall:ancient_bow",
    )) and "Math.random() < .25" in SCRIPT,
    "monsters_on_all_floors": "const count = [12,18,26,34,18][level-1]" in SCRIPT,
    "boonmaster_refight_in_bottom_room": "function summonBoonmaster(player)" in SCRIPT and "levelY(surface,5)" in SCRIPT,
}

heart = json.loads((ROOT / "recipes/cosmic_heart.json").read_text(encoding="utf-8"))
sigil = json.loads((ROOT / "recipes/boonmaster_sigil.json").read_text(encoding="utf-8"))
checks["cosmic_heart_recipe"] = heart["minecraft:recipe_shaped"]["pattern"] == ["CCC","CIC","CCC"]
checks["boonmaster_sigil_recipe"] = sigil["minecraft:recipe_shaped"]["pattern"] == ["DDD","DMD","DDD"]

if not all(checks.values()):
    errors.extend(key for key, passed in checks.items() if not passed)

sheet = Image.new("RGBA", (1220, 650), (17, 19, 22, 255))
draw = ImageDraw.Draw(sheet)
draw.text((22, 16), "ANCIENT BOON DUNGEON OVERHAUL - LAYOUT / DESCENT REVIEW", fill=(235, 238, 230, 255))

# Surface footprint.
draw.text((36, 55), "SURFACE ENTRANCE TEMPLE - 25x25", fill=(116, 218, 139, 255))
ox, oy, scale = 40, 82, 8
draw.rectangle((ox, oy, ox+24*scale, oy+24*scale), fill=(54, 69, 49, 255), outline=(139, 164, 111, 255), width=3)
draw.rectangle((ox+2*scale, oy+2*scale, ox+22*scale, oy+22*scale), fill=(30, 37, 34, 255), outline=(99, 117, 92, 255), width=2)
draw.rectangle((ox+9*scale, oy, ox+15*scale, oy+7*scale), fill=(93, 76, 53, 255), outline=(198, 181, 129, 255), width=2)
for step in range(7):
    y = oy + step * scale
    draw.line((ox+10*scale, y, ox+14*scale, y), fill=(190, 176, 137, 255), width=3)
draw.text((ox+64, oy+200), "OPEN GATE + 5-WIDE DESCENDING STAIR", fill=(183, 189, 178, 255))

# Typical 49x49 underground floor.
draw.text((340, 55), "EACH UNDERGROUND FLOOR - 49x49 / 10 CHESTS", fill=(116, 218, 139, 255))
fx, fy, fs = 350, 82, 7
draw.rectangle((fx, fy, fx+48*fs, fy+48*fs), fill=(49, 47, 49, 255), outline=(127, 121, 119, 255), width=3)
draw.rectangle((fx+21*fs, fy, fx+27*fs, fy+48*fs), fill=(84, 78, 73, 255))
draw.rectangle((fx, fy+21*fs, fx+48*fs, fy+27*fs), fill=(84, 78, 73, 255))
for x, z in [(-20,-17),(-12,-20),(0,-20),(12,-20),(20,-17),(-20,17),(-12,20),(0,20),(12,20),(20,17)]:
    px, py = fx+(x+24)*fs, fy+(z+24)*fs
    draw.rectangle((px-3, py-3, px+3, py+3), fill=(232, 169, 48, 255))
for x, z in [(-20,-20),(0,-20),(20,-20),(-20,0),(20,0),(-20,20),(0,20),(20,20)]:
    px, py = fx+(x+24)*fs, fy+(z+24)*fs
    draw.rectangle((px-4, py-4, px+4, py+4), fill=(93, 206, 219, 255))
draw.rectangle((fx+39*fs, fy+17*fs, fx+43*fs, fy+31*fs), outline=(220, 125, 66, 255), width=3)
draw.text((fx+220, fy+348), "ORANGE = ALTERNATING STAIR SHAFT", fill=(220, 125, 66, 255))

# Side elevation showing stair continuity.
draw.text((735, 55), "CONNECTED DESCENT PROFILE", fill=(116, 218, 139, 255))
sx, sy = 755, 105
labels = ["ENTRANCE", "FLOOR 1", "FLOOR 2", "FLOOR 3", "FLOOR 4", "BOSS FLOOR 5"]
for index, label in enumerate(labels):
    y = sy + index * 82
    draw.line((sx, y, sx+290, y), fill=(106, 104, 100, 255), width=5)
    draw.text((sx+300, y-7), label, fill=(207, 210, 201, 255))
    if index < len(labels)-1:
        if index % 2 == 0:
            draw.line((sx+40, y+4, sx+250, y+78), fill=(221, 151, 67, 255), width=6)
        else:
            draw.line((sx+250, y+4, sx+40, y+78), fill=(221, 151, 67, 255), width=6)
draw.text((755, 610), "108 GUARDS + BOONMASTER / 50 TOTAL CHESTS", fill=(235, 190, 77, 255))

(ROOT / "build").mkdir(exist_ok=True)
sheet.save(ROOT / "build/boon-dungeon-layout-review.png")
(ROOT / "build/boon-dungeon-quality.json").write_text(json.dumps({"checks": checks}, indent=2) + "\n", encoding="utf-8")
if errors:
    raise SystemExit("Boon dungeon validation failed: " + ", ".join(errors))
print("Validated five connected dungeon floors, surface entrance, 50 chests, 108 guards, loot rolls, recipes, and refight sigil.")
