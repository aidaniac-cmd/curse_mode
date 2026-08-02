"""Validate held weapon geometry, attachable animation bindings and bow draw rig."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
weapons = ("wither_cannon", "dragon_cannon", "mutant_mace", "mutants_blade", "helions_blade",
           "space_gun", "shield_of_the_cosmos", "cursed_cannon", "cursefalls_blade", "ancient_bow",
           "boonmaster_head", "throwing_dagger", "cosmic_crystal")
model = json.loads((ROOT / "resource_pack/models/entity/held_weapons.geo.json").read_text(encoding="utf-8-sig"))
identifiers = {g["description"]["identifier"]: g for g in model["minecraft:geometry"]}
animation_text = (ROOT / "resource_pack/animations/held_weapons.animation.json").read_text(encoding="utf-8-sig")
errors = []
for name in weapons:
    attach_path = ROOT / "resource_pack/attachables" / f"{name}.attachable.json"
    if not attach_path.exists():
        errors.append(f"{name}: missing attachable")
        continue
    attach = json.loads(attach_path.read_text(encoding="utf-8-sig"))["minecraft:attachable"]["description"]
    if attach.get("geometry", {}).get("default") != f"geometry.cursefall.{name}":
        errors.append(f"{name}: bad geometry binding")
    if f"geometry.cursefall.{name}" not in identifiers:
        errors.append(f"{name}: missing geometry")
    if not attach.get("scripts", {}).get("animate"):
        errors.append(f"{name}: no animation script")
    for animation in attach.get("animations", {}).values():
        if animation not in animation_text:
            errors.append(f"{name}: missing {animation}")
bow = identifiers.get("geometry.cursefall.ancient_bow", {})
bones = {bone["name"] for bone in bow.get("bones", [])}
if not {"upper_limb", "lower_limb", "upper_string", "lower_string"}.issubset(bones):
    errors.append("ancient_bow: incomplete draw rig")
if "q.is_using_item" not in (ROOT / "resource_pack/attachables/ancient_bow.attachable.json").read_text(encoding="utf-8"):
    errors.append("ancient_bow: draw is not connected to item use")
for name in weapons:
    text = (ROOT / "resource_pack/attachables" / f"{name}.attachable.json").read_text(encoding="utf-8")
    if "q.is_swinging" in text:
        errors.append(f"{name}: unsupported attachable swing query")
if errors:
    raise SystemExit("Held weapon validation failed:\n" + "\n".join(errors))
print(f"Validated {len(weapons)} animated held weapons, including Ancient Bow draw rig.")
