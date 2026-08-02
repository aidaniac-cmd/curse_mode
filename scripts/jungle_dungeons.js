import { world, system, ItemStack } from "@minecraft/server";

const UNLOCKED = "cursefall:jungle_dungeons_unlocked";
const SITES = "cursefall:jungle_dungeon_sites";
const SIGIL = "cursefall:boonmaster_sigil";
const busy = new Set();
let tickingAreaId = 1;
const safe = fn => { try { return fn(); } catch (error) { console.warn(`[Cursefall dungeon] ${error}`); } };
const levelY = (surface, level) => surface - 13 - (level - 1) * 12;
const rand = (minimum, maximum) => minimum + Math.floor(Math.random() * (maximum - minimum + 1));

const loot = [
  [["minecraft:iron_ingot",8,18],["minecraft:gold_ingot",4,10],["minecraft:emerald",2,7],["minecraft:arrow",16,40],["minecraft:golden_apple",1,2]],
  [["minecraft:diamond",2,6],["minecraft:gold_ingot",8,18],["minecraft:experience_bottle",6,14],["cursefall:armor_polish",1,2],["minecraft:enchanted_book",1,1]],
  [["minecraft:diamond",4,9],["minecraft:netherite_scrap",1,3],["minecraft:emerald",10,24],["cursefall:void_shard",2,5],["minecraft:totem_of_undying",1,1]],
  [["minecraft:netherite_ingot",1,2],["minecraft:diamond",8,16],["minecraft:enchanted_golden_apple",1,1],["cursefall:mutant_core",1,3],["cursefall:void_shard",5,10]],
  [["minecraft:netherite_ingot",2,4],["minecraft:diamond",16,28],["minecraft:enchanted_golden_apple",1,2],["cursefall:mutant_core",4,8],["cursefall:celestial_sigil",1,1]]
];

const rareDungeonLoot = [
  "cursefall:rubber_duck",
  "cursefall:chaotic_gloves",
  "cursefall:ancient_bow",
];

const enemies = [
  ["minecraft:zombie","minecraft:skeleton","minecraft:spider","minecraft:bogged"],
  ["minecraft:husk","minecraft:stray","minecraft:cave_spider","minecraft:breeze"],
  ["minecraft:pillager","minecraft:vindicator","minecraft:witch","cursefall:pillager_xbowman"],
  ["cursefall:possessed_armor","cursefall:void_skeleton","minecraft:evocation_illager","minecraft:ravager","cursefall:pillager_hulkguard"],
  ["cursefall:pillager_commando","cursefall:pillager_healer","cursefall:void_skeleton","cursefall:possessed_armor"],
];

function cmd(dimension, text) { safe(() => dimension.runCommand(text)); }
function fill(dimension, a, b, block) {
  cmd(dimension, `fill ${a.x} ${a.y} ${a.z} ${b.x} ${b.y} ${b.z} ${block}`);
}
function block(dimension, x, y, z, type) {
  cmd(dimension, `setblock ${x} ${y} ${z} ${type}`);
}

function chest(dimension, location, tier) {
  block(dimension, location.x, location.y, location.z, "minecraft:chest");
  safe(() => {
    const inventory = dimension.getBlock(location)?.getComponent("minecraft:inventory")?.container;
    if (!inventory) return;
    // More rolls from the existing tier pool, plus independent 25% rolls for
    // each dungeon-exclusive item in every chest.
    for (let index = 0; index < 8 + tier * 3; index++) {
      const [id, minimum, maximum] = loot[tier - 1][rand(0, loot[tier - 1].length - 1)];
      inventory.addItem(new ItemStack(id, rand(minimum, maximum)));
    }
    for (const item of rareDungeonLoot)
      if (Math.random() < .25) inventory.addItem(new ItemStack(item, 1));
  });
}

function stairBlock(level) {
  return level < 3 ? "minecraft:mossy_stone_brick_stairs" : "minecraft:polished_deepslate_stairs";
}

