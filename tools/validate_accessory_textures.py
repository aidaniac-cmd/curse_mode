"""Validate accessory icon bindings and produce a nearest-neighbor review sheet."""
from pathlib import Path
import json

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
ITEMS = ROOT / "resource_pack/textures/items"
NAMES = (
    "iron_heart", "piglin_gloves", "hardened_shell", "hermes_boots",
    "antidote", "quiver", "sturdy_string", "melee_emblem",
    "wither_emblem", "ender_dragon_emblem", "rubber_duck",
    "chaotic_gloves", "cosmic_heart",
)

atlas = json.loads((ROOT / "resource_pack/textures/item_texture.json").read_text(encoding="utf-8-sig"))
texture_data = atlas["texture_data"]
errors = []
report = {}

rows = (len(NAMES) + 3) // 4
sheet = Image.new("RGBA", (800, 48 + rows * 190), (18, 20, 21, 255))
draw = ImageDraw.Draw(sheet)
draw.text((20, 14), "CURSEFALL ACCESSORY TEXTURE REVIEW - NATIVE 32x32 / 6x PREVIEW", fill=(235, 237, 230, 255))

for index, name in enumerate(NAMES):
    path = ITEMS / f"{name}.png"
    image = Image.open(path).convert("RGBA")
    alpha = image.getchannel("A")
    bbox = alpha.getbbox()
    alpha_pixels = list(alpha.get_flattened_data())
    image_pixels = list(image.get_flattened_data())
    opaque = sum(value == 255 for value in alpha_pixels)
    translucent = sum(0 < value < 255 for value in alpha_pixels)
    colors = len({pixel[:3] for pixel in image_pixels if pixel[3]})
    coverage = opaque / (image.width * image.height)
    binding = texture_data.get(name, {}).get("textures")
    item = json.loads((ROOT / f"items/{name}.json").read_text(encoding="utf-8-sig"))
    icon = item["minecraft:item"]["components"]["minecraft:icon"]["textures"]["default"]
    checks = {
        "native_32px": image.size == (32, 32),
        "has_visible_art": bbox is not None,
        "transparent_corners": all(alpha.getpixel(point) == 0 for point in ((0, 0), (31, 0), (0, 31), (31, 31))),
        "clean_binary_alpha": translucent == 0,
        "healthy_coverage": .12 <= coverage <= .72,
        "detailed_palette": colors >= 12,
        "atlas_binding": binding == f"textures/items/{name}",
        "item_binding": icon == name,
    }
    if not all(checks.values()):
        errors.append(f"{name}: " + ", ".join(key for key, passed in checks.items() if not passed))
    report[name] = {
        "checks": checks, "coverage": round(coverage, 4), "colors": colors,
        "bbox": list(bbox) if bbox else None,
    }
    preview = image.resize((192, 192), Image.Resampling.NEAREST)
    x = 10 + (index % 4) * 198
    y = 48 + (index // 4) * 190
    sheet.alpha_composite(preview, (x + 3, y))
    draw.text((x + 4, y + 164), name.replace("_", " ").upper(), fill=(218, 221, 215, 255))
    draw.text((x + 4, y + 178), f"{coverage:.0%} fill / {colors} colors", fill=(139, 202, 158, 255))

(ROOT / "build").mkdir(exist_ok=True)
sheet.save(ROOT / "build/accessory-texture-review.png")
(ROOT / "build/accessory-texture-quality.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

if errors:
    raise SystemExit("Accessory texture validation failed:\n" + "\n".join(errors))
print(f"Validated {len(NAMES)} accessory textures, item bindings, alpha masks, coverage, and palettes.")
