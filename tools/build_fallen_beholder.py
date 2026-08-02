"""Build all Fallen Beholder phases, projectiles, textures, and spawn-item art."""
from __future__ import annotations

from pathlib import Path
import json
import math

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "resource_pack/models/entity"
TEXTURES = ROOT / "resource_pack/textures/entity"
ITEMS = ROOT / "resource_pack/textures/items"
MODEL_PATH = MODELS / "fallen_beholder.geo.json"

PALETTES = {
    "shadow": ((7, 7, 10), (22, 21, 29), (54, 50, 66)),
    "cloth": ((12, 10, 17), (37, 30, 47), (77, 56, 83)),
    "skin": ((35, 31, 38), (78, 68, 77), (132, 113, 119)),
    "steel": ((5, 7, 10), (24, 29, 36), (82, 91, 104)),
    "blade": ((2, 3, 5), (13, 17, 23), (104, 117, 136)),
    "blood": ((43, 3, 8), (118, 13, 24), (242, 45, 53)),
    "void": ((13, 3, 25), (54, 16, 81), (150, 51, 195)),
    "core": ((10, 15, 45), (35, 92, 186), (152, 241, 255)),
    "flesh": ((45, 18, 22), (111, 43, 48), (185, 82, 75)),
    "stone": ((24, 24, 29), (64, 62, 70), (126, 119, 128)),
    "bone": ((48, 45, 43), (139, 132, 119), (224, 213, 188)),
    "eye": ((78, 0, 4), (230, 14, 20), (255, 212, 184)),
}


def cube(origin, size, material, inflate=0, pivot=None, rotation=None):
    data = {"origin": list(origin), "size": list(size), "_mat": material}
    if inflate:
        data["inflate"] = inflate
    if pivot is not None:
        data["pivot"] = list(pivot)
    if rotation is not None:
        data["rotation"] = list(rotation)
    return data


def bone(name, pivot=(0, 0, 0), cubes=None, parent=None):
    data = {"name": name, "pivot": list(pivot)}
    if parent:
        data["parent"] = parent
    if cubes:
        data["cubes"] = cubes
    return data


def phase1():
    return [
        bone("root"),
        bone("body", (0, 12, 0), [
            cube((-4, 12, -2), (8, 12, 4), "cloth"),
            cube((-4.5, 12, -2.5), (9, 5, 5), "steel", .08),
            cube((-1, 15, -3), (2, 7, 1), "blood"),
        ], "root"),
        bone("coat", (0, 12, 2), [
            cube((-4.3, 8, 1.8), (4, 13, 1), "shadow"),
            cube((.3, 8, 1.8), (4, 13, 1), "shadow"),
            cube((-4.5, 11, -2.6), (9, 2, 5.2), "cloth", .04),
        ], "body"),
        bone("head", (0, 24, 0), [
            cube((-4, 24, -4), (8, 8, 8), "skin"),
            cube((-4.2, 24, -4.3), (8.4, 4, 1), "shadow", .05),
            cube((-2.6, 26, -4.9), (2, 1.5, 1), "eye"),
            cube((.6, 26, -4.9), (2, 1.5, 1), "eye"),
            cube((-4.5, 31, -3), (2, 4, 2), "shadow"),
            cube((-1, 31.5, -3), (2, 5, 2), "shadow"),
            cube((2.5, 31, -3), (2, 4, 2), "shadow"),
        ], "body"),
        bone("rightArm", (-5, 22, 0), [
            cube((-8, 12, -2), (4, 12, 4), "steel"),
            cube((-8.4, 19, -2.4), (4.8, 5, 4.8), "cloth", .05),
        ], "body"),
        bone("leftArm", (5, 22, 0), [
            cube((4, 12, -2), (4, 12, 4), "steel"),
            cube((3.6, 19, -2.4), (4.8, 5, 4.8), "cloth", .05),
        ], "body"),
        bone("rightLeg", (-2, 12, 0), [
            cube((-4, 0, -2), (4, 12, 4), "shadow"),
            cube((-4.3, 0, -3), (4.6, 4, 5), "steel"),
        ], "root"),
        bone("leftLeg", (2, 12, 0), [
            cube((0, 0, -2), (4, 12, 4), "shadow"),
            cube((-.3, 0, -3), (4.6, 4, 5), "steel"),
        ], "root"),
        bone("black_blade", (-6, 13, -1), [
            cube((-7, 9, -2), (2, 7, 2), "blood"),
            cube((-8, 10, -13), (4, 3, 12), "blade", .05),
            cube((-7, 10.5, -16), (2, 2, 4), "blade"),
            cube((-8.5, 9.5, -4), (5, 4, 2), "steel"),
            cube((-7.2, 11, -14), (.7, 1, 11), "core"),
        ], "rightArm"),
    ]