function stairFlight(dimension, cx, upperY, cz, descendingSouth, level) {
  const startZ = descendingSouth ? cz - 7 : cz + 7;
  const direction = descendingSouth ? 1 : -1;
  // Direction is the side the stair rises toward. Descending south rises north.
  const facing = descendingSouth ? 3 : 2;
  const x = cx + (level % 2 ? 18 : -18);
  fill(dimension, {x:x-3,y:upperY-1,z:startZ-direction}, {x:x+3,y:upperY+3,z:startZ+direction}, "minecraft:air");
  fill(dimension, {x:x-3,y:upperY-13,z:startZ+direction*10}, {x:x+3,y:upperY-9,z:startZ+direction*13}, "minecraft:air");
  for (let step = 0; step < 12; step++) {
    const z = startZ + direction * step;
    const floorY = upperY - 1 - step;
    fill(dimension, {x:x-2,y:floorY+1,z:z-1}, {x:x+2,y:floorY+4,z:z+1}, "minecraft:air");
  }
  for (let step = 0; step < 12; step++) {
    const z = startZ + direction * step;
    const floorY = upperY - 1 - step;
    block(dimension, x, floorY, z, `${stairBlock(level)} ["weirdo_direction"=${facing},"upside_down_bit"=false]`);
    block(dimension, x-1, floorY, z, `${stairBlock(level)} ["weirdo_direction"=${facing},"upside_down_bit"=false]`);
    block(dimension, x+1, floorY, z, `${stairBlock(level)} ["weirdo_direction"=${facing},"upside_down_bit"=false]`);
    block(dimension, x-2, floorY+1, z, "minecraft:iron_bars");
    block(dimension, x+2, floorY+1, z, "minecraft:iron_bars");
  }
}

function entranceTemple(dimension, cx, surface, cz) {
  const wall = "minecraft:mossy_stone_bricks";
  fill(dimension, {x:cx-12,y:surface-1,z:cz-12}, {x:cx+12,y:surface+8,z:cz+12}, wall);
  fill(dimension, {x:cx-10,y:surface,z:cz-10}, {x:cx+10,y:surface+7,z:cz+10}, "minecraft:air");
  fill(dimension, {x:cx-13,y:surface-1,z:cz-13}, {x:cx+13,y:surface-1,z:cz+13}, "minecraft:moss_block");
  // Open, unmistakable front gate at the top.
  fill(dimension, {x:cx-3,y:surface,z:cz-12}, {x:cx+3,y:surface+5,z:cz-9}, "minecraft:air");
  for (const x of [-10,-6,6,10])
    for (const z of [-10,10])
      fill(dimension, {x:cx+x-1,y:surface,z:cz+z-1}, {x:cx+x+1,y:surface+7,z:cz+z+1}, "minecraft:chiseled_stone_bricks");
  for (const [dx,dz] of [[-11,-11],[11,-11],[-11,11],[11,11]]) {
    fill(dimension, {x:cx+dx-1,y:surface,z:cz+dz-1}, {x:cx+dx+1,y:surface+9,z:cz+dz+1}, "minecraft:mossy_cobblestone");
    block(dimension, cx+dx, surface+10, cz+dz, "minecraft:ochre_froglight");
  }
  fill(dimension, {x:cx-10,y:surface+7,z:cz-10}, {x:cx+10,y:surface+7,z:cz+10}, "minecraft:mossy_stone_bricks");
  fill(dimension, {x:cx-7,y:surface+7,z:cz-7}, {x:cx+7,y:surface+7,z:cz+7}, "minecraft:air");
  for (let x = -8; x <= 8; x += 4)
    for (let z = -8; z <= 8; z += 4)
      block(dimension, cx+x, surface+7, cz+z, (x+z)%8 ? "minecraft:jungle_leaves" : "minecraft:ochre_froglight");
  // The entrance's first stair starts directly inside the surface gate.
  for (let step = 0; step < 13; step++) {
    const z = cz - 7 + step;
    const floorY = surface - 1 - step;
    fill(dimension, {x:cx-3,y:floorY+1,z:z}, {x:cx+3,y:floorY+4,z:z+1}, "minecraft:air");
    for (let x = -2; x <= 2; x++)
      block(dimension, cx+x, floorY, z, 'minecraft:mossy_stone_brick_stairs ["weirdo_direction"=3,"upside_down_bit"=false]');
  }
  world.sendMessage(`§2[Cursefall]§r §aA ruined stair-temple marks the dungeon entrance at §e${cx}, ${cz}§a.`);
}

