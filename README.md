# Cursefall

Cursefall is a Minecraft Bedrock add-on with 100 permanent daily curses.

## Source layout

This repository is the Behavior Pack root, matching the Coherence add-on layout:

- `manifest.json` — Behavior Pack manifest
- `scripts/main.js` — daily selector and original curse logic
- `scripts/extended.js` — detailed curses 51–100 and special attack systems
- `entities/` — custom mobs and readable vanilla overrides for native projectile curses
- `items/` and `recipes/` — the craftable Mutant Sigil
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

For focused testing, use `/scriptevent cursefall:activate <1-100>` and
`/scriptevent cursefall:deactivate <1-100>` as an operator.

Version 2.1 adds the concept-matched Mutant geometry, physical Dragon Rift Orbs,
physical Wither Soul Lances, lifecycle-safe maximum weapon enchantments, and a
native randomized Snow Golem turret that visibly targets players.

Version 2.2 adds amphibious jumping navigation to every custom mob, verification-based
bow/crossbow enchantment enforcement, expanded concept geometry for the Mutant, and
the living-metal/high-detail texture pass for Possessed Armor and the Void Skeleton.
