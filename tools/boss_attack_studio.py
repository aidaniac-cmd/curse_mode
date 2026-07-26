"""Boss Attack Studio: generate reusable Cursefall boss attack patterns.

The goal is to keep complex boss attacks data-driven instead of scattering
handwritten timing chains across scripts. The generated runtime is plain
Bedrock Script API JavaScript, and the animation output is standard RP JSON.
"""
from __future__ import annotations

import json
import argparse
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SCRIPT_OUT = ROOT / "scripts/boss_attack_patterns.generated.js"
ANIM_OUT = ROOT / "resource_pack/animations/boss_attack_patterns.animation.json"
REPORT_OUT = ROOT / "build/boss_attack_patterns.json"
MD_OUT = ROOT / "build/boss_attack_patterns.md"
TIMELINE_OUT = ROOT / "build/boss_attack_timeline.png"


BONES = ("body", "head", "rightArm", "leftArm", "rightLeg", "leftLeg")
CUSTOM_ENTITIES = {
    path.stem for path in (ROOT / "entities").glob("*.json")
} | {
    "wither_soul_lance", "dragon_rift_orb", "celestial_laser", "helion_fireball"
}
VANILLA_ENTITIES = {
    "minecraft:arrow", "minecraft:wither", "minecraft:ender_dragon", "minecraft:warden",
    "minecraft:vindicator", "minecraft:ravager", "minecraft:witch", "minecraft:skeleton",
}
PROJECTILE_IDS = {
    "minecraft:arrow", "cursefall:wither_soul_lance", "cursefall:dragon_rift_orb",
    "cursefall:celestial_laser", "cursefall:helion_fireball",
}
OP_REQUIREMENTS = {
    "sound": {"sound"},
    "ring_particles": {"particle", "radius", "count"},
    "target_markers": {"particle", "radius", "count"},
    "shockwave": {"radius", "damage"},
    "dash": {"strength"},
    "ring_projectiles": {"projectile", "count", "radius"},
    "fan_projectiles": {"projectile", "count", "spread"},
    "beam_burst": {"projectile", "count"},
    "meteor_ring": {"projectile", "count", "radius"},
    "pull_players": {"radius", "strength"},
    "target_effect": {"effect", "duration"},
    "summon_ring": {"entity", "count", "radius"},
}


def anim(name: str, length: float, frames: dict[str, list[list[float] | tuple[float, list[float]]]]) -> tuple[str, dict]:
    bones = {}
    for bone, values in frames.items():
        keyed = {}
        for item in values:
            if len(item) == 2 and isinstance(item[0], (int, float)):
                t, rot = item
            else:
                raise ValueError(f"Bad frame in {name}:{bone}")
            keyed[f"{float(t):.2f}".rstrip("0").rstrip(".")] = rot
        bones[bone] = {"rotation": keyed}
    return f"animation.cursefall.boss_studio.{name}", {"animation_length": length, "bones": bones}


def attack(
    id: str,
    boss: str,
    label: str,
    cooldown: int,
    animation: str,
    steps: list[dict],
    phase: str = "all",
    *,
    max_distance: float | None = None,
    min_distance: float | None = None,
) -> dict:
    pattern = {
        "id": id,
        "boss": boss,
        "label": label,
        "cooldown": cooldown,
        "animation": animation,
        "phase": phase,
        "steps": steps,
    }
    if max_distance is not None:
        pattern["max_distance"] = max_distance
    if min_distance is not None:
        pattern["min_distance"] = min_distance
    return pattern


