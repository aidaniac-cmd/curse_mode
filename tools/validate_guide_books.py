"""Regression checks for Cursefall's four interactive guide books."""
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
IDS = ("accessory_guide", "boss_guide", "curse_boon_guide", "progression_guide")
INGREDIENTS = {
    "accessory_guide": "minecraft:dirt",
    "boss_guide": "minecraft:gravel",
    "curse_boon_guide": "minecraft:sand",
    "progression_guide": "minecraft:rotten_flesh",
}

script = (ROOT / "scripts" / "guide_books.js").read_text(encoding="utf-8")
main = (ROOT / "scripts" / "main.js").read_text(encoding="utf-8")
atlas = json.loads((ROOT / "resource_pack" / "textures" / "item_texture.json").read_text(encoding="utf-8-sig"))["texture_data"]

assert "installGuideBookSystem({ curses: CURSES })" in main
assert "Object.entries(RINGS)" in script and "BOONS" in script
assert "Total: 9,300" in script and "All 100 Curses" in script

for book_id in IDS:
    item = json.loads((ROOT / "items" / f"{book_id}.json").read_text(encoding="utf-8-sig"))
    recipe = json.loads((ROOT / "recipes" / f"{book_id}.json").read_text(encoding="utf-8-sig"))["minecraft:recipe_shapeless"]
    assert item["minecraft:item"]["description"]["identifier"] == f"cursefall:{book_id}"
    assert recipe["ingredients"] == [{"item": INGREDIENTS[book_id]}]
    assert recipe["result"]["item"] == f"cursefall:{book_id}"
    assert book_id in atlas
    texture = Image.open(ROOT / "resource_pack" / "textures" / "items" / f"{book_id}.png")
    assert texture.size == (32, 32) and texture.mode == "RGBA"
    alpha = texture.getchannel("A")
    assert alpha.getextrema() == (0, 255)

generated = (ROOT / "scripts" / "guide_recipes.generated.js").read_text(encoding="utf-8")
for expected in ("cursefall:cosmic_heart", "cursefall:infinity_ring", "cursefall:hardened_shell"):
    assert expected in generated

print("Guide book validation passed: 4 interactive books, recipes, textures, and live data bindings.")
