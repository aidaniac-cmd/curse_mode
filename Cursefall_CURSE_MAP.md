# Cursefall implementation map

| # | Curse | Bedrock implementation |
|---:|---|---|
| 1 | Pillagers shoot fireworks | Native Pillager ranged AI physically fires firework rockets from its weapon. |
| 2 | Charged creepers | New creepers receive Bedrock's charged-creeper event. |
| 3 | Poison spiders | Spider and cave-spider melee hits add Poison. |
| 4 | Blaze artillery | Native Blaze ranged AI replaces its small-fireball shooter with ghast fireballs. |
| 5 | Equipped zombies | Zombies, husks, and drowned gain an additional equipment roll worth 50% of the vanilla baseline opportunity. |
| 6 | Hostile farm animals | Cows, pigs, and chickens pursue nearby players and deal scripted contact damage. |
| 7 | Triple-shot skeletons | Native Skeleton ranged AI physically fires three-arrow bursts at 0.18-second intervals. |
| 8 | Giant zombies | 10% of spawned zombies are replaced by a two-times-scale zombie with 60 health and a UV-correct custom texture. |
| 9 | Netherite wither skeletons | Wither skeleton main-hand equipment is replaced with a netherite sword. |
| 10 | Piglin brute disarm | A brute hit consumes a held/offhand totem first, or destroys a held/offhand shield; base hit damage is untouched. |
| 11 | Stronger husks | Husk melee hits add 20% of their base attack damage. |
| 12 | Drowned steal air | A drowned hit deals drowning-type damage and shows an air-loss warning; see API limitation in the install guide. |
| 13 | Strays on frozen ground | On ice or snow, stray damage doubles and native ranged AI fires at half the normal interval. |
| 14 | Possessed armor | Rare night-spawn monster with 100 health, about 1.5x zombie damage, UV-correct plate texture, metallic hit sound, and a two-minute 20% contact-damage vulnerability. |
| 15 | Armored horde | Hostile mobs with equipment slots get a 20% additional armor roll. |
| 16 | Oozing slimes | Slime melee hits apply Oozing for eight seconds. |
| 17 | Burning magma cubes | Magma-cube contact ignites players for five seconds. |
| 18 | Dragon-shot ghasts | Native Ghast ranged AI physically fires dragon fireballs. |
| 19 | Void skeleton | Rare skeleton with a UV-correct void texture and native wither-skull shooter. |
| 20 | Potion-barrage witches | Native Witch ranged AI physically throws four splash potions per barrage. |
| 21 | Lightning tridents | A trident-equipped drowned calls lightning at the player on a melee hit. |
| 22 | Sunproof undead | Zombies and skeleton variants continuously receive hidden Fire Resistance. |
| 23 | Spider charge | Spiders and cave spiders receive a strong opening lunge, with a per-spider engagement cooldown. |
| 24 | Night undead bonus | Undead melee hits add one point of damage at night. |
| 25 | No natural regeneration | Sets `naturalregeneration` to false permanently until the pack is reset. |
| 26 | +10% hostile spawns | At night, each ordinary hostile spawn has a 10% chance to create one guarded duplicate. |
| 27 | Teleporting silverfish | After hitting a player, silverfish teleport to a random point around them with portal particles. |
| 28 | Blinding endermites | Endermite hits apply Blindness for six seconds. |
| 29 | Rotting Touch | Zombie, husk, drowned, and zombie-villager hits apply Hunger II for eight seconds. |
| 30 | Cave Fever | Cave-spider hits apply Nausea for eight seconds. |
| 31 | Phantom Drain | Phantom hits apply Weakness II for ten seconds. |
| 32 | Vex Hex | Vex hits apply Blindness for four seconds. |
| 33 | Ravager Quake | Ravager hits launch players strongly away from the ravager. |
| 34 | Grudge Goats | Goats pursue nearby players with scripted lunges and five-damage contact attacks. |
| 35 | Royal Venom | Bee stings apply Poison II for eight seconds. |
| 36 | Wolf Moon | At night, wolves pursue nearby players and deal scripted contact damage. |
| 37 | Frostbite | Players standing on ice or snow receive Slowness II. |
| 38 | Nether Fever | Players in the Nether continuously receive Weakness. |
| 39 | Ender Sickness | Enderman hits apply Nausea for ten seconds. |
| 40 | Heavy Shell | Shulker attacks apply Levitation II for eight seconds. |
| 41 | Guardian Fatigue | Guardian and elder-guardian attacks apply Mining Fatigue II. |
| 42 | Elder Aura | Players near elder guardians continuously receive Weakness. |
| 43 | Warden's Echo | Players near wardens continuously receive Darkness. |
| 44 | Withering Blades | Wither-skeleton hits apply Wither II for ten seconds. |
| 45 | Flame Arrows | Skeleton and stray attacks ignite players for four seconds. |
| 46 | Swift Fuse | Creepers near a player continuously receive Speed II. |
| 47 | Raider Recovery | Pillagers near a player continuously regenerate health. |
| 48 | Famine | All players continuously receive Hunger. |
| 49 | Brittle Bones | Player fall damage receives an additional 50% magic-damage hit. |
| 50 | Ender Dread | Players in the End are periodically blinded. |

## Daily-choice state flow

```text
New Minecraft day
        |
        v
Remove active curses from pool -> shuffle -> save three offers
        |
        v
Choose exactly one random online player -> lock chooser name
        |
        +-- player leaves --> assign one new random online player
        |
        v
Player chooses one -> save permanently -> clear offer -> wait for next day
```
