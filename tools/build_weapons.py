"""Build clear custom weapon attachable models and transparent texture atlases."""
from __future__ import annotations

import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw

from minecraft_asset_studio import (
    AtlasPacker,
    Material,
    box_net_size,
    paint_box_net,
    isometric_preview,
    turntable_preview,
    box_face_rects,
)

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "resource_pack/models/entity/held_weapons.geo.json"
TEX = ROOT / "resource_pack/textures/models/weapons"
ATTACHABLES = ROOT / "resource_pack/attachables"
ANIMATIONS = ROOT / "resource_pack/animations/held_weapons.animation.json"
BUILD = ROOT / "build/weapon_review"
TEX.mkdir(parents=True, exist_ok=True)
BUILD.mkdir(parents=True, exist_ok=True)

ATLAS = 128
WEAPONS = ("wither_cannon", "dragon_cannon", "mutant_mace", "mutants_blade", "helions_blade",
           "space_gun", "shield_of_the_cosmos", "cursed_cannon", "cursefalls_blade", "ancient_bow",
           "boonmaster_head", "throwing_dagger", "cosmic_crystal")

PALETTES = {
    "wither": Material((22, 23, 24, 255), (88, 91, 90, 255), (5, 6, 7, 255), (204, 199, 173, 255), "armor", 17),
    "bone": Material((158, 151, 127, 255), (226, 219, 188, 255), (86, 81, 70, 255), (245, 241, 210, 255), "bone", 17),
    "dragon": Material((46, 18, 82, 255), (133, 62, 203, 255), (13, 5, 30, 255), (235, 163, 255, 255), "metal", 17),
    "mutant": Material((91, 44, 105, 255), (179, 150, 122, 255), (28, 12, 34, 255), (241, 217, 170, 255), "stone", 17),
    "redmetal": Material((84, 18, 24, 255), (207, 51, 40, 255), (15, 7, 9, 255), (255, 118, 77, 255), "metal", 17),
    "solar": Material((213, 129, 20, 255), (255, 237, 158, 255), (84, 43, 8, 255), (255, 255, 235, 255), "metal", 17),
    "space": Material((18, 50, 104, 255), (103, 234, 255, 255), (4, 12, 37, 255), (231, 175, 54, 255), "metal", 17),
    "cosmos": Material((13, 47, 135, 255), (141, 232, 255, 255), (3, 12, 52, 255), (229, 170, 48, 255), "metal", 17),
    "wood": Material((92, 58, 30, 255), (157, 105, 50, 255), (45, 28, 18, 255), (210, 158, 84, 255), "wood", 17),
    "iron": Material((111, 116, 113, 255), (198, 203, 196, 255), (55, 60, 59, 255), (235, 232, 211, 255), "armor", 17),
    "curse": Material((38, 5, 50, 255), (180, 23, 101, 255), (9, 3, 17, 255), (255, 79, 139, 255), "metal", 29),
    "obsidian": Material((15, 17, 27, 255), (79, 86, 112, 255), (4, 5, 10, 255), (244, 48, 48, 255), "armor", 31),
    "ancient": Material((79, 45, 18, 255), (205, 155, 61, 255), (31, 18, 8, 255), (246, 221, 131, 255), "wood", 23),
    "string": Material((126, 119, 105, 255), (239, 231, 203, 255), (67, 61, 54, 255), (255, 248, 224, 255), "bone", 11),
}


def cube(origin, size, material, inflate=0, pivot=None, rotation=None):
    out = {"origin": list(origin), "size": list(size), "_mat": material}
    if inflate:
        out["inflate"] = inflate
    if pivot is not None:
        out["pivot"] = list(pivot)
    if rotation is not None:
        out["rotation"] = list(rotation)
    return out


def geometry(identifier, cubes, bounds=(4, 5), rotation=(125, 0, 0)):
    return {
        "description": {
            "identifier": f"geometry.cursefall.{identifier}",
            "texture_width": ATLAS,
            "texture_height": ATLAS,
            "visible_bounds_width": bounds[0],
            "visible_bounds_height": bounds[1],
        },
        "bones": [{
            "name": "weapon",
            "pivot": [0, 19, -6],
            "rotation": list(rotation),
            "binding": "q.item_slot_to_bone_name(context.item_slot)",
            "cubes": cubes,
        }],
    }


