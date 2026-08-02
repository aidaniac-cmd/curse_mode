import { world, system, EntityDamageCause } from "@minecraft/server";

const P1 = "cursefall:fallen_beholder_phase1";
const P2 = "cursefall:fallen_beholder_phase2";
const P3 = "cursefall:fallen_beholder_phase3";
const SIGIL = "cursefall:fallen_beholder_sigil";
const phases = [P1, P2, P3];
const state = new Map();
const planets = new Map();
const beamDamage = new Map();

const safe = fn => {
  try { return fn(); }
  catch (error) {
    if (!["InvalidEntityError", "LocationInUnloadedChunkError"].includes(error?.name))
      console.warn(`[Fallen Beholder] ${error}`);
  }
};
const valid = entity => safe(() => entity?.isValid) ?? false;
const now = () => system.currentTick;
const randomInt = (minimum, maximum) => minimum + Math.floor(Math.random() * (maximum - minimum + 1));
const distance = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
const direction = (from, to) => {
  const x = to.x - from.x, y = to.y - from.y, z = to.z - from.z;
  const length = Math.max(.001, Math.hypot(x, y, z));
  return { x: x / length, y: y / length, z: z / length };
};
const targetFor = (boss, range = 96) => safe(() => boss.dimension.getPlayers({
  location: boss.location, maxDistance: range, closest: 1,
})[0]);
const healthRatio = boss => safe(() => {
  const health = boss.getComponent("minecraft:health");
  return health.currentValue / health.effectiveMax;
}) ?? 1;
const animation = (boss, name, blend = .12) => safe(() => boss.playAnimation(name, { blendOutTime: blend }));
const sound = (boss, name, volume = 1, pitch = 1) =>
  safe(() => boss.dimension.playSound(name, boss.location, { volume, pitch }));

function shootAt(owner, target, type, speed = 1.8, uncertainty = 0, y = 1.7) {
  safe(() => {
    if (!valid(owner) || !valid(target)) return;
    const start = { x: owner.location.x, y: owner.location.y + y, z: owner.location.z };
    const aim = { x: target.location.x, y: target.location.y + 1, z: target.location.z };
    const projectile = owner.dimension.spawnEntity(type, start);
    const component = projectile.getComponent("minecraft:projectile");
    const vector = direction(start, aim);
    component.owner = owner;
    component.shoot(
      {
        x: vector.x * speed + (Math.random() - .5) * uncertainty,
        y: vector.y * speed + (Math.random() - .5) * uncertainty,
        z: vector.z * speed + (Math.random() - .5) * uncertainty,
      },
      { uncertainty: 0 },
    );
  });
}

function hurtPlayers(owner, center, radius, damage, launch = .45) {
  for (const player of safe(() => owner.dimension.getPlayers({ location: center, maxDistance: radius })) ?? [])
    safe(() => {
      player.applyDamage(damage, { cause: EntityDamageCause.entityAttack, damagingEntity: owner });
      const away = direction(center, player.location);
      player.applyKnockback({ x: away.x * 1.8, z: away.z * 1.8 }, launch);
    });
}

function ring(dimension, center, radius, particle, count = 24, y = .12) {
  for (let index = 0; index < count; index++) {
    const angle = index * Math.PI * 2 / count;
    safe(() => dimension.spawnParticle(particle, {
      x: center.x + Math.cos(angle) * radius,
      y: center.y + y,
      z: center.z + Math.sin(angle) * radius,
    }));
  }
}

function phase1Daggers(boss, target) {
  animation(boss, "animation.cursefall.fallen.phase1.daggers");
  sound(boss, "crossbow.shoot", .8, 1.5);
  for (let shot = 0; shot < 3; shot++)
    system.runTimeout(() => shootAt(boss, target, "cursefall:fallen_beholder_dagger", 2.25, .08, 1.45), 5 + shot * 4);
}

function phase1Dash(boss, target) {
  animation(boss, "animation.cursefall.fallen.phase1.dash");
  sound(boss, "cursefall.helion_dash", .9, 1.25);
  const aim = direction(boss.location, target.location);
  system.runTimeout(() => safe(() => {
    if (valid(boss)) boss.applyImpulse({ x: aim.x * 2.8, y: .16, z: aim.z * 2.8 });
  }), 6);
  system.runTimeout(() => {
    if (!valid(boss)) return;
    hurtPlayers(boss, boss.location, 3.2, 30, .55);
    ring(boss.dimension, boss.location, 2.8, "minecraft:critical_hit_emitter", 16);
  }, 12);
}

