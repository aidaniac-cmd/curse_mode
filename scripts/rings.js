import { world, system, ItemStack, EquipmentSlot, EntityDamageCause } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";

const SLOT = "cursefall:equipped_ring";
const POUCH_GIVEN = "cursefall:ring_pouch_given";
const LAPIS_TICK = "cursefall:lapis_ring_tick";
const WOOD_BUFFER = "cursefall:wood_ring_buffer";
const OBSIDIAN_BUFFER = "cursefall:obsidian_ring_buffer";
const CRYING_BUFFER = "cursefall:crying_ring_buffer";
const ENDER_COOLDOWN = "cursefall:ender_ring_cooldown";
const ACCESSORY_SLOTS = "cursefall:equipped_accessories";
const ACCESSORY_CHESTS = "cursefall:accessory_chests";
const hermesState = new Map();

export const RINGS = Object.freeze({
  "cursefall:cactus_ring": { name: "Cactus Ring", lore: "Thorns I: attackers may be pricked." },
  "cursefall:wooden_ring": { name: "Wooden Ring", lore: "+1 virtual health buffer." },
  "cursefall:copper_ring": { name: "Copper Ring", lore: "Negates lightning damage only." },
  "cursefall:iron_ring": { name: "Iron Ring", lore: "Resistance I." },
  "cursefall:gold_ring": { name: "Gold Ring", lore: "Haste I." },
  "cursefall:diamond_ring": { name: "Diamond Ring", lore: "+2 damage with diamond tools and weapons." },
  "cursefall:farmers_ring": { name: "Farmer's Ring", lore: "Keeps the wearer saturated." },
  "cursefall:lapis_ring": { name: "Lapis Ring", lore: "+1 experience level every minute." },
  "cursefall:overworld_ring": { name: "Ring of the Overworld", lore: "Combines every Overworld ring effect." },
  "cursefall:magma_ring": { name: "Magma Ring", lore: "Fire Resistance I." },
  "cursefall:blaze_ring": { name: "Blaze Ring", lore: "Every attack ignites as Fire Aspect III." },
  "cursefall:obsidian_ring": { name: "Obsidian Ring", lore: "+5 virtual health buffer." },
  "cursefall:quartz_ring": { name: "Quartz Ring", lore: "Doubles mob, ore, and furnace experience." },
  "cursefall:ghast_ring": { name: "Ghast Ring", lore: "Regeneration I." },
  "cursefall:soul_ring": { name: "Soul Ring", lore: "Soul Speed III on soul blocks." },
  "cursefall:basalt_ring": { name: "Basalt Ring", lore: "+8% mining and attack speed." },
  "cursefall:netherite_ring": { name: "Netherite Ring", lore: "+10% damage and damage reduction." },
  "cursefall:nether_ring": { name: "Ring of the Nether", lore: "Combines every Nether ring effect." },
  "cursefall:endstone_ring": { name: "End Stone Ring", lore: "+12% bow projectile damage." },
  "cursefall:enderpearl_ring": { name: "Ender Pearl Ring", lore: "Random 15-block teleport; 60-second cooldown." },
  "cursefall:shulker_ring": { name: "Shulker Ring", lore: "18% damage reduction." },
  "cursefall:phantom_ring": { name: "Phantom Ring", lore: "Complete fall-damage immunity." },
  "cursefall:crying_obsidian_ring": { name: "Crying Obsidian Ring", lore: "+14 virtual health buffer." },
  "cursefall:feather_ring": { name: "Feather Ring", lore: "Bows reach full power 10% faster." },
  "cursefall:endcrystal_ring": { name: "End Crystal Ring", lore: "Projectiles explode without breaking blocks." },
  "cursefall:dragon_breath_ring": { name: "Dragon Breath Ring", lore: "Arrows trail purple breath and deal +3 damage." },
  "cursefall:end_ring": { name: "Ring of the End", lore: "Combines every End ring effect." },
  "cursefall:infinity_ring": { name: "Ring of Infinity", lore: "Contains the power of every ring." }
});

export const ACCESSORIES = Object.freeze({
  "cursefall:iron_heart": { name: "Iron Heart", lore: "Resistance I." },
  "cursefall:piglin_gloves": { name: "Piglin Gloves", lore: "Axes deal +50% damage." },
  "cursefall:hardened_shell": { name: "Hardened Shell", lore: "8% damage reduction." },
  "cursefall:hermes_boots": { name: "Hermes Boots", lore: "+10% movement speed." },
  "cursefall:antidote": { name: "Antidote", lore: "Immunity to poison." },
  "cursefall:quiver": { name: "Quiver", lore: "Bows reach full power 10% faster." },
  "cursefall:sturdy_string": { name: "Sturdy String", lore: "Arrows deal +10% damage." },
  "cursefall:melee_emblem": { name: "Melee Emblem", lore: "Melee attacks deal +10% damage." }
  ,"cursefall:wither_emblem": { name: "Wither Emblem", lore: "Wither immunity and double player damage in the Nether." }
  ,"cursefall:ender_dragon_emblem": { name: "Ender Dragon Emblem", lore: "Walk safely across the End void in Survival." }
  ,"cursefall:rubber_duck": { name: "Rubber Duck", lore: "5% chance for an incoming attack to deal no damage." }
  ,"cursefall:chaotic_gloves": { name: "Chaotic Gloves", lore: "Melee attacks erupt in a block-safe explosion." }
  ,"cursefall:cosmic_heart": { name: "Cosmic Heart", lore: "Permanent Resistance II while equipped." }
});

