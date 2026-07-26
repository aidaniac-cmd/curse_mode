import {
  world, system, ItemStack, EquipmentSlot, EnchantmentTypes, EntityDamageCause,
} from "@minecraft/server";
import { ActionFormData, FormCancelationReason } from "@minecraft/server-ui";

const PREFIX = "cursefall:";
const ACTIVE = PREFIX + "active_boons";
const OFFER = PREFIX + "boon_offer";
const CHOOSER = PREFIX + "boon_chooser";
const LAST_DAY = PREFIX + "boon_last_day";
const DEFEATED = PREFIX + "boon_master_defeated";
const APPLE_DAY = PREFIX + "boon_apple_day";

export const BOONS = [
  [1, "Restored Fleece", "Sheep regrow wool, but spiders deal 50% more damage."],
  [2, "Bottomless Stomach", "Players no longer get hungry, but Nether mobs deal double damage."],
  [3, "Peaceful Kin", "Passive mobs stop hunting players, but End mobs deal 50% more damage."],
  [4, "Moonlit Bulwark", "Gain Resistance I, but hostile mobs deal 50% more damage at night."],
  [5, "Eternal Plate", "Equipped armor never loses durability, but aquatic hostiles move faster and deal 50% more damage."],
  [6, "Gilded Morning", "Gain 10 enchanted golden apples each day, but axe-wielding mobs move faster."],
  [7, "Titan's Pace", "Move and deal 20% faster/stronger, but hostiles receive max-enchanted netherite equipment."],
  [8, "Executioner's Favor", "Maces and axes deal 25% more damage, but Void Skeletons fire wither-skull bursts."],
  [9, "Deepwood String", "Bow damage is doubled, but mobs below Y=0 deal double damage."],
  [10, "Twin Artillery", "Dragon and Wither Cannon cooldowns are halved, but Guardians deal double damage."],
];

let loaded = false;
let active = new Set();
let offer = [];
let chooser = "";
let formOpen = false;
let allCursesActive = () => false;
const damageGuard = new Map();

const safe = fn => {
  try { return fn(); }
  catch (error) {
    if (!["InvalidEntityError", "LocationInUnloadedChunkError"].includes(error?.name))
      console.warn(`[Cursefall boons] ${error}`);
  }
};
const valid = entity => safe(() => entity?.isValid) ?? false;
const hostile = entity => valid(entity) && (safe(() => entity.matches({ families: ["monster"] })) ?? false);
const dimensionName = entity => String(safe(() => entity.dimension.id) ?? "").replace("minecraft:", "");
const held = entity => safe(() => entity.getComponent("minecraft:equippable")?.getEquipment(EquipmentSlot.Mainhand));

export function hasBoon(id) {
  load();
  return active.has(id);
}

export function resetBoonProgression() {
  load();
  active.clear();
  offer = [];
  chooser = "";
  formOpen = false;
  for (const property of [ACTIVE, OFFER, CHOOSER, LAST_DAY, DEFEATED])
    world.setDynamicProperty(property, undefined);
  for (const player of world.getAllPlayers()) player.setDynamicProperty(APPLE_DAY, undefined);
}

function load() {
  if (loaded) return;
  loaded = true;
  safe(() => active = new Set(JSON.parse(String(world.getDynamicProperty(ACTIVE) ?? "[]"))));
  safe(() => offer = JSON.parse(String(world.getDynamicProperty(OFFER) ?? "[]")));
  chooser = String(world.getDynamicProperty(CHOOSER) ?? "");
}

function save() {
  world.setDynamicProperty(ACTIVE, JSON.stringify([...active]));
  world.setDynamicProperty(OFFER, JSON.stringify(offer));
  world.setDynamicProperty(CHOOSER, chooser);
}

function rollOffer() {
  const pool = BOONS.map(boon => boon[0]).filter(id => !active.has(id));
  offer = [];
  while (pool.length && offer.length < 3)
    offer.push(pool.splice(Math.floor(Math.random() * pool.length), 1)[0]);
  chooser = "";
  save();
}

