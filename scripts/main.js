import {
  world, system, ItemStack, EquipmentSlot, EnchantmentTypes, EntityDamageCause
} from "@minecraft/server";
import { ActionFormData, FormCancelationReason } from "@minecraft/server-ui";
import { EXTENDED_CURSES, createExtendedRuntime } from "./extended.js";
import { installRingSystem } from "./rings.js";
import { installArtifactSystem } from "./artifacts.js";
import { installCelestialSystem } from "./celestial.js";
import { installWeaponSystem } from "./weapons.js";
import { installJungleDungeonSystem } from "./jungle_dungeons.js";
import { installAscendedRaidSystem } from "./ascended_raids.js";
import { installBossAttackStudio } from "./boss_attack_patterns.generated.js";
import { installBoonmasterSystem } from "./boon_master.js";
import { installBoonSystem, hasBoon, resetBoonProgression } from "./boons.js";
import { installFallenBeholderSystem } from "./fallen_beholder.js";
import { installBossRewardSystem } from "./rewards.js";
import { installGuideBookSystem } from "./guide_books.js";

const P = "cursefall:";
const ACTIVE = P + "active";
const OFFER = P + "offer";
const CHOOSER = P + "chooser";
const LAST_DAY = P + "last_day";
const HURT_MARK = P + "vulnerable_until";
const MUTANT_AWAKENED = P + "mutant_awakened";

const CURSES = [
  [1, "Rocket Raiders", "Pillagers fire explosive fireworks at nearby players."],
  [2, "Supercharged", "Every naturally spawned creeper becomes charged."],
  [3, "Venomous Fangs", "Spider hits poison players."],
  [4, "Heavy Artillery", "Blazes launch ghast fireballs."],
  [5, "Well Equipped", "Zombies have a 50% chance to spawn with two to four armor pieces."],
  [6, "Farmyard Fury", "Cows, pigs, and chickens hunt players."],
  [7, "Triple Tap", "Skeletons fire arrows in bursts of three."],
  [8, "The Big Dead", "One in ten zombies becomes a giant with triple health."],
  [9, "Black Blades", "Wither skeletons wield netherite swords."],
  [10, "Brutal Disarm", "Piglin brute hits consume a totem or destroy a shield."],
  [11, "Desert Muscle", "Husks deal 20% more damage."],
  [12, "Drowning Touch", "Drowned hits remove air."],
  [13, "Home Field", "Strays deal double damage and fire faster on ice or snow."],
  [14, "Possessed Armor", "Rare haunted armor stalks the night and leaves players vulnerable."],
  [15, "Armored Horde", "All hostile mobs gain a 20% armor roll."],
  [16, "Ooze Wounds", "Slime hits inflict Oozing."],
  [17, "Molten Contact", "Magma cube hits ignite players."],
  [18, "Dragon Breath", "Ghasts launch dragon fireballs."],
  [19, "Void Skeleton", "A rare dark skeleton fires wither skulls."],
  [20, "Potion Storm", "Witches throw barrages of varied potion effects."],
  [21, "Storm Tridents", "Trident drowned call lightning when they hit."],
  [22, "Sunproof Undead", "Zombies and skeletons no longer burn in daylight."],
  [23, "Arachnid Rush", "Spider mobs charge on first engagement."],
  [24, "Dead of Night", "Undead deal one extra damage at night."],
  [25, "No Recovery", "Natural regeneration is disabled."],
  [26, "Crowded Darkness", "At night, hostile mob spawning is increased by 10%."],
  [27, "Blinkfish", "Silverfish teleport when they land a hit."],
  [28, "Sight Thieves", "Endermite hits blind players."],
  [29, "Rotting Touch", "Zombie hits inflict Hunger."],
  [30, "Cave Fever", "Cave spider hits inflict Nausea."],
  [31, "Phantom Drain", "Phantom hits inflict Weakness."],
  [32, "Vex Hex", "Vex hits briefly blind players."],
  [33, "Ravager Quake", "Ravager hits violently launch players."],
  [34, "Grudge Goats", "Goats hunt nearby players."],
  [35, "Royal Venom", "Bee stings inflict stronger Poison."],
  [36, "Wolf Moon", "Wolves hunt players at night."],
  [37, "Frostbite", "Standing on ice or snow inflicts Slowness."],
  [38, "Nether Fever", "Players in the Nether suffer Weakness."],
  [39, "Ender Sickness", "Enderman hits inflict Nausea."],
  [40, "Heavy Shell", "Shulker attacks prolong Levitation."],
  [41, "Guardian Fatigue", "Guardian attacks inflict Mining Fatigue."],
  [42, "Elder Aura", "Nearby elder guardians radiate Weakness."],
  [43, "Warden's Echo", "Nearby wardens shroud players in Darkness."],
  [44, "Withering Blades", "Wither skeleton hits inflict Wither."],
  [45, "Flame Arrows", "Skeleton attacks ignite players."],
  [46, "Swift Fuse", "Creepers gain Speed near players."],
  [47, "Raider Recovery", "Pillagers regenerate while pursuing players."],
  [48, "Famine", "All players periodically suffer Hunger."],
  [49, "Brittle Bones", "Fall damage is increased by 50%."],
  [50, "Ender Dread", "The End periodically blinds living players."],
  ...EXTENDED_CURSES
];

