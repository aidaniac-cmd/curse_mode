import {
  world, system, ItemStack, EquipmentSlot, EntityDamageCause, GameMode
} from "@minecraft/server";

const ACCESSORY_SLOTS = "cursefall:equipped_accessories";
const BAG_PREFIX = "cursefall:goodiebag_";
const useGuard = new Map();
const damageGuard = new Set();
const voidLevel = new Map();
const lastHatRoll = new Map();

const BOSS_BAGS = Object.freeze({
  "minecraft:wither": "cursefall:goodiebag_wither",
  "minecraft:ender_dragon": "cursefall:goodiebag_dragon",
  "cursefall:mutant": "cursefall:goodiebag_mutant",
  "cursefall:astraeus": "cursefall:goodiebag_astraeus",
  "cursefall:boon_master": "cursefall:goodiebag_boonmaster",
  "cursefall:fallen_beholder_phase3": "cursefall:goodiebag_cursefall",
});

const BAG_NAMES = Object.freeze({
  "cursefall:goodiebag_wither": "Wither Goodie Bag",
  "cursefall:goodiebag_dragon": "Dragon Goodie Bag",
  "cursefall:goodiebag_mutant": "Mutant Goodie Bag",
  "cursefall:goodiebag_astraeus": "Astraeus Goodie Bag",
  "cursefall:goodiebag_boonmaster": "Boonmaster Goodie Bag",
  "cursefall:goodiebag_cursefall": "Cursefall Goodie Bag",
});

const CANNON_PROJECTILES = Object.freeze([
  "cursefall:dragon_cannon_orb",
  "cursefall:wither_cannon_skull",
  "cursefall:space_gun_laser",
  "cursefall:cursed_dagger_projectile",
  "cursefall:helion_fireball",
  "cursefall:dragon_rift_orb",
  "cursefall:wither_soul_lance",
]);

const POSITIVE_EFFECTS = Object.freeze([
  "speed", "haste", "strength", "jump_boost", "regeneration", "resistance",
  "fire_resistance", "water_breathing", "night_vision", "health_boost",
  "absorption", "saturation", "slow_falling", "conduit_power", "village_hero",
]);

const HAT_EFFECTS = Object.freeze([
  "speed", "haste", "strength", "jump_boost", "regeneration",
  "resistance", "fire_resistance", "water_breathing", "night_vision",
]);

const safe = fn => {
  try { return fn(); }
  catch (error) {
    if (!["InvalidEntityError", "LocationInUnloadedChunkError"].includes(error?.name))
      console.warn(`[Cursefall Rewards] ${error}`);
  }
};

function accessories(player) {
  try { return JSON.parse(String(player.getDynamicProperty(ACCESSORY_SLOTS) || "[]")); }
  catch { return []; }
}

function hasAccessory(player, typeId) {
  return accessories(player).includes(typeId);
}

function inventory(player) {
  return player.getComponent("minecraft:inventory")?.container;
}

function give(player, typeId, amount = 1) {
  let remaining = amount;
  while (remaining > 0) {
    const count = Math.min(remaining, 64);
    const leftover = inventory(player)?.addItem(new ItemStack(typeId, count));
    if (leftover) player.dimension.spawnItem(leftover, player.location);
    remaining -= count;
  }
}

function consumeSelected(player, typeId) {
  const container = inventory(player);
  const slot = player.selectedSlotIndex;
  const stack = container?.getItem(slot);
  if (!stack || stack.typeId !== typeId) return false;
  if (stack.amount <= 1) container.setItem(slot, undefined);
  else { stack.amount -= 1; container.setItem(slot, stack); }
  return true;
}

function roll(minimum, maximum) {
  return minimum + Math.floor(Math.random() * (maximum - minimum + 1));
}

function openBag(player, bag) {
  if (!consumeSelected(player, bag)) return;
  if (bag === "cursefall:goodiebag_wither") {
    give(player, "minecraft:netherite_ingot", 10);
    give(player, "cursefall:wither_cannon");
    give(player, "cursefall:wither_emblem");
  } else if (bag === "cursefall:goodiebag_dragon") {
    give(player, "cursefall:dragon_cannon");
    give(player, "minecraft:diamond", 32);
    give(player, "cursefall:ender_dragon_emblem");
  } else if (bag === "cursefall:goodiebag_mutant") {
    give(player, "cursefall:mutant_core", roll(10, 15));
    give(player, "cursefall:mutants_blade");
    give(player, "cursefall:mutant_mace");
    give(player, "minecraft:enchanted_golden_apple", 15);
  } else if (bag === "cursefall:goodiebag_astraeus") {
    give(player, "cursefall:helions_blade");
    give(player, "cursefall:shield_of_the_cosmos");
    give(player, "cursefall:space_gun");
    give(player, "cursefall:cosmic_crystal", 12);
  } else if (bag === "cursefall:goodiebag_boonmaster") {
    give(player, "cursefall:boonmaster_head");
    give(player, "cursefall:boonmaster_hat");
    give(player, "cursefall:doubloon", roll(10, 12));
  } else if (bag === "cursefall:goodiebag_cursefall") {
    give(player, "cursefall:cursefalls_blade");
    give(player, "cursefall:cursed_cannon");
    give(player, "cursefall:throwing_dagger", 16);
    give(player, "cursefall:cursed_apple", 25);
  }
  safe(() => player.playSound("random.levelup", { volume: 1, pitch: 1.25 }));
  safe(() => player.dimension.spawnParticle("minecraft:totem_particle", {
    x: player.location.x, y: player.location.y + 1, z: player.location.z,
  }));
  player.sendMessage(`§6[Boss Rewards]§r Opened §e${BAG_NAMES[bag]}§r.`);
}