function phase1Jump(boss, target) {
  animation(boss, "animation.cursefall.fallen.phase1.jump_slam");
  sound(boss, "random.anvil_use", .9, .75);
  const impact = { x: target.location.x, y: target.location.y, z: target.location.z };
  for (const delay of [0, 5, 10, 15])
    system.runTimeout(() => valid(boss) && ring(boss.dimension, impact, 2 + delay / 6, "minecraft:critical_hit_emitter", 18), delay);
  system.runTimeout(() => safe(() => {
    if (!valid(boss)) return;
    const aim = direction(boss.location, impact);
    boss.applyImpulse({ x: aim.x * 1.4, y: 1.05, z: aim.z * 1.4 });
  }), 10);
  system.runTimeout(() => {
    if (!valid(boss)) return;
    sound(boss, "random.explode", 1.1, .7);
    safe(() => boss.dimension.spawnParticle("minecraft:huge_explosion_emitter", boss.location));
    hurtPlayers(boss, boss.location, 5.2, 38, .9);
  }, 25);
}

function tickPhase1(boss, target, current) {
  if (!target || now() < current.nextAttack) return;
  const attack = current.cursor++ % 3;
  current.nextAttack = now() + (attack === 2 ? 58 : 42);
  if (attack === 0) phase1Daggers(boss, target);
  else if (attack === 1) phase1Dash(boss, target);
  else phase1Jump(boss, target);
}

function phase2Dragon(boss, target) {
  animation(boss, "animation.cursefall.fallen.phase2.dragon_cast");
  sound(boss, "mob.enderdragon.shoot", 1.1, .72);
  for (let shot = 0; shot < 8; shot++)
    system.runTimeout(() => shootAt(boss, target, "cursefall:dragon_rift_orb", 1.6, .2, 3.2), 12 + shot * 3);
}

function phase2Slam(boss, target) {
  animation(boss, "animation.cursefall.fallen.phase2.slam");
  const impact = { x: target.location.x, y: target.location.y, z: target.location.z };
  for (const delay of [0, 6, 12, 18, 24])
    system.runTimeout(() => valid(boss) && ring(boss.dimension, impact, 2.5 + delay / 7, "minecraft:knockback_roar_particle", 24), delay);
  system.runTimeout(() => safe(() => {
    if (!valid(boss)) return;
    const aim = direction(boss.location, impact);
    boss.applyImpulse({ x: aim.x * 1.05, y: .85, z: aim.z * 1.05 });
  }), 17);
  system.runTimeout(() => {
    if (!valid(boss)) return;
    sound(boss, "random.explode", 1.4, .55);
    safe(() => boss.dimension.spawnParticle("minecraft:huge_explosion_emitter", boss.location));
    hurtPlayers(boss, boss.location, 8, 55, 1.25);
  }, 32);
}

function phase2Block(boss, target) {
  animation(boss, "animation.cursefall.fallen.phase2.block_throw");
  sound(boss, "dig.stone", 1.2, .6);
  for (const delay of [3, 9, 15, 21])
    system.runTimeout(() => valid(boss) && safe(() => boss.dimension.spawnParticle("minecraft:basic_smoke_particle", {
      x: boss.location.x - 1.2, y: boss.location.y + 4.2, z: boss.location.z,
    })), delay);
  system.runTimeout(() => {
    if (!valid(boss) || !valid(target)) return;
    sound(boss, "mob.iron_golem.attack", 1.1, .6);
    shootAt(boss, target, "cursefall:fallen_beholder_block", 1.45, .025, 4.1);
  }, 30);
}

function pointRayDistance(point, origin, directionVector, length) {
  const px = point.x - origin.x, py = point.y - origin.y, pz = point.z - origin.z;
  const projected = Math.max(0, Math.min(length, px * directionVector.x + py * directionVector.y + pz * directionVector.z));
  const closest = {
    x: origin.x + directionVector.x * projected,
    y: origin.y + directionVector.y * projected,
    z: origin.z + directionVector.z * projected,
  };
  return distance(point, closest);
}

function startCoreBeam(boss, current) {
  current.beamStart = now();
  current.beamEnds = now() + 240;
  current.beamAngle = Math.atan2(
    (targetFor(boss)?.location.z ?? boss.location.z + 1) - boss.location.z,
    (targetFor(boss)?.location.x ?? boss.location.x + 1) - boss.location.x,
  );
  current.nextBeam = current.beamEnds + randomInt(1200, 1800);
  current.nextAttack = current.beamEnds + 12;
  safe(() => boss.triggerEvent("cursefall:root"));
  animation(boss, "animation.cursefall.fallen.phase2.core_beam");
  sound(boss, "beacon.activate", 1.4, .55);
  world.sendMessage("§4[The Fallen Beholder] §cTHE CORE OPENS — RUN WITH THE ROTATION!");
}