const TOTAL_CURSES = CURSES.length;

let active = new Set();
let offer = [];
let chooserName = "";
let formOpen = false;
let initialized = false;
let mutantAwakened = false;
const cooldown = new Map();

installRingSystem();
installArtifactSystem();
installCelestialSystem();
installWeaponSystem();
installJungleDungeonSystem();
installAscendedRaidSystem();
installBossAttackStudio();
installBoonmasterSystem();
installBoonSystem({ allCursesActive: () => active.size === TOTAL_CURSES });
installFallenBeholderSystem();
installBossRewardSystem();
installGuideBookSystem({ curses: CURSES });

const now = () => system.currentTick;
const has = id => active.has(id);
const valid = e => { try { return e && e.isValid; } catch { return false; } };
const tell = msg => world.sendMessage(`§5[Cursefall]§r ${msg}`);
const safe = fn => { try { return fn(); } catch (e) {
  if (e?.name === "InvalidEntityError" || e?.name === "LocationInUnloadedChunkError") return;
  console.warn(`[Cursefall] ${e}`);
} };
const key = (e, suffix) => `${e.id}:${suffix}`;
const ready = (e, suffix, ticks) => {
  const k = key(e, suffix), until = cooldown.get(k) ?? 0;
  if (until > now()) return false;
  cooldown.set(k, now() + ticks);
  return true;
};
const isNight = () => { const t = world.getTimeOfDay(); return t >= 12500 && t <= 23500; };
const isPlayer = e => valid(e) && e.typeId === "minecraft:player";
const isUndead = e => valid(e) && ((safe(() => e.matches({ families: ["undead"] })) ?? false) || ["zombie", "husk", "drowned", "skeleton", "stray", "wither_skeleton", "giant_zombie", "void_skeleton"].some(x => e.typeId.endsWith(x)));
const hostile = e => valid(e) && (safe(() => e.matches({ families: ["monster"] })) ?? false);
const nearestPlayer = (entity, max = 24) => safe(() => entity.dimension.getPlayers({ location: entity.location, maxDistance: max, closest: 1 })[0]);
const dir = (a, b) => {
  const dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z;
  const m = Math.max(0.001, Math.hypot(dx, dy, dz));
  return { x: dx / m, y: dy / m, z: dz / m };
};

function save() {
  world.setDynamicProperty(ACTIVE, JSON.stringify([...active]));
  world.setDynamicProperty(OFFER, JSON.stringify(offer));
  world.setDynamicProperty(CHOOSER, chooserName);
}

function load() {
  if (initialized) return;
  initialized = true;
  safe(() => active = new Set(JSON.parse(String(world.getDynamicProperty(ACTIVE) ?? "[]"))));
  safe(() => offer = JSON.parse(String(world.getDynamicProperty(OFFER) ?? "[]")));
  chooserName = String(world.getDynamicProperty(CHOOSER) ?? "");
  mutantAwakened = Boolean(world.getDynamicProperty(MUTANT_AWAKENED));
  if (has(25)) safe(() => world.getDimension("overworld").runCommand("gamerule naturalregeneration false"));
}