const POUCH = "cursefall:ring_pouch";
const OVERWORLD = new Set(["cactus_ring", "wooden_ring", "copper_ring", "iron_ring", "gold_ring", "diamond_ring", "farmers_ring", "lapis_ring"].map(id => `cursefall:${id}`));
const NETHER = new Set(["magma_ring", "blaze_ring", "obsidian_ring", "quartz_ring", "ghast_ring", "soul_ring", "basalt_ring", "netherite_ring"].map(id => `cursefall:${id}`));
const END = new Set(["endstone_ring", "enderpearl_ring", "shulker_ring", "phantom_ring", "crying_obsidian_ring", "feather_ring", "endcrystal_ring", "dragon_breath_ring"].map(id => `cursefall:${id}`));
const equipped = player => String(player.getDynamicProperty(SLOT) || "");
const equippedAccessories = player => {
  try { return JSON.parse(String(player.getDynamicProperty(ACCESSORY_SLOTS) || "[]")).filter(id => ACCESSORIES[id]).slice(0,3); }
  catch { return []; }
};
const hasAccessory = (player,id) => equippedAccessories(player).includes(id);
const grants = (player, id) => {
  const ring = equipped(player);
  return ring === id || ring === "cursefall:infinity_ring" || (ring === "cursefall:overworld_ring" && OVERWORLD.has(id)) || (ring === "cursefall:nether_ring" && NETHER.has(id)) || (ring === "cursefall:end_ring" && END.has(id));
};
const safe = fn => { try { return fn(); } catch (error) {
  if (error?.name === "LocationInUnloadedChunkError" || error?.name === "InvalidEntityError") return;
  console.warn(`[Cursefall Rings] ${error}`);
} };

function inventory(player) {
  return player.getComponent("minecraft:inventory")?.container;
}

function returnItem(player, typeId) {
  if (!RINGS[typeId] && !ACCESSORIES[typeId]) return;
  const stack = new ItemStack(typeId, 1);
  const leftover = inventory(player)?.addItem(stack);
  if (leftover) player.dimension.spawnItem(leftover, player.location);
}

function removeOne(container, slot) {
  const item = container?.getItem(slot);
  if (!item || (!RINGS[item.typeId] && !ACCESSORIES[item.typeId])) return undefined;
  const typeId = item.typeId;
  if (item.amount <= 1) container.setItem(slot, undefined);
  else { item.amount -= 1; container.setItem(slot, item); }
  return typeId;
}

function findRingSlot(player, typeId) {
  const container = inventory(player);
  if (!container) return -1;
  for (let slot = 0; slot < container.size; slot++) if (container.getItem(slot)?.typeId === typeId) return slot;
  return -1;
}

function equipAccessoryFromSlot(player,slot) {
  const item=inventory(player)?.getItem(slot); if(!item||!ACCESSORIES[item.typeId]) return false;
  const current=equippedAccessories(player);
  if(current.includes(item.typeId)) { player.sendMessage(`§5[Accessories]§r §d${ACCESSORIES[item.typeId].name}§r is already equipped.`); return false; }
  if(current.length>=3) { player.sendMessage("§5[Accessories]§r All three accessory slots are full. Use the Ring Pouch to unequip one."); return false; }
  const next=removeOne(inventory(player),slot); if(!next)return false;
  current.push(next); player.setDynamicProperty(ACCESSORY_SLOTS,JSON.stringify(current));
  safe(()=>player.playSound("random.orb",{pitch:1.5,volume:.8}));
  player.sendMessage(`§5[Accessories ${current.length}/3]§r Equipped §d${ACCESSORIES[next].name}§r. ${ACCESSORIES[next].lore}`); return true;
}

function unequipAccessory(player,index) {
  const current=equippedAccessories(player), previous=current[index]; if(!previous)return;
  current.splice(index,1); player.setDynamicProperty(ACCESSORY_SLOTS,JSON.stringify(current)); returnItem(player,previous);
  safe(()=>player.playSound("random.orb",{pitch:.8,volume:.7})); player.sendMessage(`§5[Accessories]§r Unequipped §d${ACCESSORIES[previous].name}§r.`);
}

async function openAccessories(player) {
  const current=equippedAccessories(player), available=[];
  for(const id of Object.keys(ACCESSORIES)) if(findRingSlot(player,id)>=0&&!current.includes(id))available.push(id);
  const form=new ActionFormData().title("§5Accessory Slots").body(`Equipped ${current.length}/3\n\nAccessories are stored in the Ring Pouch and only work while equipped.`);
  current.forEach(id=>form.button(`§cUnequip ${ACCESSORIES[id].name}\n§8${ACCESSORIES[id].lore}`));
  if(current.length<3) available.forEach(id=>form.button(`§dEquip ${ACCESSORIES[id].name}\n§8${ACCESSORIES[id].lore}`));
  form.button("§7Back to Ring Pouch"); const response=await form.show(player); if(response.canceled||response.selection===undefined)return;
  if(response.selection<current.length)return unequipAccessory(player,response.selection);
  const choice=response.selection-current.length;
  if(choice<available.length){const slot=findRingSlot(player,available[choice]);if(slot>=0)equipAccessoryFromSlot(player,slot);return;}
  void openPouch(player);
}