ANIMS = dict([
    anim("earthbreaker_slam", 1.25, {
        "body": [(0, [0, 0, 0]), (.35, [22, 0, 0]), (.72, [-18, 0, 0]), (1.25, [0, 0, 0])],
        "rightArm": [(0, [0, 0, 0]), (.35, [-160, 22, 8]), (.72, [72, -10, 0]), (1.25, [0, 0, 0])],
        "leftArm": [(0, [0, 0, 0]), (.35, [-160, -22, -8]), (.72, [72, 10, 0]), (1.25, [0, 0, 0])],
        "head": [(0, [0, 0, 0]), (.35, [-18, 0, 0]), (.72, [14, 0, 0]), (1.25, [0, 0, 0])],
    }),
    anim("starfall_cast", 1.8, {
        "body": [(0, [0, 0, 0]), (.45, [-10, 0, 0]), (1.2, [8, 0, 0]), (1.8, [0, 0, 0])],
        "rightArm": [(0, [0, 0, 0]), (.45, [-95, 0, -28]), (1.2, [-130, 0, -42]), (1.8, [0, 0, 0])],
        "leftArm": [(0, [0, 0, 0]), (.45, [-95, 0, 28]), (1.2, [-130, 0, 42]), (1.8, [0, 0, 0])],
        "head": [(0, [0, 0, 0]), (.45, [-20, 0, 0]), (1.2, [-32, 0, 0]), (1.8, [0, 0, 0])],
    }),
    anim("blade_dash", 0.95, {
        "body": [(0, [0, 0, 0]), (.25, [28, 0, 0]), (.6, [8, 0, 0]), (.95, [0, 0, 0])],
        "rightArm": [(0, [0, 0, 0]), (.25, [-145, -18, 8]), (.6, [35, 72, 0]), (.95, [0, 0, 0])],
        "leftArm": [(0, [0, 0, 0]), (.25, [35, 0, -12]), (.6, [-40, -25, -10]), (.95, [0, 0, 0])],
        "head": [(0, [0, 0, 0]), (.25, [12, 0, 0]), (.95, [0, 0, 0])],
    }),
    anim("lunar_beam", 1.1, {
        "body": [(0, [0, 0, 0]), (.28, [-6, 0, 0]), (.7, [-6, 0, 0]), (1.1, [0, 0, 0])],
        "rightArm": [(0, [0, 0, 0]), (.28, [-78, 0, -10]), (.7, [-92, 0, -6]), (1.1, [0, 0, 0])],
        "leftArm": [(0, [0, 0, 0]), (.28, [-58, 0, 18]), (.7, [-82, 0, 10]), (1.1, [0, 0, 0])],
        "head": [(0, [0, 0, 0]), (.28, [-16, 0, 0]), (1.1, [0, 0, 0])],
    }),
    anim("royal_command", 1.4, {
        "body": [(0, [0, 0, 0]), (.4, [0, 18, 0]), (.9, [0, -18, 0]), (1.4, [0, 0, 0])],
        "rightArm": [(0, [0, 0, 0]), (.4, [-70, -25, 18]), (.9, [-20, 40, 0]), (1.4, [0, 0, 0])],
        "leftArm": [(0, [0, 0, 0]), (.4, [-70, 25, -18]), (.9, [-20, -40, 0]), (1.4, [0, 0, 0])],
        "head": [(0, [0, 0, 0]), (.4, [0, 22, 0]), (.9, [0, -22, 0]), (1.4, [0, 0, 0])],
    }),
    anim("void_vortex", 1.6, {
        "body": [(0, [0, 0, 0]), (.5, [0, 0, 18]), (1.0, [0, 0, -18]), (1.6, [0, 0, 0])],
        "rightArm": [(0, [0, 0, 0]), (.5, [-120, 0, -55]), (1.0, [-40, 0, 40]), (1.6, [0, 0, 0])],
        "leftArm": [(0, [0, 0, 0]), (.5, [-120, 0, 55]), (1.0, [-40, 0, -40]), (1.6, [0, 0, 0])],
        "head": [(0, [0, 0, 0]), (.5, [-12, 0, 0]), (1.6, [0, 0, 0])],
    }),
    anim("boon_ledger_cast", 1.45, {
        "body": [(0, [0, 0, 0]), (.35, [-8, -14, 0]), (.8, [-8, 14, 0]), (1.45, [0, 0, 0])],
        "rightArm": [(0, [0, 0, 0]), (.35, [-92, -28, 22]), (.8, [-118, 12, -8]), (1.45, [0, 0, 0])],
        "leftArm": [(0, [0, 0, 0]), (.35, [-92, 28, -22]), (.8, [-118, -12, 8]), (1.45, [0, 0, 0])],
        "head": [(0, [0, 0, 0]), (.35, [-16, -14, 0]), (.8, [-16, 14, 0]), (1.45, [0, 0, 0])],
    }),
    anim("boon_tithe", 1.2, {
        "body": [(0, [0, 0, 0]), (.3, [14, 0, 0]), (.68, [-20, 0, 0]), (1.2, [0, 0, 0])],
        "rightArm": [(0, [0, 0, 0]), (.3, [-135, -36, 18]), (.68, [42, 28, 0]), (1.2, [0, 0, 0])],
        "leftArm": [(0, [0, 0, 0]), (.3, [-135, 36, -18]), (.68, [42, -28, 0]), (1.2, [0, 0, 0])],
        "head": [(0, [0, 0, 0]), (.3, [-20, 0, 0]), (.68, [18, 0, 0]), (1.2, [0, 0, 0])],
    }),
    anim("boon_balance_due", 1.75, {
        "body": [(0, [0, 0, 0]), (.45, [0, 0, 16]), (.9, [0, 0, -16]), (1.3, [-24, 0, 0]), (1.75, [0, 0, 0])],
        "rightArm": [(0, [0, 0, 0]), (.45, [-105, 0, -52]), (.9, [-105, 0, 52]), (1.3, [58, -18, 0]), (1.75, [0, 0, 0])],
        "leftArm": [(0, [0, 0, 0]), (.45, [-105, 0, 52]), (.9, [-105, 0, -52]), (1.3, [58, 18, 0]), (1.75, [0, 0, 0])],
        "head": [(0, [0, 0, 0]), (.45, [-12, -18, 0]), (.9, [-12, 18, 0]), (1.3, [20, 0, 0]), (1.75, [0, 0, 0])],
    }),
])