function rollOffer() {
  const pool = CURSES.map(c => c[0]).filter(id => !active.has(id));
  offer = [];
  while (pool.length && offer.length < 3) offer.push(pool.splice(Math.floor(Math.random() * pool.length), 1)[0]);
  chooserName = "";
  save();
}

function ensureChooser() {
  if (!offer.length || formOpen) return;
  let p = world.getAllPlayers().find(x => x.name === chooserName);
  if (!p) {
    const players = world.getAllPlayers();
    if (!players.length) return;
    p = players[Math.floor(Math.random() * players.length)];
    chooserName = p.name;
    save();
    tell(`§e${p.name}§r was chosen to decide today's curse.`);
  }
  showChoice(p);
}

async function showChoice(player) {
  if (!valid(player) || formOpen || !offer.length || player.name !== chooserName) return;
  formOpen = true;
  const form = new ActionFormData().title("§5Today's Permanent Curse")
    .body(`Only you can choose. The selected curse becomes permanent.\n\nActive: ${active.size}/${TOTAL_CURSES}\n\n` +
      offer.map(id => { const c = CURSES[id - 1]; return `§c#${id} ${c[1]}§r\n${c[2]}`; }).join("\n\n"));
  for (const id of offer) {
    const c = CURSES[id - 1];
    form.button(`§c#${id} ${c[1]}§r`);
  }
  try {
    const res = await form.show(player);
    formOpen = false;
    if (!valid(player) || player.name !== chooserName || !offer.length) return;
    if (res.canceled) {
      system.runTimeout(ensureChooser, res.cancelationReason === FormCancelationReason.UserBusy ? 40 : 100);
      return;
    }
    const chosen = offer[res.selection];
    if (!chosen || active.has(chosen)) return;
    active.add(chosen);
    const c = CURSES[chosen - 1];
    offer = []; chooserName = ""; save();
    tell(`§cCURSE #${chosen}: ${c[1]}§r was chosen by §e${player.name}§r. ${c[2]}`);
    if (chosen === 25) safe(() => world.getDimension("overworld").runCommand("gamerule naturalregeneration false"));
    if (active.size === CURSES.length) tell(`§4All ${TOTAL_CURSES} curses are now active. Good luck.`);
  } catch (e) {
    formOpen = false;
    if (e?.name !== "FormRejectError") console.warn(`[Cursefall form] ${e}`);
    system.runTimeout(ensureChooser, 100);
  }
}

function dayCheck() {
  load();
  const day = Math.floor(world.getAbsoluteTime() / 24000);
  const last = Number(world.getDynamicProperty(LAST_DAY));
  if (!Number.isFinite(last)) {
    world.setDynamicProperty(LAST_DAY, day);
    if (!offer.length && active.size < CURSES.length) rollOffer();
  } else if (day > last) {
    world.setDynamicProperty(LAST_DAY, day);
    if (!offer.length && active.size < CURSES.length) rollOffer();
  }
  ensureChooser();
}

function equip(entity, slot, item) {
  safe(() => {
    const eq = entity.getComponent("minecraft:equippable");
    const names = new Map([[EquipmentSlot.Head,"slot.armor.head"],[EquipmentSlot.Chest,"slot.armor.chest"],[EquipmentSlot.Legs,"slot.armor.legs"],[EquipmentSlot.Feet,"slot.armor.feet"],[EquipmentSlot.Mainhand,"slot.weapon.mainhand"],[EquipmentSlot.Offhand,"slot.weapon.offhand"]]);
    if (eq) { try { eq.setEquipment(slot, item ? new ItemStack(item, 1) : undefined); return; } catch {} }
    if (item && names.has(slot)) entity.runCommand(`replaceitem entity @s ${names.get(slot)} 0 ${item} 1`);
  });
}

