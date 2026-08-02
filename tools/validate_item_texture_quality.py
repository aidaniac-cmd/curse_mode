"""Validate every custom item icon, binding, alpha mask, and pixel continuity."""
from pathlib import Path
import json

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
ITEMS = ROOT / "resource_pack/textures/items"
ATLAS = json.loads((ROOT / "resource_pack/textures/item_texture.json").read_text(encoding="utf-8-sig"))
TEXTURES = ATLAS["texture_data"]
errors = []
report = {}
review_items = []
WEAPONS = {
    "wither_cannon", "dragon_cannon", "mutant_mace", "mutants_blade",
    "helions_blade", "space_gun", "shield_of_the_cosmos", "boonmaster_head",
    "cursefalls_blade", "cursed_cannon", "throwing_dagger",
    "ancient_bow",
}
DETAILED = {
    "rubber_duck", "chaotic_gloves", "ancient_bow", "cosmic_heart",
    "boonmaster_sigil", "mutant_mace", "mutants_blade", "helions_blade",
    "shield_of_the_cosmos", "space_gun", "dragon_cannon", "cosmic_crystal",
    "wither_cannon", "cursed_cannon", "cursefalls_blade",
}

for item_path in sorted((ROOT / "items").glob("*.json")):
    data = json.loads(item_path.read_text(encoding="utf-8-sig"))
    item = data.get("minecraft:item", {})
    identifier = item.get("description", {}).get("identifier", "")
    component = item.get("components", {}).get("minecraft:icon", {})
    icon = component.get("textures", {}).get("default") if isinstance(component, dict) else None
    if not icon:
        errors.append(f"{item_path.name}: missing minecraft:icon binding")
        continue
    binding = TEXTURES.get(icon, {}).get("textures")
    expected = f"textures/items/{icon}"
    texture = ITEMS / f"{icon}.png"
    checks = {
        "atlas_binding": binding == expected,
        "texture_exists": texture.exists(),
    }
    details = {}
    if texture.exists():
        image = Image.open(texture).convert("RGBA")
        review_items.append((icon, image.copy()))
        channel = image.getchannel("A")
        alpha = list(channel.get_flattened_data() if hasattr(channel, "get_flattened_data") else channel.getdata())
        pixels = list(image.get_flattened_data() if hasattr(image, "get_flattened_data") else image.getdata())
        opaque = sum(value == 255 for value in alpha)
        translucent = sum(0 < value < 255 for value in alpha)
        coverage = opaque / max(1, image.width * image.height)
        colors = len({pixel[:3] for pixel in pixels if pixel[3]})
        pure_black = sum(1 for pixel in pixels if pixel[3] and max(pixel[:3]) <= 2)
        pinholes = 0
        access = image.load()
        for y in range(1, image.height - 1):
            for x in range(1, image.width - 1):
                if access[x, y][3]:
                    continue
                if all(access[nx, ny][3] for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))):
                    pinholes += 1
        checks.update({
            "native_32px": image.size == (32, 32),
            "visible_pixels": opaque >= 18,
            "transparent_corners": all(image.getpixel(point)[3] == 0 for point in ((0, 0), (31, 0), (0, 31), (31, 31))),
            "binary_alpha": translucent == 0,
            "no_black_background": pure_black == 0 and coverage < .92,
            "no_isolated_missing_pixels": pinholes == 0,
            "readable_palette": colors >= 4,
        })
        if icon in WEAPONS:
            bbox = image.getchannel("A").getbbox()
            checks["weapon_complete_silhouette"] = (
                bbox is not None
                and max(bbox[2] - bbox[0], bbox[3] - bbox[1]) >= 22
                and min(bbox[2] - bbox[0], bbox[3] - bbox[1]) >= 7
                and .075 <= coverage <= .78
                and colors >= 6
            )
        if icon in DETAILED:
            counts = {}
            for pixel in pixels:
                if pixel[3]:
                    counts[pixel[:3]] = counts.get(pixel[:3], 0) + 1
            dominant = max(counts.values(), default=0) / max(1, opaque)
            checks["material_detail_not_flat_paint"] = colors >= 18 and dominant < .48
        details = {
            "coverage": round(coverage, 4), "colors": colors,
            "opaque_pixels": opaque, "translucent_pixels": translucent,
            "pure_black_pixels": pure_black, "pinholes": pinholes,
        }
    if not all(checks.values()):
        errors.append(f"{identifier or item_path.name}: " + ", ".join(key for key, passed in checks.items() if not passed))
    report[identifier or item_path.stem] = {"checks": checks, **details}

(ROOT / "build").mkdir(exist_ok=True)
(ROOT / "build/item-texture-quality.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
columns = 8
rows = (len(review_items) + columns - 1) // columns
sheet = Image.new("RGBA", (columns * 120, 34 + rows * 112), (18, 20, 21, 255))
draw = ImageDraw.Draw(sheet)
draw.text((14, 11), "ALL CUSTOM ITEM ICONS - TRANSPARENT 32x32 PIXEL / BINDING REVIEW", fill=(235, 237, 230, 255))
for index, (name, image) in enumerate(review_items):
    x = (index % columns) * 120
    y = 34 + (index // columns) * 112
    preview = image.resize((88, 88), Image.Resampling.NEAREST)
    sheet.alpha_composite(preview, (x + 16, y))
    draw.text((x + 3, y + 90), name[:18].upper(), fill=(201, 205, 198, 255))
sheet.save(ROOT / "build/all-item-texture-review.png")
if errors:
    raise SystemExit("Item texture validation failed:\n" + "\n".join(errors))
print(f"Validated {len(report)} custom item textures: transparent backgrounds, complete pixels, palettes, and bindings.")