def phase2():
    return [
        bone("root"),
        bone("body", (0, 45, 0), [
            cube((-13, 30, -8), (26, 32, 16), "flesh", .2),
            cube((-15, 50, -7), (30, 10, 14), "steel", .15),
            cube((-11, 30, -9), (22, 8, 2), "shadow"),
            cube((-7, 40, -9.5), (14, 14, 2.5), "core", .1),
            cube((-3.5, 43.5, -10.3), (7, 7, 1.2), "eye"),
        ], "root"),
        bone("head", (0, 62, 0), [
            cube((-8, 62, -7), (16, 16, 14), "skin", .12),
            cube((-8.5, 63, -7.8), (17, 8, 1.5), "shadow"),
            cube((-5, 67, -8.8), (3.5, 2, 1), "eye"),
            cube((1.5, 67, -8.8), (3.5, 2, 1), "eye"),
            cube((-7, 77, -5), (3, 6, 3), "shadow"),
            cube((-1.5, 77, -5), (3, 8, 3), "shadow"),
            cube((4, 77, -5), (3, 6, 3), "shadow"),
        ], "body"),
        bone("rightArm", (-15, 56, 0), [
            cube((-24, 27, -8), (12, 30, 16), "flesh", .3),
            cube((-25, 45, -9), (14, 13, 18), "steel", .2),
            cube((-25, 20, -9), (14, 10, 18), "flesh", .35),
            cube((-22, 26, -9.5), (8, 18, 2), "blood"),
        ], "body"),
        bone("leftArm", (15, 56, 0), [
            cube((12, 27, -8), (12, 30, 16), "flesh", .3),
            cube((11, 45, -9), (14, 13, 18), "steel", .2),
            cube((11, 20, -9), (14, 10, 18), "flesh", .35),
            cube((14, 26, -9.5), (8, 18, 2), "blood"),
        ], "body"),
        bone("rightLeg", (-7, 30, 0), [
            cube((-13, 3, -7), (12, 29, 14), "shadow", .18),
            cube((-14, 0, -10), (14, 8, 20), "steel", .2),
        ], "root"),
        bone("leftLeg", (7, 30, 0), [
            cube((1, 3, -7), (12, 29, 14), "shadow", .18),
            cube((0, 0, -10), (14, 8, 20), "steel", .2),
        ], "root"),
        bone("back_spines", (0, 55, 8), [
            cube((-10, 52, 7), (4, 13, 4), "void", 0, (0, 55, 8), (25, 0, -18)),
            cube((-2, 57, 7), (4, 15, 4), "void", 0, (0, 60, 8), (25, 0, 0)),
            cube((6, 52, 7), (4, 13, 4), "void", 0, (0, 55, 8), (25, 0, 18)),
        ], "body"),
    ]