function rollGear(entity) {
  if (!valid(entity)) return;
  const zombie = ["minecraft:zombie", "minecraft:husk", "minecraft:drowned"].includes(entity.typeId);
  let chance = 0;
  if (has(5) && zombie && !entity.hasTag("cursefall:zombie_gear_checked")) {
    entity.addTag("cursefall:zombie_gear_checked");
    chance += 0.50;
  }
  if (has(15) && hostile(entity) && !entity.hasTag("cursefall:armor_checked")) {
    entity.addTag("cursefall:armor_checked");
    chance += 0.20;
  }
  if (chance <= 0) return;
  if (Math.random() >= chance) return;
  const armor = [
    [EquipmentSlot.Head, "minecraft:iron_helmet"], [EquipmentSlot.Chest, "minecraft:iron_chestplate"],
    [EquipmentSlot.Legs, "minecraft:iron_leggings"], [EquipmentSlot.Feet, "minecraft:iron_boots"]
  ];
  const shuffled = armor.sort(() => Math.random() - 0.5);
  const pieces = 2 + Math.floor(Math.random() * 3);
  for (const [slot, item] of shuffled.slice(0, pieces)) equip(entity, slot, item);
  if (zombie && Math.random() < 0.6) equip(entity, EquipmentSlot.Mainhand, "minecraft:iron_sword");
}

function enchantAwakenedItem(item) {
  if (!item || Math.random() >= 0.50) return item;
  const enchantable = item.getComponent("minecraft:enchantable");
  if (!enchantable) return item;
  const id = item.typeId;
  const specs = id.includes("bow") && !id.includes("crossbow") ? [["power",5],["punch",2],["unbreaking",3]]
    : id.includes("crossbow") ? [["quick_charge",3],["multishot",1],["unbreaking",3]]
    : ["sword","axe","trident"].some(type => id.includes(type)) ? [["sharpness",5],["unbreaking",3]]
    : [["protection",4],["unbreaking",3],["thorns",3]];
  for (const [name, level] of specs) safe(() => {
    const type = EnchantmentTypes.get(`minecraft:${name}`);
    if (type && enchantable.canAddEnchantment({ type, level: Math.min(level, type.maxLevel) })) enchantable.addEnchantment({ type, level: Math.min(level, type.maxLevel) });
  });
  return item;
}

function applyAwakenedGear(entity) {
  if (!mutantAwakened || !hostile(entity) || entity.hasTag("cursefall:awakened_gear")) return;
  entity.addTag("cursefall:awakened_gear");
  const eq = safe(() => entity.getComponent("minecraft:equippable"));
  if (!eq) return;
  const material = ["iron","golden","diamond"][Math.floor(Math.random() * 3)];
  const names = new Map([
    [EquipmentSlot.Head, `${material}_helmet`], [EquipmentSlot.Chest, `${material}_chestplate`],
    [EquipmentSlot.Legs, `${material}_leggings`], [EquipmentSlot.Feet, `${material}_boots`]
  ]);
  for (const [slot, name] of names) safe(() => {
    let item = eq.getEquipment(slot) || new ItemStack(`minecraft:${name}`, 1);
    item = enchantAwakenedItem(item);
    eq.setEquipment(slot, item);
  });
  safe(() => {
    const weapon = eq.getEquipment(EquipmentSlot.Mainhand);
    if (weapon) eq.setEquipment(EquipmentSlot.Mainhand, enchantAwakenedItem(weapon));
  });
}

const NATIVE_CURSES = new Map([
  ["minecraft:pillager", [1, "cursefall:enable_rocket_raider", "cursefall:rocket_raider"]],
  ["minecraft:blaze", [4, "cursefall:enable_heavy_artillery", "cursefall:heavy_artillery"]],
  ["minecraft:skeleton", [7, "cursefall:enable_triple_tap", "cursefall:triple_tap"]],
  ["minecraft:ghast", [18, "cursefall:enable_dragon_breath", "cursefall:dragon_breath"]],
  ["minecraft:witch", [20, "cursefall:enable_potion_storm", "cursefall:potion_storm"]]
]);

function applyNativeCurse(entity) {
  const config = NATIVE_CURSES.get(entity.typeId);
  if (!config || !has(config[0]) || entity.hasTag(config[2])) return;
  safe(() => { entity.triggerEvent(config[1]); entity.addTag(config[2]); });
}