async function showChoice(player) {
  if (!valid(player) || formOpen || !offer.length || player.name !== chooser) return;
  formOpen = true;
  const form = new ActionFormData()
    .title("§aToday's Permanent Boon")
    .body(`Choose one blessing and its price.\n\nChosen: ${active.size}/${BOONS.length}\n\n${
      offer.map(id => {
        const boon = BOONS[id - 1];
        return `§a#${id} ${boon[1]}§r\n${boon[2]}`;
      }).join("\n\n")
    }`);
  for (const id of offer) form.button(`§a#${id} ${BOONS[id - 1][1]}§r`);
  try {
    const response = await form.show(player);
    formOpen = false;
    if (!valid(player) || player.name !== chooser || !offer.length) return;
    if (response.canceled) {
      system.runTimeout(
        ensureChooser,
        response.cancelationReason === FormCancelationReason.UserBusy ? 40 : 100,
      );
      return;
    }
    const chosen = offer[response.selection];
    if (!chosen || active.has(chosen)) return;
    active.add(chosen);
    const boon = BOONS[chosen - 1];
    offer = [];
    chooser = "";
    save();
    world.sendMessage(`§2[Cursefall Boon] §a#${chosen} ${boon[1]}§r was chosen by §e${player.name}§r. ${boon[2]}`);
    if (active.size === BOONS.length)
      world.sendMessage("§6All ten Boons have been chosen. The ten-day covenant is complete.");
  } catch (error) {
    formOpen = false;
    if (error?.name !== "FormRejectError") console.warn(`[Cursefall boon form] ${error}`);
    system.runTimeout(ensureChooser, 100);
  }
}

function ensureChooser() {
  if (!offer.length || formOpen) return;
  let player = world.getAllPlayers().find(candidate => candidate.name === chooser);
  if (!player) {
    const players = world.getAllPlayers();
    if (!players.length) return;
    player = players[Math.floor(Math.random() * players.length)];
    chooser = player.name;
    save();
    world.sendMessage(`§2[Cursefall Boon] §e${player.name}§r will choose today's blessing.`);
  }
  void showChoice(player);
}

function progressionTick() {
  load();
  if (!world.getDynamicProperty(DEFEATED) || !allCursesActive() || active.size >= BOONS.length) return;
  const day = Math.floor(world.getAbsoluteTime() / 24000);
  const last = Number(world.getDynamicProperty(LAST_DAY));
  if (!Number.isFinite(last)) {
    world.setDynamicProperty(LAST_DAY, day);
    if (!offer.length) rollOffer();
  } else if (day > last) {
    world.setDynamicProperty(LAST_DAY, day);
    if (!offer.length) rollOffer();
  }
  ensureChooser();
}

function addMaxEnchantments(item) {
  const component = item?.getComponent("minecraft:enchantable");
  if (!component) return item;
  const typeId = item.typeId;
  const names = typeId.includes("bow") && !typeId.includes("crossbow")
    ? ["power", "punch", "unbreaking", "flame"]
    : typeId.includes("crossbow")
      ? ["quick_charge", "multishot", "unbreaking"]
      : ["sword", "axe", "mace"].some(name => typeId.includes(name))
        ? ["sharpness", "unbreaking", "fire_aspect", "knockback"]
        : ["protection", "unbreaking", "thorns", "mending"];
  for (const name of names) safe(() => {
    const type = EnchantmentTypes.get(`minecraft:${name}`);
    if (!type) return;
    const enchantment = { type, level: type.maxLevel };
    if (component.canAddEnchantment(enchantment)) component.addEnchantment(enchantment);
  });
  return item;
}