PATTERNS = [
    attack("mutant_earthbreaker", "cursefall:mutant", "Earthbreaker Slam", 104, "earthbreaker_slam", [
        {"delay": 0, "op": "sound", "sound": "mob.warden.sonic_boom", "volume": 1.1, "pitch": .65},
        {"delay": 4, "op": "ring_particles", "particle": "minecraft:basic_smoke_particle", "radius": 4, "count": 14},
        {"delay": 10, "op": "ring_particles", "particle": "minecraft:knockback_roar_particle", "radius": 6.5, "count": 18},
        {"delay": 18, "op": "shockwave", "radius": 7.5, "damage": 18, "launch": 1.05, "particle": "minecraft:mob_portal"},
        {"delay": 25, "op": "ring_projectiles", "projectile": "cursefall:wither_soul_lance", "count": 10, "radius": 6.5, "speed": 1.35},
        {"delay": 38, "op": "shockwave", "radius": 4.5, "damage": 9, "launch": .45, "particle": "minecraft:basic_smoke_particle"},
    ]),
    attack("mutant_void_vortex", "cursefall:mutant", "Void Vortex", 136, "void_vortex", [
        {"delay": 0, "op": "sound", "sound": "mob.endermen.stare", "volume": 1.0, "pitch": .7},
        {"delay": 5, "op": "ring_particles", "particle": "minecraft:mob_portal", "radius": 6, "count": 18},
        {"delay": 14, "op": "pull_players", "radius": 12, "strength": 1.15},
        {"delay": 24, "op": "ring_projectiles", "projectile": "cursefall:dragon_rift_orb", "count": 8, "radius": 8, "speed": 1.2},
        {"delay": 36, "op": "shockwave", "radius": 6.5, "damage": 14, "launch": .65, "particle": "minecraft:mob_portal"},
    ], "enraged"),
    attack("astraeus_starfall", "cursefall:astraeus", "Starfall Array", 148, "starfall_cast", [
        {"delay": 0, "op": "sound", "sound": "cursefall.astraeus_charge", "volume": 1.2, "pitch": .72},
        {"delay": 8, "op": "target_markers", "particle": "minecraft:critical_hit_emitter", "radius": 3, "count": 9},
        {"delay": 18, "op": "target_markers", "particle": "minecraft:mob_portal", "radius": 6, "count": 12},
        {"delay": 30, "op": "meteor_ring", "projectile": "cursefall:dragon_rift_orb", "count": 7, "radius": 7, "height": 14, "speed": 1.7},
        {"delay": 62, "op": "shockwave", "radius": 9, "damage": 21, "launch": 1.0, "particle": "minecraft:huge_explosion_emitter"},
    ]),
    attack("astraeus_laser_crown", "cursefall:astraeus", "Laser Crown", 108, "lunar_beam", [
        {"delay": 0, "op": "sound", "sound": "cursefall.celestial_laser", "volume": .8, "pitch": 1.0},
        {"delay": 4, "op": "ring_particles", "particle": "minecraft:critical_hit_emitter", "radius": 4, "count": 12},
        {"delay": 10, "op": "fan_projectiles", "projectile": "cursefall:celestial_laser", "count": 9, "spread": .58, "speed": 2.1},
        {"delay": 24, "op": "fan_projectiles", "projectile": "cursefall:celestial_laser", "count": 7, "spread": .42, "speed": 2.25},
        {"delay": 36, "op": "target_effect", "effect": "slowness", "duration": 45, "amplifier": 0},
    ]),
    attack("helion_solar_lance", "cursefall:helion", "Solar Lance Dash", 84, "blade_dash", [
        {"delay": 0, "op": "sound", "sound": "cursefall.helion_dash", "volume": 1.15, "pitch": 1.05},
        {"delay": 5, "op": "ring_particles", "particle": "minecraft:lava_particle", "radius": 3, "count": 10},
        {"delay": 10, "op": "dash", "strength": 2.35, "lift": .25},
        {"delay": 16, "op": "shockwave", "radius": 4.5, "damage": 15, "launch": .55, "particle": "minecraft:lava_particle"},
        {"delay": 22, "op": "fan_projectiles", "projectile": "cursefall:helion_fireball", "count": 5, "spread": .38, "speed": 1.35},
    ]),
    attack("lunaris_moon_thread", "cursefall:lunaris", "Moon Thread Beam", 66, "lunar_beam", [
        {"delay": 0, "op": "sound", "sound": "cursefall.celestial_laser", "volume": .7, "pitch": 1.35},
        {"delay": 3, "op": "target_markers", "particle": "minecraft:mob_portal", "radius": 2.5, "count": 8},
        {"delay": 9, "op": "beam_burst", "projectile": "cursefall:celestial_laser", "count": 4, "interval": 5, "speed": 2.35},
        {"delay": 31, "op": "target_effect", "effect": "slowness", "duration": 55, "amplifier": 1},
    ]),
    attack("boon_master_tithe_cage", "cursefall:boon_master", "Tithe Cage", 126, "boon_tithe", [
        {"delay": 0, "op": "sound", "sound": "random.anvil_land", "volume": 1.0, "pitch": .7},
        {"delay": 5, "op": "ring_particles", "particle": "minecraft:villager_happy", "radius": 8, "count": 24},
        {"delay": 15, "op": "pull_players", "radius": 12, "strength": 1.1},
        {"delay": 25, "op": "ring_projectiles", "projectile": "cursefall:celestial_laser", "count": 12, "radius": 8, "speed": 1.55},
        {"delay": 38, "op": "target_effect", "effect": "weakness", "duration": 90, "amplifier": 1},
    ]),
    attack("pillager_king_royal_volley", "cursefall:pillager_king", "Royal Volley", 112, "royal_command", [
        {"delay": 0, "op": "sound", "sound": "raid.horn", "volume": 1.1, "pitch": .9},
        {"delay": 5, "op": "ring_particles", "particle": "minecraft:critical_hit_emitter", "radius": 4, "count": 10},
        {"delay": 12, "op": "fan_projectiles", "projectile": "minecraft:arrow", "count": 11, "spread": .7, "speed": 2.0},
        {"delay": 26, "op": "fan_projectiles", "projectile": "minecraft:arrow", "count": 7, "spread": .38, "speed": 2.25},
        {"delay": 34, "op": "summon_ring", "entity": "cursefall:pillager_xbowman", "count": 3, "radius": 7},
    ]),
    attack("wither_soul_cage", "minecraft:wither", "Soul Cage", 118, "void_vortex", [
        {"delay": 0, "op": "sound", "sound": "mob.wither.ambient", "volume": 1.2, "pitch": .65},
        {"delay": 6, "op": "ring_particles", "particle": "minecraft:basic_smoke_particle", "radius": 7.5, "count": 18},
        {"delay": 14, "op": "ring_projectiles", "projectile": "cursefall:wither_soul_lance", "count": 12, "radius": 7.5, "speed": 1.55},
        {"delay": 34, "op": "pull_players", "radius": 9, "strength": .95},
        {"delay": 42, "op": "target_effect", "effect": "wither", "duration": 100, "amplifier": 1},
    ]),
    attack("dragon_rift_bloom", "minecraft:ender_dragon", "Rift Bloom", 138, "starfall_cast", [
        {"delay": 0, "op": "sound", "sound": "mob.enderdragon.growl", "volume": 1.3, "pitch": .72},
        {"delay": 8, "op": "target_markers", "particle": "minecraft:mob_portal", "radius": 5, "count": 12},
        {"delay": 18, "op": "ring_projectiles", "projectile": "cursefall:dragon_rift_orb", "count": 14, "radius": 9, "speed": 1.25},
        {"delay": 42, "op": "shockwave", "radius": 7, "damage": 12, "launch": .8, "particle": "minecraft:mob_portal"},
    ]),
    attack("mutant_bone_barrage", "cursefall:mutant", "Bone Barrage", 86, "royal_command", [
        {"delay": 0, "op": "sound", "sound": "mob.wither.shoot", "volume": 1.0, "pitch": .85},
        {"delay": 4, "op": "ring_particles", "particle": "minecraft:basic_smoke_particle", "radius": 3.5, "count": 8},
        {"delay": 8, "op": "fan_projectiles", "projectile": "cursefall:wither_soul_lance", "count": 7, "spread": .62, "speed": 1.75},
        {"delay": 20, "op": "fan_projectiles", "projectile": "cursefall:wither_soul_lance", "count": 5, "spread": .36, "speed": 1.9},
    ]),
    attack("mutant_rift_pincer", "cursefall:mutant", "Rift Pincer", 100, "starfall_cast", [
        {"delay": 0, "op": "target_markers", "particle": "minecraft:mob_portal", "radius": 5, "count": 10},
        {"delay": 14, "op": "ring_projectiles", "projectile": "cursefall:dragon_rift_orb", "count": 10, "radius": 7, "speed": 1.45},
        {"delay": 34, "op": "target_effect", "effect": "wither", "duration": 80, "amplifier": 0},
    ], "enraged"),
    attack("astraeus_gravity_well", "cursefall:astraeus", "Gravity Well", 116, "void_vortex", [
        {"delay": 0, "op": "sound", "sound": "cursefall.astraeus_charge", "volume": 1.2, "pitch": .55},
        {"delay": 6, "op": "ring_particles", "particle": "minecraft:mob_portal", "radius": 8, "count": 24},
        {"delay": 18, "op": "pull_players", "radius": 14, "strength": 1.7},
        {"delay": 34, "op": "shockwave", "radius": 6.5, "damage": 15, "launch": .35, "particle": "minecraft:mob_portal"},
    ]),
    attack("astraeus_orbital_lances", "cursefall:astraeus", "Orbital Lances", 104, "royal_command", [
        {"delay": 0, "op": "ring_particles", "particle": "minecraft:critical_hit_emitter", "radius": 7, "count": 16},
        {"delay": 12, "op": "ring_projectiles", "projectile": "cursefall:celestial_laser", "count": 16, "radius": 8, "speed": 2.05},
    ]),
    attack("helion_sunburst", "cursefall:helion", "Sunburst", 88, "starfall_cast", [
        {"delay": 0, "op": "sound", "sound": "cursefall.helion_dash", "volume": 1.0, "pitch": 1.25},
        {"delay": 8, "op": "ring_projectiles", "projectile": "cursefall:helion_fireball", "count": 12, "radius": 3.5, "speed": 1.1},
        {"delay": 22, "op": "shockwave", "radius": 5, "damage": 12, "launch": .55, "particle": "minecraft:lava_particle"},
    ]),
    attack("helion_blade_wheel", "cursefall:helion", "Blade Wheel", 66, "blade_dash", [
        {"delay": 0, "op": "dash", "strength": 1.9, "lift": .18},
        {"delay": 8, "op": "fan_projectiles", "projectile": "cursefall:helion_fireball", "count": 3, "spread": .2, "speed": 1.7},
        {"delay": 14, "op": "dash", "strength": 1.35, "lift": .12},
        {"delay": 21, "op": "shockwave", "radius": 3.6, "damage": 11, "launch": .4, "particle": "minecraft:critical_hit_emitter"},
    ]),
    attack("lunaris_eclipse_snare", "cursefall:lunaris", "Eclipse Snare", 82, "void_vortex", [
        {"delay": 0, "op": "ring_particles", "particle": "minecraft:mob_portal", "radius": 4.5, "count": 18},
        {"delay": 12, "op": "target_effect", "effect": "slowness", "duration": 90, "amplifier": 2},
        {"delay": 18, "op": "beam_burst", "projectile": "cursefall:celestial_laser", "count": 4, "interval": 4, "speed": 2.25},
    ]),
    attack("lunaris_crescent_fan", "cursefall:lunaris", "Crescent Fan", 58, "lunar_beam", [
        {"delay": 2, "op": "fan_projectiles", "projectile": "cursefall:celestial_laser", "count": 5, "spread": .7, "speed": 2.15},
        {"delay": 14, "op": "fan_projectiles", "projectile": "cursefall:celestial_laser", "count": 5, "spread": .7, "speed": 2.15},
    ]),
    attack("boon_master_emerald_audit", "cursefall:boon_master", "Emerald Audit", 102, "boon_ledger_cast", [
        {"delay": 0, "op": "sound", "sound": "beacon.activate", "volume": .9, "pitch": .75},
        {"delay": 4, "op": "target_markers", "particle": "minecraft:villager_happy", "radius": 3, "count": 10},
        {"delay": 14, "op": "beam_burst", "projectile": "cursefall:celestial_laser", "count": 5, "interval": 5, "speed": 2.15},
        {"delay": 40, "op": "target_effect", "effect": "mining_fatigue", "duration": 80, "amplifier": 1},
    ]),
    attack("boon_master_balance_due", "cursefall:boon_master", "Balance Due", 148, "boon_balance_due", [
        {"delay": 0, "op": "sound", "sound": "raid.horn", "volume": 1.1, "pitch": .65},
        {"delay": 6, "op": "ring_particles", "particle": "minecraft:mob_portal", "radius": 10, "count": 28},
        {"delay": 18, "op": "pull_players", "radius": 16, "strength": 1.65},
        {"delay": 32, "op": "shockwave", "radius": 7, "damage": 18, "launch": 1.15, "particle": "minecraft:knockback_roar_particle"},
        {"delay": 44, "op": "ring_projectiles", "projectile": "cursefall:dragon_rift_orb", "count": 10, "radius": 7, "speed": 1.4},
    ], "enraged"),
    attack("pillager_king_gold_shock", "cursefall:pillager_king", "Gold Shock", 84, "earthbreaker_slam", [
        {"delay": 0, "op": "sound", "sound": "item.trident.thunder", "volume": 1.0, "pitch": 1.1},
        {"delay": 13, "op": "shockwave", "radius": 6, "damage": 14, "launch": .75, "particle": "minecraft:critical_hit_emitter"},
        {"delay": 19, "op": "target_effect", "effect": "weakness", "duration": 60, "amplifier": 0},
    ]),
    attack("pillager_commando_crossfire", "cursefall:pillager_commando", "Crossfire", 70, "royal_command", [
        {"delay": 0, "op": "sound", "sound": "crossbow.quick_charge.start", "volume": .9, "pitch": 1.0},
        {"delay": 6, "op": "fan_projectiles", "projectile": "minecraft:arrow", "count": 9, "spread": .85, "speed": 2.15},
        {"delay": 16, "op": "fan_projectiles", "projectile": "minecraft:arrow", "count": 7, "spread": .55, "speed": 2.25},
    ]),
    attack("pillager_hulkguard_bulwark", "cursefall:pillager_hulkguard", "Bulwark Quake", 92, "earthbreaker_slam", [
        {"delay": 0, "op": "sound", "sound": "item.shield.block", "volume": 1.2, "pitch": .75},
        {"delay": 12, "op": "shockwave", "radius": 1.75, "damage": 12, "launch": 1.1, "particle": "minecraft:knockback_roar_particle"},
        {"delay": 18, "op": "target_effect", "effect": "slowness", "duration": 45, "amplifier": 1},
    ], max_distance=1.75),
    attack("wither_skull_rain", "minecraft:wither", "Skull Rain", 116, "starfall_cast", [
        {"delay": 0, "op": "target_markers", "particle": "minecraft:basic_smoke_particle", "radius": 6, "count": 10},
        {"delay": 14, "op": "target_markers", "particle": "minecraft:mob_portal", "radius": 8, "count": 12},
        {"delay": 28, "op": "meteor_ring", "projectile": "cursefall:wither_soul_lance", "count": 10, "radius": 7, "height": 12, "speed": 1.75},
    ]),
    attack("wither_black_surge", "minecraft:wither", "Black Surge", 80, "blade_dash", [
        {"delay": 0, "op": "dash", "strength": 1.75, "lift": .2},
        {"delay": 10, "op": "fan_projectiles", "projectile": "cursefall:wither_soul_lance", "count": 5, "spread": .5, "speed": 1.95},
        {"delay": 20, "op": "shockwave", "radius": 4.5, "damage": 11, "launch": .55, "particle": "minecraft:basic_smoke_particle"},
    ]),
    attack("dragon_void_dive", "minecraft:ender_dragon", "Void Dive", 124, "blade_dash", [
        {"delay": 0, "op": "sound", "sound": "mob.enderdragon.flap", "volume": 1.2, "pitch": .85},
        {"delay": 8, "op": "dash", "strength": 1.65, "lift": .35},
        {"delay": 20, "op": "shockwave", "radius": 9, "damage": 18, "launch": 1.2, "particle": "minecraft:mob_portal"},
        {"delay": 31, "op": "ring_projectiles", "projectile": "cursefall:dragon_rift_orb", "count": 9, "radius": 6, "speed": 1.35},
    ]),
    attack("dragon_ender_barrage", "minecraft:ender_dragon", "Ender Barrage", 92, "lunar_beam", [
        {"delay": 2, "op": "fan_projectiles", "projectile": "cursefall:dragon_rift_orb", "count": 9, "spread": .6, "speed": 1.85},
        {"delay": 18, "op": "fan_projectiles", "projectile": "cursefall:dragon_rift_orb", "count": 9, "spread": .6, "speed": 1.85},
    ]),
    attack("warden_echo_burst", "minecraft:warden", "Echo Burst", 112, "earthbreaker_slam", [
        {"delay": 0, "op": "sound", "sound": "mob.warden.sonic_boom", "volume": 1.2, "pitch": .8},
        {"delay": 6, "op": "ring_particles", "particle": "minecraft:knockback_roar_particle", "radius": 5, "count": 16},
        {"delay": 16, "op": "pull_players", "radius": 10, "strength": .8},
        {"delay": 24, "op": "shockwave", "radius": 8, "damage": 16, "launch": .9, "particle": "minecraft:sonic_explosion"},
        {"delay": 34, "op": "target_effect", "effect": "darkness", "duration": 100, "amplifier": 0},
    ]),
]


