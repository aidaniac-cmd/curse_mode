# Cursefall

Cursefall is a Minecraft Bedrock add-on with 50 permanent daily curses.

## Source layout

This repository is the Behavior Pack root, matching the Coherence add-on layout:

- `manifest.json` — Behavior Pack manifest
- `scripts/main.js` — daily selector and scripted curse logic
- `entities/` — custom mobs and readable vanilla overrides for native projectile curses
- `spawn_rules/` — custom mob spawning
- `resource_pack/` — complete Resource Pack source
- `tools/build_textures.py` — deterministic 64x32 UV texture builder
- `build-addon.ps1` — creates the single current `Cursefall.mcaddon`
- `Cursefall_CURSE_MAP.md` — implementation notes for all 50 curses

## Native projectile curses

Triple Tap, Potion Storm, Heavy Artillery, Dragon Breath, and Rocket Raiders use
Bedrock `minecraft:shooter` plus `minecraft:behavior.ranged_attack`. The mobs perform
their normal aiming, charging, and throwing behavior and physically fire each projectile.

## Build

Run `./build-addon.ps1`. It validates the source, rebuilds the textures, and replaces
`Cursefall.mcaddon`. No versioned build folders are created.
