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
    draw.line((8,8,15,8),fill=(91,72,109,255)); draw.line((11,13,13,13),fill=(5,4,9,255))
    draw.point((10,15),fill=(102,91,113,255)); draw.point((12,15),fill=(102,91,113,255)); draw.point((14,15),fill=(102,91,113,255))
    for y,w in [(20,3),(23,4),(26,3)]:
        draw.line((24-w,y,24+w,y),fill=(82,67,95,255)); draw.point((24,y),fill=bright)
    draw.line((20,19,20,29),fill=(8,6,12,255)); draw.line((27,19,27,29),fill=(8,6,12,255))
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
    draw.line((17,18,30,18),fill=(196,204,200,255)); draw.line((18,19,29,19),fill=(66,80,81,255))
    draw.line((23, 20, 23, 30), fill=edge)
    draw.line((26,20,26,30),fill=(20,29,31,255)); draw.rectangle((21,21,22,22),fill=(183,194,189,255)); draw.rectangle((27,21,28,22),fill=(183,194,189,255))
    draw.line((20, 27, 27, 27), fill=shadow)
    draw.line((44, 20, 44, 30), fill=edge)
    draw.line((4, 20, 4, 30), fill=edge)
    draw.line([(25,22),(24,24),(26,26),(25,28)], fill=cyan, width=1)
    draw.point((24,24),fill=(191,255,247,255)); draw.point((26,26),fill=(191,255,247,255))
    draw.line((1,19,14,19),fill=(112,126,126,255)); draw.line((41,19,54,19),fill=(112,126,126,255))
    for x in (2,13,42,53): draw.point((x,21),fill=(205,211,205,255))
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


def mutant():
    image = Image.new("RGBA", (128,128), (0,0,0,0))
    draw = ImageDraw.Draw(image)
    def material(box, base, dark, light):
        x0,y0,x1,y1=box
        draw.rectangle(box, fill=base+(255,), outline=dark+(255,))
        for y in range(y0+1,y1):
            for x in range(x0+1,x1):
                n=(x*17+y*31+x*y*3)%29
                if n<3: draw.point((x,y),fill=dark+(255,))
                elif n>26: draw.point((x,y),fill=light+(255,))
    plate=((24,23,29),(7,6,10),(52,48,58))
    flesh=((96,44,42),(48,18,24),(142,67,54))
    void=((29,18,43),(9,5,15),(66,38,91))
    green=((47,101,48),(19,49,26),(76,139,64))
    bone=((174,157,126),(84,71,59),(221,205,168))
    gold=((132,87,23),(61,37,12),(205,143,42))
    material((0,0,39,19),*plate)       # crown-mask head
    material((40,0,91,29),*plate)      # ribbed torso
    material((0,32,31,61),*void)       # void arm
    material((32,32,63,61),*flesh)     # flesh arm
    material((64,32,91,56),*plate)     # armored leg
    material((92,32,119,56),*green)    # creeper leg
    material((0,64,43,81),*bone)       # skull pauldron
    material((44,64,87,81),*gold)      # illager/piglin cage pauldron
    material((88,64,103,74),*flesh)    # chest core overlay
    material((104,64,127,79),*plate)   # crown spikes
    material((0,94,35,108),*void); material((40,94,75,108),*green)
    material((80,94,117,108),*plate); material((80,110,117,124),*green)
    glow=(255,55,42,255); hot=(255,167,73,255); black=(5,3,7,255)
    # Front face lies at x=10..19/y=10..19 for the 10px head cube.
    draw.rectangle((10,10,19,19),fill=(15,8,12,255),outline=(74,64,58,255))
    draw.rectangle((11,13,13,14),fill=glow); draw.rectangle((16,13,18,14),fill=glow)
    draw.point((12,13),fill=hot); draw.point((17,13),fill=hot)
    draw.line([(12,17),(14,18),(17,17)],fill=(201,187,153,255),width=1)
    # Glowing exposed rib cage and core on the torso's front face.
    draw.line([(53,12),(58,15),(61,12)],fill=(209,194,159,255),width=2)
    draw.line([(52,17),(58,19),(64,17)],fill=(209,194,159,255),width=2)
    draw.line([(52,22),(58,24),(64,22)],fill=(209,194,159,255),width=2)
    draw.rectangle((56,17,60,23),fill=(96,8,13,255)); draw.rectangle((57,18,59,21),fill=glow)
    # Material-specific seams from the turnaround: purple void, green mutation, gold cage.
    for pts in [[(11,38),(15,44),(12,50),(18,56)],[(23,35),(20,42),(24,48)]]: draw.line(pts,fill=(121,48,192,255),width=2)
    for pts in [[(42,37),(48,42),(44,49),(53,56)],[(101,35),(108,42),(104,50)]]: draw.line(pts,fill=(87,181,72,255),width=2)
    draw.rectangle((52,68,80,72),outline=(224,155,44,255)); draw.line((57,65,57,79),fill=(224,155,44,255),width=2)
    # Chips, straps, knuckles and boot rims keep every cube readable at game distance.
    draw.line((4,101,31,101),fill=(82,51,104,255)); draw.line((44,101,71,101),fill=(99,160,77,255))
    draw.line((82,101,115,101),fill=(191,126,34,255)); draw.line((82,117,115,117),fill=(28,25,31,255))
    image.save(OUT / "mutant.png")

    items = OUT.parent / "items"
    items.mkdir(parents=True, exist_ok=True)
    icon = Image.new("RGBA", (16,16), (0,0,0,0))
    di = ImageDraw.Draw(icon)
    di.polygon([(8,0),(14,4),(13,12),(8,15),(3,12),(2,4)], fill=(65,8,13,255), outline=(223,52,44,255))
    di.rectangle((6,5,7,7), fill=(255,150,67,255)); di.rectangle((9,5,10,7), fill=(255,150,67,255))
    di.line([(5,10),(8,8),(11,10)], fill=(20,3,5,255), width=1)
    icon.save(items / "mutant_sigil.png")


void_skeleton()
possessed_armor()
giant_zombie()
mutant()
print("Built four UV-correct entity textures and the Mutant Sigil icon.")
