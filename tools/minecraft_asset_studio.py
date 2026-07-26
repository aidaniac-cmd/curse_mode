"""Minecraft Asset Studio: deterministic Bedrock geometry and texture compiler.

The compiler intentionally works at native texture resolution. It never filters,
antialiases, or asks an image model to guess UV placement. Art direction lives in
small JSON specs; the output is reproducible Bedrock geometry plus an RGBA atlas.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from tempfile import TemporaryDirectory
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

FACES = {
    "north": (0, 1), "south": (0, 1),
    "east": (2, 1), "west": (2, 1),
    "up": (0, 2), "down": (0, 2),
}
MAX_MOB_TEXTURE = 64
STUDIO_VERSION = "2.1.0"


def cube(origin, size, material="cloth", inflate=0, pivot=None, rotation=None) -> dict[str,Any]:
    """Create one Bedrock cuboid with an authoring-only material assignment."""
    result={"origin":list(origin),"size":list(size),"_mat":material}
    if inflate:result["inflate"]=inflate
    if pivot is not None:result["pivot"]=list(pivot)
    if rotation is not None:result["rotation"]=list(rotation)
    return result


def bone(name, pivot=(0,0,0), cubes=None, parent=None, rotation=None, mirror=False) -> dict[str,Any]:
    """Create an articulated Bedrock bone with explicit hierarchy metadata."""
    result={"name":name,"pivot":list(pivot)}
    if parent:result["parent"]=parent
    if rotation is not None:result["rotation"]=list(rotation)
    if mirror:result["mirror"]=True
    if cubes:result["cubes"]=cubes
    return result


def illager_rig(materials: dict[str,str] | None = None, robe: bool = False) -> list[dict[str,Any]]:
    """Canonical articulated illager proportions derived from vanilla geometry."""
    m={"skin":"skin","body":"cloth","arms":"cloth","legs":"cloth","boots":"leather","robe":"cream"}
    if materials:m.update(materials)
    bones=[
        bone("root"),
        bone("body",(0,12,0),[cube((-4,12,-3),(8,12,6),m["body"])],"root"),
        bone("head",(0,24,0),[cube((-4,24,-4),(8,10,8),m["skin"])],"body"),
        bone("nose",(0,26,0),[cube((-1,23,-6),(2,4,2),m["skin"])],"head"),
        bone("rightArm",(-5,22,0),[cube((-8,12,-2),(4,12,4),m["arms"])],"body"),
        bone("leftArm",(5,22,0),[cube((4,12,-2),(4,12,4),m["arms"])],"body",mirror=True),
        bone("rightLeg",(-2,12,0),[cube((-4,0,-2),(4,12,4),m["legs"]),cube((-4.2,-.2,-2.2),(4.4,4,4.4),m["boots"])],"root"),
        bone("leftLeg",(2,12,0),[cube((0,0,-2),(4,12,4),m["legs"]),cube((-.2,-.2,-2.2),(4.4,4,4.4),m["boots"])],"root",mirror=True),
    ]
    if robe:
        bones.extend((bone("rightRobe",(-2,12,0),[cube((-5,5,-2.5),(5,8,5),m["robe"])],"rightLeg"),
                      bone("leftRobe",(2,12,0),[cube((0,5,-2.5),(5,8,5),m["robe"])],"leftLeg",mirror=True)))
    return bones


def geometry_bounds(bones: list[dict[str,Any]]) -> dict[str,list[float]]:
    cubes=[item for bone_item in bones for item in bone_item.get("cubes",[])]
    if not cubes:return {"minimum":[0,0,0],"maximum":[0,0,0],"size":[0,0,0]}
    minimum=[min(item["origin"][axis]-item.get("inflate",0) for item in cubes) for axis in range(3)]
    maximum=[max(item["origin"][axis]+item["size"][axis]+item.get("inflate",0) for item in cubes) for axis in range(3)]
    return {"minimum":minimum,"maximum":maximum,"size":[round(maximum[i]-minimum[i],3) for i in range(3)]}


def rgba(value: str | list[int]) -> tuple[int, int, int, int]:
    if isinstance(value, list):
        return tuple(value + [255] * (4 - len(value)))  # type: ignore[return-value]
    value = value.lstrip("#")
    if len(value) == 6:
        value += "ff"
    return tuple(int(value[i:i + 2], 16) for i in range(0, 8, 2))  # type: ignore[return-value]


def stable_seed(*parts: object) -> int:
    raw = ":".join(map(str, parts)).encode()
    return int.from_bytes(hashlib.blake2s(raw, digest_size=4).digest(), "big")


@dataclass(frozen=True)
class Material:
    base: tuple[int, int, int, int]
    light: tuple[int, int, int, int]
    shadow: tuple[int, int, int, int]
    accent: tuple[int, int, int, int]
    pattern: str = "solid"
    variation: int = 13

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> "Material":
        base = rgba(data["base"])
        return cls(
            base, rgba(data.get("light", base)), rgba(data.get("shadow", base)),
            rgba(data.get("accent", data.get("light", base))),
            data.get("pattern", "solid"), int(data.get("variation", 13)),
        )


class AtlasPacker:
    def __init__(self, width: int, height: int, padding: int = 1):
        self.width, self.height, self.padding = width, height, padding
        self.used = [[False] * width for _ in range(height)]
        self.right = self.bottom = 0

    def place(self, width: int, height: int) -> tuple[int, int]:
        p = self.padding
        candidates=[]
        for y in range(self.height - height + 1):
            for x in range(self.width - width + 1):
                x0, y0 = max(0, x - p), max(0, y - p)
                x1, y1 = min(self.width, x + width + p), min(self.height, y + height + p)
                if not any(self.used[yy][xx] for yy in range(y0, y1) for xx in range(x0, x1)):
                    adjacency=0
                    for xx in range(x,x+width):
                        adjacency+=int(y>0 and self.used[y-1][xx])+int(y+height<self.height and self.used[y+height][xx])
                    for yy in range(y,y+height):
                        adjacency+=int(x>0 and self.used[yy][x-1])+int(x+width<self.width and self.used[yy][x+width])
                    footprint=max(self.right,x+width)*max(self.bottom,y+height)
                    candidates.append((footprint,-adjacency,y,x))
        if candidates:
            _,__,y,x=min(candidates)
            for yy in range(y,y+height):
                for xx in range(x,x+width):self.used[yy][xx]=True
            self.right=max(self.right,x+width);self.bottom=max(self.bottom,y+height)
            return x,y
        raise ValueError(f"Atlas overflow while placing {width}x{height} island")


def box_net_size(size: tuple[int, int, int]) -> tuple[int, int]:
    """Return the canonical Minecraft box-UV footprint for an integer cuboid."""
    sx, sy, sz = size
    return 2 * (sx + sz), sy + sz


def box_face_rects(uv: tuple[int, int], size: tuple[int, int, int]) -> dict[str, tuple[int, int, int, int]]:
    """Canonical Bedrock/Java cuboid net: caps above a continuous side strip."""
    u, v = uv; sx, sy, sz = size
    return {
        "up": (u + sz, v, u + sz + sx - 1, v + sz - 1),
        "down": (u + sz + sx, v, u + sz + 2 * sx - 1, v + sz - 1),
        "west": (u, v + sz, u + sz - 1, v + sz + sy - 1),
        "north": (u + sz, v + sz, u + sz + sx - 1, v + sz + sy - 1),
        "east": (u + sz + sx, v + sz, u + 2 * sz + sx - 1, v + sz + sy - 1),
        "south": (u + 2 * sz + sx, v + sz, u + 2 * (sz + sx) - 1, v + sz + sy - 1),
    }


def paint_box_net(draw: ImageDraw.ImageDraw, uv: tuple[int, int], size: tuple[int, int, int],
                  material: Material, seed: int, motifs: dict[str, str | list[str]] | None = None) -> None:
    """Paint one seam-coherent canonical box net at native pixel resolution."""
    motifs = motifs or {}
    # Subtle face value hierarchy follows vanilla's readable cuboid lighting.
    face_materials = {
        "up": Material(material.light, material.light, material.base, material.accent, material.pattern, material.variation),
        "down": Material(material.shadow, material.base, material.shadow, material.accent, material.pattern, material.variation),
        "north": material,
        "south": Material(material.shadow, material.base, material.shadow, material.accent, material.pattern, material.variation),
        "west": Material(material.base, material.light, material.shadow, material.accent, material.pattern, material.variation),
        "east": Material(material.shadow, material.base, material.shadow, material.accent, material.pattern, material.variation),
    }
    for face, rect in box_face_rects(uv, size).items():
        face_material = face_materials[face]
        paint_pattern(draw, rect, face_material, stable_seed(seed, face), face_material.pattern)
        value = motifs.get(face)
        if value:
            for motif in ([value] if isinstance(value, str) else value):
                paint_motif(draw, rect, motif, face_material)


def paint_pattern(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], material: Material,
                  seed: int, pattern: str) -> None:
    x0, y0, x1, y1 = box
    w, h = x1 - x0 + 1, y1 - y0 + 1
    draw.rectangle(box, fill=material.base)
    if w > 1 and h > 1:
        draw.line((x0, y0, x1, y0), fill=material.light)
        draw.line((x0, y0, x0, y1), fill=material.light)
        draw.line((x0, y1, x1, y1), fill=material.shadow)
        draw.line((x1, y0, x1, y1), fill=material.shadow)
    # One-pixel corner occlusion creates readable cuboid volume at mob scale.
    if w >= 4 and h >= 4:
        draw.point((x1 - 1, y1 - 1), fill=material.shadow)
        if (seed & 1) == 0:
            draw.point((x0 + 1, y1 - 1), fill=material.shadow)
    # Sparse purposeful variation: enough texture to read, never television snow.
    chance = max(5, material.variation)
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1):
            n = (x * 17 + y * 31 + seed + x * y * 7) % chance
            if n == 0:
                draw.point((x, y), fill=material.light)
            elif n == 1:
                draw.point((x, y), fill=material.shadow)
    if pattern == "cloth" and w >= 4:
        for x in range(x0 + 2, x1, 4):
            draw.line((x, y0 + 1, x, y1 - 1), fill=material.shadow)
    elif pattern == "leather":
        for y in range(y0 + 2, y1, 3):
            draw.point((x0 + 1, y), fill=material.accent)
            if w > 4:
                draw.point((x1 - 1, y), fill=material.shadow)
    elif pattern == "wood" and w >= 4:
        for x in range(x0 + 2, x1, 4):
            draw.line((x, y0 + 1, x, y1 - 1), fill=material.shadow)
            if h > 4:
                draw.point((x + 1, y0 + 2 + (seed + x) % (h - 3)), fill=material.light)
    elif pattern in {"metal", "armor"}:
        if w >= 3 and h >= 3:
            draw.point((x0 + 1, y0 + 1), fill=material.accent)
            draw.point((x1 - 1, y1 - 1), fill=material.shadow)
        if pattern == "armor" and w >= 6:
            draw.line((x0 + 2, y1 - 2, x0 + 3, y1 - 3), fill=material.shadow)
    elif pattern == "chainmail":
        for y in range(y0 + 1, y1, 2):
            for x in range(x0 + 1 + ((y - y0) & 1), x1, 2):
                draw.point((x, y), fill=material.accent)
    elif pattern == "bone" and w >= 5:
        draw.line((x0 + 2, y0 + 1, x1 - 2, y1 - 1), fill=material.shadow)
    elif pattern == "cracked" and w >= 5 and h >= 5:
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        draw.line((cx, y0 + 1, cx - 1, cy, cx + 1, y1 - 1), fill=material.shadow)
    elif pattern == "skin":
        if w >= 5 and h >= 5:
            draw.point((x0 + 1, y1 - 2), fill=material.shadow)
            draw.point((x1 - 2, y0 + 1), fill=material.light)
    elif pattern == "fur":
        for y in range(y0 + 1, y1, 3):
            offset = (y + seed) & 1
            for x in range(x0 + 1 + offset, x1, 3):
                draw.line((x, y, min(x + 1, x1 - 1), min(y + 1, y1 - 1)), fill=material.shadow)
    elif pattern == "scales":
        for y in range(y0 + 1, y1, 3):
            for x in range(x0 + 1 + ((y // 3) & 1), x1, 3):
                draw.point((x, y), fill=material.light)
                if y + 1 < y1: draw.point((x + 1 if x + 1 < x1 else x, y + 1), fill=material.shadow)
    elif pattern == "stone":
        if w >= 5 and h >= 5:
            cy = y0 + 2 + seed % max(1, h - 3)
            draw.line((x0 + 1, cy, (x0 + x1) // 2, cy), fill=material.shadow)
            draw.point(((x0 + x1) // 2 + 1, min(y1 - 1, cy + 1)), fill=material.shadow)
    elif pattern == "gem":
        if w >= 4 and h >= 4:
            draw.polygon([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1), (x1 - 1, y1 - 1)], fill=material.light)
            draw.line((x0 + 1, y0 + 1, x0 + 1, y1 - 1, x1 - 1, y1 - 1), fill=material.shadow)


def paint_motif(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], motif: str,
                material: Material) -> None:
    x0, y0, x1, y1 = box
    w, h = x1 - x0 + 1, y1 - y0 + 1
    if motif == "illager_face" and w >= 7 and h >= 7:
        brow = (38, 35, 32, 255)
        eye = (177, 211, 189, 255)
        draw.line((x0 + 1, y0 + 2, x0 + 3, y0 + 2), fill=brow)
        draw.line((x1 - 3, y0 + 2, x1 - 1, y0 + 2), fill=brow)
        draw.point((x0 + 2, y0 + 3), fill=eye)
        draw.point((x1 - 2, y0 + 3), fill=eye)
        draw.point((x0 + 3, y0 + 3), fill=(226, 236, 228, 255))
        draw.point((x1 - 3, y0 + 3), fill=(226, 236, 228, 255))
        draw.line(((x0 + x1) // 2, y0 + 4, (x0 + x1) // 2, y1 - 1), fill=material.shadow)
    elif motif == "zombie_face" and w >= 7 and h >= 7:
        eye = (54, 48, 38, 255)
        draw.rectangle((x0 + 1, y0 + 2, x0 + 2, y0 + 3), fill=eye)
        draw.rectangle((x1 - 2, y0 + 2, x1 - 1, y0 + 3), fill=eye)
        draw.line((x0 + 2, y1 - 2, x1 - 2, y1 - 2), fill=material.shadow)
    elif motif == "gold_trim" and w >= 4 and h >= 4:
        draw.line((x0 + 1, y0 + 1, x1 - 1, y0 + 1), fill=material.accent)
        draw.point(((x0 + x1) // 2, y0 + 2), fill=material.light)
    elif motif == "rivet_plate" and w >= 4 and h >= 4:
        for p in ((x0 + 1, y0 + 1), (x1 - 1, y0 + 1), (x0 + 1, y1 - 1), (x1 - 1, y1 - 1)):
            draw.point(p, fill=material.accent)
    elif motif == "vertical_trim" and w >= 3:
        draw.line(((x0 + x1) // 2, y0 + 1, (x0 + x1) // 2, y1 - 1), fill=material.accent)
    elif motif == "cloth_hem" and h >= 3:
        draw.line((x0 + 1, y1 - 1, x1 - 1, y1 - 1), fill=material.accent)
        for x in range(x0 + 2, x1, 3): draw.point((x, y1 - 2), fill=material.shadow)
    elif motif == "belt_buckle" and w >= 6 and h >= 5:
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        draw.rectangle((cx - 2, cy - 1, cx + 2, cy + 1), outline=material.accent)
        draw.point((cx, cy), fill=material.shadow)
    elif motif == "scar" and w >= 5 and h >= 5:
        draw.line((x0 + 1, y0 + 1, x1 - 1, y1 - 1), fill=material.shadow)
        draw.point(((x0 + x1) // 2 + 1, (y0 + y1) // 2 - 1), fill=material.light)
    elif motif == "fangs" and w >= 6 and h >= 6:
        draw.point((x0 + 2, y1 - 2), fill=(224, 215, 184, 255))
        draw.point((x1 - 2, y1 - 2), fill=(224, 215, 184, 255))
    elif motif == "diamond_emblem" and w >= 5 and h >= 5:
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        draw.polygon([(cx, cy - 2), (cx + 2, cy), (cx, cy + 2), (cx - 2, cy)], fill=material.accent)


def compile_spec(spec_path: Path, output_root: Path, preview: bool = False) -> tuple[Path, Path]:
    spec = json.loads(spec_path.read_text(encoding="utf-8-sig"))
    spec.pop("$schema",None)
    atlas_w, atlas_h = spec.get("texture_size", [64, 64])
    if not (1 <= atlas_w <= MAX_MOB_TEXTURE and 1 <= atlas_h <= MAX_MOB_TEXTURE):
        raise ValueError(f"Mob textures must be between 1x1 and {MAX_MOB_TEXTURE}x{MAX_MOB_TEXTURE}; got {atlas_w}x{atlas_h}")
    materials = {name: Material.from_json(value) for name, value in spec["materials"].items()}
    geometry = json.loads(json.dumps(spec["geometry"]))
    desc = geometry["description"]
    desc["texture_width"], desc["texture_height"] = atlas_w, atlas_h
    image = Image.new("RGBA", (atlas_w, atlas_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    packer = AtlasPacker(atlas_w, atlas_h, int(spec.get("padding", 1)))
    entries = []
    density_default = float(spec.get("pixels_per_model_unit", 1.0))

    # Canonical contiguous box nets are the default. They preserve seams, create
    # recognizable skins, and match Mojang's own entity geometry conventions.
    if spec.get("uv_mode", "box") == "box":
        reference=None
        if spec.get("reference_texture"):
            reference=Image.open(spec_path.parent/spec["reference_texture"]).convert("RGBA")
        for bone in geometry["bones"]:
            for cube_index,cube in enumerate(bone.get("cubes",[])):
                material_name=cube.pop("material"); material=materials[material_name]
                density=float(cube.pop("pixel_density",density_default))
                if density != 1:
                    raise ValueError("Canonical box UV mode requires pixel_density 1; use per_face for oversized props")
                size=tuple(max(1,math.ceil(v)) for v in cube["size"])
                motifs=cube.pop("motifs",{})
                share=cube.pop("uv_share",True)
                reference_box=cube.pop("reference_box",None)
                nw,nh=box_net_size(size)
                key=(material_name,size,json.dumps(motifs,sort_keys=True),tuple(reference_box or [])) if share else (bone["name"],cube_index)
                entries.append((nw*nh,nw,nh,bone,cube,cube_index,material,size,motifs,key,reference_box))
        cache={}
        for _,nw,nh,bone,cube,cube_index,material,size,motifs,key,reference_box in sorted(entries,key=lambda e:e[0],reverse=True):
            if key not in cache:
                x,y=packer.place(nw,nh);cache[key]=(x,y)
                paint_box_net(draw,(x,y),size,material,stable_seed(spec["name"],bone["name"],cube_index),motifs)
                if reference_box:
                    if not reference: raise ValueError("reference_box requires reference_texture")
                    rx,ry,rw,rh=map(int,reference_box)
                    if (rw,rh)!=(nw,nh): raise ValueError(f"reference_box must be {nw}x{nh}, got {rw}x{rh}")
                    image.alpha_composite(reference.crop((rx,ry,rx+rw,ry+rh)),(x,y))
            cube["uv"]=list(cache[key])
        model_path = output_root / "models" / "entity" / f"{spec['name']}.geo.json"
        texture_path = output_root / "textures" / "entity" / f"{spec['name']}.png"
        model_path.parent.mkdir(parents=True, exist_ok=True);texture_path.parent.mkdir(parents=True, exist_ok=True)
        model={"format_version":"1.12.0","minecraft:geometry":[geometry]}
        model_path.write_text(json.dumps(model,indent=2)+"\n",encoding="utf-8")
        image.save(texture_path,optimize=False);validate_pair(model_path,texture_path)
        if preview:
            front_preview(model_path,texture_path,texture_path.with_name(texture_path.stem+".preview.png"),desc["identifier"],8)
        return model_path,texture_path

    for bone in geometry["bones"]:
        for cube_index, cube in enumerate(bone.get("cubes", [])):
            material_name = cube.pop("material")
            material = materials[material_name]
            density = float(cube.pop("pixel_density", density_default))
            motifs = cube.pop("motifs", {})
            sx, sy, sz = cube["size"]
            for face, (a, b) in FACES.items():
                values = (sx, sy, sz)
                fw = max(1, math.ceil(values[a] * density))
                fh = max(1, math.ceil(values[b] * density))
                entries.append((max(fw, fh), fw * fh, bone, cube, cube_index, face,
                                fw, fh, material_name, material, motifs.get(face)))

    for _, __, bone, cube, cube_index, face, fw, fh, mat_name, material, motif in sorted(
            entries, key=lambda item: (item[0], item[1]), reverse=True):
        x, y = packer.place(fw, fh)
        box = (x, y, x + fw - 1, y + fh - 1)
        paint_pattern(draw, box, material, stable_seed(spec["name"], bone["name"], cube_index, face),
                      material.pattern)
        if motif:
            for item in ([motif] if isinstance(motif, str) else motif):
                paint_motif(draw, box, item, material)
        cube.setdefault("uv", {})[face] = {"uv": [x, y], "uv_size": [fw, fh]}

    model_path = output_root / "models" / "entity" / f"{spec['name']}.geo.json"
    texture_path = output_root / "textures" / "entity" / f"{spec['name']}.png"
    model_path.parent.mkdir(parents=True, exist_ok=True)
    texture_path.parent.mkdir(parents=True, exist_ok=True)
    model = {"format_version": "1.12.0", "minecraft:geometry": [geometry]}
    model_path.write_text(json.dumps(model, indent=2) + "\n", encoding="utf-8")
    image.save(texture_path, optimize=False)
    validate_pair(model_path, texture_path)
    if preview:
        preview_path = texture_path.with_name(texture_path.stem + ".preview.png")
        image.resize((atlas_w * 8, atlas_h * 8), Image.Resampling.NEAREST).save(preview_path)
    return model_path, texture_path


def validate_pair(model_path: Path, texture_path: Path, identifier: str | None = None) -> dict[str, int]:
    data = json.loads(model_path.read_text(encoding="utf-8-sig"))
    image = Image.open(texture_path).convert("RGBA")
    if image.width > MAX_MOB_TEXTURE or image.height > MAX_MOB_TEXTURE:
        raise ValueError(f"Mob atlas exceeds {MAX_MOB_TEXTURE}x{MAX_MOB_TEXTURE}: {image.size}")
    islands = cubes = 0
    rectangles: set[tuple[int, int, int, int]] = set()
    for geometry in data["minecraft:geometry"]:
        if identifier and geometry["description"]["identifier"] != identifier:
            continue
        occupied: set[tuple[int, int]] = set()
        tw = geometry["description"]["texture_width"]
        th = geometry["description"]["texture_height"]
        if image.size != (tw, th):
            raise ValueError(f"Texture {image.size} does not match geometry {(tw, th)}")
        for bone in geometry["bones"]:
            for cube in bone.get("cubes", []):
                cubes += 1
                cube_uv=cube.get("uv")
                if isinstance(cube_uv, list):
                    size=tuple(max(1,math.ceil(value)) for value in cube["size"])
                    mappings={face:{"uv":[rect[0],rect[1]],"uv_size":[rect[2]-rect[0]+1,rect[3]-rect[1]+1]}
                              for face,rect in box_face_rects(tuple(map(int,cube_uv)),size).items()}
                elif isinstance(cube_uv, dict):
                    mappings=cube_uv
                else:
                    raise ValueError(f"{bone['name']} cube is missing UV data")
                for face, uv in mappings.items():
                    x, y = map(int, uv["uv"]); w, h = map(int, uv["uv_size"])
                    if x < 0 or y < 0 or x + w > tw or y + h > th:
                        raise ValueError(f"{bone['name']}/{face} UV is outside the atlas")
                    rectangle=(x,y,w,h)
                    pixels = {(xx, yy) for yy in range(y, y + h) for xx in range(x, x + w)}
                    if occupied & pixels and rectangle not in rectangles:
                        raise ValueError(f"{bone['name']}/{face} overlaps another UV island")
                    occupied |= pixels; rectangles.add(rectangle); islands += 1
    alpha_channel = image.getchannel("A")
    alpha_values = set(alpha_channel.get_flattened_data() if hasattr(alpha_channel, "get_flattened_data") else alpha_channel.getdata())
    if not alpha_values <= {0, 255}:
        raise ValueError("Mob texture contains antialiased/semitransparent pixels")
    pixels = image.get_flattened_data() if hasattr(image, "get_flattened_data") else image.getdata()
    painted = {pixel for pixel in pixels if pixel[3]}
    if len(painted) > 64:
        raise ValueError(f"Mob texture uses {len(painted)} opaque colors; maximum disciplined palette is 64")
    # Every UV pixel must contain authored paint; invisible islands are a common
    # source of apparently missing limbs in game.
    alpha = image.getchannel("A")
    if any(alpha.getpixel(point) == 0 for point in occupied):
        raise ValueError("One or more UV islands contain transparent holes")
    return {"cubes": cubes, "islands": islands, "painted_pixels": len(occupied),
            "opaque_colors": len(painted), "width": image.width, "height": image.height}


def front_preview(model_path: Path, texture_path: Path, output: Path,
                  identifier: str | None = None, scale: int = 6) -> None:
    """Render a crisp texture-aware orthographic model check without a game client."""
    data=json.loads(model_path.read_text(encoding="utf-8-sig"))
    texture=Image.open(texture_path).convert("RGBA")
    geometries=[g for g in data["minecraft:geometry"] if not identifier or g["description"]["identifier"]==identifier]
    if len(geometries)!=1:
        raise ValueError("Preview requires exactly one geometry; pass --identifier")
    geometry=geometries[0]
    cubes=[]
    for bone in geometry["bones"]:
        for cube in bone.get("cubes",[]):
            cubes.append((cube["origin"][2],bone["name"],cube))
    if not cubes: raise ValueError("Geometry has no cubes")
    min_x=min(c[2]["origin"][0] for c in cubes); max_x=max(c[2]["origin"][0]+c[2]["size"][0] for c in cubes)
    min_y=min(c[2]["origin"][1] for c in cubes); max_y=max(c[2]["origin"][1]+c[2]["size"][1] for c in cubes)
    margin=4*scale
    canvas=Image.new("RGBA",(math.ceil((max_x-min_x)*scale)+2*margin,math.ceil((max_y-min_y)*scale)+2*margin),(24,26,27,255))
    # Larger Z is farther from the camera looking toward +Z; draw it first.
    for _,bone,cube in sorted(cubes,key=lambda item:item[0],reverse=True):
        sx,sy,sz=(max(1,math.ceil(v)) for v in cube["size"])
        uv=cube.get("uv")
        if isinstance(uv,list):
            rect=box_face_rects(tuple(map(int,uv)),(sx,sy,sz))["north"]
            crop=texture.crop((rect[0],rect[1],rect[2]+1,rect[3]+1))
        elif isinstance(uv,dict) and "north" in uv:
            m=uv["north"]; u,v=map(int,m["uv"]); w,h=map(abs,map(int,m["uv_size"]))
            crop=texture.crop((u,v,u+w,v+h))
        else: continue
        crop=crop.resize((max(1,math.ceil(cube["size"][0]*scale)),max(1,math.ceil(cube["size"][1]*scale))),Image.Resampling.NEAREST)
        x=margin+round((cube["origin"][0]-min_x)*scale)
        y=margin+round((max_y-(cube["origin"][1]+cube["size"][1]))*scale)
        canvas.alpha_composite(crop,(x,y))
    output.parent.mkdir(parents=True,exist_ok=True); canvas.save(output)


def _cube_rects(cube: dict[str,Any]) -> dict[str,tuple[int,int,int,int]]:
    sx,sy,sz=(max(1,math.ceil(v)) for v in cube["size"]);uv=cube.get("uv")
    if isinstance(uv,list):return box_face_rects(tuple(map(int,uv)),(sx,sy,sz))
    if isinstance(uv,dict):
        return {face:(int(m["uv"][0]),int(m["uv"][1]),int(m["uv"][0]+abs(m["uv_size"][0])-1),int(m["uv"][1]+abs(m["uv_size"][1])-1)) for face,m in uv.items()}
    return {}


def isometric_preview(model_path: Path, texture_path: Path, output: Path,
                      identifier: str | None = None, scale: int = 5,
                      view: str = "front-right") -> None:
    """Software-render axis-aligned textured cuboids from a Minecraft-like 3/4 view."""
    data=json.loads(model_path.read_text(encoding="utf-8-sig"));texture=Image.open(texture_path).convert("RGBA")
    geometries=[g for g in data["minecraft:geometry"] if not identifier or g["description"]["identifier"]==identifier]
    if len(geometries)!=1:raise ValueError("Isometric preview requires exactly one geometry")
    views={"front-right":(1,-1,"east","north"),"front-left":(-1,-1,"west","north"),
           "back-right":(1,1,"east","south"),"back-left":(-1,1,"west","south")}
    if view not in views:raise ValueError(f"Unknown view {view}")
    sign_x,sign_z,x_face,z_face=views[view]
    quads=[];bone_map={bone["name"]:bone for bone in geometries[0]["bones"]}
    def rotate(point,pivot,angles):
        x,y,z=(point[i]-pivot[i] for i in range(3));rx,ry,rz=(math.radians(v) for v in angles)
        y,z=y*math.cos(rx)-z*math.sin(rx),y*math.sin(rx)+z*math.cos(rx)
        x,z=x*math.cos(ry)+z*math.sin(ry),-x*math.sin(ry)+z*math.cos(ry)
        x,y=x*math.cos(rz)-y*math.sin(rz),x*math.sin(rz)+y*math.cos(rz)
        return x+pivot[0],y+pivot[1],z+pivot[2]
    def transformed(point,cube,bone):
        if cube.get("rotation"):point=rotate(point,cube.get("pivot",bone.get("pivot",[0,0,0])),cube["rotation"])
        current=bone
        while current:
            if current.get("rotation"):point=rotate(point,current.get("pivot",[0,0,0]),current["rotation"])
            current=bone_map.get(current.get("parent"))
        return point
    def project(x:float,y:float,z:float)->tuple[float,float]:
        x*=sign_x;z*=sign_z
        return ((x-z)*.866*scale,(-y+(x+z)*.5)*scale)
    def add_face(cube:dict[str,Any],bone:dict[str,Any],face:str,rect:tuple[int,int,int,int]):
        ox,oy,oz=cube["origin"];sx,sy,sz=cube["size"]
        x0,y0,x1,y1=rect;tw,th=x1-x0+1,y1-y0+1
        for py in range(th):
            for px in range(tw):
                color=texture.getpixel((x0+px,y0+py))
                if not color[3]:continue
                a,b=px/tw,(px+1)/tw;c,d=py/th,(py+1)/th
                if face=="north":
                    points=[(ox+a*sx,oy+(1-c)*sy,oz),(ox+b*sx,oy+(1-c)*sy,oz),(ox+b*sx,oy+(1-d)*sy,oz),(ox+a*sx,oy+(1-d)*sy,oz)]
                elif face=="east":
                    points=[(ox+sx,oy+(1-c)*sy,oz+a*sz),(ox+sx,oy+(1-c)*sy,oz+b*sz),(ox+sx,oy+(1-d)*sy,oz+b*sz),(ox+sx,oy+(1-d)*sy,oz+a*sz)]
                elif face=="west":
                    points=[(ox,oy+(1-c)*sy,oz+b*sz),(ox,oy+(1-c)*sy,oz+a*sz),(ox,oy+(1-d)*sy,oz+a*sz),(ox,oy+(1-d)*sy,oz+b*sz)]
                elif face=="south":
                    points=[(ox+b*sx,oy+(1-c)*sy,oz+sz),(ox+a*sx,oy+(1-c)*sy,oz+sz),(ox+a*sx,oy+(1-d)*sy,oz+sz),(ox+b*sx,oy+(1-d)*sy,oz+sz)]
                else: # up
                    points=[(ox+a*sx,oy+sy,oz+c*sz),(ox+b*sx,oy+sy,oz+c*sz),(ox+b*sx,oy+sy,oz+d*sz),(ox+a*sx,oy+sy,oz+d*sz)]
                points=[transformed(p,cube,bone) for p in points]
                depth=sum(sign_x*p[0]+p[1]+sign_z*p[2] for p in points)/4
                quads.append((depth,[project(*p) for p in points],color))
    for bone in geometries[0]["bones"]:
        for cube in bone.get("cubes",[]):
            rects=_cube_rects(cube)
            for face in (z_face,x_face,"up"):
                if face in rects:add_face(cube,bone,face,rects[face])
    if not quads:raise ValueError("Nothing renderable in geometry")
    min_x=min(x for _,points,_ in quads for x,y in points);max_x=max(x for _,points,_ in quads for x,y in points)
    min_y=min(y for _,points,_ in quads for x,y in points);max_y=max(y for _,points,_ in quads for x,y in points)
    margin=12;canvas=Image.new("RGBA",(math.ceil(max_x-min_x)+2*margin,math.ceil(max_y-min_y)+2*margin),(24,26,27,255));draw=ImageDraw.Draw(canvas)
    # Far to near for the selected +X/+Y/-Z camera.
    for _,points,color in sorted(quads,key=lambda q:q[0]):
        shifted=[(round(x-min_x)+margin,round(y-min_y)+margin) for x,y in points]
        draw.polygon(shifted,fill=color)
    output.parent.mkdir(parents=True,exist_ok=True);canvas.save(output)


def turntable_preview(model_path: Path, texture_path: Path, output: Path,
                      identifier: str | None = None, scale: int = 5) -> None:
    """Render all four model quadrants into one production review sheet."""
    views=("front-right","front-left","back-right","back-left")
    with TemporaryDirectory(prefix="asset-studio-turntable-") as temporary:
        paths=[]
        for view in views:
            path=Path(temporary)/f"{view}.png"
            isometric_preview(model_path,texture_path,path,identifier,scale,view);paths.append(path)
        images=[Image.open(path).convert("RGBA") for path in paths]
        cell_w=max(image.width for image in images)+24;cell_h=max(image.height for image in images)+38
        sheet=Image.new("RGBA",(cell_w*2,cell_h*2),(18,20,21,255));draw=ImageDraw.Draw(sheet)
        for index,(view,image) in enumerate(zip(views,images)):
            col,row=index%2,index//2;x=col*cell_w+(cell_w-image.width)//2;y=row*cell_h+22+(cell_h-22-image.height)//2
            sheet.alpha_composite(image,(x,y));draw.text((col*cell_w+8,row*cell_h+6),view.replace("-"," ").upper(),fill=(205,208,202,255))
        output.parent.mkdir(parents=True,exist_ok=True);sheet.save(output)


def texture_metrics(texture_path: Path) -> dict[str, float | int]:
    image=Image.open(texture_path).convert("RGBA")
    pixels=list(image.get_flattened_data() if hasattr(image,"get_flattened_data") else image.getdata())
    opaque=[p for p in pixels if p[3]]
    colors=set(opaque)
    # Count opaque pixels with no same-colored 4-neighbor: a useful noise signal.
    singletons=0
    for y in range(image.height):
        for x in range(image.width):
            p=image.getpixel((x,y))
            if not p[3]: continue
            neighbors=[image.getpixel((nx,ny)) for nx,ny in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)) if 0<=nx<image.width and 0<=ny<image.height]
            if p not in neighbors: singletons+=1
    luminances=[.2126*p[0]+.7152*p[1]+.0722*p[2] for p in colors]
    return {"width":image.width,"height":image.height,"opaque_pixels":len(opaque),"opaque_colors":len(colors),
            "atlas_occupancy":round(len(opaque)/(image.width*image.height),4),
            "luminance_range":round(max(luminances,default=0)-min(luminances,default=0),2),
            "singleton_pixels":singletons,"singleton_ratio":round(singletons/max(1,len(opaque)),4)}


def quality_gate(model_path: Path, texture_path: Path, identifier: str | None = None) -> dict[str,Any]:
    validation=validate_pair(model_path,texture_path,identifier);texture=texture_metrics(texture_path);model=model_metrics(model_path)
    checks={
        "native_64_or_smaller":texture["width"]<=64 and texture["height"]<=64,
        "disciplined_palette":8<=texture["opaque_colors"]<=48,
        "clean_pixel_clusters":texture["singleton_ratio"]<=.18,
        "useful_atlas_occupancy":.12<=texture["atlas_occupancy"]<=.90,
        "readable_value_range":texture["luminance_range"]>=70,
        "model_has_articulation":model["bones"]>=6 and model["parented_bones"]>=4,
        "model_has_authored_detail":model["cubes"]>=7,
    }
    return {"passed":all(checks.values()),"checks":checks,"texture":texture,"model":model,"uv":validation}


def atlas_debug(model_path: Path, texture_path: Path, output: Path,
                identifier: str | None = None, scale: int = 8) -> None:
    """Render an enlarged atlas with every sampled face outlined and identified."""
    data=json.loads(model_path.read_text(encoding="utf-8-sig"));source=Image.open(texture_path).convert("RGBA")
    canvas=source.resize((source.width*scale,source.height*scale),Image.Resampling.NEAREST)
    draw=ImageDraw.Draw(canvas)
    palette=[(255,90,90,255),(90,220,255,255),(255,214,70,255),(132,255,128,255),(220,120,255,255)]
    index=0
    for geometry in data["minecraft:geometry"]:
        if identifier and geometry["description"]["identifier"]!=identifier:continue
        for bone in geometry["bones"]:
            for cube in bone.get("cubes",[]):
                sx,sy,sz=(max(1,math.ceil(v)) for v in cube["size"]);uv=cube.get("uv")
                if isinstance(uv,list): rects=box_face_rects(tuple(map(int,uv)),(sx,sy,sz))
                elif isinstance(uv,dict):
                    rects={face:(int(m["uv"][0]),int(m["uv"][1]),int(m["uv"][0]+abs(m["uv_size"][0])-1),int(m["uv"][1]+abs(m["uv_size"][1])-1)) for face,m in uv.items()}
                else:continue
                color=palette[index%len(palette)];index+=1
                for face,(x0,y0,x1,y1) in rects.items():
                    draw.rectangle((x0*scale,y0*scale,(x1+1)*scale-1,(y1+1)*scale-1),outline=color,width=1)
                    if (x1-x0+1)*scale>=18 and (y1-y0+1)*scale>=10:
                        draw.text((x0*scale+1,y0*scale+1),f"{bone['name'][:3]}:{face[0]}",fill=color)
    output.parent.mkdir(parents=True,exist_ok=True);canvas.save(output)


def model_metrics(model_path: Path) -> dict[str, int | float]:
    data=json.loads(model_path.read_text(encoding="utf-8-sig"));bones=cubes=rotated=parents=0;volume=0.0
    for geometry in data.get("minecraft:geometry",[]):
        bone_list=geometry.get("bones",[]);names={bone["name"] for bone in bone_list}
        if len(names)!=len(bone_list):raise ValueError(f"Duplicate bone name in {geometry['description']['identifier']}")
        parent_map={bone["name"]:bone.get("parent") for bone in bone_list}
        for name in names:
            seen=set();current=name
            while current:
                if current in seen:raise ValueError(f"Bone parent cycle at {name}")
                seen.add(current);current=parent_map.get(current)
        for bone in geometry.get("bones",[]):
            bones+=1
            if bone.get("parent"):
                parents+=1
                if bone["parent"] not in names: raise ValueError(f"Unknown parent {bone['parent']} for {bone['name']}")
            if bone.get("rotation"):rotated+=1
            for cube in bone.get("cubes",[]):
                if len(cube.get("origin",[]))!=3 or len(cube.get("size",[]))!=3:raise ValueError(f"Malformed cube on {bone['name']}")
                if any(not math.isfinite(value) for value in cube["origin"]+cube["size"]):raise ValueError(f"Non-finite cube on {bone['name']}")
                if any(value<=0 for value in cube["size"]):raise ValueError(f"Non-positive cube size on {bone['name']}")
                cubes+=1;volume+=math.prod(cube["size"])
                if cube.get("rotation"):rotated+=1
    return {"bones":bones,"cubes":cubes,"rotated_elements":rotated,"parented_bones":parents,"cuboid_volume":round(volume,2)}


def extract_palette(image_path: Path, colors: int = 16,
                    crop: tuple[int,int,int,int] | None = None,
                    remove_border_background: bool = False, threshold: int = 28) -> list[dict[str,Any]]:
    """Extract a weighted, deterministic concept palette using median-cut clusters."""
    image=Image.open(image_path).convert("RGB")
    if crop:
        x,y,w,h=crop;image=image.crop((x,y,x+w,y+h))
    # Downsample without smoothing color boundaries, then quantize deterministically.
    image.thumbnail((512,512),Image.Resampling.NEAREST)
    if remove_border_background:
        border=[]
        for x in range(image.width):border.extend((image.getpixel((x,0)),image.getpixel((x,image.height-1))))
        for y in range(image.height):border.extend((image.getpixel((0,y)),image.getpixel((image.width-1,y))))
        border_image=Image.new("RGB",(len(border),1));border_image.putdata(border)
        border_quantized=border_image.quantize(colors=8,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE).convert("RGB")
        background=set(border_quantized.get_flattened_data() if hasattr(border_quantized,"get_flattened_data") else border_quantized.getdata())
        source=image.get_flattened_data() if hasattr(image,"get_flattened_data") else image.getdata()
        kept=[pixel for pixel in source if min(sum((pixel[i]-bg[i])**2 for i in range(3)) for bg in background)>threshold**2]
        if kept:
            image=Image.new("RGB",(len(kept),1));image.putdata(kept)
    quantized=image.quantize(colors=max(2,min(64,colors)),method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE).convert("RGB")
    counts={}
    pixels=quantized.get_flattened_data() if hasattr(quantized,"get_flattened_data") else quantized.getdata()
    for color in pixels:counts[color]=counts.get(color,0)+1
    total=sum(counts.values())
    return [{"hex":"#%02x%02x%02x"%color,"rgb":list(color),"weight":round(count/total,4)}
            for color,count in sorted(counts.items(),key=lambda item:item[1],reverse=True)]


def audit_pack(resource_root: Path) -> dict[str, Any]:
    report: dict[str, Any] = {"pairs": [], "unpaired_models": [], "errors": []}
    unpaired: set[str] = set()
    models = resource_root / "models" / "entity"
    textures = resource_root / "textures" / "entity"
    for model in sorted(models.glob("*.geo.json")):
        try:
            data = json.loads(model.read_text(encoding="utf-8-sig"))
            for geometry in data.get("minecraft:geometry", []):
                name = geometry["description"]["identifier"].rsplit(".", 1)[-1]
                candidates = [textures / f"{name}.png", textures / "pillagers" / f"{name}.png"]
                texture = next((p for p in candidates if p.exists()), None)
                if texture:
                    stats = validate_pair(model, texture, geometry["description"]["identifier"])
                    report["pairs"].append({"model": str(model), "texture": str(texture), **stats})
                else:
                    unpaired.add(str(model))
        except Exception as error:
            report["errors"].append({"file": str(model), "error": str(error)})
    report["unpaired_models"] = sorted(unpaired)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Compile and validate vanilla-style Bedrock assets")
    parser.add_argument("--version",action="version",version=f"Minecraft Asset Studio {STUDIO_VERSION}")
    sub = parser.add_subparsers(dest="command", required=True)
    compile_cmd = sub.add_parser("compile", help="compile a JSON art spec")
    compile_cmd.add_argument("spec", type=Path)
    compile_cmd.add_argument("--output-root", type=Path, default=Path("resource_pack"))
    compile_cmd.add_argument("--preview", action="store_true")
    validate_cmd = sub.add_parser("validate", help="validate one geometry/texture pair")
    validate_cmd.add_argument("model", type=Path); validate_cmd.add_argument("texture", type=Path)
    audit_cmd = sub.add_parser("audit", help="audit entity assets in a resource pack")
    audit_cmd.add_argument("resource_root", type=Path, nargs="?", default=Path("resource_pack"))
    audit_cmd.add_argument("--report", type=Path)
    preview_cmd=sub.add_parser("preview",help="render a crisp front model preview")
    preview_cmd.add_argument("model",type=Path); preview_cmd.add_argument("texture",type=Path); preview_cmd.add_argument("output",type=Path)
    preview_cmd.add_argument("--identifier"); preview_cmd.add_argument("--scale",type=int,default=6)
    iso_cmd=sub.add_parser("iso-preview",help="render a textured isometric cuboid preview")
    iso_cmd.add_argument("model",type=Path);iso_cmd.add_argument("texture",type=Path);iso_cmd.add_argument("output",type=Path)
    iso_cmd.add_argument("--identifier");iso_cmd.add_argument("--scale",type=int,default=5)
    iso_cmd.add_argument("--view",choices=("front-right","front-left","back-right","back-left"),default="front-right")
    turn_cmd=sub.add_parser("turntable",help="render all four isometric views into one review sheet")
    turn_cmd.add_argument("model",type=Path);turn_cmd.add_argument("texture",type=Path);turn_cmd.add_argument("output",type=Path)
    turn_cmd.add_argument("--identifier");turn_cmd.add_argument("--scale",type=int,default=5)
    metrics_cmd=sub.add_parser("metrics",help="report palette and pixel-cluster quality metrics")
    metrics_cmd.add_argument("texture",type=Path)
    debug_cmd=sub.add_parser("atlas-debug",help="render an enlarged labeled UV atlas")
    debug_cmd.add_argument("model",type=Path);debug_cmd.add_argument("texture",type=Path);debug_cmd.add_argument("output",type=Path)
    debug_cmd.add_argument("--identifier");debug_cmd.add_argument("--scale",type=int,default=8)
    model_cmd=sub.add_parser("model-metrics",help="report structural model complexity")
    model_cmd.add_argument("model",type=Path)
    palette_cmd=sub.add_parser("palette",help="extract a weighted concept-art palette")
    palette_cmd.add_argument("image",type=Path);palette_cmd.add_argument("--colors",type=int,default=16)
    palette_cmd.add_argument("--crop",help="x,y,width,height")
    palette_cmd.add_argument("--remove-background",action="store_true")
    palette_cmd.add_argument("--background-threshold",type=int,default=28)
    gate_cmd=sub.add_parser("quality-gate",help="enforce the vanilla-mob production profile")
    gate_cmd.add_argument("model",type=Path);gate_cmd.add_argument("texture",type=Path);gate_cmd.add_argument("--identifier")
    args = parser.parse_args()
    if args.command == "compile":
        model, texture = compile_spec(args.spec, args.output_root, args.preview)
        print(json.dumps({"model": str(model), "texture": str(texture)}, indent=2))
    elif args.command == "validate":
        print(json.dumps(validate_pair(args.model, args.texture), indent=2))
    elif args.command == "audit":
        result = audit_pack(args.resource_root)
        text = json.dumps(result, indent=2)
        if args.report:
            args.report.write_text(text + "\n", encoding="utf-8")
        print(text)
        if result["errors"]:
            raise SystemExit(1)
    elif args.command == "preview":
        front_preview(args.model,args.texture,args.output,args.identifier,args.scale)
        print(args.output)
    elif args.command == "iso-preview":
        isometric_preview(args.model,args.texture,args.output,args.identifier,args.scale,args.view)
        print(args.output)
    elif args.command == "turntable":
        turntable_preview(args.model,args.texture,args.output,args.identifier,args.scale);print(args.output)
    elif args.command == "metrics":
        print(json.dumps(texture_metrics(args.texture),indent=2))
    elif args.command == "atlas-debug":
        atlas_debug(args.model,args.texture,args.output,args.identifier,args.scale);print(args.output)
    elif args.command == "model-metrics":
        print(json.dumps(model_metrics(args.model),indent=2))
    elif args.command == "palette":
        crop=tuple(map(int,args.crop.split(","))) if args.crop else None
        if crop and len(crop)!=4:raise ValueError("--crop requires x,y,width,height")
        print(json.dumps(extract_palette(args.image,args.colors,crop,args.remove_background,args.background_threshold),indent=2))
    else:
        result=quality_gate(args.model,args.texture,args.identifier);print(json.dumps(result,indent=2))
        if not result["passed"]:raise SystemExit(1)


if __name__ == "__main__":
    main()