def phase3():
    # Directly authored at final scale.  The silhouette is approximately
    # fourteen blocks tall, but uses tapered plates, ribs and articulated
    # claws instead of scaling a small collection of rectangular cubes.
    return [
        bone("root"),
        bone("body", (0, 82, 0), [
            cube((-22, 8, -14), (44, 16, 28), "shadow", .3),
            cube((-25, 23, -15), (50, 15, 30), "shadow", .3),
            cube((-28, 37, -16), (56, 15, 32), "stone", .4),
            cube((-31, 51, -17), (62, 17, 34), "stone", .45),
            cube((-29, 67, -18), (25, 25, 36), "stone", .45, (-18, 74, 0), (0, 0, -5)),
            cube((4, 67, -18), (25, 25, 36), "stone", .45, (18, 74, 0), (0, 0, 5)),
            cube((-25, 91, -17), (21, 27, 33), "stone", .35, (-15, 96, 0), (0, 0, -7)),
            cube((4, 91, -17), (21, 27, 33), "stone", .35, (15, 96, 0), (0, 0, 7)),
            cube((-18, 116, -13), (36, 18, 26), "shadow", .2),
            cube((-30, 20, -19), (7, 49, 4), "blood"),
            cube((23, 20, -19), (7, 49, 4), "blood"),
            cube((-13, 50, -22), (26, 34, 5), "flesh", .15),
        ], "root"),
        bone("core", (0, 70, -22), [
            cube((-13, 56, -24), (26, 28, 5), "blood", .4),
            cube((-9, 60, -26), (18, 20, 4), "core", .25),
            cube((-4, 65, -28), (8, 10, 3), "eye", .15),
        ], "body"),
        bone("rib_cage", (0, 98, -19), [
            cube((-25, 105, -22), (50, 5, 6), "stone"),
            cube((-27, 95, -22), (54, 5, 6), "stone"),
            cube((-29, 85, -22), (58, 5, 6), "stone"),
            cube((-25, 75, -22), (16, 5, 6), "stone"),
            cube((9, 75, -22), (16, 5, 6), "stone"),
            cube((-4, 78, -23), (8, 34, 7), "steel", .1),
        ], "body"),
        bone("head", (0, 145, 0), [
            cube((-14, 143, -16), (28, 30, 27), "skin", .25),
            cube((-18, 146, -13), (8, 23, 23), "stone", .2, (-12, 152, 0), (0, 0, -8)),
            cube((10, 146, -13), (8, 23, 23), "stone", .2, (12, 152, 0), (0, 0, 8)),
            cube((-12, 171, -13), (24, 13, 23), "stone", .2),
            cube((-16, 151, -19), (32, 13, 5), "shadow"),
            cube((-13, 155, -22), (8, 6, 4), "eye", .15),
            cube((5, 155, -22), (8, 6, 4), "eye", .15),
            cube((-5, 166, -21), (4, 4, 3), "eye"),
            cube((1, 166, -21), (4, 4, 3), "eye"),
            cube((-3, 143, -22), (6, 12, 4), "shadow"),
        ], "body"),
        bone("jaw", (0, 139, -16), [
            cube((-14, 131, -18), (28, 9, 22), "skin"),
            cube((-11, 124, -14), (22, 8, 17), "shadow"),
            cube((-13, 127, -22), (5, 8, 4), "bone"),
            cube((-5, 127, -22), (4, 9, 4), "bone"),
            cube((2, 127, -22), (4, 9, 4), "bone"),
            cube((9, 127, -22), (5, 8, 4), "bone"),
        ], "head"),
        bone("crown", (0, 180, 0), [
            cube((-17, 178, -11), (6, 29, 7), "void", 0, (-14, 180, -7), (0, 0, -18)),
            cube((-7, 179, -12), (6, 38, 7), "void", 0, (-4, 181, -8), (0, 0, -7)),
            cube((1, 179, -12), (6, 38, 7), "void", 0, (4, 181, -8), (0, 0, 7)),
            cube((11, 178, -11), (6, 29, 7), "void", 0, (14, 180, -7), (0, 0, 18)),
        ], "head"),
        bone("rightArm", (-30, 111, 0), [
            cube((-54, 88, -18), (28, 35, 34), "stone", .55, (-29, 109, 0), (0, 0, -10)),
            cube((-65, 60, -16), (25, 35, 30), "shadow", .4, (-46, 88, 0), (0, 0, 12)),
            cube((-71, 42, -15), (23, 27, 28), "stone", .35, (-57, 64, 0), (0, 0, 8)),
            cube((-65, 52, -19), (12, 33, 5), "blood"),
            cube((-60, 111, -20), (32, 16, 39), "steel", .25),
        ], "body"),
        bone("rightClaws", (-69, 45, -2), [
            cube((-82, 24, -20), (27, 25, 36), "stone", .45),
            cube((-89, 17, -19), (8, 31, 8), "bone", 0, (-82, 42, -15), (0, 0, -17)),
            cube((-82, 13, -11), (8, 34, 8), "bone", 0, (-75, 40, -7), (0, 0, -8)),
            cube((-77, 12, -2), (8, 35, 8), "bone"),
            cube((-81, 15, 7), (8, 32, 8), "bone", 0, (-74, 40, 11), (0, 0, 10)),
        ], "rightArm"),
        bone("leftArm", (30, 111, 0), [
            cube((26, 88, -18), (28, 35, 34), "stone", .55, (29, 109, 0), (0, 0, 10)),
            cube((40, 60, -16), (25, 35, 30), "shadow", .4, (46, 88, 0), (0, 0, -12)),
            cube((48, 42, -15), (23, 27, 28), "stone", .35, (57, 64, 0), (0, 0, -8)),
            cube((53, 52, -19), (12, 33, 5), "blood"),
            cube((28, 111, -20), (32, 16, 39), "steel", .25),
        ], "body"),
        bone("leftClaws", (69, 45, -2), [
            cube((55, 24, -20), (27, 25, 36), "stone", .45),
            cube((81, 17, -19), (8, 31, 8), "bone", 0, (82, 42, -15), (0, 0, 17)),
            cube((74, 13, -11), (8, 34, 8), "bone", 0, (75, 40, -7), (0, 0, 8)),
            cube((69, 12, -2), (8, 35, 8), "bone"),
            cube((73, 15, 7), (8, 32, 8), "bone", 0, (74, 40, 11), (0, 0, -10)),
        ], "leftArm"),
        bone("ground_spikes", (0, 0, 0), [
            cube((-44, -4, -19), (9, 46, 9), "void", 0, (-40, 0, -14), (0, 0, -24)),
            cube((35, -4, -19), (9, 46, 9), "void", 0, (40, 0, -14), (0, 0, 24)),
            cube((-27, -5, 8), (9, 39, 9), "void", 0, (-23, 0, 12), (-18, 0, 0)),
            cube((18, -5, 8), (9, 39, 9), "void", 0, (23, 0, 12), (-18, 0, 0)),
            cube((-17, -3, -20), (34, 21, 40), "shadow", .4),
        ], "root"),
    ]


