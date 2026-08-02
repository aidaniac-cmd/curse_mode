"""Build boss reward icons and repair every custom inventory icon's alpha mask."""
from __future__ import annotations

from collections import deque
from pathlib import Path
import json

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "tools/concept_art/boss_goodiebag_reward_reference-alpha.png"
DUNGEON_SOURCE = ROOT / "tools/concept_art/dungeon_item_realistic_reference-alpha.png"
ARSENAL_SOURCE = ROOT / "tools/concept_art/polished_arsenal_reference-alpha.png"
ARSENAL_CROPS = {
    "shield_of_the_cosmos": (34, 12, 546, 410),
    "space_gun": (568, 41, 1142, 375),
    "dragon_cannon": (24, 393, 677, 695),
    "cosmic_crystal": (799, 365, 1017, 700),
    "wither_cannon": (23, 703, 580, 965),
    "cursed_cannon": (643, 699, 1224, 979),
    "cursefalls_blade": (127, 1005, 1088, 1231),
}
ITEMS = ROOT / "resource_pack/textures/items"
BUILD = ROOT / "build"

# Crops are taken from the approved ImageGen reference sheet. The source is
# retained in tools/concept_art; only deterministic nearest-neighbor reductions
# become game assets.
CROPS = {
    "goodiebag_wither": (46, 110, 266, 373),
    "goodiebag_dragon": (295, 108, 522, 374),
    "goodiebag_mutant": (552, 108, 768, 374),
    "goodiebag_astraeus": (803, 114, 1013, 374),
    "goodiebag_boonmaster": (1035, 110, 1253, 373),
    "goodiebag_cursefall": (1279, 114, 1500, 378),
    "wither_emblem": (65, 435, 265, 639),
    "ender_dragon_emblem": (326, 430, 520, 647),
    "boonmaster_head": (566, 441, 768, 643),
    "boonmaster_hat": (809, 441, 1024, 643),
    "doubloon": (1072, 451, 1247, 632),
    "cursefalls_blade": (1288, 425, 1463, 659),
    "cursed_cannon": (55, 710, 356, 893),
    "throwing_dagger": (408, 715, 596, 908),
    "cursed_apple": (656, 696, 859, 922),
}

DUNGEON_CROPS = {
    "rubber_duck": (72, 78, 376, 370),
    "chaotic_gloves": (467, 52, 855, 396),
    "ancient_bow": (952, 29, 1265, 401),
    "cosmic_heart": (1363, 41, 1737, 401),
    "boonmaster_sigil": (28, 448, 412, 834),
    "mutant_mace": (456, 448, 855, 833),
    "mutants_blade": (902, 452, 1274, 840),
    "helions_blade": (1333, 446, 1713, 840),
}


def clean_pixel(r: int, g: int, b: int, a: int):
    if a < 88:
        return (0, 0, 0, 0)
    # Minecraft's inventory renderer can expose opaque RGB(0,0,0) as a
    # rectangular artifact on some clients. Preserve black-looking outlines
    # with a safe near-black color.
    if max(r, g, b) <= 2:
        return (8, 8, 10, 255)
    return (r, g, b, 255)