function equipFromSlot(player, slot) {
  const container = inventory(player);
  const next = removeOne(container, slot);
  if (!next) return false;
  const previous = equipped(player);
  player.setDynamicProperty(SLOT, next);
  player.setDynamicProperty(LAPIS_TICK, system.currentTick);
  if (["cursefall:wooden_ring","cursefall:overworld_ring","cursefall:infinity_ring"].includes(next)) player.setDynamicProperty(WOOD_BUFFER, 1);
  if (["cursefall:obsidian_ring","cursefall:nether_ring","cursefall:infinity_ring"].includes(next)) player.setDynamicProperty(OBSIDIAN_BUFFER, 5);
  if (["cursefall:crying_obsidian_ring","cursefall:end_ring","cursefall:infinity_ring"].includes(next)) player.setDynamicProperty(CRYING_BUFFER, 14);
  if (previous) returnItem(player, previous);
  safe(() => player.playSound("random.orb", { pitch: 1.35, volume: 0.8 }));
  player.sendMessage(`§5[Ring Slot]§r Equipped §d${RINGS[next].name}§r. ${RINGS[next].lore}`);
  return true;
}

function unequip(player) {
  const previous = equipped(player);
  if (!previous) return;
  player.setDynamicProperty(SLOT, undefined);
  returnItem(player, previous);
  safe(() => player.playSound("random.orb", { pitch: 0.8, volume: 0.7 }));
  player.sendMessage(`§5[Ring Slot]§r Unequipped §d${RINGS[previous]?.name || "ring"}§r.`);
}

function activateEnderPearl(player) {
  const remaining = Number(player.getDynamicProperty(ENDER_COOLDOWN) || 0) - system.currentTick;
  if (remaining > 0) return player.sendMessage(`§5[Ring Slot]§r Ender teleport recharges in §d${Math.ceil(remaining / 20)}s§r.`);
  const angle = Math.random() * Math.PI * 2;
  const x = Math.floor(player.location.x + Math.cos(angle) * 15) + 0.5;
  const z = Math.floor(player.location.z + Math.sin(angle) * 15) + 0.5;
  let destination;
  for (let offset = 8; offset >= -8; offset--) {
    const y = Math.floor(player.location.y + offset);
    const feet = safe(() => player.dimension.getBlock({ x: Math.floor(x), y, z: Math.floor(z) }));
    const head = safe(() => player.dimension.getBlock({ x: Math.floor(x), y: y + 1, z: Math.floor(z) }));
    const floor = safe(() => player.dimension.getBlock({ x: Math.floor(x), y: y - 1, z: Math.floor(z) }));
    if (feet?.isAir && head?.isAir && floor && !floor.isAir) { destination = { x, y, z }; break; }
  }
  if (!destination) return player.sendMessage("§5[Ring Slot]§r The Ender Pearl Ring could not find a safe destination.");
  safe(() => player.dimension.spawnParticle("minecraft:mob_portal", player.location));
  player.teleport(destination);
  safe(() => player.dimension.spawnParticle("minecraft:mob_portal", destination));
  safe(() => player.playSound("mob.endermen.portal", { volume: 0.9, pitch: 1.15 }));
  player.setDynamicProperty(ENDER_COOLDOWN, system.currentTick + 1200);
}

async function openStats(player) {
  const ring = equipped(player);
  const health = player.getComponent("minecraft:health");
  const virtualMax = (grants(player,"cursefall:wooden_ring") ? 1 : 0) + (grants(player,"cursefall:obsidian_ring") ? 5 : 0) + (grants(player,"cursefall:crying_obsidian_ring") ? 14 : 0);
  const virtualNow = Math.round(((grants(player,"cursefall:wooden_ring") ? Number(player.getDynamicProperty(WOOD_BUFFER) || 0) : 0) + (grants(player,"cursefall:obsidian_ring") ? Number(player.getDynamicProperty(OBSIDIAN_BUFFER) || 0) : 0) + (grants(player,"cursefall:crying_obsidian_ring") ? Number(player.getDynamicProperty(CRYING_BUFFER) || 0) : 0)) * 10) / 10;
  const reductions = [];
  if (grants(player,"cursefall:iron_ring")) reductions.push(0.20);
  if (grants(player,"cursefall:netherite_ring")) reductions.push(0.10);
  if (grants(player,"cursefall:shulker_ring")) reductions.push(0.18);
  if (hasAccessory(player,"cursefall:hardened_shell")) reductions.push(0.08);
  const reduction = (1 - reductions.reduce((remaining, value) => remaining * (1-value), 1)) * 100;
  const lines = [
    `§dAccessories§r: ${equippedAccessories(player).map(id=>ACCESSORIES[id].name).join(", ") || "None"}`,
    `§dEquipped§r: ${RINGS[ring]?.name || "None"}`,
    `§cHealth§r: ${health ? health.currentValue.toFixed(1) : "?"}/${health ? health.effectiveMax.toFixed(1) : "?"} + ${virtualNow.toFixed(1)}/${virtualMax} virtual HP`,
    `§9Damage reduction§r: ${reduction.toFixed(1)}%`,
    `§6Attack damage§r: ${grants(player,"cursefall:netherite_ring") ? "+10%" : "+0%"}${grants(player,"cursefall:diamond_ring") ? " • +2 with diamond tools" : ""}`,
    `§5Projectile damage§r: ${grants(player,"cursefall:endstone_ring") ? "+12%" : "+0%"}${grants(player,"cursefall:dragon_breath_ring") ? " • +3 arrows" : ""}`,
    `§eMining speed§r: ${grants(player,"cursefall:gold_ring") || grants(player,"cursefall:basalt_ring") ? "Haste I" : "Normal"}`,
    `§bAttack speed§r: ${grants(player,"cursefall:basalt_ring") ? "+8%" : "+0%"}`,
    `§3Bow draw§r: ${grants(player,"cursefall:feather_ring") ? "10% faster" : "Normal"}`,
    `§aRegeneration§r: ${grants(player,"cursefall:ghast_ring") ? "Active" : "None"}`,
    `§4Fire Aspect§r: ${grants(player,"cursefall:blaze_ring") ? "III" : "None"}`,
    `§fImmunities§r: ${[grants(player,"cursefall:magma_ring")&&"fire",grants(player,"cursefall:copper_ring")&&"lightning",grants(player,"cursefall:phantom_ring")&&"fall"].filter(Boolean).join(", ") || "none"}`,
    `§dProjectile explosion§r: ${grants(player,"cursefall:endcrystal_ring") ? "Enabled (no block damage)" : "Disabled"}`
  ];
  const response = await new ActionFormData().title("§5Player Ring Stats").body(lines.join("\n")).button("§7Back to Ring Pouch").show(player);
  if (!response.canceled) void openPouch(player);
}