JS_HEADER = """// Generated by tools/boss_attack_studio.py. Edit the tool, not this file.
import { world, system, EntityDamageCause } from "@minecraft/server";

const PATTERNS = __PATTERNS__;
const safe = fn => { try { return fn(); } catch (e) { if (!["InvalidEntityError","LocationInUnloadedChunkError"].includes(e?.name)) console.warn(`[BossAttackStudio] ${e}`); } };
const valid = e => safe(() => e?.isValid) ?? false;
const cooldown = new Map();
const cursor = new Map();
const key = (e, id) => `${e.id}:${id}`;
const dist = (a,b) => Math.hypot(a.x-b.x,a.y-b.y,a.z-b.z);
const dir = (a,b) => { const dx=b.x-a.x, dy=b.y-a.y, dz=b.z-a.z, m=Math.max(.001,Math.hypot(dx,dy,dz)); return {x:dx/m,y:dy/m,z:dz/m}; };
const targetFor = (boss, range=72) => safe(() => boss.dimension.getPlayers({location:boss.location,maxDistance:range,closest:1})[0]);
const healthRatio = e => safe(() => { const h=e.getComponent("minecraft:health"); return h ? h.currentValue / h.effectiveMax : 1; }) ?? 1;
const ready = (boss, pattern) => { const k=key(boss, "global"), until=cooldown.get(k)||0; if (system.currentTick < until) return false; cooldown.set(k, system.currentTick + pattern.cooldown); return true; };
const animationName = name => `animation.cursefall.boss_studio.${name}`;

function shootAt(owner, projectile, start, point, speed=1.5) { safe(() => {
  const entity = owner.dimension.spawnEntity(projectile, start);
  const component = entity.getComponent("minecraft:projectile");
  const d = dir(start, point);
  component.owner = owner;
  component.shoot({x:d.x*speed,y:d.y*speed,z:d.z*speed},{uncertainty:0});
});}

function playersNear(owner, center, radius) {
  return safe(() => owner.dimension.getPlayers({location:center,maxDistance:radius})) ?? [];
}

function nearbyOpenFloor(dimension, x, y, z) {
  const bx=Math.floor(x), bz=Math.floor(z), centerY=Math.floor(y);
  for (let sy=centerY+3;sy>=centerY-5;sy--) {
    const ground=dimension.getBlock({x:bx,y:sy-1,z:bz});
    const feet=dimension.getBlock({x:bx,y:sy,z:bz});
    const head=dimension.getBlock({x:bx,y:sy+1,z:bz});
    if (ground?.isSolid && !ground.isLiquid && feet && !feet.isSolid && !feet.isLiquid && head && !head.isSolid && !head.isLiquid)
      return {x:bx+.5,y:sy,z:bz+.5};
  }
  return {x,y,z};
}

function executeStep(boss, target, step) { safe(() => {
  if (!valid(boss)) return;
  const center = target && valid(target) ? target.location : boss.location;
  if (step.op === "sound") boss.dimension.playSound(step.sound, boss.location, {volume: step.volume ?? 1, pitch: step.pitch ?? 1});
  if (step.op === "ring_particles") for (let i=0;i<step.count;i++) {
    const a=i*Math.PI*2/step.count;
    boss.dimension.spawnParticle(step.particle, {x:boss.location.x+Math.cos(a)*step.radius,y:boss.location.y+.35,z:boss.location.z+Math.sin(a)*step.radius});
  }
  if (step.op === "target_markers") for (let i=0;i<step.count;i++) {
    const a=i*Math.PI*2/step.count;
    boss.dimension.spawnParticle(step.particle, {x:center.x+Math.cos(a)*step.radius,y:center.y+.15,z:center.z+Math.sin(a)*step.radius});
  }
  if (step.op === "shockwave") {
    boss.dimension.spawnParticle(step.particle ?? "minecraft:basic_smoke_particle", center);
    boss.dimension.playSound("random.explode", center, {volume:1.1,pitch:.7});
    for (const player of playersNear(boss, center, step.radius)) {
      const d=dir(center, player.location);
      player.applyKnockback({x:d.x*1.8,z:d.z*1.8}, step.launch ?? .55);
      player.applyDamage(step.damage, {cause: EntityDamageCause.magic, damagingEntity: boss});
    }
  }
  if (step.op === "dash" && target && valid(target)) {
    const d=dir(boss.location, target.location);
    boss.applyImpulse({x:d.x*step.strength,y:step.lift ?? .2,z:d.z*step.strength});
  }
  if (step.op === "ring_projectiles") for (let i=0;i<step.count;i++) {
    const a=i*Math.PI*2/step.count;
    const start={x:center.x+Math.cos(a)*step.radius,y:center.y+1.7,z:center.z+Math.sin(a)*step.radius};
    shootAt(boss, step.projectile, start, {x:center.x,y:center.y+1,z:center.z}, step.speed ?? 1.4);
  }
  if (step.op === "fan_projectiles" && target && valid(target)) {
    const base=Math.atan2(target.location.z-boss.location.z,target.location.x-boss.location.x);
    for (let i=0;i<step.count;i++) {
      const t=step.count===1 ? 0 : (i/(step.count-1)-.5);
      const a=base+t*step.spread;
      const start={x:boss.location.x,y:boss.location.y+1.8,z:boss.location.z};
      shootAt(boss, step.projectile, start, {x:start.x+Math.cos(a)*16,y:target.location.y+1,z:start.z+Math.sin(a)*16}, step.speed ?? 1.6);
    }
  }
  if (step.op === "beam_burst" && target && valid(target)) for (let i=0;i<step.count;i++) system.runTimeout(() => {
    if (valid(boss) && valid(target)) shootAt(boss, step.projectile, {x:boss.location.x,y:boss.location.y+1.9,z:boss.location.z}, {x:target.location.x,y:target.location.y+1,z:target.location.z}, step.speed ?? 2);
  }, i*(step.interval ?? 4));
  if (step.op === "meteor_ring") for (let i=0;i<step.count;i++) {
    const a=i*Math.PI*2/step.count;
    const loc={x:center.x+Math.cos(a)*step.radius,y:center.y+(step.height ?? 16),z:center.z+Math.sin(a)*step.radius};
    boss.dimension.spawnParticle("minecraft:mob_portal", loc);
    shootAt(boss, step.projectile, loc, {x:center.x,y:center.y+1,z:center.z}, step.speed ?? 1.55);
  }
  if (step.op === "pull_players") for (const player of playersNear(boss, boss.location, step.radius)) {
    const d=dir(player.location, boss.location);
    player.applyKnockback({x:d.x*step.strength,z:d.z*step.strength}, .15);
  }
  if (step.op === "target_effect" && target && valid(target)) target.addEffect(step.effect, step.duration, {amplifier: step.amplifier ?? 0, showParticles: true});
  if (step.op === "summon_ring") for (let i=0;i<step.count;i++) {
    const a=i*Math.PI*2/step.count;
    const mob=boss.dimension.spawnEntity(step.entity, nearbyOpenFloor(boss.dimension,boss.location.x+Math.cos(a)*step.radius,boss.location.y,boss.location.z+Math.sin(a)*step.radius));
    mob.addTag("cursefall:boss_studio_summon");
  }
});}

function firePattern(boss, pattern, target) {
  if (!ready(boss, pattern)) return;
  safe(() => boss.playAnimation(animationName(pattern.animation), {blendOutTime:.15}));
  for (const step of pattern.steps) system.runTimeout(() => executeStep(boss, target, step), step.delay);
}

function bossPatterns(typeId) { return PATTERNS.filter(p => p.boss === typeId); }

function tickBoss(boss) {
  if (boss.typeId === "cursefall:boon_master") return;
  const patterns = bossPatterns(boss.typeId);
  if (!patterns.length) return;
  const target = targetFor(boss);
  if (!target) return;
  const ratio = healthRatio(boss);
  const d = dist(boss.location, target.location);
  const available = patterns.filter(p =>
    (p.phase === "all" || (p.phase === "enraged" && ratio <= .5)) &&
    (p.max_distance === undefined || d <= p.max_distance) &&
    (p.min_distance === undefined || d >= p.min_distance)
  );
  if (!available.length) return;
  const k = key(boss, "cursor");
  const next = (cursor.get(k) ?? -1) + 1;
  cursor.set(k, next);
  firePattern(boss, available[next % available.length], target);
}

export function installBossAttackStudio() {
  system.runInterval(() => {
    for (const dimensionName of ["overworld","nether","the_end"]) {
      const dimension = world.getDimension(dimensionName);
      for (const typeId of [...new Set(PATTERNS.map(p => p.boss))]) {
        for (const boss of dimension.getEntities({type:typeId})) tickBoss(boss);
      }
    }
  }, 10);
}
"""