def weapon_specs():
    specs = {
        "wither_cannon": geometry("wither_cannon", [
            cube([-3.5, 13, -14], [7, 7, 18], "wither"),
            cube([-4.5, 14, -17], [9, 5, 4], "bone"),
            cube([-2.5, 15, -19], [5, 3, 3], "bone"),
            cube([-5, 15, -9], [10, 3, 4], "iron"),
            cube([-4, 10, -2], [2, 5, 5], "wither"),
            cube([-1, 9, -1], [2, 6, 5], "wood"),
            cube([2, 10, -2], [2, 5, 5], "wither"),
            cube([-2, 6, -3], [4, 8, 4], "wood"),
        ], (4, 4)),
        "dragon_cannon": geometry("dragon_cannon", [
            cube([-4, 12, -14], [8, 8, 18], "dragon"),
            cube([-6, 13, -17], [12, 6, 4], "dragon"),
            cube([-3, 14, -20], [6, 4, 4], "iron"),
            cube([-5, 15, -7], [10, 3, 5], "iron"),
            cube([-6, 20, -11], [3, 5, 3], "bone", 0, [-4, 21, -10], [0, 0, -25]),
            cube([3, 20, -11], [3, 5, 3], "bone", 0, [4, 21, -10], [0, 0, 25]),
            cube([-2, 6, -2], [4, 8, 4], "wood"),
            cube([-4, 9, 0], [2, 4, 2], "dragon"),
            cube([2, 9, 0], [2, 4, 2], "dragon"),
        ], (4, 4)),
        "mutant_mace": geometry("mutant_mace", [
            cube([-1, 5, -7], [2, 19, 2], "wood"),
            cube([-2, 4, -8], [4, 3, 4], "iron"),
            cube([-5, 22, -11], [10, 9, 10], "mutant"),
            cube([-2, 31, -8], [4, 4, 4], "iron"),
            cube([-2, 18, -13], [4, 4, 4], "iron"),
            cube([-2, 24, 1], [4, 4, 4], "iron"),
            cube([-8, 24, -8], [4, 4, 4], "iron"),
            cube([4, 24, -8], [4, 4, 4], "iron"),
        ], (4, 5)),
        "mutants_blade": geometry("mutants_blade", [
            cube([-1, 4, -7], [2, 9, 2], "wood"),
            cube([-6, 12, -9], [12, 2, 5], "iron"),
            cube([-2.5, 14, -8.5], [5, 22, 5], "redmetal"),
            cube([-4.5, 19, -8.5], [3, 4, 3], "redmetal"),
            cube([1.5, 24, -8.5], [3, 4, 3], "redmetal"),
            cube([-4.5, 29, -8.5], [3, 4, 3], "redmetal"),
            cube([-1, 36, -7], [2, 5, 2], "iron"),
        ], (4, 6)),
        "helions_blade": geometry("helions_blade", [
            cube([-1, 3, -7], [2, 10, 2], "wood"),
            cube([-7, 12, -9], [14, 2, 5], "solar"),
            cube([-2, 14, -8], [4, 25, 4], "solar"),
            cube([-1, 39, -7], [2, 6, 2], "solar"),
            cube([-5, 15, -7], [3, 6, 2], "solar", 0, [-3, 16, -7], [0, 0, -18]),
            cube([2, 15, -7], [3, 6, 2], "solar", 0, [3, 16, -7], [0, 0, 18]),
        ], (4, 6)),
        "space_gun": geometry("space_gun", [
            cube([-3, 13, -14], [6, 6, 18], "space"),
            cube([-4, 14, -17], [8, 4, 4], "space"),
            cube([-2, 15, -20], [4, 2, 4], "iron"),
            cube([-5, 15, -4], [10, 3, 4], "iron"),
            cube([-4, 12, -9], [2, 2, 10], "cosmos"),
            cube([2, 12, -9], [2, 2, 10], "cosmos"),
            cube([-2, 6, -2], [4, 8, 4], "wood"),
        ], (4, 4)),
        "shield_of_the_cosmos": geometry("shield_of_the_cosmos", [
            cube([-9, 8, -8], [18, 24, 2], "cosmos"),
            cube([-12, 13, -8.2], [24, 14, 2], "cosmos"),
            cube([-7, 6, -8.4], [14, 28, 2], "cosmos"),
            cube([-2, 18, -10], [4, 5, 4], "wood"),
            cube([-2, 31, -8.4], [4, 4, 3], "iron"),
            cube([-2, 5, -8.4], [4, 4, 3], "iron"),
            cube([10, 18, -8.4], [4, 4, 3], "iron"),
            cube([-14, 18, -8.4], [4, 4, 3], "iron"),
        ], (5, 5), (90, 0, 0)),
        "cursed_cannon": geometry("cursed_cannon", [
            cube([-5, 12, -18], [10, 9, 25], "obsidian", .15),
            cube([-7, 13, -23], [14, 7, 6], "curse", .1),
            cube([-4, 14, -28], [8, 5, 6], "obsidian"),
            cube([-6, 14, -12], [12, 5, 5], "curse"),
            cube([-7, 18, -6], [14, 5, 8], "obsidian"),
            cube([-5, 22, -15], [3, 5, 3], "curse", 0, [-4, 22, -14], [0, 0, -24]),
            cube([2, 22, -15], [3, 5, 3], "curse", 0, [4, 22, -14], [0, 0, 24]),
            cube([-3, 6, -2], [6, 9, 5], "obsidian"),
            cube([-1, 15, -24], [2, 3, 29], "redmetal"),
            cube([-6, 15, -18], [2, 3, 3], "blood" if "blood" in PALETTES else "redmetal"),
        ], (5, 5)),
        "cursefalls_blade": geometry("cursefalls_blade", [
            cube([-2, 2, -8], [4, 11, 4], "wood"),
            cube([-9, 12, -10], [18, 3, 7], "obsidian"),
            cube([-4, 15, -9], [8, 35, 6], "obsidian"),
            cube([-3, 49, -8], [6, 10, 4], "obsidian", 0, [0, 49, -6], [0, 0, 0]),
            cube([-2, 17, -10], [4, 34, 2], "redmetal"),
            cube([-8, 18, -8], [5, 8, 4], "curse", 0, [-3, 19, -6], [0, 0, -25]),
            cube([3, 27, -8], [5, 8, 4], "curse", 0, [3, 28, -6], [0, 0, 25]),
            cube([-7, 37, -8], [5, 8, 4], "curse", 0, [-3, 38, -6], [0, 0, -25]),
        ], (5, 7)),
        "boonmaster_head": geometry("boonmaster_head", [
            # A compact handheld copy of the boss's actual head: square iron
            # skull, brass face plate, one jade optic, ear pistons and top hat.
            cube([-5, 13, -9], [10, 8, 9], "iron", .08),
            cube([-4, 14, -10], [8, 5, 2], "ancient", .04),
            cube([-2, 15, -12], [4, 4, 3], "cosmos", .1),
            cube([-1, 16, -13], [2, 2, 2], "space", .05),
            cube([-6, 15, -6], [2, 4, 4], "ancient"),
            cube([4, 15, -6], [2, 4, 4], "ancient"),
            cube([-6, 21, -9], [12, 2, 10], "obsidian", .04),
            cube([-4, 23, -8], [8, 7, 8], "ancient", .06),
            cube([-4, 24, -9], [8, 2, 9], "obsidian"),
            cube([-3, 30, -7], [6, 2, 6], "iron"),
            cube([-3, 11, -7], [2, 3, 3], "wood"),
            cube([1, 11, -7], [2, 3, 3], "wood"),
        ], (3, 4), (92, 0, 0)),
        "throwing_dagger": geometry("throwing_dagger", [
            cube([-1, 7, -7], [2, 8, 2], "wood"),
            cube([-5, 14, -9], [10, 2, 5], "obsidian"),
            cube([-2, 16, -8], [4, 18, 3], "obsidian"),
            cube([-1, 18, -9], [2, 15, 2], "redmetal"),
            cube([-1, 34, -7], [2, 5, 1], "iron"),
            cube([-4, 18, -7], [3, 5, 2], "curse", 0, [-2, 18, -6], [0, 0, -20]),
        ], (3, 5)),
        "cosmic_crystal": geometry("cosmic_crystal", [
            cube([-4, 8, -8], [8, 20, 8], "cosmos", .1),
            cube([-2, 28, -6], [4, 9, 4], "space"),
            cube([-9, 9, -5], [6, 14, 6], "dragon", 0, [-4, 10, -3], [0, 0, -22]),
            cube([3, 11, -5], [6, 15, 6], "dragon", 0, [4, 12, -3], [0, 0, 23]),
            cube([-7, 4, -4], [5, 11, 5], "space", 0, [-3, 7, -2], [0, 0, -30]),
            cube([2, 5, -4], [5, 10, 5], "space", 0, [3, 7, -2], [0, 0, 28]),
        ], (4, 5)),
    }
    specs["ancient_bow"] = ancient_bow_geometry()
    return specs


