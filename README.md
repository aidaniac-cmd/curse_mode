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
- `tools/minecraft_asset_studio.py` — Asset Studio model/texture compiler, renderer, palette extractor, and quality gate
- `tools/boss_attack_studio.py` — Boss Attack Studio pattern/animation generator for detailed reusable boss attacks
- `tools/asset_specs/` — schema-backed 64×64 mob authoring specifications
- `tools/validate_pillager_quality.py` — mandatory concept-review and production-art checks
- `Cursefall_CURSE_MAP.md` — implementation notes for all 50 curses

## Native projectile curses

Triple Tap, Potion Storm, Heavy Artillery, Dragon Breath, and Rocket Raiders use
Bedrock `minecraft:shooter` plus `minecraft:behavior.ranged_attack`. The mobs perform
their normal aiming, charging, and throwing behavior and physically fire each projectile.

## Build

Run `./build-addon.ps1`. It validates the source, rebuilds the textures, and replaces
`Cursefall.mcaddon`. No versioned build folders are created.

### Minecraft Asset Studio

Asset Studio owns the custom pillager model and texture pipeline. It provides canonical
box UVs, deliberate UV reuse, seam-aware material painting, vanilla illager anatomy,
role-specific palettes, concept-palette extraction, front/isometric/four-view rendering,
labeled atlas debugging, deterministic compilation, and strict 64×64 quality gates.

Every addon build regenerates the five pillagers and fails if any model or texture
regresses. Review outputs are written to `build/pillager-concept-review.png`,
`build/pillager-quality.json`, and `build/pillager_review/`.

### Boss Attack Studio

Boss Attack Studio generates `scripts/boss_attack_patterns.generated.js`,
`resource_pack/animations/boss_attack_patterns.animation.json`, and review reports
for reusable boss attacks. The current library includes 28 timed patterns and 6
detailed animation timelines across the Mutant, celestial bosses, raid bosses,
Wither, Ender Dragon, and Warden. Use `python tools/boss_attack_studio.py --check`
or `python tools/boss_attack_studio.py --list` for focused validation.

For focused testing, use `/scriptevent cursefall:activate <1-100>` and
`/scriptevent cursefall:deactivate <1-100>` as an operator.

Version 2.1 adds the concept-matched Mutant geometry, physical Dragon Rift Orbs,
physical Wither Soul Lances, lifecycle-safe maximum weapon enchantments, and a
native randomized Snow Golem turret that visibly targets players.

Version 2.2 adds amphibious jumping navigation to every custom mob, verification-based
bow/crossbow enchantment enforcement, expanded concept geometry for the Mutant, and
the living-metal/high-detail texture pass for Possessed Armor and the Void Skeleton.

## Boon covenant and Boonmaster

Once all 100 curses are active and the Boonmaster has been defeated, a ten-day
covenant begins. Each Minecraft day one player chooses one permanent Boon from
three remaining choices. Every Boon includes its listed advantage and drawback,
and all ten are selected exactly once.

The Boonmaster is a steampunk golem with a brass boiler, plum coat, jade optics,
and a tall mechanical hat. Below half health its head detaches and telegraphs
rapid laser shots while the headless body signals, launches, and lands periodic
area-damage jumps. The implementation concept sheet is
`tools/concept_art/boonmaster_steampunk_concept.png`.

## Final boss: Cursefall, the Fallen Beholder

The Sigil of the Fallen Beholder creates a 65-by-65 block final arena and begins
a three-phase encounter. Phase one is a fast player-sized black-blade duelist.
Phase two is a five-block muscular giant with a rotating chest-core beam and a
half-health pair of Mutant reinforcements. Phase three is a stationary upper-body
horror emerging from the arena floor, with telegraphed arm slams, tracking eye
lasers, two-minute random boss summons, 100-damage planet rain, and a mixed
projectile storm.

`tools/build_fallen_beholder.py` deterministically generates all five models
(three phases and two projectiles), their detailed textures, and the sigil icon.
`tools/validate_fallen_beholder.py` renders the three-phase review sheet and
gates silhouettes, attack timings, transformations, planet damage, and item
bindings.

## Multiplayer boss goodie bags

The Wither, Ender Dragon, Mutant, Astraeus, Boonmaster, and final Cursefall
phase award one physical goodie bag to every online player. A one-player server
receives one bag; four online players receive four bags, each dropped at its
recipient's feet. Opening a bag consumes it and grants that boss's reward set.

The Wither and Ender Dragon emblems use the Ring Pouch's three accessory slots.
The Wither Emblem blocks Wither damage and doubles player damage in the Nether.
The Ender Dragon Emblem supports its wearer over the End void in Survival.
Boonmaster's wearable hat rolls a positive level-II effect every minute, while
its detached head fires 15-damage rapid lasers.

Cursefall's rewards include a 100-damage blade (use for leap slam, sneak and
use for a 200-damage dash), the half-second Cursed Cannon barrage, 50-damage
throwing daggers, and Cursed Apples that grant level V beneficial effects for
30 minutes.

`tools/build_reward_items.py` converts the approved reward concept sheet into
native 32x32 sprites and normalizes every bound custom icon to a binary alpha
mask. `tools/validate_item_texture_quality.py` rejects opaque backgrounds,
partial alpha, missing-pixel pinholes, invalid bindings, and unreadable icons.

## Ancient Boon Dungeon overhaul

The jungle dungeon is now a 49-by-49, five-floor complex beneath a visible
25-by-25 ruined surface temple. A broad staircase enters from the open top
gate, and alternating twelve-block stair flights connect every underground
floor. Fifty chests and 108 guards are distributed through the halls and side
rooms before the Boonmaster chamber.

Every chest has independent 25% rolls for the Rubber Duck, Chaotic Gloves, and
Ancient Bow. The Duck negates 5% of incoming attacks, the gloves make melee
hits explode without breaking blocks, and the bow deals double arrow damage.
Eight Cosmic Crystals around an Iron Heart craft a Resistance-II Cosmic Heart.
Eight Doubloons around a Mutant Core craft a Boonmaster Sigil, usable inside
the dungeon to refight the boss in its deepest chamber.

`tools/validate_boon_dungeon.py` gates room size, entrance and stair continuity,
chest and monster density, special-item probabilities, recipes, and the refight
flow. It renders `build/boon-dungeon-layout-review.png`.

## Version 3.6.2 release polish

Cursefall's stationary final phase now uses a fourteen-block clean-panel horror
model with tapered armor, an exposed rib/core cavity, four-eye skull, split jaw,
crown spikes, segmented arms, and articulated claws. The approved production
concept is `tools/concept_art/cursefall_phase3_polished_concept.png`.

Thirteen custom held items now use animated attachables. The Ancient Bow stands
upright, bends both
limbs and pulls its physical string while drawing; the Cursed Cannon and
Cursefall's Blade have dedicated high-detail held geometry. The Cosmos Shield,
Space Gun, Dragon Cannon, Cosmic Crystal, Wither Cannon, Cursed Cannon, and
Cursefall Blade inventory sprites are derived from
`tools/concept_art/polished_arsenal_reference.png`.

The final sigil recipe is six Netherite Ingots around one Doubloon, one Mutant
Core, and one Cosmic Crystal.

The release repair expands this to thirteen physical held models, removes
unsupported attachable Molang, force-loads dungeon chunks throughout staged
construction, and corrects every descending stair orientation. Boss music was
removed entirely in 3.6.2.
