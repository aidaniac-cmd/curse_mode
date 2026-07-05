"""Build UV-correct Cursefall textures from Mojang's standard humanoid atlases.

The custom mobs use the vanilla skeleton/zombie geometries, so these 64x32 atlases
wrap exactly like their vanilla counterparts. No generated noise or guessed UVs.
"""
from pathlib import Path
from PIL import Image, ImageDraw
from collections import deque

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
        (3, 2, 9), (10, 7, 22), (22, 14, 42), (43, 27, 72), (78, 49, 112)
    ])
    draw = ImageDraw.Draw(image)
    glow = (164, 27, 255, 255)
    bright = (239, 157, 255, 255)
    deep = (5, 3, 11, 255)
    ridge = (63, 47, 82, 255)
    # Face, sternum and limb fissures stay inside the vanilla UV faces.
    draw.rectangle((8, 9, 15, 12), fill=deep)
    draw.rectangle((9, 10, 10, 11), fill=bright)
    draw.rectangle((13, 10, 14, 11), fill=bright)
    draw.point((9,10),fill=(255,255,255,255)); draw.point((13,10),fill=(255,255,255,255))
    draw.line((8,8,15,8),fill=ridge); draw.line((11,13,13,13),fill=deep)
    draw.point((10,15),fill=(102,91,113,255)); draw.point((12,15),fill=(102,91,113,255)); draw.point((14,15),fill=(102,91,113,255))
    for y,w in [(20,3),(23,4),(26,3)]:
        draw.line((24-w,y,24+w,y),fill=ridge); draw.point((24,y),fill=bright)
    draw.line((20,19,20,29),fill=(8,6,12,255)); draw.line((27,19,27,29),fill=(8,6,12,255))
    for points in [[(22,20),(23,22),(22,24),(24,26)], [(45,20),(46,23),(45,25)], [(3,21),(4,24),(3,27)]]:
        draw.line(points, fill=glow, width=1)
    # Fine carved runes and layered bone shading on every visible front-facing limb.
    draw.line([(8,5),(10,4),(12,5),(14,4)],fill=(103,82,122,255),width=1)
    draw.point((9,6),fill=glow); draw.point((14,6),fill=glow)
    for x,y in [(21,21),(26,22),(20,25),(27,27),(2,22),(5,25),(43,22),(47,27)]:
        draw.point((x,y),fill=(118,94,137,255))
    draw.line([(21,29),(23,28),(25,29),(27,28)],fill=(5,4,8,255),width=1)
    # Horn, jaw, hand, and foot regions used by the custom geometry.
    for y in range(0,12):
        draw.line((48,y,63,y),fill=((18+y%3*8),(12+y%2*8),(30+y%4*7),255))
    for x,y in [(50,2),(55,5),(61,3),(52,9),(59,10)]: draw.point((x,y),fill=glow)
    draw.rectangle((48,12,63,19),fill=(17,10,29,255),outline=ridge)
    draw.rectangle((50,14,61,17),fill=(72,23,105,255)); draw.rectangle((54,14,57,18),fill=bright)
    for box in [(0,16,15,31),(16,16,31,31),(32,16,47,31),(48,20,63,31)]:
        x0,y0,x1,y1=box; draw.rectangle(box,outline=(48,35,65,255))
        draw.line((x0+2,y1-2,x0+6,y0+3,x0+10,y1-5),fill=glow,width=1)
    # Sparse crystalline bloom makes the fissures read as light inside black bone.
    for x,y in [(3,20),(8,27),(18,23),(27,28),(35,19),(43,25),(50,22),(58,29)]:
        draw.point((x,y),fill=bright)
        if x+1<64: draw.point((x+1,y),fill=(102,30,181,255))
    image.save(OUT / "void_skeleton.png")