function tickCoreBeam(boss, current) {
  if (now() >= current.beamEnds) {
    current.beamEnds = 0;
    safe(() => boss.triggerEvent("cursefall:unroot"));
    animation(boss, "animation.cursefall.fallen.phase2.idle");
    sound(boss, "beacon.deactivate", 1.2, .65);
    return;
  }
  const progress = (now() - current.beamStart) / Math.max(1, current.beamEnds - current.beamStart);
  const angle = current.beamAngle + progress * Math.PI * 2;
  const ray = { x: Math.cos(angle), y: 0, z: Math.sin(angle) };
  const origin = { x: boss.location.x, y: boss.location.y + 3.05, z: boss.location.z };
  for (let step = 1; step <= 30; step += 1.25)
    safe(() => boss.dimension.spawnParticle(
      step % 2 < 1 ? "minecraft:sonic_explosion" : "minecraft:endrod",
      { x: origin.x + ray.x * step, y: origin.y, z: origin.z + ray.z * step },
    ));
  for (const player of safe(() => boss.dimension.getPlayers({ location: boss.location, maxDistance: 32 })) ?? []) {
    const center = { x: player.location.x, y: player.location.y + 1, z: player.location.z };
    if (pointRayDistance(center, origin, ray, 30) > 1.35) continue;
    if ((beamDamage.get(player.id) ?? 0) > now()) continue;
    beamDamage.set(player.id, now() + 10);
    safe(() => player.applyDamage(22, { cause: EntityDamageCause.magic, damagingEntity: boss }));
  }
}

function tickPhase2(boss, target, current) {
  if (healthRatio(boss) <= .5 && !boss.hasTag("cursefall:mutant_pair")) safe(() => {
    boss.addTag("cursefall:mutant_pair");
    for (const side of [-1, 1]) {
      const mutant = boss.dimension.spawnEntity("cursefall:mutant", {
        x: boss.location.x + side * 8, y: boss.location.y, z: boss.location.z + 2,
      });
      mutant.addTag("cursefall:beholder_summon");
    }
    world.sendMessage("§4[The Fallen Beholder] §cTwo Mutants answer the wounded core!");
  });
  if (current.beamEnds) return tickCoreBeam(boss, current);
  if (now() >= current.nextBeam) return startCoreBeam(boss, current);
  if (!target || now() < current.nextAttack) return;
  const attack = current.cursor++ % 3;
  current.nextAttack = now() + (attack === 2 ? 95 : 76);
  if (attack === 0) phase2Dragon(boss, target);
  else if (attack === 1) phase2Slam(boss, target);
  else phase2Block(boss, target);
}

function phase3ArmSlam(boss, target, current) {
  current.busyUntil = now() + 44;
  animation(boss, "animation.cursefall.fallen.phase3.arm_slam");
  const impact = { x: target.location.x, y: target.location.y, z: target.location.z };
  sound(boss, "mob.warden.heartbeat", 1.2, .55);
  for (let delay = 0; delay <= 34; delay += 5)
    system.runTimeout(() => {
      if (!valid(boss)) return;
      ring(boss.dimension, impact, 2 + delay / 8, delay < 25 ? "minecraft:critical_hit_emitter" : "minecraft:knockback_roar_particle", 26);
    }, delay);
  system.runTimeout(() => {
    if (!valid(boss)) return;
    sound(boss, "random.explode", 1.5, .5);
    safe(() => boss.dimension.spawnParticle("minecraft:huge_explosion_emitter", impact));
    hurtPlayers(boss, impact, 6.5, 70, 1.35);
  }, 36);
}

function startEyeLasers(boss, target, current) {
  current.busyUntil = now() + 120;
  current.laserEnds = current.busyUntil;
  current.laserDirection = direction(
    { x: boss.location.x, y: boss.location.y + 9.2, z: boss.location.z },
    { x: target.location.x, y: target.location.y + 1, z: target.location.z },
  );
  animation(boss, "animation.cursefall.fallen.phase3.eye_laser");
  sound(boss, "cursefall.celestial_laser", 1.1, .65);
}