def repair_pinholes(image: Image.Image) -> Image.Image:
    image = image.convert("RGBA")
    pixels = image.load()
    replacements = []
    for y in range(1, image.height - 1):
        for x in range(1, image.width - 1):
            if pixels[x, y][3]:
                continue
            neighbors = [pixels[x - 1, y], pixels[x + 1, y], pixels[x, y - 1], pixels[x, y + 1]]
            if all(pixel[3] == 255 for pixel in neighbors):
                rgb = tuple(sum(pixel[channel] for pixel in neighbors) // 4 for channel in range(3))
                replacements.append((x, y, rgb + (255,)))
    for x, y, color in replacements:
        pixels[x, y] = color
    return image


def normalize(image: Image.Image) -> Image.Image:
    image = image.convert("RGBA")
    data = image.get_flattened_data() if hasattr(image, "get_flattened_data") else image.getdata()
    image.putdata([clean_pixel(*pixel) for pixel in data])
    return repair_pinholes(image)


def extract_icons() -> None:
    source = Image.open(SOURCE).convert("RGBA")
    for name, box in CROPS.items():
        art = source.crop(box)
        alpha_box = art.getchannel("A").getbbox()
        if not alpha_box:
            raise SystemExit(f"No visible ImageGen concept pixels for {name}")
        art = art.crop(alpha_box)
        art.thumbnail((30, 30), Image.Resampling.NEAREST)
        # A compact fixed palette keeps every pixel stable between builds.
        art = art.quantize(colors=32, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).convert("RGBA")
        art = normalize(art)
        canvas = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
        canvas.alpha_composite(art, ((32 - art.width) // 2, (32 - art.height) // 2))
        normalize(canvas).save(ITEMS / f"{name}.png", optimize=False)


def extract_dungeon_icons() -> None:
    """Create material-rich sprites from the approved realistic pixel-art sheet."""
    source = Image.open(DUNGEON_SOURCE).convert("RGBA")
    for name, box in DUNGEON_CROPS.items():
        art = source.crop(box)
        alpha_box = art.getchannel("A").getbbox()
        if not alpha_box:
            raise SystemExit(f"No visible dungeon concept pixels for {name}")
        art = art.crop(alpha_box)
        # The reference is already authored as hard pixel art. LANCZOS retains
        # its fine metal/leather lighting when reducing to inventory scale;
        # quantization then restores crisp Minecraft clusters.
        art.thumbnail((30, 30), Image.Resampling.LANCZOS)
        art = art.quantize(colors=40, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).convert("RGBA")
        art = normalize(art)
        canvas = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
        canvas.alpha_composite(art, ((32 - art.width) // 2, (32 - art.height) // 2))
        normalize(canvas).save(ITEMS / f"{name}.png", optimize=False)


def extract_arsenal_icons() -> None:
    """Reduce the approved high-detail arsenal sheet into crisp native sprites."""
    source = Image.open(ARSENAL_SOURCE).convert("RGBA")
    for name, box in ARSENAL_CROPS.items():
        art = source.crop(box)
        alpha_box = art.getchannel("A").getbbox()
        if not alpha_box:
            raise SystemExit(f"No visible arsenal concept pixels for {name}")
        art = art.crop(alpha_box)
        if name == "cursefalls_blade":
            art = art.rotate(-34, resample=Image.Resampling.BICUBIC, expand=True)
            art = art.crop(art.getchannel("A").getbbox())
        art.thumbnail((30, 30), Image.Resampling.LANCZOS)
        art = art.quantize(colors=48, method=Image.Quantize.FASTOCTREE,
                           dither=Image.Dither.NONE).convert("RGBA")
        art = normalize(art)
        canvas = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
        canvas.alpha_composite(art, ((32 - art.width) // 2, (32 - art.height) // 2))
        normalize(canvas).save(ITEMS / f"{name}.png", optimize=False)


def cosmic_crystal() -> None:
    image = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.polygon([(16, 1), (25, 9), (22, 24), (16, 31), (8, 23), (6, 10)],
                 fill=(10, 37, 91, 255), outline=(5, 10, 38, 255))
    draw.polygon([(16, 3), (22, 10), (19, 24), (16, 28)],
                 fill=(73, 222, 255, 255), outline=(172, 245, 255, 255))
    draw.polygon([(8, 11), (15, 4), (15, 27), (10, 22)],
                 fill=(34, 102, 196, 255))
    draw.line((16, 4, 16, 27), fill=(238, 255, 255, 255), width=1)
    for point in [(4, 7), (27, 6), (27, 19), (5, 25)]:
        x, y = point
        draw.polygon([(x, y - 2), (x + 2, y), (x, y + 2), (x - 2, y)],
                     fill=(231, 181, 55, 255))
    image.save(ITEMS / "cosmic_crystal.png", optimize=False)


def legacy_weapon_icons() -> None:
    """Replace the old cropped presentation art with complete native sprites."""
    def canvas():
        image = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
        return image, ImageDraw.Draw(image)

    # Wither cannon: complete skull-steel silhouette without the old studio box.
    image, draw = canvas()
    draw.polygon([(2, 11), (19, 7), (28, 10), (29, 18), (20, 22), (5, 22), (2, 18)],
                 fill=(25, 27, 29, 255), outline=(8, 9, 11, 255))
    draw.rectangle((6, 12, 23, 18), fill=(57, 60, 60, 255), outline=(135, 136, 126, 255))
    for x in (5, 10, 15):
        draw.ellipse((x, 11, x + 5, 17), fill=(185, 180, 157, 255), outline=(69, 67, 61, 255))
        draw.point((x + 2, 13), fill=(13, 14, 15, 255))
    draw.polygon([(18, 20), (23, 20), (20, 29), (16, 28)], fill=(87, 55, 29, 255), outline=(24, 19, 16, 255))
    image.save(ITEMS / "wither_cannon.png", optimize=False)

    # Dragon cannon: purple dragon-metal receiver with horned muzzle.
    image, draw = canvas()
    draw.polygon([(2, 12), (20, 7), (28, 11), (28, 19), (20, 23), (4, 22), (1, 18)],
                 fill=(42, 15, 76, 255), outline=(12, 5, 27, 255))
    draw.rectangle((6, 12, 23, 19), fill=(80, 29, 125, 255), outline=(167, 82, 225, 255))
    draw.ellipse((1, 12, 10, 20), fill=(17, 8, 32, 255), outline=(222, 151, 255, 255))
    draw.polygon([(5, 11), (2, 5), (9, 10)], fill=(194, 178, 155, 255))
    draw.polygon([(8, 21), (3, 27), (11, 22)], fill=(194, 178, 155, 255))
    draw.polygon([(18, 21), (23, 22), (20, 29), (16, 28)], fill=(73, 43, 24, 255), outline=(22, 14, 13, 255))
    draw.point((18, 15), fill=(244, 175, 255, 255))
    image.save(ITEMS / "dragon_cannon.png", optimize=False)

    # Mutant mace.
    image, draw = canvas()
    draw.line((5, 29, 18, 14), fill=(43, 28, 20, 255), width=5)
    draw.line((6, 28, 19, 13), fill=(153, 105, 52, 255), width=2)
    draw.polygon([(14, 5), (22, 2), (29, 8), (27, 17), (20, 21), (13, 16), (10, 10)],
                 fill=(90, 43, 104, 255), outline=(26, 13, 31, 255))
    for x, y in ((14, 5), (22, 2), (29, 8), (27, 17), (20, 21), (13, 16)):
        draw.rectangle((x - 1, y - 1, x + 1, y + 1), fill=(199, 181, 147, 255))
    draw.line((15, 8, 25, 16), fill=(181, 65, 70, 255), width=2)
    image.save(ITEMS / "mutant_mace.png", optimize=False)

    def sword_icon(path, dark, mid, light, glow):
        image, draw = canvas()
        draw.line((6, 28, 13, 21), fill=(77, 50, 27, 255), width=4)
        draw.line((10, 23, 17, 16), fill=(181, 164, 132, 255), width=3)
        draw.line((7, 20, 15, 28), fill=light + (255,), width=3)
        draw.polygon([(13, 20), (20, 5), (27, 1), (24, 11), (17, 23)],
                     fill=mid + (255,), outline=dark + (255,))
        draw.polygon([(18, 17), (22, 7), (25, 4), (22, 13)],
                     fill=light + (255,))
        draw.line((15, 20, 25, 3), fill=glow + (255,), width=1)
        image.save(ITEMS / path, optimize=False)

    sword_icon("mutants_blade.png", (28, 7, 10), (154, 24, 30), (226, 67, 55), (255, 145, 95))
    sword_icon("helions_blade.png", (86, 45, 8), (222, 136, 18), (255, 223, 91), (255, 255, 224))

    # Space gun.
    image, draw = canvas()
    draw.polygon([(2, 12), (21, 8), (29, 12), (28, 18), (20, 21), (3, 20)],
                 fill=(15, 47, 100, 255), outline=(4, 12, 36, 255))
    draw.rectangle((7, 12, 24, 17), fill=(31, 92, 151, 255), outline=(93, 228, 255, 255))
    draw.rectangle((1, 13, 8, 18), fill=(216, 164, 49, 255), outline=(92, 61, 17, 255))
    draw.line((11, 10, 22, 8), fill=(231, 175, 54, 255), width=2)
    draw.polygon([(18, 19), (23, 19), (20, 29), (16, 27)], fill=(69, 43, 27, 255), outline=(19, 15, 14, 255))
    draw.point((15, 14), fill=(226, 255, 255, 255))
    image.save(ITEMS / "space_gun.png", optimize=False)

    # Shield of the Cosmos.
    image, draw = canvas()
    draw.polygon([(16, 1), (28, 6), (27, 20), (22, 27), (16, 31), (9, 27), (4, 20), (4, 6)],
                 fill=(12, 44, 128, 255), outline=(3, 11, 49, 255))
    draw.polygon([(16, 4), (24, 8), (23, 20), (16, 27), (8, 20), (8, 8)],
                 fill=(27, 91, 172, 255), outline=(134, 225, 255, 255))
    draw.line((16, 5, 16, 26), fill=(230, 174, 51, 255), width=2)
    draw.line((8, 15, 24, 15), fill=(230, 174, 51, 255), width=2)
    draw.polygon([(16, 10), (21, 15), (16, 20), (11, 15)], fill=(170, 239, 255, 255))
    image.save(ITEMS / "shield_of_the_cosmos.png", optimize=False)


def repair_all_custom_icons() -> None:
    """Normalize alpha and isolated holes on every bound Cursefall item icon."""
    atlas = json.loads((ROOT / "resource_pack/textures/item_texture.json").read_text(encoding="utf-8-sig"))
    for name, binding in atlas["texture_data"].items():
        relative = binding["textures"] + ".png"
        path = ROOT / "resource_pack" / relative
        if not path.exists():
            continue
        image = Image.open(path).convert("RGBA")
        # Item atlas entries must remain native 32px. Larger entity/projectile
        # textures do not appear in this atlas and are unaffected.
        if image.size != (32, 32):
            image.thumbnail((30, 30), Image.Resampling.NEAREST)
            canvas = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
            canvas.alpha_composite(image, ((32 - image.width) // 2, (32 - image.height) // 2))
            image = canvas
        normalize(image).save(path, optimize=False)


def review() -> None:
    names = list(CROPS) + ["cosmic_crystal"]
    sheet = Image.new("RGBA", (800, 620), (18, 20, 21, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((18, 14), "BOSS GOODIE BAG / FINAL REWARD ICON REVIEW - NATIVE 32x32", fill=(235, 237, 230, 255))
    for index, name in enumerate(names):
        image = Image.open(ITEMS / f"{name}.png").convert("RGBA")
        preview = image.resize((128, 128), Image.Resampling.NEAREST)
        x = 10 + (index % 5) * 158
        y = 48 + (index // 5) * 142
        sheet.alpha_composite(preview, (x + 14, y))
        draw.text((x + 3, y + 124), name.replace("_", " ").upper(), fill=(215, 218, 211, 255))
    BUILD.mkdir(exist_ok=True)
    sheet.save(BUILD / "boss-goodiebag-item-review.png")
    dungeon = Image.new("RGBA", (800, 360), (18, 20, 21, 255))
    dungeon_draw = ImageDraw.Draw(dungeon)
    dungeon_draw.text((18, 14), "BOON DUNGEON ITEMS / REALISTIC WEAPON TEXTURE REVIEW", fill=(235, 237, 230, 255))
    for index, name in enumerate(DUNGEON_CROPS):
        image = Image.open(ITEMS / f"{name}.png").convert("RGBA")
        preview = image.resize((128, 128), Image.Resampling.NEAREST)
        x = 8 + (index % 4) * 198
        y = 46 + (index // 4) * 150
        dungeon.alpha_composite(preview, (x + 34, y))
        dungeon_draw.text((x + 4, y + 128), name.replace("_", " ").upper(), fill=(215, 218, 211, 255))
    dungeon.save(BUILD / "boon-dungeon-item-review.png")


def main() -> None:
    ITEMS.mkdir(parents=True, exist_ok=True)
    extract_icons()
    cosmic_crystal()
    legacy_weapon_icons()
    extract_arsenal_icons()
    extract_dungeon_icons()
    repair_all_custom_icons()
    review()
    print(f"Built {len(CROPS) + len(DUNGEON_CROPS) + 1} detailed reward/dungeon icons and repaired every bound custom item alpha mask.")


if __name__ == "__main__":
    main()
