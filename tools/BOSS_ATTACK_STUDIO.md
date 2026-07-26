# Boss Attack Studio

`tools/boss_attack_studio.py` is the reusable Cursefall boss-pattern generator.
It turns a data library of attacks into:

- `scripts/boss_attack_patterns.generated.js`
- `resource_pack/animations/boss_attack_patterns.animation.json`
- `build/boss_attack_patterns.json`
- `build/boss_attack_patterns.md`
- `build/boss_attack_timeline.png`

The generated JavaScript is installed from `scripts/main.js`, and `build-addon.ps1`
runs the generator before packaging.

## Current library

- 28 boss attack patterns
- 6 reusable detailed animation timelines
- 11 boss/entity families covered:
  - Mutant
  - Astraeus
  - Helion
  - Lunaris
  - Boon Master
  - Pillager King
  - Pillager Commando
  - Pillager Hulkguard
  - Wither
  - Ender Dragon
  - Warden

## Commands

```powershell
python tools/boss_attack_studio.py
python tools/boss_attack_studio.py --check
python tools/boss_attack_studio.py --list
python tools/test_boss_attack_studio.py
```

## Pattern model

Each pattern is data:

- `id`: stable unique id.
- `boss`: entity identifier to attach the pattern to.
- `label`: review/report name.
- `cooldown`: global boss-studio cooldown in ticks.
- `animation`: one of the generated animation names.
- `phase`: `all` or `enraged`.
- `steps`: timed operations.

Supported operations:

- `sound`
- `ring_particles`
- `target_markers`
- `shockwave`
- `dash`
- `ring_projectiles`
- `fan_projectiles`
- `beam_burst`
- `meteor_ring`
- `pull_players`
- `target_effect`
- `summon_ring`

The validator checks operation names, required fields, sorted timing, cooldown
length, projectile ids, summon entity ids, and unreasonable counts.

## Design rule

Edit `tools/boss_attack_studio.py`, not the generated JS. The generated runtime
uses one global cooldown per boss, so a boss cannot machine-gun multiple studio
patterns at once.