async function openPouch(player) {
  const current = equipped(player);
  const available = [];
  for (const id of Object.keys(RINGS)) if (findRingSlot(player, id) >= 0) available.push(id);
  const form = new ActionFormData()
    .title("§5Ring Slot")
    .body(current ? `Equipped: §d${RINGS[current]?.name || current}§r\n${RINGS[current]?.lore || ""}\n\nRing effects are active only in this slot.` : "Equipped: §8Empty§r\n\nChoose a ring from your inventory. Ring effects are active only in this slot.");
  if (current) form.button("§cUnequip Ring\n§8Return it to inventory");
  const canTeleport = grants(player, "cursefall:enderpearl_ring");
  if (canTeleport) form.button("§3Activate Ender Teleport\n§815 blocks • 60s cooldown");
  form.button("§bView Player Stats\n§8Damage, health, reduction, and more");
  form.button(`§5Manage Accessories\n§8${equippedAccessories(player).length}/3 equipped`);
  for (const id of available) form.button(`§d${RINGS[id].name}\n§8Equip from inventory`);
  form.button("§7Close");
  const response = await form.show(player);
  if (response.canceled || response.selection === undefined) return;
  let index = response.selection;
  if (current) {
    if (index === 0) return unequip(player);
    index--;
  }
  if (canTeleport) {
    if (index === 0) return activateEnderPearl(player);
    index--;
  }
  if (index === 0) return void openStats(player);
  index--;
  if (index === 0) return void openAccessories(player);
  index--;
  const id = available[index];
  if (!id) return;
  const slot = findRingSlot(player, id);
  if (slot >= 0) equipFromSlot(player, slot);
}

function heldDiamondTool(player) {
  const item = player.getComponent("minecraft:equippable")?.getEquipment(EquipmentSlot.Mainhand);
  return !!item && item.typeId.startsWith("minecraft:diamond_") && ["sword", "axe", "pickaxe", "shovel", "hoe"].some(name => item.typeId.endsWith(name));
}
function heldAxe(player) { return player.getComponent("minecraft:equippable")?.getEquipment(EquipmentSlot.Mainhand)?.typeId?.endsWith("_axe") === true; }

const useTick = new Map();
function structureChestKind(block) {
  const id=block?.typeId||""; if(!id.includes("chest")&&!id.includes("barrel"))return "";
  const dim=block.dimension, p=block.location;
  if(dim.id==="minecraft:nether") {
    let blackstone=0; for(let x=-5;x<=5;x+=2)for(let y=-3;y<=3;y+=2)for(let z=-5;z<=5;z+=2){const bid=safe(()=>dim.getBlock({x:p.x+x,y:p.y+y,z:p.z+z})?.typeId)||"";if(bid.includes("blackstone")||bid.includes("gilded_blackstone"))blackstone++;}
    if(blackstone>=4)return "bastion";
  }
  if(dim.id==="minecraft:overworld"&&p.y<64) {
    let rails=0; for(let x=-6;x<=6;x+=2)for(let y=-3;y<=3;y++)for(let z=-6;z<=6;z+=2){const bid=safe(()=>dim.getBlock({x:p.x+x,y:p.y+y,z:p.z+z})?.typeId)||"";if(bid.includes("rail"))rails++;}
    if(rails>=2)return "mineshaft";
  }
  return "";
}
function injectAccessoryChest(block) {
  const kind=structureChestKind(block); if(!kind)return;
  const p=block.location,key=`${block.dimension.id}:${p.x},${p.y},${p.z}`;
  let seen=[];try{seen=JSON.parse(String(world.getDynamicProperty(ACCESSORY_CHESTS)||"[]"));}catch{}
  if(seen.includes(key))return; seen.push(key);if(seen.length>500)seen=seen.slice(-500);world.setDynamicProperty(ACCESSORY_CHESTS,JSON.stringify(seen));
  if(Math.random()>=.20)return;
  const id=kind==="bastion"?"cursefall:piglin_gloves":"cursefall:hermes_boots";
  const container=block.getComponent("minecraft:inventory")?.container; if(!container)return;
  const leftover=container.addItem(new ItemStack(id,1));if(leftover)block.dimension.spawnItem(leftover,{x:p.x+.5,y:p.y+1,z:p.z+.5});
}
function handleRingUse(player, id) {
  if (player?.typeId !== "minecraft:player") return;
  if (id !== POUCH && !RINGS[id] && !ACCESSORIES[id]) return;
  const key = `${player.id}:${id}`;
  if (useTick.get(key) === system.currentTick) return;
  useTick.set(key, system.currentTick);
  if (id === POUCH) return void openPouch(player);
  const slot = player.selectedSlotIndex;
  if (inventory(player)?.getItem(slot)?.typeId === id) {
    if(ACCESSORIES[id]) equipAccessoryFromSlot(player,slot); else equipFromSlot(player, slot);
  }
}