function tickEyeLasers(boss, current) {
  if (now() >= current.laserEnds) {
    current.laserEnds = 0;
    animation(boss, "animation.cursefall.fallen.phase3.idle");
    return;
  }
  const target = targetFor(boss);
  if (!target) return;
  const origin = { x: boss.location.x, y: boss.location.y + 9.2, z: boss.location.z - 1.3 };
  const wanted = direction(origin, { x: target.location.x, y: target.location.y + 1, z: target.location.z });
  const blend = .045;
  const mixed = {
    x: current.laserDirection.x * (1 - blend) + wanted.x * blend,
    y: current.laserDirection.y * (1 - blend) + wanted.y * blend,
    z: current.laserDirection.z * (1 - blend) + wanted.z * blend,
  };
  const normalized = direction({ x: 0, y: 0, z: 0 }, mixed);
  current.laserDirection = normalized;
  for (const offset of [-.28, .28])
    for (let step = 1; step <= 42; step += 1.5)
      safe(() => boss.dimension.spawnParticle("minecraft:endrod", {
        x: origin.x + offset + normalized.x * step,
        y: origin.y + normalized.y * step,
        z: origin.z + normalized.z * step,
      }));
  for (const player of safe(() => boss.dimension.getPlayers({ location: boss.location, maxDistance: 44 })) ?? []) {
    if (pointRayDistance({ x: player.location.x, y: player.location.y + 1, z: player.location.z }, origin, normalized, 42) > 1.15) continue;
    if ((beamDamage.get(player.id) ?? 0) > now()) continue;
    beamDamage.set(player.id, now() + 8);
    safe(() => player.applyDamage(18, { cause: EntityDamageCause.magic, damagingEntity: boss }));
  }
}

function phase3Planets(boss, target, current) {
  current.busyUntil = now() + 80;
  animation(boss, "animation.cursefall.fallen.phase3.planet_rain");
  sound(boss, "cursefall.planet_fall", 1.4, .58);
  for (let index = 0; index < 8; index++) system.runTimeout(() => {
    if (!valid(boss) || !valid(target)) return;
    const angle = index * Math.PI * 2 / 8 + Math.random() * .3;
    const radius = index === 0 ? 0 : 4 + (index % 3) * 3;
    const impact = {
      x: target.location.x + Math.cos(angle) * radius,
      y: target.location.y,
      z: target.location.z + Math.sin(angle) * radius,
    };
    ring(boss.dimension, impact, 3.5, "minecraft:critical_hit_emitter", 22);
    const planet = safe(() => boss.dimension.spawnEntity("cursefall:celestial_planet", {
      x: impact.x, y: impact.y + 24, z: impact.z,
    }));
    if (planet) planets.set(planet.id, { entity: planet, owner: boss, impact, age: 0 });
  }, 12 + index * 5);
}

const STORM_PROJECTILES = [
  "cursefall:fallen_beholder_dagger", "cursefall:dragon_rift_orb",
  "cursefall:wither_soul_lance", "cursefall:helion_fireball",
  "cursefall:celestial_laser", "minecraft:arrow",
];

function phase3Storm(boss, target, current) {
  current.busyUntil = now() + 90;
  animation(boss, "animation.cursefall.fallen.phase3.projectile_storm");
  world.sendMessage("§4[The Fallen Beholder] §cTHE CURSEFALL OPENS!");
  for (let wave = 0; wave < 14; wave++) system.runTimeout(() => {
    if (!valid(boss) || !valid(target)) return;
    for (let shot = 0; shot < 4; shot++) {
      const type = STORM_PROJECTILES[(wave + shot) % STORM_PROJECTILES.length];
      shootAt(boss, target, type, 1.45 + Math.random() * .75, .35, 9.0);
    }
  }, 8 + wave * 5);
  system.runTimeout(() => valid(boss) && animation(boss, "animation.cursefall.fallen.phase3.idle"), 85);
}

const SUMMON_POOL = [
  "cursefall:mutant", "cursefall:boon_master", "cursefall:astraeus",
  "cursefall:pillager_king", "minecraft:wither", "minecraft:warden",
];

function summonRandomBoss(boss, current) {
  current.nextSummon = now() + 2400;
  current.busyUntil = Math.max(current.busyUntil, now() + 50);
  animation(boss, "animation.cursefall.fallen.phase3.summon");
  const type = SUMMON_POOL[Math.floor(Math.random() * SUMMON_POOL.length)];
  system.runTimeout(() => safe(() => {
    if (!valid(boss)) return;
    const summon = boss.dimension.spawnEntity(type, {
      x: boss.location.x + (Math.random() < .5 ? -12 : 12),
      y: boss.location.y,
      z: boss.location.z + 8,
    });
    summon.addTag("cursefall:beholder_summon");
    world.sendMessage(`§4[The Fallen Beholder] §cA stolen boss-shape enters the arena: §f${type.replace("cursefall:", "").replace("minecraft:", "").replaceAll("_", " ")}§c!`);
  }), 28);
}