function equipNetherite(entity) {
  if (!hasBoon(7) || !hostile(entity) || entity.hasTag("cursefall:boon_netherite")) return;
  const equipment = safe(() => entity.getComponent("minecraft:equippable"));
  if (!equipment) return;
  entity.addTag("cursefall:boon_netherite");
  const armor = [
    [EquipmentSlot.Head, "minecraft:netherite_helmet"],
    [EquipmentSlot.Chest, "minecraft:netherite_chestplate"],
    [EquipmentSlot.Legs, "minecraft:netherite_leggings"],
    [EquipmentSlot.Feet, "minecraft:netherite_boots"],
  ];
  for (const [slot, typeId] of armor)
    safe(() => equipment.setEquipment(slot, addMaxEnchantments(new ItemStack(typeId, 1))));
  safe(() => {
    const current = equipment.getEquipment(EquipmentSlot.Mainhand);
    const weapon = current && (current.typeId.includes("bow") || current.typeId.includes("crossbow"))
      ? current
      : new ItemStack("minecraft:netherite_sword", 1);
    equipment.setEquipment(EquipmentSlot.Mainhand, addMaxEnchantments(weapon));
  });
}

function restoreArmor(player) {
  if (!hasBoon(5)) return;
  const equipment = safe(() => player.getComponent("minecraft:equippable"));
  if (!equipment) return;
  for (const slot of [EquipmentSlot.Head, EquipmentSlot.Chest, EquipmentSlot.Legs, EquipmentSlot.Feet]) safe(() => {
    const item = equipment.getEquipment(slot);
    const durability = item?.getComponent("minecraft:durability");
    if (!durability || durability.damage === 0) return;
    durability.damage = 0;
    equipment.setEquipment(slot, item);
  });
}

function giveDailyApples(player, day) {
  if (!hasBoon(6) || Number(player.getDynamicProperty(APPLE_DAY)) === day) return;
  const inventory = safe(() => player.getComponent("minecraft:inventory")?.container);
  if (!inventory) return;
  const remainder = inventory.addItem(new ItemStack("minecraft:enchanted_golden_apple", 10));
  if (remainder) safe(() => player.dimension.spawnItem(remainder, player.location));
  player.setDynamicProperty(APPLE_DAY, day);
  player.sendMessage("§6Gilded Morning: §r10 enchanted golden apples have arrived.");
}

function isAquatic(entity) {
  return safe(() => entity.matches({ families: ["aquatic"] })) ?? [
    "minecraft:drowned", "minecraft:guardian", "minecraft:elder_guardian",
  ].includes(entity.typeId);
}

function upkeepTick() {
  load();
  const day = Math.floor(world.getAbsoluteTime() / 24000);
  for (const player of world.getAllPlayers()) safe(() => {
    if (hasBoon(2)) {
      player.removeEffect("hunger");
      player.addEffect("saturation", 30, { amplifier: 0, showParticles: false });
    }
    if (hasBoon(4)) player.addEffect("resistance", 30, { amplifier: 0, showParticles: false });
    if (hasBoon(7)) player.addEffect("speed", 30, { amplifier: 0, showParticles: false });
    restoreArmor(player);
    giveDailyApples(player, day);
  });
  for (const dimensionId of ["overworld", "nether", "the_end"]) {
    const dimension = world.getDimension(dimensionId);
    if (hasBoon(1)) for (const sheep of dimension.getEntities({ type: "minecraft:sheep" }))
      safe(() => sheep.triggerEvent("minecraft:grow_wool"));
    for (const entity of dimension.getEntities()) safe(() => {
      equipNetherite(entity);
      if (hasBoon(5) && hostile(entity) && isAquatic(entity))
        entity.addEffect("speed", 30, { amplifier: 1, showParticles: false });
      if (hasBoon(6) && hostile(entity) && held(entity)?.typeId.includes("_axe"))
        entity.addEffect("speed", 30, { amplifier: 1, showParticles: false });
    });
  }
}

