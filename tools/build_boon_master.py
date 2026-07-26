"""Build the steampunk golem Boonmaster from deterministic Bedrock cuboids."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "resource_pack/models/entity/boon_master.geo.json"


def cube(origin, size, inflate=0, pivot=None, rotation=None):
    result = {"origin": origin, "size": size, "uv": [0, 0]}
    if inflate:
        result["inflate"] = inflate
    if pivot is not None:
        result["pivot"] = pivot
    if rotation is not None:
        result["rotation"] = rotation
    return result


def bone(name, pivot, cubes=None, parent=None):
    result = {"name": name, "pivot": pivot}
    if parent:
        result["parent"] = parent
    if cubes:
        result["cubes"] = cubes
    return result


bones = [
    bone("root", [0, 0, 0]),
    bone("body", [0, 26, 0], [
        cube([-9, 18, -6], [18, 18, 12], .18),
        cube([-10, 29, -5.5], [20, 6, 11], .12),
        cube([-8.5, 14, -5.5], [17, 5, 11], .08),
        cube([-4.5, 23, -7.1], [9, 9, 2.2], .12),
        cube([-2.5, 25, -8], [5, 5, 1.2], .05),
        cube([-8, 12, -5], [7, 7, 10], .04),
        cube([1, 12, -5], [7, 7, 10], .04),
    ], "root"),
    bone("coat", [0, 18, 4], [
        cube([-9.5, 16, 5.3], [19, 19, 2], .08),
        cube([-8.5, 8, 4.8], [7.5, 10, 2], .06, [0, 18, 5], [0, 0, -5]),
        cube([1, 8, 4.8], [7.5, 10, 2], .06, [0, 18, 5], [0, 0, 5]),
        cube([-9.8, 17, -6.4], [3, 17, 1.4], .04),
        cube([6.8, 17, -6.4], [3, 17, 1.4], .04),
    ], "body"),
    bone("boiler", [0, 27, 5], [
        cube([-5, 21, 5], [10, 13, 5], .12),
        cube([-2, 34, 6.5], [4, 5, 3]),
        cube([-7, 27, 6], [2, 6, 3]),
        cube([5, 27, 6], [2, 6, 3]),
    ], "body"),
    bone("head", [0, 39, 0], [
        cube([-6.5, 35, -5.5], [13, 11, 11], .15),
        cube([-5.5, 36, -6.3], [11, 7, 1.4], .05),
        cube([-2.7, 38, -7.2], [5.4, 5.4, 1.5], .12),
        cube([-1.3, 39.4, -7.8], [2.6, 2.6, 1], .06),
        cube([-7.2, 38, -1.8], [2, 5, 3.6]),
        cube([5.2, 38, -1.8], [2, 5, 3.6]),
    ], "body"),
    bone("hat", [0, 46, 0], [
        cube([-8, 45.5, -7], [16, 2, 14], .08),
        cube([-6, 47, -5], [12, 10, 10], .12),
        cube([-6.3, 48, -5.3], [12.6, 2.4, 10.6], .05),
        cube([-5.5, 55.8, -4.5], [11, 2, 9], .05),
        cube([-7.2, 50.5, -5.8], [2, 4, 2]),
        cube([5.2, 50.5, -5.8], [2, 4, 2]),
    ], "head"),
    bone("rightShoulder", [-10, 33, 0], [
        cube([-15, 28, -6], [8, 9, 12], .22),
        cube([-14, 35, -4], [6, 3, 8], .08),
    ], "body"),
    bone("leftShoulder", [10, 33, 0], [
        cube([7, 28, -6], [8, 9, 12], .22),
        cube([8, 35, -4], [6, 3, 8], .08),
    ], "body"),
    bone("rightArm", [-11, 31, 0], [
        cube([-16, 16, -5], [9, 15, 10], .12),
        cube([-16.5, 10, -5.5], [10, 8, 11], .18),
        cube([-14.5, 17, -6.1], [6, 8, 1.5]),
        cube([-17, 7, -6], [11, 5, 12], .14),
    ], "rightShoulder"),
    bone("leftArm", [11, 31, 0], [
        cube([7, 16, -5], [9, 15, 10], .12),
        cube([6.5, 10, -5.5], [10, 8, 11], .18),
        cube([8.5, 17, -6.1], [6, 8, 1.5]),
        cube([6, 7, -6], [11, 5, 12], .14),
    ], "leftShoulder"),
    bone("rightLeg", [-5, 18, 0], [
        cube([-9, 5, -5], [8, 14, 10], .13),
        cube([-8, 8, -6.2], [6, 8, 1.6]),
        cube([-9.5, 0, -7], [9.5, 7, 13], .2),
        cube([-8, 14, 5], [6, 3, 3]),
    ], "root"),
    bone("leftLeg", [5, 18, 0], [
        cube([1, 5, -5], [8, 14, 10], .13),
        cube([2, 8, -6.2], [6, 8, 1.6]),
        cube([0, 0, -7], [9.5, 7, 13], .2),
        cube([2, 14, 5], [6, 3, 3]),
    ], "root"),
]

geometry = {
    "format_version": "1.12.0",
    "minecraft:geometry": [{
        "description": {
            "identifier": "geometry.cursefall.boon_master",
            "texture_width": 512,
            "texture_height": 512,
            "visible_bounds_width": 5.2,
            "visible_bounds_height": 6.2,
            "visible_bounds_offset": [0, 2.7, 0],
        },
        "bones": bones,
    }],
}

OUTPUT.write_text(json.dumps(geometry, indent=2) + "\n", encoding="utf-8")
print("Built steampunk golem Boonmaster with detachable head, top hat, boiler, coat, and piston limbs.")