function tickPhase3(boss, target, current) {
  if (current.laserEnds) tickEyeLasers(boss, current);
  if (now() >= current.nextSummon) summonRandomBoss(boss, current);
  if (!target || now() < current.nextAttack || now() < current.busyUntil || current.laserEnds) return;
  const attack = current.cursor++ % 4;
  current.nextAttack = now() + 100;
  if (attack === 0) phase3ArmSlam(boss, target, current);
  else if (attack === 1) startEyeLasers(boss, target, current);
  else if (attack === 2) phase3Planets(boss, target, current);
  else phase3Storm(boss, target, current);
}

function tickPlanets() {
  for (const [id, current] of planets) {
    if (!valid(current.entity) || !valid(current.owner)) {
      planets.delete(id);
      continue;
    }
    current.age += 2;
    if (current.age >= 38 || current.entity.location.y <= current.impact.y + 2) {
      const dimension = current.entity.dimension;
      safe(() => dimension.playSound("cursefall.celestial_impact", current.impact, { volume: 1.7, pitch: .45 }));
      safe(() => dimension.spawnParticle("minecraft:huge_explosion_emitter", current.impact));
      hurtPlayers(current.owner, current.impact, 5.2, 100, 1.4);
      safe(() => dimension.createExplosion(current.impact, 4, { breaksBlocks: false, causesFire: false, source: current.owner }));
      safe(() => current.entity.remove());
      planets.delete(id);
      continue;
    }
    safe(() => current.entity.teleport({
      x: current.impact.x, y: current.entity.location.y - 1.35, z: current.impact.z,
    }, { keepVelocity: false }));
    safe(() => current.entity.dimension.spawnParticle("minecraft:mob_portal", current.entity.location));
  }
}

function stateFor(boss) {
  let current = state.get(boss.id);
  if (!current) {
    current = {
      cursor: 0,
      nextAttack: now() + 35,
      busyUntil: 0,
      beamEnds: 0,
      laserEnds: 0,
      nextBeam: now() + randomInt(1200, 1800),
      nextSummon: now() + 2400,
    };
    state.set(boss.id, current);
  }
  return current;
}

function tickBosses() {
  const alive = new Set();
  for (const dimensionName of ["overworld", "nether", "the_end"]) {
    const dimension = world.getDimension(dimensionName);
    for (const type of phases) for (const boss of dimension.getEntities({ type })) {
      alive.add(boss.id);
      const current = stateFor(boss);
      const target = targetFor(boss);
      if (type === P1) tickPhase1(boss, target, current);
      else if (type === P2) tickPhase2(boss, target, current);
      else tickPhase3(boss, target, current);
    }
  }
  for (const id of state.keys()) if (!alive.has(id)) state.delete(id);
  tickPlanets();
}

