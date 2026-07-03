"""Build UV-correct Cursefall textures from Mojang's standard humanoid atlases.

The custom mobs use the vanilla skeleton/zombie geometries, so these 64x32 atlases
wrap exactly like their vanilla counterparts. No generated noise or guessed UVs.
"""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "tools" / "texture_bases"
OUT = ROOT / "resource_pack" / "textures" / "entity"


def recolor(source, stops):
    image = Image.open(source).convert("RGBA")
    pixels = image.load()
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, a = pixels[x, y]
            if not a:
                continue
            light = (r * 30 + g * 59 + b * 11) // 100
            index = min(len(stops) - 1, light * len(stops) // 256)
            nr, ng, nb = stops[index]
            pixels[x, y] = (nr, ng, nb, a)
    return image


def void_skeleton():
    image = recolor(BASE / "wither_skeleton.png", [
        (7, 6, 12), (16, 13, 25), (29, 23, 42), (49, 39, 64), (73, 58, 88)
    ])
    draw = ImageDraw.Draw(image)
    glow = (176, 63, 255, 255)
    bright = (224, 155, 255, 255)
    # Face, sternum and limb fissures stay inside the vanilla UV faces.
    draw.rectangle((9, 10, 10, 11), fill=bright)
    draw.rectangle((13, 10, 14, 11), fill=bright)
    for points in [[(22,20),(23,22),(22,24),(24,26)], [(45,20),(46,23),(45,25)], [(3,21),(4,24),(3,27)]]:
        draw.line(points, fill=glow, width=1)
    image.save(OUT / "void_skeleton.png")


def possessed_armor():
    image = recolor(BASE / "zombie.png", [
        (12, 18, 20), (28, 39, 42), (48, 62, 65), (77, 91, 92), (112, 124, 124)
    ])
    draw = ImageDraw.Draw(image)
    edge = (151, 163, 161, 255)
    shadow = (13, 22, 24, 255)
    cyan = (50, 241, 222, 255)
    # Helm visor, breastplate ridge, segmented waist and vambrace highlights.
    draw.rectangle((8, 9, 15, 12), fill=shadow)
    draw.rectangle((9, 10, 10, 11), fill=cyan)
    draw.rectangle((13, 10, 14, 11), fill=cyan)
    draw.line((20, 20, 27, 20), fill=edge)
    draw.line((23, 20, 23, 30), fill=edge)
    draw.line((20, 27, 27, 27), fill=shadow)
    draw.line((44, 20, 44, 30), fill=edge)
    draw.line((4, 20, 4, 30), fill=edge)
    draw.line([(25,22),(24,24),(26,26),(25,28)], fill=cyan, width=1)
    image.save(OUT / "possessed_armor.png")


def giant_zombie():
    source = Image.open(BASE / "zombie.png").convert("RGBA")
    image = source.copy()
    pixels = image.load()
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, a = pixels[x, y]
            if not a:
                continue
            # Preserve the vanilla material separation while deepening its palette.
            if g > r * 1.12: pixels[x, y] = (max(25, r * 3 // 4), max(45, g * 3 // 4), max(28, b * 3 // 4), a)
            elif b > g: pixels[x, y] = (max(26, r * 3 // 4), max(29, g * 3 // 4), max(38, b * 3 // 4), a)
            else: pixels[x, y] = (max(43, r * 4 // 5), max(28, g * 3 // 4), max(20, b * 2 // 3), a)
    draw = ImageDraw.Draw(image)
    draw.line([(11,9),(12,10),(11,12)], fill=(39, 61, 42, 255), width=1)
    draw.line([(21,21),(23,23),(22,26)], fill=(124, 73, 48, 255), width=1)
    draw.line((20, 29, 27, 29), fill=(45, 28, 27, 255))
    image.save(OUT / "giant_zombie.png")


void_skeleton()
possessed_armor()
giant_zombie()
print("Built three UV-correct 64x32 entity textures.")