def ancient_bow_geometry():
    desc = {
        "identifier": "geometry.cursefall.ancient_bow", "texture_width": ATLAS,
        "texture_height": ATLAS, "visible_bounds_width": 5, "visible_bounds_height": 6,
    }
    return {"description": desc, "bones": [
        {"name": "weapon", "pivot": [0, 19, -6], "rotation": [0, 0, -8],
         "binding": "q.item_slot_to_bone_name(context.item_slot)",
         "cubes": [cube([-2, 14, -8], [4, 10, 4], "ancient")]},
        {"name": "upper_limb", "parent": "weapon", "pivot": [0, 23, -6],
         "cubes": [cube([-2, 22, -7], [4, 18, 3], "ancient", 0, [0, 23, -6], [0, 0, -18]),
                   cube([-3, 37, -7], [5, 4, 3], "iron")]},
        {"name": "lower_limb", "parent": "weapon", "pivot": [0, 15, -6],
         "cubes": [cube([-2, -3, -7], [4, 18, 3], "ancient", 0, [0, 15, -6], [0, 0, 18]),
                   cube([-3, -5, -7], [5, 4, 3], "iron")]},
        {"name": "upper_string", "parent": "weapon", "pivot": [0, 40, -7],
         "cubes": [cube([0, 19, -8], [1, 22, 1], "string")]},
        {"name": "lower_string", "parent": "weapon", "pivot": [0, -3, -7],
         "cubes": [cube([0, -3, -8], [1, 22, 1], "string")]},
    ]}