function awardPerPlayer(dead) {
  const bag = BOSS_BAGS[dead.typeId];
  if (!bag) return;
  const players = world.getAllPlayers();
  for (const player of players) safe(() => {
    player.dimension.spawnItem(new ItemStack(bag, 1), {
      x: player.location.x, y: player.location.y + .5, z: player.location.z,
    });
    player.sendMessage(`§6[Boss Rewards]§r Your §e${BAG_NAMES[bag]}§r dropped at your feet.`);
    player.playSound("random.orb", { volume: .9, pitch: .8 });
  });
  world.sendMessage(`§6[Boss Rewards]§r ${players.length} ${BAG_NAMES[bag]}${players.length === 1 ? "" : "s"} awarded—one per online player.`);
}

function direction(player) {
  const d = player.getViewDirection();
  const length = Math.max(.001, Math.hypot(d.x, d.y, d.z));
  return { x: d.x / length, y: d.y / length, z: d.z / length };
}

function shoot(player, typeId, speed = 2.2, uncertainty = 0) {
  safe(() => {
    const d = direction(player);
    const projectile = player.dimension.spawnEntity(typeId, {
      x: player.location.x + d.x,
      y: player.location.y + 1.55 + d.y * .4,
      z: player.location.z + d.z,
    });
    const component = projectile.getComponent("minecraft:projectile");
    component.owner = player;
    component.shoot({ x: d.x * speed, y: d.y * speed, z: d.z * speed }, { uncertainty });
  });
}

function ready(player, key, ticks) {
  const id = `${player.id}:${key}`;
  if ((useGuard.get(id) || 0) > system.currentTick) return false;
  useGuard.set(id, system.currentTick + ticks);
  return true;
}

function boonmasterLaser(player) {
  if (!ready(player, "boonmaster_head", 3)) return;
  shoot(player, "cursefall:boonmaster_head_laser", 2.8, .002);
  safe(() => player.playSound("cursefall.celestial_laser", { volume: .55, pitch: 1.65 }));
}

function cursedCannon(player) {
  if (!ready(player, "cursed_cannon", 10)) return;
  safe(() => player.playSound("mob.wither.shoot", { volume: 1.1, pitch: .55 }));
  CANNON_PROJECTILES.forEach((typeId, index) =>
    system.runTimeout(() => {
      if (player.isValid) shoot(player, typeId, 1.9 + index * .06, .035 + index * .006);
    }, index));
}

function throwDagger(player) {
  if (!ready(player, "throwing_dagger", 6)) return;
  if (!consumeSelected(player, "cursefall:throwing_dagger")) return;
  shoot(player, "cursefall:cursed_dagger_projectile", 2.65, .006);
  safe(() => player.playSound("item.trident.throw", { volume: .8, pitch: 1.45 }));
}

function attackLine(player, damage) {
  const d = direction(player);
  const hit = new Set();
  for (let step = 1; step <= 14; step++) {
    const point = {
      x: player.location.x + d.x * step,
      y: player.location.y + 1 + d.y * step,
      z: player.location.z + d.z * step,
    };
    for (const entity of player.dimension.getEntities({ location: point, maxDistance: 1.65 })) {
      if (entity.id === player.id || entity.typeId === "minecraft:player" || hit.has(entity.id)) continue;
      hit.add(entity.id);
      safe(() => entity.applyDamage(damage, {
        cause: EntityDamageCause.entityAttack, damagingEntity: player,
      }));
    }
  }
}

function cursefallBlade(player) {
  const d = direction(player);
  if (player.isSneaking) {
    if (!ready(player, "cursefall_blade_dash", 60)) return;
    player.applyImpulse({ x: d.x * 2.9, y: Math.max(.12, d.y * .35), z: d.z * 2.9 });
    attackLine(player, 200);
    safe(() => player.playSound("cursefall.helion_dash", { volume: 1.1, pitch: .65 }));
    return;
  }
  if (!ready(player, "cursefall_blade_slam", 80)) return;
  player.applyImpulse({ x: d.x * .9, y: 1.15, z: d.z * .9 });
  safe(() => player.playSound("mob.enderdragon.flap", { volume: .8, pitch: .7 }));
  system.runTimeout(() => safe(() => {
    if (!player.isValid) return;
    const center = player.location;
    player.dimension.spawnParticle("minecraft:huge_explosion_emitter", center);
    player.dimension.playSound("random.explode", center, { volume: 1.3, pitch: .62 });
    for (const entity of player.dimension.getEntities({ location: center, maxDistance: 6 })) {
      if (entity.id === player.id || entity.typeId === "minecraft:player") continue;
      entity.applyDamage(100, { cause: EntityDamageCause.entityAttack, damagingEntity: player });
      const dx = entity.location.x - center.x, dz = entity.location.z - center.z;
      const length = Math.max(.01, Math.hypot(dx, dz));
      entity.applyKnockback({ x: dx / length * 2.8, z: dz / length * 2.8 }, .8);
    }
  }), 18);
}