function applyFrostBarrage(entity) {
  if (!has(13) || entity.typeId !== "minecraft:stray") return;
  safe(() => {
    const b = entity.dimension.getBlock({ x: Math.floor(entity.location.x), y: Math.floor(entity.location.y - 1), z: Math.floor(entity.location.z) });
    const frozen = b && (b.typeId.includes("ice") || b.typeId.includes("snow"));
    const enabled = entity.hasTag("cursefall:frost_barrage");
    if (frozen && !enabled) { entity.triggerEvent("cursefall:enable_frost_barrage"); entity.addTag("cursefall:frost_barrage"); }
    else if (!frozen && enabled) { entity.triggerEvent("cursefall:disable_frost_barrage"); entity.removeTag("cursefall:frost_barrage"); }
  });
}

function handleSpawn(entity) {
  if (!valid(entity)) return;
  const id = entity.typeId;
  extended.onSpawn(entity);
  applyNativeCurse(entity);
  if (id === "cursefall:possessed_armor" && !has(14)) return safe(() => entity.remove());
  if (id === "cursefall:void_skeleton" && !has(19)) return safe(() => entity.remove());
  applyAwakenedGear(entity);
  if (id === "cursefall:giant_zombie") return;
  if (has(2) && id === "minecraft:creeper") safe(() => entity.triggerEvent("minecraft:become_charged"));
  if (has(8) && id === "minecraft:zombie" && !entity.hasTag("cursefall:no_giant") && Math.random() < 0.10) safe(() => {
    const giant = entity.dimension.spawnEntity("cursefall:giant_zombie", entity.location);
    giant.addTag("cursefall:spawned"); entity.remove();
  });
  if (has(9) && id === "minecraft:wither_skeleton") safe(() => entity.runCommand("replaceitem entity @s slot.weapon.mainhand 0 minecraft:netherite_sword 1"));
  rollGear(entity);
  if (has(26) && isNight() && hostile(entity) && !entity.hasTag("cursefall:spawned") && Math.random() < 0.10) safe(() => {
    const copy = entity.dimension.spawnEntity(id, { x: entity.location.x + 1, y: entity.location.y, z: entity.location.z + 1 });
    copy.addTag("cursefall:spawned");
  });
}

function extraDamage(victim, amount, attacker) {
  system.run(() => safe(() => valid(victim) && victim.applyDamage(amount, { cause: EntityDamageCause.entityAttack, damagingEntity: attacker })));
}

function projectileOwner(ev) {
  const direct = ev.damageSource?.damagingEntity;
  if (valid(direct) && direct.typeId !== "minecraft:arrow") return direct;
  const projectile = ev.damageSource?.damagingProjectile;
  return (valid(projectile) ? safe(() => projectile.getComponent("minecraft:projectile")?.owner) : undefined) ?? direct;
}

const extended = createExtendedRuntime({ has, hasBoon, activeCount: () => active.size, valid, safe, isPlayer, hostile, dir, ready, extraDamage });

world.afterEvents.entitySpawn.subscribe(ev => system.run(() => handleSpawn(ev.entity)));