def annotate(draw: ImageDraw.ImageDraw, rect, name: str, material: str, face: str):
    x0, y0, x1, y1 = rect
    if x1 <= x0 or y1 <= y0:
        return
    mat = PALETTES[material]
    # crisp edges and face-specific readable accents
    draw.line((x0, y0, x1, y0), fill=mat.light)
    draw.line((x0, y0, x0, y1), fill=mat.light)
    draw.line((x0, y1, x1, y1), fill=mat.shadow)
    draw.line((x1, y0, x1, y1), fill=mat.shadow)
    w, h = x1 - x0 + 1, y1 - y0 + 1
    if w >= 4 and h >= 4:
        if material in ("wither", "dragon", "space", "cosmos"):
            draw.point((x0 + w // 2, y0 + h // 2), fill=mat.accent)
        if material in ("iron", "bone", "mutant"):
            draw.line((x0 + 1, y0 + 1, x1 - 1, y1 - 1), fill=mat.light)
        if material == "solar":
            draw.line((x0 + w // 2, y0 + 1, x0 + w // 2, y1 - 1), fill=mat.accent)
        if material == "redmetal":
            draw.line((x0 + 1, y1 - 2, x1 - 1, y0 + 1), fill=mat.accent)
    if face == "north" and w >= 5 and h >= 5:
        if name == "wither_cannon" and material == "bone":
            draw.rectangle((x0 + 1, y0 + 1, x1 - 1, y1 - 1), outline=mat.shadow)
            draw.point((x0 + 2, y0 + 2), fill=(8, 8, 8, 255))
            draw.point((x1 - 2, y0 + 2), fill=(8, 8, 8, 255))
        elif name == "dragon_cannon" and material == "dragon":
            draw.ellipse((x0 + 1, y0 + 1, x1 - 1, y1 - 1), outline=mat.accent)
        elif name == "shield_of_the_cosmos" and material == "cosmos":
            cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
            draw.line((cx, y0 + 1, cx, y1 - 1), fill=mat.accent)
            draw.line((x0 + 1, cy, x1 - 1, cy), fill=mat.accent)
            draw.point((cx, cy), fill=mat.light)


def paint_weapon(name: str, geo: dict) -> None:
    image = Image.new("RGBA", (ATLAS, ATLAS), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    packer = AtlasPacker(ATLAS, ATLAS, 1)
    cache = {}
    for bone in geo["bones"]:
        for index, item in enumerate(bone.get("cubes", [])):
            size = tuple(max(1, math.ceil(value)) for value in item["size"])
            key = (item["_mat"], size, index)
            nw, nh = box_net_size(size)
            x, y = packer.place(nw, nh)
            item["uv"] = [x, y]
            material = PALETTES[item["_mat"]]
            paint_box_net(draw, (x, y), size, material, sum(map(ord, f"{name}:{index}:{item['_mat']}")))
            # Extra face accents after base paint.
            from minecraft_asset_studio import box_face_rects
            for face, rect in box_face_rects((x, y), size).items():
                annotate(draw, rect, name, item["_mat"], face)
            item.pop("_mat")
    image.save(TEX / f"{name}.png", optimize=False)


def build_review(specs: dict[str, dict]) -> None:
    sheet = Image.new("RGBA", (len(WEAPONS) * 160, 450), (18, 20, 21, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((18, 14), "CUSTOM WEAPON MODEL / TRANSPARENT TEXTURE REVIEW", fill=(224, 226, 220, 255))
    for index, name in enumerate(WEAPONS):
        hero = BUILD / f"{name}-hero.png"
        isometric_preview(MODEL, TEX / f"{name}.png", hero, f"geometry.cursefall.{name}", 4, "front-right")
        turntable_preview(MODEL, TEX / f"{name}.png", BUILD / f"{name}-turntable.png", f"geometry.cursefall.{name}", 4)
        image = Image.open(hero).convert("RGBA")
        image.thumbnail((145, 305), Image.Resampling.NEAREST)
        x = index * 160 + (160 - image.width) // 2
        y = 62 + (305 - image.height) // 2
        sheet.alpha_composite(image, (x, y))
        draw.text((index * 160 + 8, 382), name.upper().replace("_", " "), fill=(210, 213, 207, 255))
    sheet.save(ROOT / "build/weapon-model-review.png")


def write_runtime_bindings() -> None:
    ATTACHABLES.mkdir(parents=True, exist_ok=True)
    animations = {
        "animation.cursefall.weapon.idle": {
            "loop": True,
            "bones": {"weapon": {"rotation": [0, 0, "math.sin(q.life_time * 30.0) * 0.8"]}},
        },
        "animation.cursefall.weapon.swing": {
            "animation_length": 0.35,
            "bones": {"weapon": {"rotation": {"0.0": [0, 0, 0], "0.12": [-18, 0, -34],
                                                 "0.24": [12, 0, 18], "0.35": [0, 0, 0]}}},
        },
        "animation.cursefall.weapon.use": {
            "animation_length": 0.3,
            "bones": {"weapon": {"position": {"0.0": [0, 0, 0], "0.08": [0, 1.1, 2.4],
                                                 "0.3": [0, 0, 0]}}},
        },
        "animation.cursefall.ancient_bow.draw": {
            "loop": True,
            "bones": {
                "upper_limb": {"rotation": [0, 0, "-math.min(q.anim_time * 42.0, 15.0)"]},
                "lower_limb": {"rotation": [0, 0, "math.min(q.anim_time * 42.0, 15.0)"]},
                "upper_string": {"rotation": ["math.min(q.anim_time * 48.0, 20.0)", 0, 0]},
                "lower_string": {"rotation": ["-math.min(q.anim_time * 48.0, 20.0)", 0, 0]},
                "weapon": {"rotation": [0, 0, 0]},
            },
        },
    }
    ANIMATIONS.write_text(json.dumps({"format_version": "1.8.0", "animations": animations}, indent=2) + "\n",
                          encoding="utf-8")
    cannons = {"wither_cannon", "dragon_cannon", "space_gun", "cursed_cannon",
               "boonmaster_head", "throwing_dagger"}
    for name in WEAPONS:
        animation_map = {
            "idle": "animation.cursefall.weapon.idle",
            "swing": "animation.cursefall.weapon.swing",
            "use": "animation.cursefall.weapon.use",
        }
        animate = ["idle", {"use": "q.is_using_item"}]
        if name == "ancient_bow":
            animation_map["draw"] = "animation.cursefall.ancient_bow.draw"
            animate = ["idle", {"draw": "q.is_using_item"}]
        elif name not in cannons:
            animate = ["idle"]
        data = {
            "format_version": "1.10.0",
            "minecraft:attachable": {
                "description": {
                    "identifier": f"cursefall:{name}",
                    "materials": {"default": "entity_alphatest"},
                    "textures": {"default": f"textures/models/weapons/{name}"},
                    "geometry": {"default": f"geometry.cursefall.{name}"},
                    "animations": animation_map,
                    "scripts": {"animate": animate},
                    "render_controllers": ["controller.render.default"],
                }
            },
        }
        (ATTACHABLES / f"{name}.attachable.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def validate_outputs() -> dict:
    report = {"weapons": {}, "review_image": "build/weapon-model-review.png"}
    data = json.loads(MODEL.read_text(encoding="utf-8-sig"))
    for name in WEAPONS:
        texture = TEX / f"{name}.png"
        image = Image.open(texture).convert("RGBA")
        alpha_channel = image.getchannel("A")
        alpha = list(alpha_channel.get_flattened_data() if hasattr(alpha_channel, "get_flattened_data") else alpha_channel.getdata())
        pixels = list(image.get_flattened_data() if hasattr(image, "get_flattened_data") else image.getdata())
        alpha_values = sorted(set(alpha))
        opaque = sum(1 for value in alpha if value)
        black = sum(1 for pixel in pixels if pixel[3] and max(pixel[:3]) <= 2)
        if 0 not in alpha_values:
            raise SystemExit(f"{name} texture has no transparent background")
        if black > 0:
            raise SystemExit(f"{name} texture contains pure opaque black pixels")
        uv = validate_weapon_pair(texture, f"geometry.cursefall.{name}")
        geometry_data = next(g for g in data["minecraft:geometry"] if g["description"]["identifier"] == f"geometry.cursefall.{name}")
        cubes = sum(len(bone.get("cubes", [])) for bone in geometry_data["bones"])
        if cubes < 6:
            raise SystemExit(f"{name} has too few cubes for a readable custom weapon")
        report["weapons"][name] = {"cubes": cubes, "opaque_pixels": opaque, "alpha_values": alpha_values, "uv": uv}
    (ROOT / "build/weapon-quality.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def clean_item_icons() -> None:
    items = ROOT / "resource_pack/textures/items"
    for name in WEAPONS:
        path = items / f"{name}.png"
        image = Image.open(path).convert("RGBA")
        pixels = image.load()
        for y in range(image.height):
            for x in range(image.width):
                r, g, b, a = pixels[x, y]
                if a and max(r, g, b) <= 2:
                    pixels[x, y] = (14, 15, 17, a)
        image.save(path, optimize=False)


def validate_weapon_pair(texture: Path, identifier: str) -> dict:
    data = json.loads(MODEL.read_text(encoding="utf-8-sig"))
    image = Image.open(texture).convert("RGBA")
    geometry_data = next(g for g in data["minecraft:geometry"] if g["description"]["identifier"] == identifier)
    occupied = set()
    cubes = 0
    islands = 0
    for bone in geometry_data["bones"]:
        for item in bone.get("cubes", []):
            cubes += 1
            uv = item.get("uv", [0, 0])
            sx, sy, sz = (max(1, math.ceil(value)) for value in item["size"])
            if not isinstance(uv, list):
                raise SystemExit(f"{identifier} uses unexpected weapon UV mapping")
            x, y = map(int, uv)
            width = 2 * (sx + sz)
            height = sy + sz
            if x < 0 or y < 0 or x + width > image.width or y + height > image.height:
                raise SystemExit(f"{identifier} UV island exceeds atlas bounds")
            for rect in box_face_rects((x, y), (sx, sy, sz)).values():
                islands += 1
                x0, y0, x1, y1 = rect
                for yy in range(y0, y1 + 1):
                    for xx in range(x0, x1 + 1):
                        occupied.add((xx, yy))
    if any(image.getpixel(point)[3] == 0 for point in occupied):
        raise SystemExit(f"{identifier} has transparent holes inside weapon UV islands")
    return {"cubes": cubes, "islands": islands, "painted_pixels": len(occupied), "width": image.width, "height": image.height}


def main() -> None:
    specs = weapon_specs()
    geometries = []
    for name in WEAPONS:
        geo = specs[name]
        paint_weapon(name, geo)
        geometries.append(geo)
    MODEL.write_text(json.dumps({"format_version": "1.16.0", "minecraft:geometry": geometries}, indent=2) + "\n", encoding="utf-8")
    write_runtime_bindings()
    clean_item_icons()
    build_review(specs)
    validate_outputs()
    print(f"Built {len(WEAPONS)} animated custom weapon models with transparent texture atlases.")


if __name__ == "__main__":
    main()
