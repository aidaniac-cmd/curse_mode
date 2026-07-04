# Cursefall implementation map

| # | Curse | Bedrock implementation |
|---:|---|---|
| 1 | Pillagers shoot fireworks | Native Pillager ranged AI physically fires firework rockets from its weapon. |
| 2 | Charged creepers | New creepers receive Bedrock's charged-creeper event. |
| 3 | Poison spiders | Spider and cave-spider melee hits add Poison. |
| 4 | Blaze artillery | Native Blaze ranged AI replaces its small-fireball shooter with ghast fireballs. |
| 5 | Equipped zombies | Zombies, husks, and drowned have a visible 50% chance to receive two to four iron armor pieces. |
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
| 51 | Chicken Nursery | Baby zombies are mounted onto newly spawned chickens. |
| 52 | Shield Rush | 5% of zombies receive shields, defensive dash windows, impact damage, and a three-second stun. |
| 53 | Dragon Arsenal | Void Dive telegraphs an eight-block shockwave, Rift Ring collapses twelve physical orbs inward, and Ender Barrage fires nine predictive Rift Orbs. |
| 54 | Perfect Draw | Eligible bow mobs are checked continuously and receive Power V, Punch II, Flame I, and Unbreaking III if vanilla equipment initialization replaces their weapon. |
| 55 | Titanic Dead | Giant zombie damage is tripled and movement is increased by 20%. |
| 56 | Relentless Armor | Possessed Armor doubles its speed and applies armor-bypassing magic follow-up damage. |
| 57 | Cruel Trials | Enemies detected near Trial Spawners gain Strength, Resistance, and Regeneration. |
| 58 | Dragon Vitality | A native component group raises Dragon health from 200 to 600. |
| 59 | Hostile Ascension | Hostiles gain approximately 15% maximum health and 15% attack damage. |
| 60 | Desert Carapace | Husks and Parched skeletons recover half of incoming nonlethal damage. |
| 61 | Armored Jockeys | Hostile riders detected beside valid mounts receive two to four iron armor pieces. |
| 62 | Executioner Axes | Hostile axe hits add 3 damage. |
| 63 | DEADLY: THE MUTANT | Unlocks the Mutant Sigil and a concept-matched asymmetric boss whose health, damage, speed, resistance, and attack cadence scale with every active curse. |
| 64 | Cold Fleece | Sheep trigger their native sheared state on spawn. |
| 65 | Perfect Mechanisms | Crossbow wielders are checked continuously and receive Quick Charge III, Multishot I, and Unbreaking III. |
| 66 | Drowned Arsenal | Drowned main-hand equipment is replaced with a trident. |
| 67 | Shulker Malaise | A three-block aura continuously applies Weakness and Blindness. |
| 68 | Endborn Fury | Endermen, endermites, shulkers, and the Dragon deal double damage. |
| 69 | Loyal Violence | Wolf and golem damage is doubled. |
| 70 | Chaos Turrets | Native Snow Golem ranged AI attacks every 0.1 seconds using a randomized projectile group. |
| 71 | Abundant Life | Passive-mob maximum health is doubled through persistent Health Boost. |
| 72 | Guardian Hearts | Wolves and both golem types receive double health. |
| 73 | Splitting Edge | Every axe wielder adds 3 damage; it stacks with Executioner Axes. |
| 74 | Skitterstep | Spider variants receive persistent Speed. |
| 75 | Certain Critical | Every hostile hit receives a guaranteed 50% critical bonus. |
| 76 | Bone and Powder | Skeletons and creepers deal proximity contact damage. |
| 77 | Worldbreaker | Pursuing Wardens remove nearby non-bedrock obstruction blocks. |
| 78 | Wither Arsenal | Soul Cage closes ten physical lances inward, Skull Rain launches 12–18 overhead lances, and Withering Rush ends in a five-lance fan. |
| 79 | Wither Vitality | A native component group raises Wither health to 1,800. |
| 80 | Boss Enrage | Bosses below half health gain Speed, Strength, and doubled special-pattern cadence. |
| 81 | Permafrost Guardians | Snow golems gain triple health and persistent Fire Resistance, disabling heat damage. |
| 82 | Illager Supremacy | Illager-family attacks gain 25% damage. |
| 83 | Nature Bites Back | Passive-mob attacks deal double damage. |
| 84 | Emerald Rot | Zombie villagers gain Strength and drop one to three emeralds. |
| 85 | Ram Fleece | Sheep lunge toward nearby players and deal contact damage. |
| 86 | Black Plate | 65% of wither skeletons receive two to four armor pieces. |
| 87 | Gilded Legions | Piglin variants receive full golden armor. |
| 88 | Deep Strength | Hostiles below Y -60 gain double health and double damage. |
| 89 | Bloodfed Ravagers | Successful Ravager attacks restore 6 health. |
| 90 | Ghast Salvo | Native Ghast AI fires four-shot barrages with a layered custom sound event. |
| 91 | Armed Infants | Baby zombies receive a random sword or axe. |
| 92 | Blood Bats | Bats pursue, lunge, and bite nearby players. |
| 93 | Mutant Reinforcements | At half health the Mutant summons four fully equipped netherite giants. |
| 94 | Nothing | Intentionally has no gameplay effect. |
| 95 | Dense Magma | Magma cubes receive a one-point damage buffer. |
| 96 | Enderman Gaze | Precise sustained eye contact deals 1 magic damage per second. |
| 97 | Hardened Silverfish | Silverfish receive a three-point damage buffer. |
| 98 | Witch Vitality | Witch maximum health is doubled. |
| 99 | Polar Fury | Polar bear damage is doubled. |
| 100 | Forged Reflexes | Native Iron Golem melee cooldown is reduced to 0.5 seconds. |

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