function buildLevel(dimension, cx, y, cz, level) {
  const radius = 24;
  const wall = level < 3 ? "minecraft:mossy_stone_bricks" : level < 5 ? "minecraft:deepslate_bricks" : "minecraft:polished_blackstone_bricks";
  const floor = level === 5 ? "minecraft:polished_blackstone_bricks" : level < 3 ? "minecraft:cracked_stone_bricks" : "minecraft:polished_deepslate";
  fill(dimension, {x:cx-radius,y:y-1,z:cz-radius}, {x:cx+radius,y:y+8,z:cz+radius}, wall);
  fill(dimension, {x:cx-radius+1,y,z:cz-radius+1}, {x:cx+radius-1,y:y+7,z:cz+radius-1}, "minecraft:air");
  fill(dimension, {x:cx-radius+2,y:y-1,z:cz-radius+2}, {x:cx+radius-2,y:y-1,z:cz+radius-2}, floor);

  // A large central hall plus eight side rooms, all joined by broad arches.
  fill(dimension, {x:cx-3,y,z:cz-radius+1}, {x:cx+3,y:y+5,z:cz+radius-1}, wall);
  fill(dimension, {x:cx-radius+1,y,z:cz-3}, {x:cx+radius-1,y:y+5,z:cz+3}, wall);
  for (const [x0,z0,x1,z1] of [
    [cx-3,cz-19,cx+3,cz-15],[cx-3,cz-9,cx+3,cz-5],
    [cx-3,cz+5,cx+3,cz+9],[cx-3,cz+15,cx+3,cz+19],
    [cx-19,cz-3,cx-15,cz+3],[cx-9,cz-3,cx-5,cz+3],
    [cx+5,cz-3,cx+9,cz+3],[cx+15,cz-3,cx+19,cz+3],
  ]) fill(dimension, {x:x0,y,z:z0}, {x:x1,y:y+4,z:z1}, "minecraft:air");

  for (const [dx,dz] of [[-20,-20],[0,-20],[20,-20],[-20,0],[20,0],[-20,20],[0,20],[20,20]]) {
    fill(dimension, {x:cx+dx-1,y,z:cz+dz-1}, {x:cx+dx+1,y:y+5,z:cz+dz+1},
      level === 5 ? "minecraft:gilded_blackstone" : "minecraft:chiseled_stone_bricks");
    block(dimension, cx+dx, y+6, cz+dz, level >= 4 ? "minecraft:shroomlight" : "minecraft:sea_lantern");
  }

  const chestPositions = [
    [-20,-17],[-12,-20],[0,-20],[12,-20],[20,-17],
    [-20,17],[-12,20],[0,20],[12,20],[20,17],
  ];
  for (const [dx,dz] of chestPositions) chest(dimension, {x:cx+dx,y,z:cz+dz}, level);

}

function spawnGuard(dimension, type, location, level, index) {
  safe(() => {
    const mob = dimension.spawnEntity(type, location);
    mob.addTag(`cursefall:dungeon_layer_${level}`);
    mob.addTag("cursefall:dungeon_guardian");
    mob.addEffect("strength", 20000000, { amplifier: Math.max(0, level-2), showParticles: false });
    mob.addEffect("resistance", 20000000, { amplifier: Math.max(0, level-3), showParticles: false });
    if (level >= 3) mob.addEffect("speed", 20000000, { amplifier: Math.min(2, level-3), showParticles: false });
    if (index % 7 === 0) mob.nameTag = `§2Ancient Guard — Floor ${level}`;
  });
}

function populate(dimension, cx, y, cz, level) {
  const count = [12,18,26,34,18][level-1];
  const pool = enemies[level-1];
  for (let index = 0; index < count; index++) {
    const angle = index / count * Math.PI * 2;
    const radius = 7 + (index % 4) * 4;
    spawnGuard(dimension, pool[index % pool.length], {
      x: cx + Math.cos(angle) * radius,
      y,
      z: cz + Math.sin(angle) * radius,
    }, level, index);
  }
  if (level === 5) {
    const boss = safe(() => dimension.spawnEntity("cursefall:boon_master", {x:cx+.5,y,z:cz+.5}));
    if (boss) {
      boss.nameTag = "§l§5BOON MASTER§r";
      boss.addTag("cursefall:dungeon_guardian");
      boss.addTag("cursefall:dungeon_boss");
    }
  }
}

function consumeSelected(player, typeId) {
  const inventory = player.getComponent("minecraft:inventory")?.container;
  const slot = player.selectedSlotIndex;
  const stack = inventory?.getItem(slot);
  if (!stack || stack.typeId !== typeId) return false;
  if (stack.amount <= 1) inventory.setItem(slot, undefined);
  else { stack.amount -= 1; inventory.setItem(slot, stack); }
  return true;
}

function sites() {
  try { return JSON.parse(String(world.getDynamicProperty(SITES) || "[]")); }
  catch { return []; }
}

function summonBoonmaster(player) {
  const site = sites().filter(value => Number.isFinite(value.x) && Number.isFinite(value.z))
    .sort((a,b) => Math.hypot(a.x-player.location.x,a.z-player.location.z)-Math.hypot(b.x-player.location.x,b.z-player.location.z))[0];
  if (!site || Math.hypot(site.x-player.location.x,site.z-player.location.z) > 96 || player.dimension.id !== "minecraft:overworld")
    return player.sendMessage("§5[Boonmaster Sigil]§r The sigil only answers inside an Ancient Boon Dungeon.");
  const surface = Number.isFinite(site.surface) ? site.surface : Math.floor(player.location.y) + 60;
  const location = {x:site.x+.5,y:levelY(surface,5),z:site.z+.5};
  const existing = player.dimension.getEntities({type:"cursefall:boon_master",location,maxDistance:64})[0];
  if (existing) return player.sendMessage("§5[Boonmaster Sigil]§r The Boonmaster already controls this dungeon.");
  if (!consumeSelected(player, SIGIL)) return;
  const boss = safe(() => player.dimension.spawnEntity("cursefall:boon_master", location));
  if (boss) {
    boss.nameTag = "§l§5BOON MASTER — REFORGED§r";
    boss.addTag("cursefall:dungeon_guardian");
    boss.addTag("cursefall:dungeon_boss");
    player.dimension.spawnParticle("minecraft:totem_particle", location);
    player.dimension.playSound("mob.iron_golem.repair", location, {volume:1.3,pitch:.55});
    world.sendMessage(`§5[Boonmaster Sigil]§r §d${player.name} has reforged the dungeon's master.`);
  }
}

