"""Prove that every Mutant face is opaque and sourced pixel-for-pixel from its concept."""
from pathlib import Path
import hashlib
import json

from PIL import Image
from minecraft_asset_studio import turntable_preview

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "resource_pack/models/entity/mutant.geo.json"
TEXTURE = ROOT / "resource_pack/textures/entity/mutant.png"
CONCEPT = ROOT / "tools/concept_art/mutant_uv_refinement.png"
IDENTIFIER = "geometry.cursefall.mutant"

data = json.loads(MODEL.read_text(encoding="utf-8-sig"))
geometry = next(item for item in data["minecraft:geometry"] if item["description"]["identifier"] == IDENTIFIER)
texture = Image.open(TEXTURE).convert("RGBA")
concept = Image.open(CONCEPT).convert("RGB")
concept_colors = set(concept.get_flattened_data())
errors = []
faces = 0

for bone in geometry["bones"]:
    for cube_index, cube in enumerate(bone.get("cubes", [])):
        if not isinstance(cube.get("uv"), dict):
            errors.append(f"{bone['name']} cube {cube_index}: does not use isolated face UVs")
            continue
        for face, mapping in cube["uv"].items():
            faces += 1
            u, v = map(int, mapping["uv"])
            width, height = map(lambda value: abs(int(value)), mapping["uv_size"])
            pixels = [texture.getpixel((x, y)) for y in range(v, v + height) for x in range(u, u + width)]
            if any(pixel[3] != 255 for pixel in pixels):
                errors.append(f"{bone['name']} cube {cube_index} {face}: transparent break inside UV face")
            if any(pixel[:3] not in concept_colors for pixel in pixels):
                errors.append(f"{bone['name']} cube {cube_index} {face}: contains non-concept pixels")
            gutters = []
            if u > 0:
                gutters.extend(texture.getpixel((u - 1, y)) for y in range(v, v + height))
            if u + width < texture.width:
                gutters.extend(texture.getpixel((u + width, y)) for y in range(v, v + height))
            if v > 0:
                gutters.extend(texture.getpixel((x, v - 1)) for x in range(u, u + width))
            if v + height < texture.height:
                gutters.extend(texture.getpixel((x, v + height)) for x in range(u, u + width))
            if any(pixel[3] != 255 for pixel in gutters):
                errors.append(f"{bone['name']} cube {cube_index} {face}: missing opaque seam gutter")

opaque = [pixel for pixel in texture.get_flattened_data() if pixel[3] == 255]
palette_checks = {
    "red_corruption": any(r > 145 and r > g * 1.45 and r > b * 1.2 for r, g, b, _ in opaque),
    "void_purple": any(b > 85 and r > 45 and b > g * 1.35 for r, g, b, _ in opaque),
    "mutant_green": any(g > 85 and g > r * 1.25 and g > b * 1.15 for r, g, b, _ in opaque),
    "bone": any(r > 125 and g > 110 and b < 115 for r, g, b, _ in opaque),
    "gold": any(r > 145 and 75 < g < 155 and b < 65 for r, g, b, _ in opaque),
}
if not all(palette_checks.values()):
    errors.append("Missing concept palette family: " + ", ".join(key for key, value in palette_checks.items() if not value))

(ROOT / "build").mkdir(exist_ok=True)
turntable_preview(MODEL, TEXTURE, ROOT / "build/mutant-boss-turntable.png", IDENTIFIER, 4)
report = {
    "concept_sha256": hashlib.sha256(CONCEPT.read_bytes()).hexdigest(),
    "texture_sha256": hashlib.sha256(TEXTURE.read_bytes()).hexdigest(),
    "faces_checked": faces,
    "concept_pixel_only": not any("non-concept pixels" in error for error in errors),
    "opaque_faces_and_gutters": not any("transparent" in error or "gutter" in error for error in errors),
    "palette_checks": palette_checks,
}
(ROOT / "build/mutant-texture-quality.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

if errors:
    raise SystemExit("Mutant texture validation failed:\n" + "\n".join(errors))
print(f"Validated {faces} Mutant faces: concept pixels only, opaque surfaces, and seam gutters.")