def write_outputs() -> None:
    ANIM_OUT.parent.mkdir(parents=True, exist_ok=True)
    SCRIPT_OUT.parent.mkdir(parents=True, exist_ok=True)
    REPORT_OUT.parent.mkdir(parents=True, exist_ok=True)
    animations = {"format_version": "1.10.0", "animations": ANIMS}
    ANIM_OUT.write_text(json.dumps(animations, indent=2) + "\n", encoding="utf-8")
    script = JS_HEADER.replace("__PATTERNS__", json.dumps(PATTERNS, indent=2))
    SCRIPT_OUT.write_text(script, encoding="utf-8")
    per_boss = {}
    per_op = {}
    for pattern in PATTERNS:
        per_boss.setdefault(pattern["boss"], {"patterns": 0, "average_cooldown": 0, "operations": 0})
        per_boss[pattern["boss"]]["patterns"] += 1
        per_boss[pattern["boss"]]["average_cooldown"] += pattern["cooldown"]
        per_boss[pattern["boss"]]["operations"] += len(pattern["steps"])
        for step in pattern["steps"]:
            per_op[step["op"]] = per_op.get(step["op"], 0) + 1
    for value in per_boss.values():
        value["average_cooldown"] = round(value["average_cooldown"] / value["patterns"], 2)
    report = {
        "pattern_count": len(PATTERNS),
        "animation_count": len(ANIMS),
        "bosses": sorted({p["boss"] for p in PATTERNS}),
        "per_boss": per_boss,
        "operation_counts": dict(sorted(per_op.items())),
        "patterns": PATTERNS,
        "outputs": {
            "script": str(SCRIPT_OUT.relative_to(ROOT)),
            "animations": str(ANIM_OUT.relative_to(ROOT)),
            "report": str(REPORT_OUT.relative_to(ROOT)),
            "markdown": str(MD_OUT.relative_to(ROOT)),
            "timeline": str(TIMELINE_OUT.relative_to(ROOT)),
        },
    }
    REPORT_OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Boss Attack Studio Pattern Library",
        "",
        f"- Patterns: {len(PATTERNS)}",
        f"- Animations: {len(ANIMS)}",
        "",
        "| Boss | Pattern | Cooldown | Phase | Steps | Animation |",
        "|---|---:|---:|---|---:|---|",
    ]
    for p in PATTERNS:
        lines.append(f"| `{p['boss']}` | {p['label']} | {p['cooldown']} ticks | {p['phase']} | {len(p['steps'])} | `{p['animation']}` |")
    MD_OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    write_timeline()