def possessed_armor():
    image = recolor(BASE / "zombie.png", [
        (5, 14, 17), (16, 31, 36), (31, 52, 58), (55, 76, 82), (102, 119, 120)
    ])
    draw = ImageDraw.Draw(image)
    edge = (164, 174, 171, 255)
    edge_hi = (220, 224, 214, 255)
    shadow = (6, 17, 20, 255)
    cyan = (32, 242, 223, 255)
    # Helm visor, breastplate ridge, segmented waist and vambrace highlights.
    draw.rectangle((8, 8, 15, 13), fill=shadow, outline=edge)
    draw.rectangle((9, 10, 10, 11), fill=cyan)
    draw.rectangle((13, 10, 14, 11), fill=cyan)
    draw.line((20, 20, 27, 20), fill=edge_hi)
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
    # Living metal: energy capillaries pulse beneath separate plates rather than reading as painted stone.
    living=(21,125,121,255); core=(137,255,239,255)
    for pts in [[(19,22),(21,23),(20,25),(22,26)],[(28,22),(26,24),(28,26),(27,29)],[(5,22),(7,24),(6,27)],[(46,22),(48,24),(47,28)]]:
        draw.line(pts,fill=living,width=1)
    draw.point((21,23),fill=core); draw.point((27,26),fill=core); draw.point((47,24),fill=core)
    draw.line((9,14,14,14),fill=(6,12,13,255)); draw.point((11,14),fill=cyan); draw.point((13,14),fill=cyan)
    draw.line((17,30,30,30),fill=(5,12,13,255)); draw.point((19,30),fill=edge); draw.point((28,30),fill=edge)
    # Etched silver borders and cyan seams across every atlas region used by armor layers.
    for box in [(0,0,31,15),(16,16,39,31),(40,16,63,31)]:
        x0,y0,x1,y1=box
        draw.line((x0,y0,x1,y0),fill=edge_hi); draw.line((x0,y1,x1,y1),fill=(73,84,84,255))
    draw.line((12,0,12,7),fill=edge_hi); draw.line((11,1,13,1),fill=(245,244,225,255))
    draw.rectangle((20,21,27,28),outline=(91,104,102,255))
    draw.polygon([(24,22),(27,25),(24,28),(21,25)],fill=(6,64,67,255),outline=cyan)
    draw.point((24,25),fill=(224,255,250,255))
    for x,y in [(2,18),(13,18),(42,18),(53,18),(18,22),(29,22),(5,28),(47,28)]:
        draw.point((x,y),fill=edge_hi)
    # The detailed geometry reaches beyond the vanilla 64x32 layout.  Preserve the
    # authored vanilla-compatible quadrant and provide dedicated metal for every
    # extended pauldron, bracer, boot, and trim face.
    atlas = Image.new("RGBA", (128,64), (18,29,32,255))
    ad = ImageDraw.Draw(atlas)
    for y in range(64):
        for x in range(128):
            n=(x*13+y*19+x*y)%31
            if n<3: ad.point((x,y),fill=(7,17,20,255))
            elif n>28: ad.point((x,y),fill=(72,88,89,255))
    for x in range(0,128,16): ad.line((x,0,x,63),fill=(104,118,117,255))
    for y in range(0,64,16): ad.line((0,y,127,y),fill=(183,192,186,255))
    for x,y in [(70,8),(88,24),(108,12),(76,45),(99,53),(121,37)]:
        ad.line((x-3,y,x,y+3,x+4,y-2),fill=(21,144,138,255),width=1)
        ad.point((x,y),fill=(129,255,243,255))
    atlas.alpha_composite(image,(0,0))
    # Hand-hammered plate facets, silver rivets, and spirit-lit joints.
    ad=ImageDraw.Draw(atlas)
    for x,y in [(6,5),(22,7),(38,4),(54,11),(70,18),(91,7),(113,22),(11,42),(34,53),(58,39),(83,48),(108,57)]:
        ad.line((x,y,x+3,y-2),fill=(92,111,113,255)); ad.point((x+1,y-1),fill=(190,200,196,255))
    for x,y in [(18,35),(31,46),(52,55),(76,31),(96,42),(118,50)]:
        ad.line((x,y,x+2,y+3,x+5,y),fill=(16,132,130,255)); ad.point((x+2,y+2),fill=(142,255,244,255))
    atlas.save(OUT / "possessed_armor.png")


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
    plate=((29,28,34),(6,5,9),(67,62,70))
    flesh=((111,47,47),(45,14,21),(170,76,64))
    void=((31,17,52),(7,3,14),(82,40,126))
    green=((52,112,49),(16,44,23),(96,164,75))
    bone=((184,165,127),(76,62,48),(235,218,177))
    gold=((154,98,20),(57,32,8),(232,157,42))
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
    material((0,82,59,91),*bone)       # protruding rib bars
    material((96,80,111,91),*((72,16,20),(28,5,9),(128,31,31))) # torn loincloth
    material((104,80,111,93),*void)    # void claws
    material((112,80,127,93),*green)   # mutated claws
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
    # Concept-specific face: iron crown band, recessed red eyes, and five bone mandibles.
    draw.line((9,9,20,9),fill=(121,109,91,255),width=2)
    draw.rectangle((10,12,19,15),fill=(8,3,6,255))
    draw.rectangle((11,13,13,14),fill=glow); draw.rectangle((16,13,18,14),fill=glow)
    for x,h in [(10,3),(12,5),(14,6),(16,5),(18,3)]:
        draw.rectangle((x,17,x+1,17+h),fill=(194,181,148,255))
    # Cracked asymmetrical materials and recognizable trophies from the turnaround.
    draw.line([(4,35),(10,41),(7,48),(15,56)],fill=(146,62,226,255),width=2)
    draw.line([(37,35),(43,39),(41,46),(51,53),(48,59)],fill=(110,171,72,255),width=2)
    draw.rectangle((3,67,18,76),outline=(226,211,174,255)); draw.rectangle((8,69,13,74),fill=(35,27,22,255))
    draw.rectangle((49,67,82,78),outline=(235,162,43,255)); draw.line((58,66,58,80),fill=(235,162,43,255),width=2)
    draw.line((67,66,67,80),fill=(235,162,43,255),width=2); draw.line((76,66,76,80),fill=(235,162,43,255),width=2)
    for x,y in [(7,97),(18,103),(29,99),(47,97),(61,104),(70,98),(88,99),(105,102),(99,115),(111,119)]:
        draw.point((x,y),fill=(226,153,48,255))
    # Distinct stitched seams, rot freckles, chipped bone, and glowing corruption.
    for x,y in [(35,38),(39,45),(46,53),(51,58),(93,39),(101,48),(110,54)]:
        draw.point((x,y),fill=(208,101,81,255)); draw.point((x+1,y+1),fill=(42,17,22,255))
    for x,y in [(4,68),(12,72),(22,76),(31,70)]: draw.line((x,y,x+2,y-1),fill=(245,226,184,255))
    for x,y in [(6,41),(15,50),(24,56),(107,39),(102,51),(114,58)]:
        draw.point((x,y),fill=(191,83,255,255) if x<32 else (124,226,92,255))
    # Never resize concept art over a UV atlas.  The old refinement was a square
    # presentation render, not a UV map; shrinking it here painted unrelated parts
    # of the render onto the head faces and caused the in-game "scrambled head".
    image.save(OUT / "mutant.png")

    items = OUT.parent / "items"
    items.mkdir(parents=True, exist_ok=True)
    icon = Image.new("RGBA", (32,32), (0,0,0,0))
    di = ImageDraw.Draw(icon)
    # Blackened iron medallion, trophy skull, paired ribs, and corruption core.
    di.ellipse((1,1,30,30),fill=(10,9,12,255),outline=(76,71,72,255),width=2)
    di.ellipse((4,4,27,27),outline=(35,32,37,255),width=2)
    for x,y in [(5,6),(24,6),(3,15),(26,15),(6,24),(23,24)]:
        di.rectangle((x,y,x+2,y+2),fill=(73,66,63,255)); di.point((x+1,y),fill=(170,155,127,255))
    di.polygon([(11,5),(15,3),(20,5),(21,10),(18,13),(13,13),(10,10)],fill=(176,160,130,255),outline=(69,59,49,255))
    di.rectangle((12,8,14,10),fill=(19,13,13,255)); di.rectangle((17,8,19,10),fill=(19,13,13,255)); di.point((16,12),fill=(73,52,44,255))
    for y,w in [(15,9),(19,8),(23,6)]:
        di.arc((16-w,y-3,16,y+3),180,350,fill=(218,199,159,255),width=2)
        di.arc((16,y-3,16+w,y+3),190,360,fill=(218,199,159,255),width=2)
    di.polygon([(16,12),(20,17),(18,25),(16,29),(14,25),(12,17)],fill=(126,7,14,255),outline=(244,46,42,255))
    di.rectangle((15,16,17,22),fill=(255,72,48,255)); di.point((16,18),fill=(255,226,156,255))
    icon.save(items / "mutant_sigil.png")


