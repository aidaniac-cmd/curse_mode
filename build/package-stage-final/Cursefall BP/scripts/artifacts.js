import { world, system, EnchantmentTypes } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";

const SHARD = "cursefall:void_shard";
const POLISH = "cursefall:armor_polish";
const TABLE = "cursefall:max_enchanting_table";
const safe = fn => { try { return fn(); } catch (error) { console.warn(`[Cursefall Artifacts] ${error}`); } };
const container = player => player.getComponent("minecraft:inventory")?.container;
const openUi = new Set();
const uiCooldown = new Map();

function queueUi(player, opener) {
  const id=player.id;
  if(openUi.has(id)||Number(uiCooldown.get(id)||0)>system.currentTick) return;
  // Lock before system.run: a held interaction can emit several events in the
  // same tick, before the first async form begins executing.
  openUi.add(id);
  system.run(()=>void Promise.resolve(opener(player)).catch(error=>console.warn(`[Cursefall Artifacts] ${error}`)).finally(()=>{
    openUi.delete(id);
    uiCooldown.set(id,system.currentTick+10);
  }));
}

function consume(player, typeId, amount=1) {
  const inv=container(player); if(!inv) return false;
  let found=0;
  for(let i=0;i<inv.size;i++) if(inv.getItem(i)?.typeId===typeId) found+=inv.getItem(i).amount;
  if(found<amount) return false;
  for(let i=0;i<inv.size&&amount>0;i++) {
    const item=inv.getItem(i); if(item?.typeId!==typeId) continue;
    const take=Math.min(amount,item.amount); amount-=take; item.amount-=take;
    inv.setItem(i,item.amount>0?item:undefined);
  }
  return true;
}

function cursedSlots(player) {
  const inv=container(player), result=[]; if(!inv) return result;
  for(let slot=0;slot<inv.size;slot++) {
    const item=inv.getItem(slot), ench=item?.getComponent("minecraft:enchantable");
    if(ench && (ench.getEnchantment("minecraft:binding") || ench.getEnchantment("minecraft:vanishing"))) result.push({slot,item});
  }
  return result;
}

async function openPolish(player) {
  const choices=cursedSlots(player);
  if(!choices.length) return player.sendMessage("§3[Armor Polish]§r No cursed armor, tool, or weapon was found in your inventory.");
  const form=new ActionFormData().title("§bArmor Polish Anvil").body("Choose an item. One Armor Polish removes Curse of Binding and Curse of Vanishing while preserving every beneficial enchantment.");
  for(const {slot,item} of choices) form.button(`§f${item.nameTag || item.typeId.replace("minecraft:","")}\n§8Inventory slot ${slot+1}`);
  form.button("§7Cancel");
  const response=await form.show(player); if(response.canceled||response.selection===undefined) return;
  const choice=choices[response.selection]; if(!choice) return;
  if(!consume(player,POLISH,1)) return player.sendMessage("§3[Armor Polish]§r You need Armor Polish.");
  const inv=container(player), item=inv?.getItem(choice.slot), ench=item?.getComponent("minecraft:enchantable");
  if(!item||!ench) return;
  safe(()=>ench.removeEnchantment("minecraft:binding")); safe(()=>ench.removeEnchantment("minecraft:vanishing"));
  inv.setItem(choice.slot,item); player.playSound("random.anvil_use",{volume:.9,pitch:1.3});
  player.sendMessage(`§3[Armor Polish]§r §f${item.nameTag || item.typeId.replace("minecraft:","")}§r has been cleansed.`);
}

function maxSpecs(item) {
  const id=item.typeId;
  const base=[["unbreaking",3],["mending",1]];
  if(id.endsWith("_helmet")) return [["protection",4],["respiration",3],["aqua_affinity",1],["thorns",3],...base];
  if(id.endsWith("_chestplate")) return [["protection",4],["thorns",3],...base];
  if(id.endsWith("_leggings")) return [["protection",4],["swift_sneak",3],["thorns",3],...base];
  if(id.endsWith("_boots")) return [["protection",4],["feather_falling",4],["depth_strider",3],["soul_speed",3],["thorns",3],...base];
  if(id.endsWith("_sword")) return [["sharpness",5],["looting",3],["fire_aspect",2],["knockback",2],...base];
  if(id.endsWith("_axe")) return [["sharpness",5],["efficiency",5],["fortune",3],...base];
  if(id.endsWith("_pickaxe")||id.endsWith("_shovel")||id.endsWith("_hoe")) return [["efficiency",5],["fortune",3],...base];
  if(id==="minecraft:bow") return [["power",5],["punch",2],["flame",1],["infinity",1],["unbreaking",3]];
  if(id==="minecraft:crossbow") return [["quick_charge",3],["multishot",1],...base];
  if(id==="minecraft:trident") return [["impaling",5],["loyalty",3],["channeling",1],...base];
  if(id==="minecraft:shield"||id==="minecraft:elytra") return base;
  return [];
}

function enchantableSlots(player) {
  const inv=container(player), result=[]; if(!inv) return result;
  for(let slot=0;slot<inv.size;slot++) { const item=inv.getItem(slot); if(item?.getComponent("minecraft:enchantable")&&maxSpecs(item).length) result.push({slot,item}); }
  return result;
}

async function openMaxTable(player) {
  const choices=enchantableSlots(player);
  if(!choices.length) return player.sendMessage("§5[Max Enchanting]§r Put an armor piece, tool, or weapon in your inventory first.");
  const form=new ActionFormData().title("§5Max Enchanting Table").body("Choose gear to maximize. Cost: §d1 Void Shard§r. Existing compatible enchantments are preserved or upgraded.");
  for(const {slot,item} of choices) form.button(`§d${item.nameTag || item.typeId.replace("minecraft:","")}\n§8Inventory slot ${slot+1}`);
  form.button("§7Cancel");
  const response=await form.show(player); if(response.canceled||response.selection===undefined) return;
  const choice=choices[response.selection]; if(!choice) return;
  if(!consume(player,SHARD,1)) return player.sendMessage("§5[Max Enchanting]§r You need §d1 Void Shard§r.");
  const inv=container(player), item=inv?.getItem(choice.slot), ench=item?.getComponent("minecraft:enchantable");
  if(!item||!ench) return;
  for(const [name,level] of maxSpecs(item)) safe(()=>{
    const type=EnchantmentTypes.get(`minecraft:${name}`); if(!type) return;
    const enchantment={type,level:Math.min(level,type.maxLevel)};
    const current=ench.getEnchantment(type.id);
    if(current&&current.level>=enchantment.level) return;
    if(current) ench.removeEnchantment(type.id);
    if(ench.canAddEnchantment(enchantment)) ench.addEnchantment(enchantment);
  });
  inv.setItem(choice.slot,item); player.playSound("random.enchant_use",{volume:1,pitch:.8});
  player.sendMessage(`§5[Max Enchanting]§r §d${item.nameTag || item.typeId.replace("minecraft:","")}§r has reached its maximum compatible enchantments.`);
}

export function installArtifactSystem() {
  safe(()=>world.beforeEvents.playerInteractWithBlock.subscribe(event=>{
    const id=event.block?.typeId||"", held=event.itemStack?.typeId;
    if(id===TABLE) { event.cancel=true; queueUi(event.player,openMaxTable); return; }
    if(id.includes("anvil")&&held===POLISH) { event.cancel=true; queueUi(event.player,openPolish); }
  }));
}