function buildArena(player) {
  const existing = phases.some(type => player.dimension.getEntities({
    type, location: player.location, maxDistance: 128,
  }).length);
  if (existing) return player.sendMessage("§cA Fallen Beholder encounter is already active nearby.");
  const x = Math.floor(player.location.x);
  const y = Math.floor(player.location.y);
  const z = Math.floor(player.location.z);
  const dimension = player.dimension;
  const command = text => safe(() => dimension.runCommand(text));
  world.sendMessage(`§4[CURSEFALL] §c${player.name} has raised the final arena.`);
  command(`fill ${x - 32} ${y - 2} ${z - 32} ${x + 32} ${y - 2} ${z + 32} minecraft:bedrock`);
  command(`fill ${x - 32} ${y - 1} ${z - 32} ${x + 32} ${y - 1} ${z + 32} minecraft:polished_blackstone_bricks`);
  for (const [x0, z0, x1, z1] of [
    [x - 30, z - 30, x, z], [x + 1, z - 30, x + 30, z],
    [x - 30, z + 1, x, z + 30], [x + 1, z + 1, x + 30, z + 30],
  ]) command(`fill ${x0} ${y} ${z0} ${x1} ${y + 24} ${z1} minecraft:air`);
  command(`fill ${x - 32} ${y} ${z - 32} ${x + 32} ${y + 20} ${z - 31} minecraft:obsidian`);
  command(`fill ${x - 32} ${y} ${z + 31} ${x + 32} ${y + 20} ${z + 32} minecraft:obsidian`);
  command(`fill ${x - 32} ${y} ${z - 30} ${x - 31} ${y + 20} ${z + 30} minecraft:obsidian`);
  command(`fill ${x + 31} ${y} ${z - 30} ${x + 32} ${y + 20} ${z + 30} minecraft:obsidian`);
  for (const [dx, dz] of [[-27, -27], [27, -27], [-27, 27], [27, 27]]) {
    command(`fill ${x + dx - 1} ${y} ${z + dz - 1} ${x + dx + 1} ${y + 18} ${z + dz + 1} minecraft:crying_obsidian`);
    command(`setblock ${x + dx} ${y + 19} ${z + dz} minecraft:sea_lantern`);
  }
  for (let radius = 6; radius <= 24; radius += 6)
    for (let index = 0; index < 24; index++) {
      const angle = index * Math.PI * 2 / 24;
      command(`setblock ${Math.round(x + Math.cos(angle) * radius)} ${y - 1} ${Math.round(z + Math.sin(angle) * radius)} ${radius % 12 ? "minecraft:crying_obsidian" : "minecraft:gilded_blackstone"}`);
    }
  safe(() => player.runCommand(`clear @s ${SIGIL} 0 1`));
  safe(() => player.teleport({ x, y: y + .2, z: z + 22 }));
  system.runTimeout(() => safe(() => {
    const boss = dimension.spawnEntity(P1, { x: x + .5, y, z: z + .5 });
    boss.addTag("cursefall:final_encounter");
    boss.addTag(`cursefall:center:${x + .5}:${y}:${z + .5}`);
    dimension.spawnParticle("minecraft:huge_explosion_emitter", boss.location);
    dimension.playSound("mob.wither.spawn", boss.location, { volume: 1.4, pitch: .55 });
    world.sendMessage("§4§lCURSEFALL, THE FALLEN BEHOLDER§r §7draws the black blade.");
  }), 30);
}

function transition(dead, nextType, delay, message) {
  const centerTag = safe(() => dead.getTags().find(tag => tag.startsWith("cursefall:center:")));
  const centerParts = centerTag?.split(":").slice(2).map(Number);
  const center = centerParts?.length === 3 && centerParts.every(Number.isFinite)
    ? { x: centerParts[0], y: centerParts[1], z: centerParts[2] }
    : undefined;
  const location = nextType === P3 && center ? center : { ...dead.location };
  const dimension = dead.dimension;
  world.sendMessage(message);
  system.runTimeout(() => safe(() => {
    const next = dimension.spawnEntity(nextType, location);
    next.addTag("cursefall:final_encounter");
    if (centerTag) next.addTag(centerTag);
    dimension.spawnParticle("minecraft:huge_explosion_emitter", location);
    dimension.playSound("mob.wither.spawn", location, { volume: 1.5, pitch: .48 });
  }), delay);
}

export function installFallenBeholderSystem() {
  world.afterEvents.itemUse.subscribe(event => {
    if (event.source?.typeId === "minecraft:player" && event.itemStack?.typeId === SIGIL)
      system.run(() => buildArena(event.source));
  });
  world.afterEvents.entityDie.subscribe(event => {
    const dead = event.deadEntity;
    if (dead.typeId === P1)
      transition(dead, P2, 60, "§4[The Fallen Beholder] §cThe blade-body dies. Something enormous tears free...");
    else if (dead.typeId === P2)
      transition(dead, P3, 80, "§4[The Fallen Beholder] §cThe giant collapses—but the earth grows a face.");
    else if (dead.typeId === P3) {
      world.setDynamicProperty("cursefall:fallen_beholder_defeated", true);
      world.sendMessage("§6§lCURSEFALL HAS ENDED.§r §fThe Fallen Beholder is finally dead.");
    }
  });
  safe(() => world.afterEvents.projectileHitEntity.subscribe(event => {
    if (event.projectile?.typeId !== "cursefall:fallen_beholder_block") return;
    const victim = event.getEntityHit()?.entity;
    if (!valid(victim)) return;
    victim.addEffect("slowness", 70, { amplifier: 4, showParticles: true });
    victim.addEffect("weakness", 70, { amplifier: 1, showParticles: true });
    victim.addEffect("nausea", 50, { amplifier: 0, showParticles: true });
  }));
  system.runInterval(tickBosses, 2);
}
