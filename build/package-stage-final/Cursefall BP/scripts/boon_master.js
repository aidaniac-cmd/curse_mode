import { world, system, EntityDamageCause } from "@minecraft/server";

const TYPE = "cursefall:boon_master";
const state = new Map();
const safe = fn => {
  try { return fn(); }
  catch (error) {
    if (!["InvalidEntityError", "LocationInUnloadedChunkError"].includes(error?.name))
      console.warn(`[Boonmaster] ${error}`);
  }
};
const valid = entity => safe(() => entity?.isValid) ?? false;
const direction = (from, to) => {
  const x = to.x - from.x, y = to.y - from.y, z = to.z - from.z;
  const length = Math.max(.001, Math.hypot(x, y, z));
  return { x: x / length, y: y / length, z: z / length };
};

function targetFor(boss) {
  return safe(() => boss.dimension.getPlayers({
    location: boss.location, maxDistance: 64, closest: 1,
  })[0]);
}

function healthRatio(boss) {
  return safe(() => {
    const health = boss.getComponent("minecraft:health");
    return health.currentValue / health.effectiveMax;
  }) ?? 1;
}

function particleLine(boss, start, end, particle, count = 18) {
  for (let index = 0; index <= count; index++) {
    const t = index / count;
    safe(() => boss.dimension.spawnParticle(particle, {
      x: start.x + (end.x - start.x) * t,
      y: start.y + (end.y - start.y) * t,
      z: start.z + (end.z - start.z) * t,
    }));
  }
}

function shootLaser(boss, target) {
  if (!valid(boss) || !valid(target)) return;
  const start = { x: boss.location.x, y: boss.location.y + 4.8, z: boss.location.z };
  const end = { x: target.location.x, y: target.location.y + 1, z: target.location.z };
  particleLine(boss, start, end, "minecraft:endrod", 20);
  safe(() => {
    boss.playAnimation("animation.cursefall.boon_master.laser_recoil", { blendOutTime: .08 });
    boss.dimension.playSound("cursefall.celestial_laser", start, { volume: .85, pitch: 1.45 });
    const laser = boss.dimension.spawnEntity("cursefall:celestial_laser", start);
    const projectile = laser.getComponent("minecraft:projectile");
    const aim = direction(start, end);
    projectile.owner = boss;
    projectile.shoot({ x: aim.x * 2.5, y: aim.y * 2.5, z: aim.z * 2.5 }, { uncertainty: 0 });
  });
}

function telegraphLaser(boss, target) {
  if (!valid(boss) || !valid(target)) return;
  const start = { x: boss.location.x, y: boss.location.y + 4.8, z: boss.location.z };
  const end = { x: target.location.x, y: target.location.y + 1, z: target.location.z };
  particleLine(boss, start, end, "minecraft:basic_flame_particle", 12);
  safe(() => boss.dimension.playSound("beacon.activate", start, { volume: .45, pitch: 1.8 }));
  system.runTimeout(() => shootLaser(boss, target), 4);
}

function jumpWarning(boss) {
  if (!valid(boss)) return;
  safe(() => {
    boss.playAnimation("animation.cursefall.boon_master.jump_charge", { blendOutTime: .08 });
    boss.dimension.playSound("random.anvil_use", boss.location, { volume: .9, pitch: .55 });
  });
  for (const delay of [0, 6, 12, 18, 24]) system.runTimeout(() => {
    if (!valid(boss)) return;
    const radius = 1.8 + delay / 12;
    for (let index = 0; index < 20; index++) {
      const angle = index * Math.PI * 2 / 20;
      safe(() => boss.dimension.spawnParticle(
        delay < 18 ? "minecraft:crop_growth_emitter" : "minecraft:knockback_roar_particle",
        {
          x: boss.location.x + Math.cos(angle) * radius,
          y: boss.location.y + .12,
          z: boss.location.z + Math.sin(angle) * radius,
        },
      ));
    }
    safe(() => boss.dimension.spawnParticle("minecraft:basic_smoke_particle", {
      x: boss.location.x + (Math.random() - .5) * 1.5,
      y: boss.location.y + .8,
      z: boss.location.z + (Math.random() - .5) * 1.5,
    }));
  }, delay);
}

function launchJump(boss, target) {
  if (!valid(boss) || !valid(target)) return;
  const aim = direction(boss.location, target.location);
  safe(() => {
    boss.dimension.playSound("mob.iron_golem.attack", boss.location, { volume: 1.1, pitch: .6 });
    boss.applyImpulse({ x: aim.x * 1.15, y: 1.38, z: aim.z * 1.15 });
  });
  system.runTimeout(() => landJump(boss), 20);
}

function landJump(boss) {
  if (!valid(boss)) return;
  const center = boss.location;
  safe(() => {
    boss.playAnimation("animation.cursefall.boon_master.land", { blendOutTime: .1 });
    boss.dimension.playSound("random.explode", center, { volume: 1.25, pitch: .58 });
    boss.dimension.spawnParticle("minecraft:huge_explosion_emitter", center);
  });
  for (let index = 0; index < 28; index++) {
    const angle = index * Math.PI * 2 / 28;
    const radius = 5.5;
    safe(() => boss.dimension.spawnParticle("minecraft:knockback_roar_particle", {
      x: center.x + Math.cos(angle) * radius,
      y: center.y + .15,
      z: center.z + Math.sin(angle) * radius,
    }));
  }
  for (const player of safe(() => boss.dimension.getPlayers({
    location: center, maxDistance: 6.5,
  })) ?? []) safe(() => {
    const away = direction(center, player.location);
    player.applyKnockback({ x: away.x * 2.2, z: away.z * 2.2 }, 1.05);
    player.applyDamage(22, { cause: EntityDamageCause.magic, damagingEntity: boss });
  });
}

function tickBoss(boss) {
  const target = targetFor(boss);
  if (!target) return;
  const current = state.get(boss.id) ?? {
    split: false, nextLaser: system.currentTick, nextJump: system.currentTick + 50,
  };
  const split = healthRatio(boss) <= .5;
  if (split && !current.split) safe(() => {
    current.split = true;
    boss.addTag("cursefall:boonmaster_split");
    boss.dimension.playSound("random.anvil_break", boss.location, { volume: 1.3, pitch: .6 });
    boss.dimension.spawnParticle("minecraft:totem_particle", {
      x: boss.location.x, y: boss.location.y + 4.1, z: boss.location.z,
    });
    world.sendMessage("§5The Boonmaster's head tears free! §aJade optics acquire their targets...");
  });
  if (split && system.currentTick >= current.nextLaser) {
    telegraphLaser(boss, target);
    current.nextLaser = system.currentTick + 14;
  }
  if (split && system.currentTick >= current.nextJump) {
    jumpWarning(boss);
    system.runTimeout(() => launchJump(boss, target), 27);
    current.nextJump = system.currentTick + 105;
  }
  state.set(boss.id, current);
}

export function installBoonmasterSystem() {
  system.runInterval(() => {
    const alive = new Set();
    for (const dimensionName of ["overworld", "nether", "the_end"]) {
      const dimension = world.getDimension(dimensionName);
      for (const boss of dimension.getEntities({ type: TYPE })) {
        alive.add(boss.id);
        tickBoss(boss);
      }
    }
    for (const id of state.keys()) if (!alive.has(id)) state.delete(id);
  }, 2);
}