function bonusDamage(event) {
  load();
  const victim = event.hurtEntity;
  if (!valid(victim) || (damageGuard.get(victim.id) ?? 0) >= system.currentTick) return;
  const attacker = event.damageSource?.damagingEntity;
  if (!valid(attacker)) return;
  let multiplier = 0;
  if (attacker.typeId === "minecraft:player") {
    const weapon = held(attacker)?.typeId ?? "";
    if (hasBoon(7)) multiplier += .20;
    if (hasBoon(8) && event.damageSource?.cause === EntityDamageCause.entityAttack &&
        (weapon.includes("_axe") || weapon.includes("mace"))) multiplier += .25;
    if (hasBoon(9) && event.damageSource?.damagingProjectile &&
        (weapon.includes("bow") || event.damageSource.damagingProjectile.typeId === "minecraft:arrow"))
      multiplier += 1;
  } else {
    const typeId = attacker.typeId;
    if (hasBoon(1) && ["minecraft:spider", "minecraft:cave_spider"].includes(typeId)) multiplier += .5;
    if (hasBoon(2) && dimensionName(attacker) === "nether") multiplier += 1;
    if (hasBoon(3) && dimensionName(attacker) === "the_end") multiplier += .5;
    const time = world.getTimeOfDay();
    if (hasBoon(4) && hostile(attacker) && time >= 12500 && time <= 23500) multiplier += .5;
    if (hasBoon(5) && hostile(attacker) && isAquatic(attacker)) multiplier += .5;
    if (hasBoon(9) && attacker.location.y < 0) multiplier += 1;
    if (hasBoon(10) && ["minecraft:guardian", "minecraft:elder_guardian"].includes(typeId)) multiplier += 1;
  }
  if (multiplier <= 0) return;
  damageGuard.set(victim.id, system.currentTick + 2);
  system.run(() => safe(() => victim.applyDamage(event.damage * multiplier, {
    cause: EntityDamageCause.magic, damagingEntity: attacker,
  })));
}

function shootVoidBurst(skeleton, target) {
  if (!valid(skeleton) || !valid(target)) return;
  const start = { x: skeleton.location.x, y: skeleton.location.y + 1.7, z: skeleton.location.z };
  const dx = target.location.x - start.x, dy = target.location.y + 1 - start.y;
  const dz = target.location.z - start.z;
  const length = Math.max(.001, Math.hypot(dx, dy, dz));
  for (let shot = 0; shot < 4; shot++) system.runTimeout(() => safe(() => {
    if (!valid(skeleton) || !valid(target)) return;
    const projectile = skeleton.dimension.spawnEntity("cursefall:wither_soul_lance", start);
    const component = projectile.getComponent("minecraft:projectile");
    component.owner = skeleton;
    component.shoot({
      x: dx / length * 1.75 + (Math.random() - .5) * .09,
      y: dy / length * 1.75 + (Math.random() - .5) * .06,
      z: dz / length * 1.75 + (Math.random() - .5) * .09,
    }, { uncertainty: 0 });
  }), shot * 3);
}

function voidSkeletonTick() {
  if (!hasBoon(8) || system.currentTick % 50 !== 0) return;
  for (const dimensionName of ["overworld", "nether", "the_end"]) {
    const dimension = world.getDimension(dimensionName);
    for (const skeleton of dimension.getEntities({ type: "cursefall:void_skeleton" })) {
      const target = safe(() => dimension.getPlayers({
        location: skeleton.location, maxDistance: 40, closest: 1,
      })[0]);
      if (target) shootVoidBurst(skeleton, target);
    }
  }
}

export function installBoonSystem(options = {}) {
  allCursesActive = options.allCursesActive ?? allCursesActive;
  world.afterEvents.entityDie.subscribe(event => {
    if (event.deadEntity.typeId !== "cursefall:boon_master") return;
    world.setDynamicProperty(DEFEATED, true);
    world.setDynamicProperty(LAST_DAY, undefined);
    system.runTimeout(() => {
      world.sendMessage(allCursesActive()
        ? "§2The Boonmaster is defeated. The ten-day Boon covenant begins now."
        : "§2The Boonmaster is defeated. Complete all 100 curses to begin the ten-day Boon covenant.");
      progressionTick();
    }, 4);
  });
  world.afterEvents.entitySpawn.subscribe(event => system.run(() => equipNetherite(event.entity)));
  world.afterEvents.entityHurt.subscribe(bonusDamage);
  system.runInterval(progressionTick, 40);
  system.runInterval(upkeepTick, 20);
  system.runInterval(voidSkeletonTick, 10);
}
