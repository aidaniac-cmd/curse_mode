"""Validate Cursefall client entity bindings before packaging.

Bedrock often fails quietly when a client entity points at a missing custom
animation, geometry, or texture. This catches those mistakes during the build.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RP = ROOT / "resource_pack"

VANILLA_TEXTURES = {
    "textures/entity/fireworks",
    "textures/entity/wither_boss",
    "textures/entity/wither_boss/wither",
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def collect_animations() -> set[str]:
    found: set[str] = set()
    for path in (RP / "animations").glob("*.json"):
        found.update(load_json(path).get("animations", {}).keys())
    return found


def collect_geometries() -> set[str]:
    found: set[str] = set()
    for path in (RP / "models" / "entity").glob("*.geo.json"):
        for geometry in load_json(path).get("minecraft:geometry", []):
            identifier = geometry.get("description", {}).get("identifier")
            if identifier:
                found.add(identifier)
    return found


def texture_exists(reference: str) -> bool:
    if reference in VANILLA_TEXTURES:
        return True
    return (RP / f"{reference}.png").exists() or (RP / f"{reference}.tga").exists()


def main() -> None:
    animations = collect_animations()
    geometries = collect_geometries()
    errors: list[str] = []
    checked = 0

    for path in sorted((RP / "entity").glob("*.json")):
        description = load_json(path).get("minecraft:client_entity", {}).get("description", {})
        name = path.name
        for key, reference in description.get("animations", {}).items():
            checked += 1
            if isinstance(reference, str) and reference.startswith("animation.cursefall.") and reference not in animations:
                errors.append(f"{name}: animation '{key}' references missing {reference}")
        for key, reference in description.get("geometry", {}).items():
            checked += 1
            if isinstance(reference, str) and reference.startswith("geometry.cursefall.") and reference not in geometries:
                errors.append(f"{name}: geometry '{key}' references missing {reference}")
        for key, reference in description.get("textures", {}).items():
            checked += 1
            if isinstance(reference, str) and reference.startswith("textures/") and not texture_exists(reference):
                errors.append(f"{name}: texture '{key}' references missing {reference}.png")

    if errors:
        raise SystemExit("Resource binding validation failed:\n" + "\n".join(errors))
    print(f"Validated {checked} client entity animation, geometry, and texture bindings.")


if __name__ == "__main__":
    main()