function generate(player) {
  const dimension = player.dimension;
  const cx = Math.floor(player.location.x/96)*96+48;
  const cz = Math.floor(player.location.z/96)*96+48;
  const key = `${cx},${cz}`;
  if (busy.has(key)) return;
  const known = sites();
  if (known.some(site => Math.hypot(site.x-cx,site.z-cz)<720)) return;
  busy.add(key);
  const surface = Math.max(62, Math.min(116, Math.floor(player.location.y)));
  world.sendMessage(`§2[Cursefall]§r §aThe jungle trembles... a vast Ancient Boon Dungeon forms near §e${cx}, ${cz}§a.`);
  const areaName = `cursefall_dungeon_${tickingAreaId++}`;
  cmd(dimension, `tickingarea add circle ${cx} ${surface} ${cz} 4 ${areaName} true`);
  const chunksReady = () => {
    try {
      for (const [dx,dz] of [[-24,-24],[24,-24],[-24,24],[24,24]])
        if (!dimension.getBlock({x:cx+dx,y:surface,z:cz+dz})) return false;
      return true;
    } catch (_) { return false; }
  };
  const finish = attempt => {
    if (!chunksReady()) {
      if (attempt < 40) return system.runTimeout(() => finish(attempt + 1), 5);
      cmd(dimension, `tickingarea remove ${areaName}`);
      busy.delete(key);
      world.sendMessage("Dungeon generation paused because its chunks could not be loaded. It can be attempted again.");
      return;
    }
    known.push({x:cx,z:cz,surface});
    world.setDynamicProperty(SITES, JSON.stringify(known.slice(-32)));
    for (let level = 1; level <= 5; level++)
      system.runTimeout(() => buildLevel(dimension, cx, levelY(surface,level), cz, level), level - 1);
    system.runTimeout(() => {
      for (let level = 1; level < 5; level++)
        stairFlight(dimension, cx, levelY(surface,level), cz, level % 2 === 1, level);
      entranceTemple(dimension, cx, surface, cz);
    }, 7);
    for (let level = 1; level <= 5; level++)
      system.runTimeout(() => populate(dimension, cx, levelY(surface,level), cz, level), 50 + level * 20);
    system.runTimeout(() => {
      cmd(dimension, `tickingarea remove ${areaName}`);
      busy.delete(key);
    }, 190);
  };
  system.runTimeout(() => finish(0), 10);
}

function inJungle(player) {
  const biome = safe(() => player.dimension.getBiome(player.location));
  return !!biome && ["minecraft:jungle","minecraft:bamboo_jungle","minecraft:sparse_jungle"].includes(biome.id);
}

function dungeonAnchor(event) {
  const killer = event.damageSource?.damagingEntity;
  if (killer?.typeId === "minecraft:player" && killer.dimension.id === "minecraft:overworld") return killer;
  return world.getAllPlayers().find(player => player.dimension.id === "minecraft:overworld");
}

export function installJungleDungeonSystem() {
  world.afterEvents.entityDie.subscribe(event => {
    if (event.deadEntity.typeId !== "cursefall:mutant" || world.getDynamicProperty(UNLOCKED)) return;
    world.setDynamicProperty(UNLOCKED, true);
    system.runTimeout(() => world.sendMessage("§2[Cursefall]§r §aAncient Boon Dungeons can now spawn in jungle biomes!§r"), 2);
    system.runTimeout(() => {
      const player = dungeonAnchor(event);
      if (player) generate(player);
    }, 40);
  });
  world.afterEvents.itemUse.subscribe(event => {
    if (event.source?.typeId === "minecraft:player" && event.itemStack?.typeId === SIGIL)
      system.run(() => summonBoonmaster(event.source));
  });
  system.runInterval(() => {
    if (!world.getDynamicProperty(UNLOCKED)) return;
    for (const player of world.getAllPlayers())
      if (player.dimension.id === "minecraft:overworld" && inJungle(player) && Math.random() < .08) generate(player);
  }, 200);
}
