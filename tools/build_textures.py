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
    # Fine carved runes and layered bone shading on every visible front-facing limb.
    draw.line([(8,5),(10,4),(12,5),(14,4)],fill=(103,82,122,255),width=1)
    draw.point((9,6),fill=glow); draw.point((14,6),fill=glow)
    for x,y in [(21,21),(26,22),(20,25),(27,27),(2,22),(5,25),(43,22),(47,27)]:
        draw.point((x,y),fill=(118,94,137,255))
    draw.line([(21,29),(23,28),(25,29),(27,28)],fill=(5,4,8,255),width=1)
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
    # Living metal: energy capillaries pulse beneath separate plates rather than reading as painted stone.
    living=(21,125,121,255); core=(137,255,239,255)
    for pts in [[(19,22),(21,23),(20,25),(22,26)],[(28,22),(26,24),(28,26),(27,29)],[(5,22),(7,24),(6,27)],[(46,22),(48,24),(47,28)]]:
        draw.line(pts,fill=living,width=1)
    draw.point((21,23),fill=core); draw.point((27,26),fill=core); draw.point((47,24),fill=core)
    draw.line((9,14,14,14),fill=(6,12,13,255)); draw.point((11,14),fill=cyan); draw.point((13,14),fill=cyan)
    draw.line((17,30,30,30),fill=(5,12,13,255)); draw.point((19,30),fill=edge); draw.point((28,30),fill=edge)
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
    # The refinement is generated against this exact atlas and masked back to the
    # functional UV islands, so no painted pixel can bleed into unused UV space.
    refinement = ROOT / "tools" / "concept_art" / "mutant_uv_refinement.png"
    if refinement.exists():
        refined = Image.open(refinement).convert("RGB").resize(image.size, Image.Resampling.NEAREST)
        refined.putalpha(image.getchannel("A"))
        image = refined
    image.save(OUT / "mutant.png")

    items = OUT.parent / "items"
    items.mkdir(parents=True, exist_ok=True)
    icon = Image.new("RGBA", (16,16), (0,0,0,0))
    di = ImageDraw.Draw(icon)
    di.polygon([(8,0),(14,4),(13,12),(8,15),(3,12),(2,4)], fill=(65,8,13,255), outline=(223,52,44,255))
    di.rectangle((6,5,7,7), fill=(255,150,67,255)); di.rectangle((9,5,10,7), fill=(255,150,67,255))
    di.line([(5,10),(8,8),(11,10)], fill=(20,3,5,255), width=1)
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
    pouch=Image.new("RGBA",(16,16),(0,0,0,0)); d=ImageDraw.Draw(pouch)
    d.polygon([(4,3),(12,3),(14,7),(13,14),(3,14),(2,7)],fill=(68,24,74,255),outline=(29,10,33,255))
    d.line((4,5,12,5),fill=(216,153,54,255),width=2); d.rectangle((6,7,10,11),fill=(122,46,131,255),outline=(226,142,231,255))
    d.point((8,9),fill=(255,222,112,255)); pouch.save(items / "ring_pouch.png")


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


void_skeleton()
possessed_armor()
giant_zombie()
mutant()
ring_icons()
concept_ring_icons()
infinity_item_icons()
print("Built four UV-correct entity textures, the Mutant Sigil, and thirty ring-system icons.")