def ring_icons():
    """Render compact, hard-edged 16px icons from the approved ring concept sheet."""
    items = OUT.parent / "items"
    items.mkdir(parents=True, exist_ok=True)
    palettes = {
        "cactus_ring": ((30, 91, 34), (78, 166, 53), (193, 199, 91)),
        "wooden_ring": ((75, 39, 14), (151, 91, 31), (225, 160, 69)),
        "copper_ring": ((105, 46, 29), (207, 105, 62), (53, 164, 146)),
        "iron_ring": ((55, 63, 71), (145, 154, 161), (232, 238, 239)),
        "gold_ring": ((130, 66, 4), (242, 169, 18), (255, 241, 119)),
        "diamond_ring": ((48, 60, 69), (139, 153, 160), (72, 226, 230)),
        "farmers_ring": ((102, 64, 12), (207, 153, 38), (255, 223, 103)),
        "lapis_ring": ((15, 35, 91), (34, 79, 178), (250, 205, 64)),
        "overworld_ring": ((50, 42, 58), (221, 164, 32), (99, 238, 217)),
        "magma_ring": ((45, 13, 12), (139, 38, 17), (255, 112, 18)),
        "blaze_ring": ((91, 39, 3), (225, 119, 8), (255, 235, 73)),
        "obsidian_ring": ((15, 9, 28), (48, 23, 82), (133, 65, 210)),
        "quartz_ring": ((105, 100, 103), (211, 203, 196), (255, 251, 239)),
        "ghast_ring": ((84, 88, 92), (205, 210, 207), (245, 255, 255)),
        "soul_ring": ((48, 26, 19), (83, 48, 33), (54, 229, 220)),
        "basalt_ring": ((20, 20, 24), (57, 58, 64), (112, 112, 119)),
        "netherite_ring": ((25, 21, 27), (65, 57, 66), (196, 140, 38)),
        "nether_ring": ((34, 12, 24), (90, 29, 40), (244, 206, 84)),
        "endstone_ring": ((107, 105, 61), (205, 203, 132), (255, 253, 194)),
        "enderpearl_ring": ((8, 48, 52), (28, 122, 123), (125, 243, 224)),
        "shulker_ring": ((51, 27, 63), (123, 70, 135), (208, 133, 211)),
        "phantom_ring": ((18, 24, 54), (48, 59, 116), (121, 139, 211)),
        "crying_obsidian_ring": ((13, 8, 27), (46, 22, 72), (190, 42, 222)),
        "feather_ring": ((99, 96, 90), (200, 200, 193), (255, 255, 250)),
        "endcrystal_ring": ((61, 68, 81), (145, 157, 175), (238, 100, 231)),
        "dragon_breath_ring": ((55, 19, 61), (133, 47, 143), (234, 103, 245)),
        "end_ring": ((38, 25, 55), (126, 76, 145), (219, 184, 53)),
    }
    for name, (dark, mid, light) in palettes.items():
        im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.polygon([(4,2),(11,2),(14,5),(14,10),(11,14),(5,14),(2,11),(2,6)], fill=dark+(255,))
        d.polygon([(5,3),(11,3),(13,6),(13,10),(10,13),(5,13),(3,10),(3,6)], fill=mid+(255,))
        d.polygon([(6,5),(10,5),(11,7),(11,10),(9,12),(6,12),(4,10),(4,7)], fill=(0,0,0,0))
        d.line([(5,3),(10,3),(12,5)], fill=light+(255,), width=1)
        d.point((3,8), fill=light+(255,)); d.point((12,11), fill=dark+(255,))
        if name == "cactus_ring":
            for p in [(3,4),(12,4),(2,9),(13,8),(6,13)]: d.point(p, fill=(238,220,145,255))
        elif name == "wooden_ring": d.line([(6,3),(8,4),(10,3)], fill=dark+(255,))
        elif name == "copper_ring": d.line([(10,3),(11,5),(13,6)], fill=light+(255,))
        elif name == "diamond_ring":
            d.polygon([(6,1),(10,1),(12,3),(8,6),(4,3)], fill=(45,196,219,255), outline=(205,255,255,255))
        elif name == "farmers_ring":
            for p in [(4,3),(6,2),(8,3),(10,2),(12,4)]: d.point(p, fill=light+(255,))
        elif name == "lapis_ring":
            d.rectangle((6,1,10,4), fill=(27,64,171,255), outline=light+(255,))
        elif name == "overworld_ring":
            accents=[(63,173,70),(187,96,49),(190,198,205),(249,190,35),(64,213,226),(39,75,178)]
            for p,c in zip([(4,3),(7,2),(10,3),(12,6),(12,10),(9,13)],accents): d.point(p,fill=c+(255,))
        elif name == "magma_ring": d.line([(4,4),(7,6),(6,9),(10,12)], fill=(255,184,35,255))
        elif name == "blaze_ring":
            d.line([(4,4),(7,3),(10,4)], fill=(255,245,126,255)); d.point((12,6),fill=(255,83,5,255))
        elif name == "obsidian_ring": d.line([(5,3),(8,4),(11,3)], fill=(176,92,255,255))
        elif name == "quartz_ring": d.polygon([(6,1),(9,0),(11,4),(8,6),(5,4)],fill=(250,246,239,255),outline=(157,149,151,255))
        elif name == "ghast_ring": d.polygon([(8,0),(11,4),(8,7),(5,4)],fill=(223,255,255,255),outline=(104,157,170,255))
        elif name == "soul_ring":
            d.line([(4,4),(6,3),(7,5),(9,3),(12,5)],fill=(83,255,240,255)); d.point((3,9),fill=(59,234,222,255))
        elif name == "basalt_ring":
            d.line([(5,3),(5,6)],fill=(126,126,133,255)); d.line([(9,3),(9,5)],fill=(10,10,13,255))
        elif name == "netherite_ring": d.line([(4,4),(8,2),(12,5)],fill=(218,157,47,255),width=1)
        elif name == "nether_ring":
            d.polygon([(8,0),(9,3),(12,4),(10,6),(11,9),(8,7),(5,9),(6,6),(4,4),(7,3)],fill=(238,229,255,255),outline=(138,68,204,255))
        elif name == "endstone_ring":
            for p in [(5,3),(10,4),(3,8),(12,10),(7,13)]: d.point(p,fill=(133,130,76,255))
        elif name == "enderpearl_ring": d.ellipse((5,0,11,6),fill=(28,137,135,255),outline=(127,255,237,255))
        elif name == "shulker_ring": d.line([(4,4),(8,2),(12,4)],fill=(236,157,226,255),width=2)
        elif name == "phantom_ring":
            d.polygon([(2,3),(7,5),(8,2),(9,5),(14,3),(12,7),(9,7),(8,10),(7,7),(4,7)],fill=(77,93,170,255))
        elif name == "crying_obsidian_ring":
            d.line([(5,3),(5,7)],fill=(211,46,242,255)); d.line([(11,4),(11,9)],fill=(139,30,213,255))
        elif name == "feather_ring": d.line([(4,10),(11,2)],fill=(255,255,255,255),width=2)
        elif name == "endcrystal_ring": d.polygon([(8,0),(11,3),(8,7),(5,3)],fill=(244,103,238,255),outline=(225,244,255,255))
        elif name == "dragon_breath_ring":
            for p in [(5,2),(9,1),(12,4),(4,6)]: d.point(p,fill=(247,123,255,255))
        elif name == "end_ring": d.ellipse((5,0,11,6),fill=(84,205,172,255),outline=(218,190,55,255))
        im.save(items / f"{name}.png")
    pouch=Image.new("RGBA",(32,32),(0,0,0,0)); d=ImageDraw.Draw(pouch)
    # Worn leather bag with restrained purple lining and a small brass buckle.
    d.polygon([(8,7),(12,4),(23,5),(27,9),(28,24),(24,28),(8,28),(4,23),(5,11)],fill=(25,23,29,255))
    d.polygon([(7,10),(12,7),(23,8),(26,11),(25,24),(22,26),(9,26),(6,22)],fill=(48,43,50,255))
    d.polygon([(7,9),(11,4),(23,5),(27,10),(23,15),(10,14)],fill=(55,49,57,255))
    d.line((8,9,12,6,22,7,25,10),fill=(87,76,82,255),width=1)
    d.line((9,14,23,15),fill=(31,25,35,255),width=2); d.line((11,13,21,14),fill=(85,38,106,255),width=1)
    d.rectangle((13,12,19,18),fill=(113,70,19,255)); d.rectangle((14,13,18,17),fill=(207,145,38,255)); d.rectangle((15,14,17,17),fill=(38,31,30,255))
    d.line((8,18,8,24),fill=(79,69,72,255)); d.line((23,18,22,24),fill=(21,19,23,255))
    for x,y,c in [(10,20,(65,57,62,255)),(13,23,(75,65,67,255)),(19,21,(37,33,39,255)),(21,24,(88,75,72,255)),(11,8,(99,83,84,255))]: d.point((x,y),fill=c)
    pouch.save(items / "ring_pouch.png")