def projectiles():
    dagger = [
        bone("root", cubes=[
            cube((-1, -1, -8), (2, 2, 10), "blade"),
            cube((-2, -2, 1), (4, 4, 2), "steel"),
            cube((-1, -1, 3), (2, 2, 4), "blood"),
        ]),
    ]
    block = [
        bone("root", cubes=[
            cube((-6, -6, -6), (12, 12, 12), "stone", .2),
            cube((-4, -4, -6.5), (3, 3, 1), "core"),
            cube((2, 1, -6.5), (2, 4, 1), "blood"),
        ]),
    ]
    return dagger, block


def paint_face(draw, rect, material, seed, bone_name, face, clean=False):
    x0, y0, x1, y1 = rect
    dark, mid, light = PALETTES[material]
    if clean and material == "core":
        dark, mid, light = (47, 0, 7), (190, 12, 28), (255, 124, 88)
    draw.rectangle(rect, fill=mid + (255,))
    if clean:
        # Broad deliberate panels and veins: detail without salt-and-pepper noise.
        width, height = x1 - x0 + 1, y1 - y0 + 1
        if width >= 7 and height >= 7:
            draw.rectangle((x0 + 2, y0 + 2, x1 - 2, y1 - 2),
                           outline=tuple((a + b) // 2 for a, b in zip(mid, light)) + (255,))
        if width >= 12 and height >= 10:
            offset = 2 + seed % max(2, width - 5)
            draw.line((x0 + offset, y0 + 2, x0 + max(2, offset - 3), y0 + height // 2,
                       x0 + min(width - 2, offset + 2), y1 - 2), fill=dark + (255,), width=1)
    else:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                value = (x * 17 + y * 29 + seed * 13 + x * y * 3) % 47
                if value < 5:
                    draw.point((x, y), fill=dark + (255,))
                elif value > 42:
                    draw.point((x, y), fill=light + (255,))
    draw.line((x0, y0, x1, y0), fill=light + (255,))
    draw.line((x0, y0, x0, y1), fill=tuple(max(0, value - 20) for value in light) + (255,))
    draw.line((x0, y1, x1, y1), fill=dark + (255,))
    draw.line((x1, y0, x1, y1), fill=dark + (255,))
    width, height = x1 - x0 + 1, y1 - y0 + 1
    if material in ("steel", "blade", "stone") and width >= 6 and height >= 6:
        draw.line((x0 + 2, y1 - 2, x0 + width // 2, y0 + 2), fill=light + (255,))
        draw.point((x1 - 2, y0 + 2), fill=(180, 188, 201, 255))
    if material in ("flesh", "skin") and width >= 8 and height >= 8:
        draw.arc((x0 + 2, y0 + 2, x1 - 2, y1 - 2), 195, 345, fill=light + (255,), width=2)
        draw.line((x0 + 2, y0 + height // 2, x1 - 2, y0 + height // 2), fill=dark + (255,))
    if material in ("blood", "void") and width >= 5 and height >= 5:
        draw.line((x0 + 1, y0 + 1, x0 + width // 2, y0 + height // 2, x1 - 1, y1 - 1), fill=light + (255,))
    if material in ("core", "eye") and width >= 4 and height >= 4:
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        draw.rectangle((cx - 1, cy - 1, cx + 1, cy + 1), fill=(235, 252, 255, 255))
        draw.rectangle((x0 + 1, y0 + 1, x1 - 1, y1 - 1), outline=light + (255,))
    if bone_name == "black_blade" and face in ("north", "south") and width >= 6:
        draw.line((x0 + 1, y1 - 2, x1 - 1, y0 + 1), fill=(123, 200, 226, 255))


def pack_texture(name, bones, size=512):
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    cursor_x = cursor_y = 1
    row_height = 0
    seed = 0
    for bone_data in bones:
        for cube_data in bone_data.get("cubes", []):
            sx, sy, sz = [max(1, int(math.ceil(value))) for value in cube_data["size"]]
            dimensions = {
                "north": (sx, sy), "south": (sx, sy),
                "east": (sz, sy), "west": (sz, sy),
                "up": (sx, sz), "down": (sx, sz),
            }
            mappings = {}
            for face, (width, height) in dimensions.items():
                if cursor_x + width + 2 >= size:
                    cursor_x = 1
                    cursor_y += row_height + 3
                    row_height = 0
                if cursor_y + height + 2 >= size:
                    raise RuntimeError(f"{name} texture overflow")
                rect = (cursor_x, cursor_y, cursor_x + width - 1, cursor_y + height - 1)
                paint_face(draw, rect, cube_data["_mat"], seed, bone_data["name"], face,
                           clean=name == "fallen_beholder_phase3")
                mappings[face] = {"uv": [cursor_x, cursor_y], "uv_size": [width, height]}
                cursor_x += width + 3
                row_height = max(row_height, height)
                seed += 1
            cube_data["uv"] = mappings
            cube_data.pop("_mat")
    image.save(TEXTURES / f"{name}.png")


def geometry(identifier, bones, bounds, texture_size=512):
    return {
        "description": {
            "identifier": identifier,
            "texture_width": texture_size,
            "texture_height": texture_size,
            "visible_bounds_width": bounds[0],
            "visible_bounds_height": bounds[1],
            "visible_bounds_offset": bounds[2],
        },
        "bones": bones,
    }


def main():
    MODELS.mkdir(parents=True, exist_ok=True)
    TEXTURES.mkdir(parents=True, exist_ok=True)
    ITEMS.mkdir(parents=True, exist_ok=True)
    p1, p2, p3 = phase1(), phase2(), phase3()
    dagger, thrown_block = projectiles()
    assets = [
        ("fallen_beholder_phase1", p1, 512),
        ("fallen_beholder_phase2", p2, 512),
        ("fallen_beholder_phase3", p3, 1024),
        ("fallen_beholder_dagger", dagger, 512),
        ("fallen_beholder_block", thrown_block, 512),
    ]
    for name, bones, texture_size in assets:
        pack_texture(name, bones, texture_size)
    geometries = [
        geometry("geometry.cursefall.fallen_beholder_phase1", p1, (3.2, 3.2, [0, 1.5, 0])),
        geometry("geometry.cursefall.fallen_beholder_phase2", p2, (7.2, 6.2, [0, 2.6, 0])),
        geometry("geometry.cursefall.fallen_beholder_phase3", p3, (18, 22, [0, 9.5, 0]), 1024),
        geometry("geometry.cursefall.fallen_beholder_dagger", dagger, (2, 2, [0, 0, 0])),
        geometry("geometry.cursefall.fallen_beholder_block", thrown_block, (2, 2, [0, 0, 0])),
    ]
    MODEL_PATH.write_text(json.dumps({"format_version": "1.12.0", "minecraft:geometry": geometries}, indent=2) + "\n", encoding="utf-8")

    icon = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(icon)
    draw.polygon([(16, 1), (27, 7), (30, 17), (24, 28), (16, 31), (8, 28), (2, 17), (5, 7)], fill=(18, 15, 25, 255), outline=(94, 85, 111, 255))
    draw.ellipse((6, 9, 26, 23), fill=(64, 8, 18, 255), outline=(181, 37, 50, 255), width=2)
    draw.ellipse((11, 11, 21, 21), fill=(224, 21, 31, 255), outline=(255, 138, 104, 255))
    draw.rectangle((15, 12, 17, 20), fill=(252, 246, 222, 255))
    draw.polygon([(5, 8), (1, 3), (9, 6)], fill=(23, 24, 31, 255), outline=(104, 112, 126, 255))
    draw.polygon([(27, 8), (31, 3), (23, 6)], fill=(23, 24, 31, 255), outline=(104, 112, 126, 255))
    icon.save(ITEMS / "fallen_beholder_sigil.png")
    print("Built Fallen Beholder phases, projectiles, textures, and sigil icon.")


if __name__ == "__main__":
    main()