function useReward(player, typeId) {
  if (player?.typeId !== "minecraft:player") return;
  if (typeId.startsWith(BAG_PREFIX)) return openBag(player, typeId);
  if (typeId === "cursefall:boonmaster_head") return boonmasterLaser(player);
  if (typeId === "cursefall:cursed_cannon") return cursedCannon(player);
  if (typeId === "cursefall:throwing_dagger") return throwDagger(player);
  if (typeId === "cursefall:cursefalls_blade") return cursefallBlade(player);
}

function drinkCursedApple(player) {
  for (const effect of POSITIVE_EFFECTS)
    safe(() => player.addEffect(effect, 36000, { amplifier: 4, showParticles: true }));
  safe(() => player.playSound("random.totem", { volume: 1, pitch: .75 }));
  player.sendMessage("§4[Cursefall]§r The Cursed Apple grants every positive effect at level V for 30 minutes.");
}

function hatTick(player) {
  const hat = safe(() => player.getComponent("minecraft:equippable")?.getEquipment(EquipmentSlot.Head));
  if (hat?.typeId !== "cursefall:boonmaster_hat") { lastHatRoll.delete(player.id); return; }
  if ((lastHatRoll.get(player.id) || 0) > system.currentTick) return;
  lastHatRoll.set(player.id, system.currentTick + 1200);
  const effect = HAT_EFFECTS[Math.floor(Math.random() * HAT_EFFECTS.length)];
  safe(() => player.addEffect(effect, 1220, { amplifier: 1, showParticles: true }));
  player.sendMessage(`§2[Boonmaster Hat]§r Rolled §a${effect.replaceAll("_", " ")} II§r for 60 seconds.`);
}

function hasGroundBelow(player) {
  const x = Math.floor(player.location.x), z = Math.floor(player.location.z);
  for (let offset = 1; offset <= 12; offset++) {
    const block = safe(() => player.dimension.getBlock({
      x, y: Math.floor(player.location.y) - offset, z,
    }));
    if (block && !block.isAir && !block.isLiquid) return true;
  }
  return false;
}

function voidWalkTick(player) {
  const equipped = hasAccessory(player, "cursefall:ender_dragon_emblem");
  const survival = safe(() => player.getGameMode() === GameMode.Survival);
  if (!equipped || !survival || player.dimension.id !== "minecraft:the_end") {
    voidLevel.delete(player.id);
    return;
  }
  if (hasGroundBelow(player)) {
    voidLevel.delete(player.id);
    return;
  }
  const level = voidLevel.get(player.id) ?? player.location.y;
  voidLevel.set(player.id, level);
  safe(() => player.addEffect("slow_falling", 8, { amplifier: 0, showParticles: false }));
  if (Math.abs(player.location.y - level) > .08)
    safe(() => player.teleport({ x: player.location.x, y: level, z: player.location.z }));
}

export function installBossRewardSystem() {
  world.afterEvents.entityDie.subscribe(event => system.run(() => awardPerPlayer(event.deadEntity)));
  world.afterEvents.itemUse.subscribe(event => useReward(event.source, event.itemStack?.typeId));
  safe(() => world.afterEvents.itemCompleteUse?.subscribe(event => {
    if (event.itemStack?.typeId === "cursefall:cursed_apple") drinkCursedApple(event.source);
  }));
  safe(() => world.beforeEvents.entityHurt?.subscribe(event => {
    const player = event.hurtEntity;
    if (player?.typeId !== "minecraft:player" || !hasAccessory(player, "cursefall:wither_emblem")) return;
    if (String(event.damageSource?.cause).toLowerCase().includes("wither")) event.cancel = true;
  }));
  world.afterEvents.entityHurt.subscribe(event => {
    const attacker = event.damageSource?.damagingEntity;
    const victim = event.hurtEntity;
    if (attacker?.typeId !== "minecraft:player" || attacker.dimension.id !== "minecraft:nether") return;
    if (!hasAccessory(attacker, "cursefall:wither_emblem") || damageGuard.has(victim.id)) return;
    damageGuard.add(victim.id);
    system.run(() => {
      safe(() => victim.applyDamage(event.damage, {
        cause: EntityDamageCause.entityAttack, damagingEntity: attacker,
      }));
      damageGuard.delete(victim.id);
    });
  });
  system.runInterval(() => {
    for (const player of world.getAllPlayers()) safe(() => {
      hatTick(player);
      voidWalkTick(player);
    });
  }, 2);
}