def entity_exists(identifier: str) -> bool:
    if identifier in VANILLA_ENTITIES:
        return True
    if not identifier.startswith("cursefall:"):
        return False
    return identifier.split(":", 1)[1] in CUSTOM_ENTITIES


def write_timeline() -> None:
    row_h, left, top, scale = 26, 250, 34, 3
    max_tick = max(max(step["delay"] for step in p["steps"]) + 10 for p in PATTERNS)
    width = left + max_tick * scale + 80
    height = top + len(PATTERNS) * row_h + 74
    image = Image.new("RGBA", (width, height), (18, 20, 21, 255))
    draw = ImageDraw.Draw(image)
    draw.text((12, 10), "Boss Attack Studio Timing Review", fill=(230, 232, 226, 255))
    for tick in range(0, max_tick + 1, 20):
        x = left + tick * scale
        draw.line((x, top - 8, x, height - 24), fill=(44, 48, 48, 255))
        draw.text((x - 5, height - 20), str(tick), fill=(125, 132, 128, 255))
    colors = {
        "sound": (126, 176, 255, 255),
        "shockwave": (255, 111, 76, 255),
        "ring_projectiles": (205, 118, 255, 255),
        "fan_projectiles": (205, 118, 255, 255),
        "beam_burst": (113, 232, 255, 255),
        "meteor_ring": (255, 188, 77, 255),
        "summon_ring": (128, 230, 136, 255),
        "target_effect": (180, 200, 96, 255),
    }
    for index, pattern in enumerate(PATTERNS):
        y = top + index * row_h
        draw.text((10, y + 4), f"{pattern['boss'].replace('cursefall:', '')}: {pattern['label']}"[:38], fill=(210, 214, 208, 255))
        draw.line((left, y + 13, left + pattern["cooldown"] * scale, y + 13), fill=(72, 76, 74, 255), width=2)
        for step in pattern["steps"]:
            x = left + step["delay"] * scale
            color = colors.get(step["op"], (220, 220, 220, 255))
            draw.rectangle((x - 3, y + 8, x + 3, y + 18), fill=color)
    legend_y = top + len(PATTERNS) * row_h + 8
    legend_items = [
        ("sound", colors["sound"]), ("projectile", colors["ring_projectiles"]),
        ("impact", colors["shockwave"]), ("summon", colors["summon_ring"]),
        ("effect", colors["target_effect"]), ("meteor", colors["meteor_ring"]),
    ]
    x = 12
    for label, color in legend_items:
        draw.rectangle((x, legend_y + 3, x + 10, legend_y + 13), fill=color)
        draw.text((x + 14, legend_y), label, fill=(178, 184, 180, 255))
        x += 100
    TIMELINE_OUT.parent.mkdir(parents=True, exist_ok=True)
    image.save(TIMELINE_OUT)