world.afterEvents.entityHitEntity.subscribe(ev => {
  load();
  const a = ev.damagingEntity, v = ev.hitEntity;
  if (!valid(a) || !isPlayer(v)) return;
  extended.onHit(a, v);
  const id = a.typeId;
  if (has(3) && (id === "minecraft:spider" || id === "minecraft:cave_spider")) safe(() => v.addEffect("poison", 100, { amplifier: 0 }));
  if (has(10) && id === "minecraft:piglin_brute") safe(() => {
    const eq = v.getComponent("minecraft:equippable");
    for (const slot of [EquipmentSlot.Offhand, EquipmentSlot.Mainhand]) {
      const item = eq?.getEquipment(slot);
      if (item?.typeId === "minecraft:totem_of_undying") { eq.setEquipment(slot, undefined); v.dimension.playSound("random.totem", v.location); return; }
      if (item?.typeId === "minecraft:shield") { eq.setEquipment(slot, undefined); v.dimension.playSound("random.break", v.location); return; }
    }
  });
  if (has(12) && id === "minecraft:drowned") safe(() => {
    v.applyDamage(2, { cause: EntityDamageCause.drowning });
    v.runCommand("title @s actionbar §bYour air was dragged away!");
  });
  if (has(14) && id === "cursefall:possessed_armor") { v.setDynamicProperty(HURT_MARK, now() + 2400); safe(() => v.addEffect("weakness", 2400, { amplifier: 0, showParticles: true })); }
  if (has(16) && id === "minecraft:slime") safe(() => v.addEffect("oozing", 160, { amplifier: 0 }));
  if (has(17) && id === "minecraft:magma_cube") safe(() => v.setOnFire(5, true));
  if (has(21) && id === "minecraft:drowned" && safe(() => a.getComponent("minecraft:equippable")?.getEquipment(EquipmentSlot.Mainhand)?.typeId === "minecraft:trident")) safe(() => v.dimension.spawnEntity("minecraft:lightning_bolt", v.location));
  if (has(27) && id === "minecraft:silverfish") safe(() => {
    const angle = Math.random() * Math.PI * 2, dist = 4 + Math.random() * 5;
    a.teleport({ x: v.location.x + Math.cos(angle) * dist, y: v.location.y + 1, z: v.location.z + Math.sin(angle) * dist });
    a.dimension.spawnParticle("minecraft:mob_portal", a.location);
  });
  if (has(28) && id === "minecraft:endermite") safe(() => v.addEffect("blindness", 120, { amplifier: 0 }));
  if (has(29) && ["minecraft:zombie", "minecraft:husk", "minecraft:drowned", "minecraft:zombie_villager"].includes(id)) safe(() => v.addEffect("hunger", 160, { amplifier: 1 }));
  if (has(30) && id === "minecraft:cave_spider") safe(() => v.addEffect("nausea", 160, { amplifier: 0 }));
  if (has(31) && id === "minecraft:phantom") safe(() => v.addEffect("weakness", 200, { amplifier: 1 }));
  if (has(32) && id === "minecraft:vex") safe(() => v.addEffect("blindness", 80, { amplifier: 0 }));
  if (has(33) && id === "minecraft:ravager") safe(() => {
    const d = dir(a.location, v.location); v.applyKnockback({ x: d.x * 2.4, z: d.z * 2.4 }, 0.7);
  });
  if (has(35) && id === "minecraft:bee") safe(() => v.addEffect("poison", 160, { amplifier: 1 }));
  if (has(39) && id === "minecraft:enderman") safe(() => v.addEffect("nausea", 200, { amplifier: 0 }));
  if (has(40) && id === "minecraft:shulker") safe(() => v.addEffect("levitation", 160, { amplifier: 1 }));
  if (has(41) && (id === "minecraft:guardian" || id === "minecraft:elder_guardian")) safe(() => v.addEffect("mining_fatigue", 300, { amplifier: 1 }));
  if (has(44) && id === "minecraft:wither_skeleton") safe(() => v.addEffect("wither", 200, { amplifier: 1 }));
});

world.afterEvents.entityHurt.subscribe(ev => {
  load();
  const v = ev.hurtEntity, a = projectileOwner(ev);
  extended.onHurt(ev, v, a);
  if (mutantAwakened && valid(a) && !isPlayer(a) && ev.damageSource.cause === EntityDamageCause.entityAttack && safe(() => v.dimension.id === "minecraft:overworld") && ready(v, "awakened_contact", 2)) {
    extraDamage(v, ev.damage, a);
  }
  if (has(14) && v.typeId === "cursefall:possessed_armor") safe(() => v.dimension.playSound("random.anvil_land", v.location, { volume: 0.65, pitch: 1.8 }));
  if (has(49) && isPlayer(v) && ev.damageSource.cause === EntityDamageCause.fall && ready(v, "brittle_fall", 2)) {
    system.run(() => safe(() => valid(v) && v.applyDamage(ev.damage * 0.50, { cause: EntityDamageCause.magic })));
  }
  if (!isPlayer(v) || !valid(a)) return;
  if (has(21) && a.typeId === "minecraft:drowned" && ev.damageSource?.damagingProjectile?.typeId === "minecraft:thrown_trident") {
    safe(() => v.dimension.spawnEntity("minecraft:lightning_bolt", v.location));
  }
  if (has(45) && (a.typeId === "minecraft:skeleton" || a.typeId === "minecraft:stray")) safe(() => v.setOnFire(4, true));
  let bonus = 0;
  if (has(11) && a.typeId === "minecraft:husk") bonus += ev.damage * 0.20;
  if (has(13) && a.typeId === "minecraft:stray") safe(() => {
    const b = a.dimension.getBlock({ x: Math.floor(a.location.x), y: Math.floor(a.location.y - 1), z: Math.floor(a.location.z) });
    if (b && (b.typeId.includes("ice") || b.typeId.includes("snow"))) bonus += ev.damage;
  });
  if (has(14) && ev.damageSource.cause === EntityDamageCause.entityAttack && Number(v.getDynamicProperty(HURT_MARK) || 0) > now()) bonus += Math.max(0.5, ev.damage * 0.20);
  if (has(24) && isNight() && isUndead(a)) bonus += 1;
  if (bonus > 0 && ready(v, "combined_bonus", 2)) extraDamage(v, bonus, a);
});