export function installRingSystem() {
  // Item use is supported directly; registering an additional custom item
  // component makes current Bedrock builds report it as unused.
  world.afterEvents.itemUse.subscribe(event => {
    handleRingUse(event.source, event.itemStack?.typeId);
  });
  safe(()=>world.beforeEvents.playerInteractWithBlock.subscribe(event=>system.run(()=>safe(()=>injectAccessoryChest(event.block)))));
  safe(()=>world.beforeEvents.playerInteractWithEntity.subscribe(event=>{
    const player=event.player,target=event.target,item=event.itemStack;
    if(target?.typeId!=="minecraft:villager_v2"||!player?.isSneaking||item?.typeId!=="minecraft:emerald"||item.amount<20)return;
    const profession=Number(target.getComponent("minecraft:mark_variant")?.value??-1);
    if(![8,9,10].includes(profession)&&!String(target.nameTag||"").toLowerCase().includes("blacksmith"))return;
    event.cancel=true;system.run(()=>safe(()=>{
      const inv=inventory(player),slot=player.selectedSlotIndex,stack=inv?.getItem(slot);if(!stack||stack.typeId!=="minecraft:emerald"||stack.amount<20)return;
      if(stack.amount===20)inv.setItem(slot,undefined);else{stack.amount-=20;inv.setItem(slot,stack);}
      const leftover=inv.addItem(new ItemStack("cursefall:melee_emblem",1));if(leftover)player.dimension.spawnItem(leftover,player.location);
      player.playSound("random.orb",{pitch:1.1,volume:.8});player.sendMessage("§6[Blacksmith Trade]§r Traded §a20 Emeralds§r for a §cMelee Emblem§r.");
    }));
  }));

  const bowStarted = new Map();
  const breathArrows = new Set();
  safe(() => world.afterEvents.itemStartUse?.subscribe(event => {
    if (event.source?.typeId === "minecraft:player" && event.itemStack?.typeId === "minecraft:bow") bowStarted.set(event.source.id, system.currentTick);
  }));
  world.afterEvents.entitySpawn.subscribe(event => {
    if (event.entity.typeId !== "minecraft:arrow") return;
    system.run(() => safe(() => {
      if (!event.entity.isValid) return;
      const owner = event.entity.getComponent("minecraft:projectile")?.owner;
      if (owner?.typeId !== "minecraft:player") return;
      if (grants(owner, "cursefall:dragon_breath_ring")) breathArrows.add(event.entity);
      const elapsed = system.currentTick - Number(bowStarted.get(owner.id) || system.currentTick);
      if ((grants(owner, "cursefall:feather_ring") || hasAccessory(owner,"cursefall:quiver")) && elapsed >= 18 && elapsed < 20) {
        const velocity = event.entity.getVelocity();
        event.entity.applyImpulse({ x: velocity.x * 0.112, y: velocity.y * 0.112, z: velocity.z * 0.112 });
      }
    }));
  });
  system.runInterval(() => {
    for (const arrow of breathArrows) {
      try {
        if (!arrow.isValid) { breathArrows.delete(arrow); continue; }
        // mob_portal is purple, self-contained, and does not require actor MoLang variables.
        arrow.dimension.spawnParticle("minecraft:mob_portal", arrow.location);
      } catch (error) {
        if (error?.name === "LocationInUnloadedChunkError" || error?.name === "InvalidEntityError") breathArrows.delete(arrow);
        else console.warn(`[Cursefall Rings] ${error}`);
      }
    }
  }, 2);

  world.afterEvents.playerSpawn.subscribe(event => system.runTimeout(() => safe(() => {
    const player = event.player;
    if (!player.getDynamicProperty(POUCH_GIVEN)) {
      const leftover = inventory(player)?.addItem(new ItemStack(POUCH, 1));
      if (leftover) player.dimension.spawnItem(leftover, player.location);
      player.setDynamicProperty(POUCH_GIVEN, true);
      player.sendMessage("§5[Ring Slot]§r You received a §dRing Pouch§r. Use a ring to equip it; use the pouch to inspect, swap, or unequip.");
    }
  }), 20));

  // The current API exposes a cancelable pre-hurt event. Guard it for compatibility with older engines.
  safe(() => world.beforeEvents.entityHurt?.subscribe(event => {
    if (event.hurtEntity?.typeId === "minecraft:player" && event.damageSource?.cause === EntityDamageCause.lightning && grants(event.hurtEntity, "cursefall:copper_ring")) event.cancel = true;
    if (event.hurtEntity?.typeId === "minecraft:player" && event.damageSource?.cause === EntityDamageCause.fall && grants(event.hurtEntity, "cursefall:phantom_ring")) event.cancel = true;
    if (event.hurtEntity?.typeId === "minecraft:player" && (event.damageSource?.damagingEntity || event.damageSource?.damagingProjectile) && hasAccessory(event.hurtEntity,"cursefall:rubber_duck") && Math.random() < .05) {
      event.cancel = true;
      system.run(() => safe(() => {
        event.hurtEntity.playSound("mob.chicken.say", { volume: .8, pitch: 1.8 });
        event.hurtEntity.sendMessage("§e[Rubber Duck]§r §6Quack!§r The attack dealt no damage.");
      }));
    }
  }));

  const damageGuard = new Set();
  world.afterEvents.entityHurt.subscribe(event => {
    const victim = event.hurtEntity;
    const attacker = event.damageSource?.damagingEntity;
    if (victim?.typeId === "minecraft:player") {
      if (hasAccessory(victim,"cursefall:hardened_shell")) {
        system.run(() => safe(() => victim.getComponent("minecraft:health")?.setCurrentValue(Math.min(victim.getComponent("minecraft:health").effectiveMax, victim.getComponent("minecraft:health").currentValue + event.damage * 0.08))));
      }
      if (grants(victim, "cursefall:copper_ring") && event.damageSource?.cause === EntityDamageCause.lightning) {
        system.run(() => safe(() => victim.getComponent("minecraft:health")?.setCurrentValue(Math.min(victim.getComponent("minecraft:health").effectiveMax, victim.getComponent("minecraft:health").currentValue + event.damage))));
      }
      if (grants(victim, "cursefall:wooden_ring") && Number(victim.getDynamicProperty(WOOD_BUFFER) || 0) > 0 && event.damageSource?.cause !== EntityDamageCause.magic) {
        victim.setDynamicProperty(WOOD_BUFFER, 0);
        system.run(() => safe(() => victim.getComponent("minecraft:health")?.setCurrentValue(Math.min(victim.getComponent("minecraft:health").effectiveMax, victim.getComponent("minecraft:health").currentValue + 1))));
      }
      if (grants(victim, "cursefall:obsidian_ring") && Number(victim.getDynamicProperty(OBSIDIAN_BUFFER) || 0) > 0 && event.damageSource?.cause !== EntityDamageCause.magic) {
        const absorbed = Math.min(event.damage, Number(victim.getDynamicProperty(OBSIDIAN_BUFFER) || 0));
        victim.setDynamicProperty(OBSIDIAN_BUFFER, Math.max(0, Number(victim.getDynamicProperty(OBSIDIAN_BUFFER) || 0) - absorbed));
        system.run(() => safe(() => victim.getComponent("minecraft:health")?.setCurrentValue(Math.min(victim.getComponent("minecraft:health").effectiveMax, victim.getComponent("minecraft:health").currentValue + absorbed))));
      }
      if (grants(victim, "cursefall:netherite_ring") && event.damageSource?.cause !== EntityDamageCause.magic) {
        system.run(() => safe(() => victim.getComponent("minecraft:health")?.setCurrentValue(Math.min(victim.getComponent("minecraft:health").effectiveMax, victim.getComponent("minecraft:health").currentValue + event.damage * 0.10))));
      }
      if (grants(victim, "cursefall:phantom_ring") && event.damageSource?.cause === EntityDamageCause.fall) {
        system.run(() => safe(() => victim.getComponent("minecraft:health")?.setCurrentValue(Math.min(victim.getComponent("minecraft:health").effectiveMax, victim.getComponent("minecraft:health").currentValue + event.damage))));
      }
      if (grants(victim, "cursefall:crying_obsidian_ring") && Number(victim.getDynamicProperty(CRYING_BUFFER) || 0) > 0 && event.damageSource?.cause !== EntityDamageCause.magic) {
        const absorbed = Math.min(event.damage, Number(victim.getDynamicProperty(CRYING_BUFFER) || 0));
        victim.setDynamicProperty(CRYING_BUFFER, Math.max(0, Number(victim.getDynamicProperty(CRYING_BUFFER) || 0) - absorbed));
        system.run(() => safe(() => victim.getComponent("minecraft:health")?.setCurrentValue(Math.min(victim.getComponent("minecraft:health").effectiveMax, victim.getComponent("minecraft:health").currentValue + absorbed))));
      }
      if (grants(victim, "cursefall:shulker_ring") && event.damageSource?.cause !== EntityDamageCause.magic) {
        system.run(() => safe(() => victim.getComponent("minecraft:health")?.setCurrentValue(Math.min(victim.getComponent("minecraft:health").effectiveMax, victim.getComponent("minecraft:health").currentValue + event.damage * 0.18))));
      }
      if (grants(victim, "cursefall:cactus_ring") && attacker?.isValid && !damageGuard.has(attacker.id) && Math.random() < 0.15) {
        damageGuard.add(attacker.id);
        system.run(() => { safe(() => attacker.applyDamage(1 + Math.floor(Math.random() * 4), { cause: EntityDamageCause.thorns, damagingEntity: victim })); damageGuard.delete(attacker.id); });
      }
    }
    if (attacker?.typeId === "minecraft:player" && grants(attacker, "cursefall:blaze_ring")) safe(() => victim.setOnFire(12, true));
    const projectile = event.damageSource?.damagingProjectile;
    if(attacker?.typeId==="minecraft:player"&&!damageGuard.has(victim.id)) {
      let accessoryBonus=0;
      if(projectile&&hasAccessory(attacker,"cursefall:sturdy_string")) accessoryBonus+=event.damage*.10;
      if(!projectile&&hasAccessory(attacker,"cursefall:melee_emblem")) accessoryBonus+=event.damage*.10;
      if(!projectile&&heldAxe(attacker)&&hasAccessory(attacker,"cursefall:piglin_gloves")) accessoryBonus+=event.damage*.50;
      if(accessoryBonus>0){damageGuard.add(victim.id);system.run(()=>{safe(()=>victim.applyDamage(accessoryBonus,{cause:EntityDamageCause.entityAttack,damagingEntity:attacker}));damageGuard.delete(victim.id);});}
      const heldItem=attacker.getComponent("minecraft:equippable")?.getEquipment(EquipmentSlot.Mainhand)?.typeId;
      if(!projectile&&event.damageSource?.cause===EntityDamageCause.entityAttack&&heldItem!=="cursefall:ancient_bow"&&hasAccessory(attacker,"cursefall:chaotic_gloves")){
        system.run(()=>safe(()=>{
          victim.dimension.createExplosion(victim.location,2.6,{breaksBlocks:false,causesFire:false,source:attacker});
          victim.dimension.spawnParticle("minecraft:huge_explosion_emitter",victim.location);
        }));
      }
    }
    let endBonus = 0;
    if (attacker?.typeId === "minecraft:player" && projectile && grants(attacker, "cursefall:endstone_ring")) endBonus += event.damage * 0.12;
    if (attacker?.typeId === "minecraft:player" && projectile?.typeId === "minecraft:arrow" && grants(attacker, "cursefall:dragon_breath_ring")) endBonus += 3;
    if (endBonus > 0 && !damageGuard.has(victim.id)) {
      damageGuard.add(victim.id);
      system.run(() => { safe(() => victim.applyDamage(endBonus, { cause: EntityDamageCause.magic, damagingEntity: attacker })); damageGuard.delete(victim.id); });
    }
    if (attacker?.typeId === "minecraft:player" && projectile && grants(attacker, "cursefall:endcrystal_ring")) {
      system.run(() => safe(() => victim.dimension.createExplosion(victim.location, 2.25, { breaksBlocks: false, causesFire: false, source: attacker })));
    }
    if (attacker?.typeId === "minecraft:player" && grants(attacker, "cursefall:diamond_ring") && heldDiamondTool(attacker) && !damageGuard.has(victim.id)) {
      damageGuard.add(victim.id);
      system.run(() => { safe(() => victim.applyDamage(2, { cause: EntityDamageCause.entityAttack, damagingEntity: attacker })); damageGuard.delete(victim.id); });
    }
    if (attacker?.typeId === "minecraft:player" && grants(attacker, "cursefall:netherite_ring") && !damageGuard.has(victim.id)) {
      damageGuard.add(victim.id);
      system.run(() => { safe(() => victim.applyDamage(event.damage * 0.10, { cause: EntityDamageCause.entityAttack, damagingEntity: attacker })); damageGuard.delete(victim.id); });
    }
  });

  const mobXp = id => ({
    "minecraft:ender_dragon": 12000, "minecraft:wither": 50, "minecraft:warden": 5,
    "minecraft:blaze": 10, "minecraft:ravager": 20, "minecraft:piglin_brute": 20,
    "minecraft:elder_guardian": 10, "minecraft:ghast": 5
  }[id] ?? 5);
  world.afterEvents.entityDie.subscribe(event => {
    const player = event.damageSource?.damagingEntity;
    if (player?.typeId === "minecraft:player" && grants(player, "cursefall:quartz_ring")) system.run(() => safe(() => player.addExperience(mobXp(event.deadEntity.typeId))));
    if(player?.typeId!=="minecraft:player")return;
    const drops={
      "minecraft:iron_golem":["cursefall:iron_heart",.20], "minecraft:bee":["cursefall:antidote",.10],
      "minecraft:skeleton":["cursefall:quiver",.05], "minecraft:stray":["cursefall:quiver",.05],
      "minecraft:spider":["cursefall:sturdy_string",.05], "minecraft:cave_spider":["cursefall:sturdy_string",.05]
    };
    const drop=drops[event.deadEntity.typeId]; if(drop&&Math.random()<drop[1]) system.run(()=>safe(()=>event.deadEntity.dimension.spawnItem(new ItemStack(drop[0],1),event.deadEntity.location)));
  });

  const oreXp = id => {
    if (id.includes("diamond_ore") || id.includes("emerald_ore")) return 3 + Math.floor(Math.random() * 5);
    if (id.includes("lapis_ore") || id === "minecraft:nether_quartz_ore") return 2 + Math.floor(Math.random() * 4);
    if (id.includes("redstone_ore")) return 1 + Math.floor(Math.random() * 5);
    if (id.includes("coal_ore")) return Math.floor(Math.random() * 3);
    if (id === "minecraft:sculk") return 1;
    return 0;
  };
  world.afterEvents.playerBreakBlock.subscribe(event => {
    if (!grants(event.player, "cursefall:quartz_ring")) return;
    const amount = oreXp(event.brokenBlockPermutation?.type?.id || "");
    if (amount > 0) system.run(() => safe(() => event.player.addExperience(amount)));
  });

  // Furnaces release XP orbs at their block; add the matching bonus directly to the wearer.
  world.afterEvents.entitySpawn.subscribe(event => {
    if (event.entity.typeId !== "minecraft:xp_orb") return;
    const player = event.entity.dimension.getPlayers({ location: event.entity.location, maxDistance: 6 }).find(p => grants(p, "cursefall:quartz_ring"));
    if (!player) return;
    const p = event.entity.location;
    let furnace = false;
    for (let x = -1; x <= 1 && !furnace; x++) for (let y = -1; y <= 1 && !furnace; y++) for (let z = -1; z <= 1; z++) {
      const id = safe(() => event.entity.dimension.getBlock({ x: Math.floor(p.x + x), y: Math.floor(p.y + y), z: Math.floor(p.z + z) })?.typeId) || "";
      if (id.includes("furnace") || id === "minecraft:smoker") { furnace = true; break; }
    }
    if (furnace) system.run(() => safe(() => player.addExperience(1)));
  });

  system.runInterval(() => {
    for (const player of world.getAllPlayers()) safe(() => {
      if (grants(player, "cursefall:iron_ring")) player.addEffect("resistance", 25, { amplifier: 0, showParticles: false });
      if (hasAccessory(player,"cursefall:iron_heart")) player.addEffect("resistance",25,{amplifier:0,showParticles:false});
      if (hasAccessory(player,"cursefall:cosmic_heart")) player.addEffect("resistance",25,{amplifier:1,showParticles:false});
      if (hasAccessory(player,"cursefall:antidote")) safe(()=>player.removeEffect("poison"));
      const wearingHermes=hasAccessory(player,"cursefall:hermes_boots");
      const previousHermes=hermesState.get(player.id);
      if(previousHermes===undefined)hermesState.set(player.id,wearingHermes);
      if((previousHermes===undefined&&wearingHermes)||(previousHermes!==undefined&&previousHermes!==wearingHermes)){
        const movement=player.getComponent("minecraft:movement");
        if(movement?.setCurrentValue&&movement.defaultValue)movement.setCurrentValue(movement.defaultValue*(wearingHermes?1.10:1));
        hermesState.set(player.id,wearingHermes);
      }
      if (grants(player, "cursefall:gold_ring")) player.addEffect("haste", 25, { amplifier: 0, showParticles: false });
      if (grants(player, "cursefall:farmers_ring")) player.addEffect("saturation", 25, { amplifier: 0, showParticles: false });
      if (grants(player, "cursefall:magma_ring")) player.addEffect("fire_resistance", 25, { amplifier: 0, showParticles: false });
      if (grants(player, "cursefall:ghast_ring")) player.addEffect("regeneration", 25, { amplifier: 0, showParticles: false });
      if (grants(player, "cursefall:basalt_ring")) player.addEffect("haste", 25, { amplifier: 0, showParticles: false });
      if (grants(player, "cursefall:soul_ring")) {
        const block = player.dimension.getBlock({ x: Math.floor(player.location.x), y: Math.floor(player.location.y - 1), z: Math.floor(player.location.z) });
        if (block && (block.typeId === "minecraft:soul_sand" || block.typeId === "minecraft:soul_soil")) player.addEffect("speed", 25, { amplifier: 2, showParticles: false });
      }
      if (grants(player, "cursefall:wooden_ring")) {
        const health = player.getComponent("minecraft:health");
        if (health && health.currentValue >= health.effectiveMax) player.setDynamicProperty(WOOD_BUFFER, 1);
      }
      if (grants(player, "cursefall:obsidian_ring")) {
        const health = player.getComponent("minecraft:health");
        if (health && health.currentValue >= health.effectiveMax) player.setDynamicProperty(OBSIDIAN_BUFFER, 5);
      }
      if (grants(player, "cursefall:crying_obsidian_ring")) {
        const health = player.getComponent("minecraft:health");
        if (health && health.currentValue >= health.effectiveMax) player.setDynamicProperty(CRYING_BUFFER, 14);
      }
      if (grants(player, "cursefall:lapis_ring")) {
        const last = Number(player.getDynamicProperty(LAPIS_TICK) || system.currentTick);
        if (system.currentTick - last >= 1200) {
          player.addLevels(1);
          player.setDynamicProperty(LAPIS_TICK, system.currentTick);
          player.playSound("random.orb", { pitch: 1.6, volume: 0.55 });
        }
      }
    });
  }, 20);

  system.afterEvents.scriptEventReceive.subscribe(event => {
    if (event.id === "cursefall:rings" && event.sourceEntity?.typeId === "minecraft:player") void openPouch(event.sourceEntity);
  });
}