def validate() -> None:
    ids = set()
    for p in PATTERNS:
        if p["id"] in ids:
            raise SystemExit(f"Duplicate attack id {p['id']}")
        ids.add(p["id"])
        if p["animation"] not in {name.rsplit(".", 1)[-1] for name in ANIMS}:
            raise SystemExit(f"{p['id']} references missing animation {p['animation']}")
        delays = [step["delay"] for step in p["steps"]]
        if delays != sorted(delays):
            raise SystemExit(f"{p['id']} steps are not sorted")
        if p["cooldown"] < max(delays) + 10:
            raise SystemExit(f"{p['id']} cooldown is too short for its timeline")
        for step in p["steps"]:
            if "op" not in step:
                raise SystemExit(f"{p['id']} has a step without op")
            op = step["op"]
            if op not in OP_REQUIREMENTS:
                raise SystemExit(f"{p['id']} uses unknown operation {op}")
            missing = OP_REQUIREMENTS[op] - set(step)
            if missing:
                raise SystemExit(f"{p['id']} {op} missing required fields: {', '.join(sorted(missing))}")
            if "projectile" in step and step["projectile"] not in PROJECTILE_IDS:
                raise SystemExit(f"{p['id']} references unknown projectile {step['projectile']}")
            if "entity" in step and not entity_exists(step["entity"]):
                raise SystemExit(f"{p['id']} references unknown entity {step['entity']}")
            if "count" in step and not (1 <= int(step["count"]) <= 32):
                raise SystemExit(f"{p['id']} has unreasonable count {step['count']}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Generate and validate Cursefall boss attack patterns.")
    parser.add_argument("--check", action="store_true", help="validate pattern definitions without writing outputs")
    parser.add_argument("--list", action="store_true", help="print a compact pattern list")
    args = parser.parse_args(argv)
    validate()
    if args.list:
        for pattern in PATTERNS:
            print(f"{pattern['boss']:28} {pattern['id']:30} {pattern['cooldown']:>3}t {pattern['phase']}")
        return
    if args.check:
        print(f"Boss Attack Studio check passed: {len(PATTERNS)} patterns, {len(ANIMS)} animations.")
        return
    write_outputs()
    print(f"Built Boss Attack Studio: {len(PATTERNS)} patterns, {len(ANIMS)} detailed animations.")


if __name__ == "__main__":
    main()