world.afterEvents.entityDie.subscribe(ev => {
  load();
  if (ev.deadEntity.typeId !== "cursefall:mutant" || mutantAwakened) return;
  mutantAwakened = true;
  world.setDynamicProperty(MUTANT_AWAKENED, true);
  tell("§l§4The Mutant's defeat has awakened the Overworld!§r");
  tell("§6Permanent world changes now active:§r");
  tell("§c• All monsters now have a 100% armor roll.§r");
  tell("§c• Non-player entities deal double contact damage in the Overworld.§r");
  tell("§d• Every armor piece and equipped weapon has a 50% enchantment chance.§r");
  system.run(() => {
    for (const dimension of ["overworld","nether","the_end"]) for (const entity of world.getDimension(dimension).getEntities()) applyAwakenedGear(entity);
  });
});

world.afterEvents.playerSpawn.subscribe(ev => {
  system.runTimeout(() => { load(); ensureChooser(); }, 20);
});

system.afterEvents.scriptEventReceive.subscribe(ev => {
  if (ev.id === "cursefall:enable_all") {
    active = new Set(Array.from({ length: TOTAL_CURSES }, (_, index) => index + 1));
    offer = [];
    chooserName = "";
    save();
    tell(`§aCreative testing enabled all ${TOTAL_CURSES} curses.`);
  }
  if (ev.id === "cursefall:activate") {
    const id = Math.floor(Number(ev.message));
    if (id >= 1 && id <= TOTAL_CURSES) {
      active.add(id); save();
      tell(`§aDebug activated curse #${id}: ${CURSES[id-1][1]}.`);
    }
  }
  if (ev.id === "cursefall:deactivate") {
    const id = Math.floor(Number(ev.message));
    if (active.delete(id)) { save(); tell(`§7Debug deactivated curse #${id}.`); }
  }
  if (ev.id === "cursefall:status") {
    const names = [...active].sort((a,b) => a-b).map(id => `#${id} ${CURSES[id-1][1]}`).join(", ") || "none";
    if (ev.sourceEntity?.typeId === "minecraft:player") ev.sourceEntity.runCommand(`tellraw @s {"rawtext":[{"text":"§5[Cursefall]§r Active (${active.size}/${TOTAL_CURSES}): ${names}"}]}`);
  }
  if (ev.id === "cursefall:reroll" && offer.length) { rollOffer(); tell("Today's three choices were rerolled by an operator."); }
  if (ev.id === "cursefall:reset") {
    active.clear(); offer = []; chooserName = ""; world.setDynamicProperty(LAST_DAY, undefined); save();
    resetBoonProgression();
    safe(() => world.getDimension("overworld").runCommand("gamerule naturalregeneration true"));
    tell("All curses, Boons, boss gates, and daily timers were reset.");
  }
});

