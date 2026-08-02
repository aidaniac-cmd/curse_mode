"""Gate every Cursefall failure signature observed in the Bedrock content log."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
errors = []

for path in (ROOT / "resource_pack/attachables").glob("*.attachable.json"):
    text = path.read_text(encoding="utf-8-sig")
    if "q.is_swinging" in text:
        errors.append(f"{path.name}: unsupported query.is_swinging")

dungeon = (ROOT / "scripts/jungle_dungeons.js").read_text(encoding="utf-8-sig")
for marker in ("tickingarea add circle", "chunksReady", "tickingarea remove",
               "const facing = descendingSouth ? 3 : 2", '"weirdo_direction"=3'):
    if marker not in dungeon:
        errors.append(f"dungeon: missing {marker}")

raid = (ROOT / "scripts/ascended_raids.js").read_text(encoding="utf-8-sig")
for line in raid.splitlines():
    if "applyDamage(" in line and "damagingEntity:" in line and "cause:" not in line:
        errors.append(f"raid: damage options missing cause: {line.strip()}")

sounds = json.loads((ROOT / "resource_pack/sounds/sound_definitions.json").read_text(encoding="utf-8-sig"))
for name, definition in sounds["sound_definitions"].items():
    if name.startswith("cursefall.music."):
        errors.append(f"music: removed boss event still registered: {name}")
if (ROOT / "scripts/boss_music.js").exists() or any((ROOT / "resource_pack/sounds/cursefall").glob("music_*")):
    errors.append("music: removed boss-music files still exist")

if errors:
    raise SystemExit("Content-log regression validation failed:\n" + "\n".join(errors))
print("Validated Bedrock content-log regressions and confirmed boss music is fully removed.")