def concept_ring_icons():
    """Extract faithful 32px icons directly from the three approved 3x3 concept sheets."""
    sheets = [
        ("ring_set.png", ["cactus_ring","wooden_ring","copper_ring","iron_ring","gold_ring","diamond_ring","farmers_ring","lapis_ring","overworld_ring"]),
        ("nether_ring_set.png", ["magma_ring","blaze_ring","obsidian_ring","quartz_ring","ghast_ring","soul_ring","basalt_ring","netherite_ring","nether_ring"]),
        ("end_ring_set.png", ["endstone_ring","enderpearl_ring","shulker_ring","phantom_ring","crying_obsidian_ring","feather_ring","endcrystal_ring","dragon_breath_ring","end_ring"]),
    ]
    target = OUT.parent / "items"
    for filename, names in sheets:
        sheet = Image.open(ROOT / "tools" / "concept_art" / filename).convert("RGB")
        cw, ch = sheet.width // 3, sheet.height // 3
        for index, name in enumerate(names):
            col, row = index % 3, index // 3
            cell = sheet.crop((col*cw, row*ch, (col+1)*cw, (row+1)*ch)).convert("RGBA")
            pixels = cell.load(); width, height = cell.size
            seen=set(); queue=deque()
            def background(x,y):
                r,g,b,_=pixels[x,y]
                return max(r,g,b)-min(r,g,b) < 9 and min(r,g,b) > 222
            for x in range(width):
                if background(x,0): queue.append((x,0))
                if background(x,height-1): queue.append((x,height-1))
            for y in range(height):
                if background(0,y): queue.append((0,y))
                if background(width-1,y): queue.append((width-1,y))
            # The ring opening is an enclosed checkerboard region.
            for sx,sy in [(width//2,height//2),(width//2,height//2+35)]:
                if background(sx,sy): queue.append((sx,sy))
            while queue:
                x,y=queue.popleft()
                if (x,y) in seen or not background(x,y): continue
                seen.add((x,y)); pixels[x,y]=(0,0,0,0)
                for nx,ny in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                    if 0 <= nx < width and 0 <= ny < height and (nx,ny) not in seen: queue.append((nx,ny))
            alpha=cell.getchannel("A"); box=alpha.getbbox()
            if not box: continue
            icon=cell.crop(box)
            icon.thumbnail((30,30), Image.Resampling.NEAREST)
            canvas=Image.new("RGBA",(32,32),(0,0,0,0))
            canvas.alpha_composite(icon,((32-icon.width)//2,(32-icon.height)//2))
            canvas.save(target / f"{name}.png")


def infinity_item_icons():
    source = Image.open(ROOT / "tools" / "concept_art" / "infinity_items.png").convert("RGB")
    target = OUT.parent / "items"
    for index,name in enumerate(("mutant_core","infinity_ring")):
        cell=source.crop((index*source.width//2,0,(index+1)*source.width//2,source.height)).convert("RGBA")
        px=cell.load(); w,h=cell.size; seen=set(); queue=deque()
        def bg(x,y):
            r,g,b,_=px[x,y]
            return max(r,g,b)-min(r,g,b) < 9 and min(r,g,b) > 222
        for x in range(w):
            if bg(x,0): queue.append((x,0))
            if bg(x,h-1): queue.append((x,h-1))
        for y in range(h):
            if bg(0,y): queue.append((0,y))
            if bg(w-1,y): queue.append((w-1,y))
        while queue:
            x,y=queue.popleft()
            if (x,y) in seen or not bg(x,y): continue
            seen.add((x,y)); px[x,y]=(0,0,0,0)
            for nx,ny in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if 0 <= nx < w and 0 <= ny < h and (nx,ny) not in seen: queue.append((nx,ny))
        box=cell.getchannel("A").getbbox()
        icon=cell.crop(box); icon.thumbnail((30,30),Image.Resampling.NEAREST)
        canvas=Image.new("RGBA",(32,32),(0,0,0,0)); canvas.alpha_composite(icon,((32-icon.width)//2,(32-icon.height)//2))
        canvas.save(target / f"{name}.png")


def void_artifact_textures():
    target=OUT.parent/"items"
    shard=Image.new("RGBA",(32,32),(0,0,0,0)); d=ImageDraw.Draw(shard)
    d.polygon([(17,1),(22,4),(21,10),(26,8),(23,16),(28,14),(23,24),(16,31),(11,26),(5,27),(9,19),(4,20),(10,11),(8,6)],fill=(7,4,22,255))
    d.polygon([(17,3),(20,6),(17,13),(22,10),(19,18),(24,16),(20,23),(16,28),(14,22),(9,25),(12,17),(8,19),(13,10),(11,7)],fill=(31,15,67,255))
    d.polygon([(16,5),(18,7),(15,14),(18,16),(15,22),(16,27),(13,22),(14,16),(12,14)],fill=(74,29,132,255))
    d.line([(18,4),(16,12),(19,15),(16,21),(16,27)],fill=(166,73,232,255),width=1)
    d.line([(16,12),(11,18),(13,21)],fill=(96,43,177,255)); d.point((18,14),fill=(226,174,255,255))
    for x,y,c in [(7,7,(67,32,119,255)),(26,9,(99,43,176,255)),(5,15,(136,72,201,255)),(26,23,(70,30,126,255)),(9,28,(43,19,77,255))]: d.point((x,y),fill=c)
    shard.save(target/"void_shard.png")

    polish=Image.new("RGBA",(32,32),(0,0,0,0)); d=ImageDraw.Draw(polish)
    d.ellipse((2,5,18,11),fill=(92,101,102,255)); d.rectangle((2,8,18,23),fill=(31,38,42,255))
    d.line((3,8,17,8),fill=(157,164,160,255)); d.line((4,10,16,10),fill=(12,18,21,255)); d.line((3,12,17,12),fill=(19,116,128,255),width=1)
    d.rectangle((4,13,16,21),fill=(42,50,54,255)); d.line((5,14,5,20),fill=(80,87,88,255)); d.ellipse((2,19,18,25),fill=(22,28,31,255))
    d.rectangle((6,15,9,20),outline=(105,113,112,255)); d.point((8,17),fill=(180,187,180,255))
    d.polygon([(12,17),(25,14),(30,20),(23,29),(9,26)],fill=(29,47,68,255)); d.polygon([(14,18),(24,16),(28,20),(22,26),(11,24)],fill=(43,65,91,255))
    d.line((11,25,23,28,29,20),fill=(23,113,137,255),width=1); d.line((15,19,18,21,21,18),fill=(76,160,179,255))
    for x,y in [(24,17),(20,23),(26,25)]: d.point((x,y),fill=(143,221,229,255))
    polish.save(target/"armor_polish.png")
    blocks=OUT.parent/"blocks"; blocks.mkdir(parents=True,exist_ok=True)
    side=Image.new("RGBA",(32,32),(12,8,25,255)); d=ImageDraw.Draw(side)
    d.rectangle((0,0,31,31),outline=(67,68,78,255),width=3); d.rectangle((4,4,27,27),outline=(63,26,112,255),width=2)
    d.line([(7,8),(12,8),(12,15),(18,15),(18,8),(25,8)],fill=(177,60,255,255),width=2); d.line([(7,24),(12,18),(16,24),(20,18),(25,24)],fill=(110,36,199,255),width=2)
    for p in [(3,3),(28,3),(3,28),(28,28)]: d.rectangle((p[0]-1,p[1]-1,p[0]+1,p[1]+1),fill=(116,112,127,255))
    side.save(blocks/"max_enchanting_table_side.png")
    top=Image.new("RGBA",(32,32),(15,9,30,255)); d=ImageDraw.Draw(top); d.rectangle((0,0,31,31),outline=(74,72,86,255),width=3); d.rectangle((5,5,26,26),outline=(128,42,218,255),width=2)
    d.polygon([(16,5),(24,10),(21,24),(16,27),(11,24),(8,10)],fill=(72,35,102,255),outline=(213,133,255,255)); d.line((16,7,16,25),fill=(236,190,255,255),width=1)
    for x,y in [(3,3),(28,3),(3,28),(28,28)]: d.polygon([(x,y-2),(x+2,y),(x,y+2),(x-2,y)],fill=(151,58,248,255))
    top.save(blocks/"max_enchanting_table_top.png")
    bottom=Image.new("RGBA",(32,32),(10,8,17,255)); d=ImageDraw.Draw(bottom); d.rectangle((1,1,30,30),outline=(48,46,57,255),width=3); d.line((4,16,27,16),fill=(76,31,116,255),width=2); bottom.save(blocks/"max_enchanting_table_bottom.png")


def celestial_textures():
    def atlas(name,dark,mid,light,accent,secondary):
        im=Image.new("RGBA",(128,128),(0,0,0,0)); d=ImageDraw.Draw(im)
        regions=[(0,0,39,19),(40,0,91,29),(0,32,31,62),(32,32,63,62),(64,32,91,58),(92,32,119,58),(0,64,43,85),(44,64,87,85),(88,64,103,78),(104,64,127,85),(80,94,127,127)]
        for box in regions:
            d.rectangle(box,fill=mid+(255,),outline=dark+(255,));x0,y0,x1,y1=box
            for y in range(y0+1,y1):
                for x in range(x0+1,x1):
                    n=(x*19+y*29+x*y*5)%37
                    if n<3:d.point((x,y),fill=dark+(255,))
                    elif n>34:d.point((x,y),fill=light+(255,))
        d.rectangle((10,10,19,19),fill=dark+(255,),outline=light+(255,));d.rectangle((11,13,13,14),fill=accent+(255,));d.rectangle((16,13,18,14),fill=accent+(255,))
        d.polygon([(57,12),(63,18),(57,26),(51,18)],fill=secondary+(255,),outline=accent+(255,));d.point((57,18),fill=(255,255,255,255))
        for x,y in [(44,5),(50,9),(69,6),(78,14),(17,38),(42,41),(72,38),(99,45)]:d.point((x,y),fill=accent+(255,))
        d.line([(3,39),(11,48),(6,57)],fill=secondary+(255,),width=2);d.line([(37,39),(48,49),(42,58)],fill=secondary+(255,),width=2)
        d.line((82,101,124,101),fill=accent+(255,),width=2);d.line((82,116,124,116),fill=secondary+(255,),width=2)
        im.save(OUT/f"{name}.png")
    atlas("astraeus",(4,10,31),(12,31,77),(42,72,135),(249,204,91),(123,92,255))
    # Astraeus receives a dedicated concept-faithful pass over the shared celestial atlas.
    astraeus=Image.open(OUT/"astraeus.png").convert("RGBA"); da=ImageDraw.Draw(astraeus)
    navy=(2,9,40,255); blue=(8,27,83,255); royal=(22,53,142,255)
    gold=(238,170,40,255); gold_hi=(255,226,112,255); violet=(151,75,255,255); star=(255,255,242,255)
    # Crowned mask and blue-white eyes.
    da.rectangle((10,10,19,19),fill=navy,outline=gold)
    da.rectangle((11,13,13,14),fill=(104,210,255,255)); da.rectangle((16,13,18,14),fill=(104,210,255,255))
    da.point((12,13),fill=star); da.point((17,13),fill=star)
    da.line((9,9,20,9),fill=gold_hi,width=2); da.line((14,5,14,18),fill=gold,width=1)
    da.polygon([(14,3),(17,8),(14,11),(11,8)],outline=gold_hi,fill=royal)
    # Galaxy core, overlapping cuirass, and gold chevrons.
    da.rectangle((51,10,64,27),fill=blue)
    da.polygon([(58,11),(66,19),(58,28),(50,19)],fill=(38,25,100,255),outline=gold)
    for r,c in [(6,violet),(4,(213,139,255,255)),(2,star)]:
        da.ellipse((58-r,19-r,58+r,19+r),fill=c)
    da.line([(43,7),(50,12),(43,17)],fill=gold,width=2); da.line([(72,7),(65,12),(72,17)],fill=gold,width=2)
    # Constellation cloth fields and bright trim on cape, tabards, limbs, and shield.
    regions=[(0,32,31,62),(32,32,63,62),(64,32,91,58),(92,32,119,58),(0,64,43,85),(44,64,87,85),(80,94,127,127)]
    for x0,y0,x1,y1 in regions:
        da.rectangle((x0,y0,x1,y1),outline=gold,width=1)
        pts=[]
        for i in range(4):
            x=x0+3+((i*11+y0)%max(4,x1-x0-5)); y=y0+3+((i*7+x0)%max(4,y1-y0-5)); pts.append((x,y))
            da.point((x,y),fill=star); da.point((min(x+1,x1),y),fill=gold_hi)
        if len(pts)>1: da.line(pts,fill=(204,153,83,255),width=1)
    # Aegis bands and central celestial axis.
    for y in (96,101,108,116,123): da.line((81,y,126,y),fill=gold if y in (96,123) else royal,width=1)
    da.line((103,95,103,126),fill=gold_hi,width=2)
    da.polygon([(103,104),(108,110),(103,116),(98,110)],outline=gold_hi,fill=violet)
    # Large aegis/cape geometry needs real atlas space beyond the original 128px.
    # Fill it with the same cosmic cloth, constellation lines, and gold borders.
    full=Image.new("RGBA",(256,256),(4,13,48,255)); fd=ImageDraw.Draw(full)
    for y in range(256):
        for x in range(256):
            n=(x*17+y*29+x*y*3)%97
            if n<4: fd.point((x,y),fill=(43,66,146,255))
            elif n>94: fd.point((x,y),fill=(184,151,255,255))
    for x,y in [(142,18),(186,31),(225,14),(156,82),(202,105),(236,74),(147,145),(188,176),(231,154),(166,222),(218,236)]:
        fd.point((x,y),fill=(255,255,238,255)); fd.point((x+1,y),fill=(248,201,82,255))
    constellations=[[(132,12),(151,31),(174,18),(193,42)],[(137,74),(165,91),(189,68),(218,103),(242,82)],[(134,145),(158,169),(187,151),(213,187),(241,162)],[(143,218),(174,201),(203,231),(239,208)]]
    for pts in constellations: fd.line(pts,fill=(237,181,65,255),width=2)
    for x in (128,160,192,224,254): fd.line((x,0,x,255),fill=(237,181,65,255),width=2)
    for y in (0,64,128,192,254): fd.line((128,y,255,y),fill=(237,181,65,255),width=2)
    full.alpha_composite(astraeus,(0,0)); full.save(OUT/"astraeus.png")
    atlas("helion",(77,43,17),(180,154,120),(245,236,215),(255,139,19),(255,211,55))
    atlas("lunaris",(17,18,49),(66,67,118),(185,192,225),(111,235,255),(133,88,235))
    planet=Image.new("RGBA",(64,32),(20,24,86,255));d=ImageDraw.Draw(planet)
    for y in range(32):
        for x in range(64):
            n=(x*17+y*31+x*y)%41
            if n<5:d.point((x,y),fill=(48,55,147,255))
            elif n>38:d.point((x,y),fill=(130,101,224,255))
    for pts in [[(4,5),(11,10),(18,8),(24,15)],[(35,2),(41,9),(38,18),(48,24)],[(53,7),(58,13),(55,25)]]:d.line(pts,fill=(244,183,64,255),width=2)
    planet.save(OUT/"celestial_planet.png")
    source=Image.open(ROOT/"tools"/"concept_art"/"celestial_assets.png").convert("RGB")
    for index,name,dest in ((0,"celestial_sigil",OUT.parent/"items"),):
        cell=source.crop((index*source.width//3,0,(index+1)*source.width//3,source.height)).convert("RGBA");px=cell.load();w,h=cell.size;seen=set();q=deque()
        def bg(x,y):r,g,b,_=px[x,y];return max(r,g,b)-min(r,g,b)<9 and min(r,g,b)>222
        for x in range(w):
            if bg(x,0):q.append((x,0))
            if bg(x,h-1):q.append((x,h-1))
        for y in range(h):
            if bg(0,y):q.append((0,y))
            if bg(w-1,y):q.append((w-1,y))
        while q:
            x,y=q.popleft()
            if (x,y) in seen or not bg(x,y):continue
            seen.add((x,y));px[x,y]=(0,0,0,0)
            for nx,ny in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                if 0<=nx<w and 0<=ny<h and (nx,ny) not in seen:q.append((nx,ny))
        box=cell.getchannel("A").getbbox();icon=cell.crop(box);icon.thumbnail((30,30),Image.Resampling.NEAREST);canvas=Image.new("RGBA",(32,32),(0,0,0,0));canvas.alpha_composite(icon,((32-icon.width)//2,(32-icon.height)//2));canvas.save(dest/f"{name}.png")
    # Projectiles use model UVs, not a flattened picture of a laser.
    laser=Image.new("RGBA",(16,16),(21,57,145,255));dl=ImageDraw.Draw(laser)
    dl.rectangle((0,0,15,15),outline=(104,224,255,255),width=2)
    dl.rectangle((4,4,11,11),fill=(167,241,255,255));dl.rectangle((6,6,9,9),fill=(255,255,255,255))
    laser.save(OUT/"celestial_laser.png")
    fire=Image.new("RGBA",(16,16),(173,42,4,255));df=ImageDraw.Draw(fire)
    df.rectangle((0,0,15,15),outline=(255,109,5,255),width=2)
    df.rectangle((3,3,12,12),fill=(255,172,15,255));df.rectangle((6,6,9,9),fill=(255,250,153,255))
    fire.save(OUT/"helion_fireball.png")


void_skeleton()
possessed_armor()
giant_zombie()
mutant()
ring_icons()
concept_ring_icons()
infinity_item_icons()
void_artifact_textures()
celestial_textures()
print("Built custom mob, celestial boss, projectile, item, and workstation textures.")