function combatTick() {
  load();
  for (const dimName of ["overworld", "nether", "the_end"]) {
    const dim = world.getDimension(dimName);
    for (const e of dim.getEntities()) {
      if (!valid(e)) continue;
      const id = e.typeId, target = nearestPlayer(e, 30);
      extended.tickEntity(e, target);
      applyNativeCurse(e);
      applyFrostBarrage(e);
      if (has(9) && id === "minecraft:wither_skeleton" && !e.hasTag("cursefall:black_blade")) safe(() => {
        e.runCommand("replaceitem entity @s slot.weapon.mainhand 0 minecraft:netherite_sword 1");
        e.addTag("cursefall:black_blade");
      });
      if (has(22) && (id.includes("zombie") || id.includes("skeleton") || id === "minecraft:husk" || id === "minecraft:drowned")) safe(() => e.addEffect("fire_resistance", 80, { amplifier: 0, showParticles: false }));
      if (!target) continue;
      if (has(6) && !hasBoon(3) && ["minecraft:cow", "minecraft:pig", "minecraft:chicken"].includes(id) && ready(e, "farm_hit", 25)) safe(() => {
        const d = dir(e.location, target.location); e.applyImpulse({ x: d.x * 0.25, y: 0.12, z: d.z * 0.25 });
        if (Math.hypot(target.location.x-e.location.x, target.location.y-e.location.y, target.location.z-e.location.z) < 2.2) extraDamage(target, id === "minecraft:chicken" ? 2 : 4, e);
      });
      if (has(23) && (id === "minecraft:spider" || id === "minecraft:cave_spider") && ready(e, "charge", 200)) safe(() => {
        const d = dir(e.location, target.location); e.applyImpulse({ x: d.x * 1.15, y: 0.28, z: d.z * 1.15 });
      });
      if (has(34) && !hasBoon(3) && id === "minecraft:goat" && ready(e, "grudge", 25)) safe(() => {
        const d = dir(e.location, target.location); e.applyImpulse({ x: d.x * 0.38, y: 0.10, z: d.z * 0.38 });
        if (Math.hypot(target.location.x-e.location.x, target.location.y-e.location.y, target.location.z-e.location.z) < 2.3) extraDamage(target, 5, e);
      });
      if (has(36) && !hasBoon(3) && isNight() && id === "minecraft:wolf" && ready(e, "moon_hunt", 25)) safe(() => {
        const d = dir(e.location, target.location); e.applyImpulse({ x: d.x * 0.42, y: 0.10, z: d.z * 0.42 });
        if (Math.hypot(target.location.x-e.location.x, target.location.y-e.location.y, target.location.z-e.location.z) < 2.2) extraDamage(target, 4, e);
      });
      if (has(42) && id === "minecraft:elder_guardian") safe(() => target.addEffect("weakness", 80, { amplifier: 0, showParticles: false }));
      if (has(43) && id === "minecraft:warden") safe(() => target.addEffect("darkness", 100, { amplifier: 0, showParticles: false }));
      if (has(46) && id === "minecraft:creeper") safe(() => e.addEffect("speed", 80, { amplifier: 1, showParticles: false }));
      if (has(47) && id === "minecraft:pillager") safe(() => e.addEffect("regeneration", 80, { amplifier: 0, showParticles: false }));
    }
    for (const p of dim.getPlayers()) safe(() => {
      if (has(37)) {
        const b = dim.getBlock({ x: Math.floor(p.location.x), y: Math.floor(p.location.y - 1), z: Math.floor(p.location.z) });
        if (b && (b.typeId.includes("ice") || b.typeId.includes("snow"))) p.addEffect("slowness", 60, { amplifier: 1, showParticles: false });
      }
      if (has(38) && dimName === "nether") p.addEffect("weakness", 60, { amplifier: 0, showParticles: false });
      if (has(48) && !hasBoon(2)) p.addEffect("hunger", 60, { amplifier: 0, showParticles: false });
      if (has(50) && dimName === "the_end" && now() % 200 < 20) p.addEffect("blindness", 80, { amplifier: 0 });
    });
  }
}

system.runInterval(dayCheck, 40);
system.runInterval(combatTick, 20);
system.runInterval(() => {
  for (const dimName of ["overworld", "nether", "the_end"]) for (const e of world.getDimension(dimName).getEntities()) rollGear(e);
  for (const [k, t] of cooldown) if (t + 1200 < now()) cooldown.delete(k);
}, 200);
