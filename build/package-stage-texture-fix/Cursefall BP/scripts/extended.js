import { world, system, ItemStack, EquipmentSlot, EnchantmentTypes, EntityDamageCause } from "@minecraft/server";

export const EXTENDED_CURSES = [
  [51,"Chicken Nursery","Baby zombies always spawn riding chickens."],
  [52,"Shield Rush","Zombies have a 5% chance to become shield-bearing chargers that stun on impact."],
  [53,"Dragon Arsenal","The Ender Dragon gains three attacks: Void Dive, Rift Ring, and Ender Barrage."],
  [54,"Perfect Draw","Skeletons spawn with maximally enchanted bows."],
  [55,"Titanic Dead","Giant zombies deal triple damage and move 20% faster."],
  [56,"Relentless Armor","Possessed Armor moves twice as fast and marks victims for armor-piercing damage."],
  [57,"Cruel Trials","Trial Chamber enemies gain strength, speed, resistance, and regeneration."],
  [58,"Dragon Vitality","The Ender Dragon has triple health."],
  [59,"Hostile Ascension","All hostile mobs deal 15% more damage and gain 15% more health."],
  [60,"Desert Carapace","Husks and Parched skeletons take 50% less damage."],
  [61,"Armored Jockeys","Hostile jockey riders always spawn with armor."],
  [62,"Executioner Axes","Hostile axe attacks deal 3 additional damage."],
  [63,"§l§4DEADLY: THE MUTANT§r","Unlocks the craftable Mutant Sigil, which summons the ultimate cursed mob."],
  [64,"Cold Fleece","Sheep spawn already sheared."],
  [65,"Perfect Mechanisms","Crossbow-wielding mobs receive maximum compatible enchantments."],
  [66,"Drowned Arsenal","Every drowned spawns with a trident."],
  [67,"Shulker Malaise","Shulkers project a 3-block Weakness and Blindness aura."],
  [68,"Endborn Fury","Mobs native to the End deal double damage."],
  [69,"Loyal Violence","Golems and wolves deal double damage."],
  [70,"Chaos Turrets","Snow golems attack ten times faster with randomized projectiles."],
  [71,"Abundant Life","Passive mobs have double health."],
  [72,"Guardian Hearts","Wolves and golems have double health."],
  [73,"Splitting Edge","Every axe wielder deals 3 additional damage."],
  [74,"Skitterstep","Spiders move 20% faster."],
  [75,"Certain Critical","Every hostile attack critically strikes for 50% bonus damage."],
  [76,"Bone and Powder","Skeletons and creepers inflict contact damage."],
  [77,"Worldbreaker","Wardens break nearby blocks while pursuing players."],
  [78,"Wither Arsenal","The Wither gains Soul Cage, Skull Rain, and Withering Rush."],
  [79,"Wither Vitality","The Wither has triple health."],
  [80,"Boss Enrage","Bosses below half health move faster and cycle attacks twice as quickly."],
  [81,"Permafrost Guardians","Snow golems gain triple health and immunity to heat."],
  [82,"Illager Supremacy","Pillager and illager attacks deal 25% more damage."],
  [83,"Nature Bites Back","Attacks from passive mobs deal double damage."],
  [84,"Emerald Rot","Zombie villagers hit harder and drop emeralds when slain."],
  [85,"Ram Fleece","Sheep charge nearby players and deal damage."],
  [86,"Black Plate","Wither skeletons can spawn wearing armor."],
  [87,"Gilded Legions","Piglins spawn in full gold armor."],
  [88,"Deep Strength","Mobs below Y -60 deal double damage and gain double health."],
  [89,"Bloodfed Ravagers","Ravagers heal after every successful attack."],
  [90,"Ghast Salvo","Ghasts fire roaring barrages."],
  [91,"Armed Infants","Baby zombies always spawn holding a weapon."],
  [92,"Blood Bats","Bats hunt and bite players."],
  [93,"Mutant Reinforcements","At half health, the Mutant summons four fully armed netherite giants."],
  [94,"Nothing","Nothing happens. The silence is permanent."],
  [95,"Dense Magma","Magma cubes gain 1 additional health."],
  [96,"Enderman Gaze","Sustained eye contact with an Enderman deals 1 damage each second."],
  [97,"Hardened Silverfish","Silverfish gain 3 additional health."],
  [98,"Witch Vitality","Witches have double health."],
  [99,"Polar Fury","Polar bears deal double damage."],
  [100,"Forged Reflexes","Iron golems attack twice as fast."]
];

const AXES = ["wooden_axe","stone_axe","copper_axe","golden_axe","iron_axe","diamond_axe","netherite_axe"];
const PASSIVE = ["cow","pig","chicken","sheep","rabbit","horse","donkey","mule","llama","camel","sniffer","mooshroom","turtle","armadillo","frog","axolotl","villager"];
const END_MOBS = ["enderman","endermite","shulker","ender_dragon"];
const ILLAGERS = ["pillager","vindicator","evoker","illusioner","ravager","vex"];
const BOSS = ["ender_dragon","wither","warden"];
const TRIAL = ["breeze","bogged","husk","skeleton","stray","slime","spider","cave_spider","zombie"];
const idEnds = (e, list) => list.some(x => e.typeId.endsWith(x));
const dist = (a,b) => Math.hypot(a.x-b.x,a.y-b.y,a.z-b.z);

export function createExtendedRuntime(api) {
  const { has, hasBoon = () => false, activeCount, valid, safe, isPlayer, hostile, dir, ready, extraDamage } = api;

  const commandEquip = (e, slot, item) => safe(() => e.runCommand(`replaceitem entity @s ${slot} 0 minecraft:${item} 1`));
  const armorSet = (e, material, count=4) => {
    const pieces = [["slot.armor.head",`${material}_helmet`],["slot.armor.chest",`${material}_chestplate`],["slot.armor.legs",`${material}_leggings`],["slot.armor.feet",`${material}_boots`]];
    pieces.sort(()=>Math.random()-.5).slice(0,count).forEach(([s,i])=>commandEquip(e,s,i));
  };
  const held = e => safe(() => e.getComponent("minecraft:equippable")?.getEquipment(EquipmentSlot.Mainhand));
  const enchant = (item, specs) => safe(() => {
    const c=item?.getComponent("minecraft:enchantable");
    if(!c)return;
    for(const [name,level] of specs){const type=EnchantmentTypes.get(`minecraft:${name}`);if(type)c.addEnchantment({type,level:Math.min(level,type.maxLevel)});}
    return item;
  });
  const equipEnchanted = (e, type, specs) => safe(() => {
    const item=enchant(new ItemStack(`minecraft:${type}`,1),specs);
    const eq=e.getComponent("minecraft:equippable");
    if(!eq||!item) return false;
    eq.setEquipment(EquipmentSlot.Mainhand,item);
    return true;
  });
  const weaponMaxed = (e,type,specs) => safe(()=>{
    const item=held(e);
    if(item?.typeId!==`minecraft:${type}`)return false;
    const c=item.getComponent("minecraft:enchantable");
    return !!c&&specs.every(([name,level])=>(c.getEnchantment(`minecraft:${name}`)?.level??0)>=level);
  })??false;
  const BOW_SPECS=[["power",5],["punch",2],["flame",1],["unbreaking",3]];
  const CROSSBOW_SPECS=[["quick_charge",3],["multishot",1],["unbreaking",3]];
  const isBowMob = id => ["minecraft:skeleton","minecraft:stray","minecraft:bogged","minecraft:parched","cursefall:void_skeleton"].includes(id);
  const boostHealth = (e, multiplier, tag) => safe(() => {
    if(e.hasTag(tag)) return;
    const h=e.getComponent("minecraft:health"), base=h?.defaultValue;
    if(!base) return;
    const extra=Math.max(1,Math.ceil(base*(multiplier-1)/4));
    e.addEffect("health_boost",20000000,{amplifier:Math.min(254,extra-1),showParticles:false});
    e.addTag(tag);
    system.run(()=>safe(()=>e.getComponent("minecraft:health")?.resetToMaxValue()));
  });
  const isBabyZombie = e => e.typeId.includes("zombie") && !!safe(()=>e.getComponent("minecraft:is_baby"));
  const nearTrialSpawner = e => safe(()=>{
    for(let x=-8;x<=8;x+=2) for(let y=-4;y<=4;y+=2) for(let z=-8;z<=8;z+=2){
      const b=e.dimension.getBlock({x:Math.floor(e.location.x+x),y:Math.floor(e.location.y+y),z:Math.floor(e.location.z+z)});
      if(b?.typeId.includes("trial_spawner")) return true;
    }
    return false;
  })??false;

  function onSpawn(e) {
    if(!valid(e)) return;
    const id=e.typeId;
    if(id==="cursefall:mutant"&&!has(63)){safe(()=>e.remove());return;}
    if(has(51)&&isBabyZombie(e)&&!e.hasTag("cursefall:chicken_jockey")) safe(()=>{
      const c=e.dimension.spawnEntity("minecraft:chicken",e.location); c.addTag("cursefall:jockey_mount");
      e.runCommand("ride @s start_riding @e[type=minecraft:chicken,tag=cursefall:jockey_mount,r=3,c=1] teleport_rider"); e.addTag("cursefall:chicken_jockey");
    });
    if(has(52)&&id.includes("zombie")&&Math.random()<.05){ commandEquip(e,"slot.weapon.offhand","shield"); e.addTag("cursefall:shield_rusher"); }
    if(has(54)&&isBowMob(id)) equipEnchanted(e,"bow",BOW_SPECS);
    if(has(55)&&id==="cursefall:giant_zombie") e.addEffect("speed",20000000,{amplifier:0,showParticles:false});
    if(has(56)&&id==="cursefall:possessed_armor") e.addEffect("speed",20000000,{amplifier:4,showParticles:false});
    if(has(57)&&idEnds(e,TRIAL)&&nearTrialSpawner(e)) safe(()=>{ e.addEffect("strength",20000000,{amplifier:1,showParticles:false}); e.addEffect("resistance",20000000,{amplifier:0,showParticles:false}); e.addEffect("regeneration",20000000,{amplifier:0,showParticles:false}); });
    if(has(58)&&id.endsWith("ender_dragon")) safe(()=>e.triggerEvent("cursefall:triple_health"));
    if(has(59)&&hostile(e)) boostHealth(e,1.15,"cursefall:hostile_health");
    if(has(60)&&idEnds(e,["husk","parched"])) e.addTag("cursefall:desert_reduction");
    if(has(61)&&hostile(e)&&safe(()=>e.dimension.getEntities({location:e.location,maxDistance:1.6}).some(m=>m.id!==e.id&&idEnds(m,["chicken","spider","skeleton_horse","ravager"])))) armorSet(e,"iron",2+Math.floor(Math.random()*3));
    if(has(64)&&id.endsWith("sheep")) safe(()=>e.triggerEvent("minecraft:on_sheared"));
    if(has(65)&&held(e)?.typeId.includes("crossbow")) equipEnchanted(e,"crossbow",CROSSBOW_SPECS);
    if(has(66)&&id.endsWith("drowned")) commandEquip(e,"slot.weapon.mainhand","trident");
    if(has(71)&&idEnds(e,PASSIVE)) boostHealth(e,2,"cursefall:passive_health");
    if(has(72)&&idEnds(e,["wolf","iron_golem","snow_golem"])) boostHealth(e,2,"cursefall:guardian_health");
    if(has(74)&&idEnds(e,["spider","cave_spider"])) e.addEffect("speed",20000000,{amplifier:0,showParticles:false});
    if(has(79)&&id.endsWith("wither")) safe(()=>e.triggerEvent("cursefall:triple_health"));
    if(has(81)&&id.endsWith("snow_golem")){ boostHealth(e,3,"cursefall:snow_health"); e.addEffect("fire_resistance",20000000,{amplifier:0,showParticles:false}); }
    if(has(84)&&id.endsWith("zombie_villager")) e.addEffect("strength",20000000,{amplifier:0,showParticles:false});
    if(has(86)&&id.endsWith("wither_skeleton")&&Math.random()<.65) armorSet(e,["chainmail","iron","diamond"][Math.floor(Math.random()*3)],2+Math.floor(Math.random()*3));
    if(has(87)&&id.includes("piglin")) armorSet(e,"golden",4);
    if(has(88)&&e.location.y<-60&&hostile(e)) boostHealth(e,2,"cursefall:deep_health");
    if(has(91)&&isBabyZombie(e)){ const w=["wooden_sword","stone_sword","iron_sword","iron_axe"]; commandEquip(e,"slot.weapon.mainhand",w[Math.floor(Math.random()*w.length)]); }
    if(has(95)&&id.endsWith("magma_cube")) e.addTag("cursefall:magma_buffer");
    if(has(97)&&id.endsWith("silverfish")) e.addTag("cursefall:silverfish_buffer");
    if(has(98)&&id.endsWith("witch")) boostHealth(e,2,"cursefall:witch_health");
    if(has(70)&&id.endsWith("snow_golem")) safe(()=>e.triggerEvent("cursefall:chaos_turret"));
    if(has(90)&&id.endsWith("ghast")) safe(()=>e.triggerEvent("cursefall:enable_ghast_salvo"));
    if(has(100)&&id.endsWith("iron_golem")) safe(()=>e.triggerEvent("cursefall:rapid_attack"));
    if(id==="cursefall:mutant") {
      const count=activeCount();
      e.nameTag=`§l§4THE MUTANT §c[${count}/100]§r`;
      if(count>0){e.addEffect("health_boost",20000000,{amplifier:Math.min(49,Math.ceil(count/2)-1),showParticles:false});system.run(()=>safe(()=>e.getComponent("minecraft:health")?.resetToMaxValue()));}
      e.setDynamicProperty("cursefall:mutant_curse_count",count);
    }
  }

  function onHit(a,v) {
    if(!valid(a)||!isPlayer(v)) return;
    const id=a.typeId;
    if(has(52)&&a.hasTag("cursefall:shield_rusher")){ v.addEffect("slowness",60,{amplifier:5}); v.addEffect("weakness",60,{amplifier:2}); extraDamage(v,6,a); }
    if(has(56)&&id==="cursefall:possessed_armor"){ v.addEffect("weakness",160,{amplifier:1}); v.setDynamicProperty("cursefall:pierced_until",system.currentTick+160); system.run(()=>safe(()=>v.applyDamage(4,{cause:EntityDamageCause.magic}))); }
    if(has(89)&&id.endsWith("ravager")) safe(()=>{const h=a.getComponent("minecraft:health");h?.setCurrentValue(Math.min(h.effectiveMax,h.currentValue+6));});
  }

  function onHurt(ev,v,a) {
    if(!valid(v)) return;
    if(has(60)&&v.hasTag("cursefall:desert_reduction")&&ready(v,"desert_heal",2)) system.run(()=>safe(()=>{const h=v.getComponent("minecraft:health");h?.setCurrentValue(Math.min(h.effectiveMax,h.currentValue+ev.damage*.5));}));
    if(has(95)&&v.hasTag("cursefall:magma_buffer")){v.removeTag("cursefall:magma_buffer");system.run(()=>safe(()=>{const h=v.getComponent("minecraft:health");h?.setCurrentValue(Math.min(h.effectiveMax,h.currentValue+1));}));}
    if(has(97)&&v.hasTag("cursefall:silverfish_buffer")){v.removeTag("cursefall:silverfish_buffer");system.run(()=>safe(()=>{const h=v.getComponent("minecraft:health");h?.setCurrentValue(Math.min(h.effectiveMax,h.currentValue+3));}));}
    if(!isPlayer(v)||!valid(a)) return;
    let bonus=0; const id=a.typeId, item=held(a)?.typeId??"";
    if(has(55)&&id==="cursefall:giant_zombie") bonus+=ev.damage*2;
    if(id==="cursefall:mutant") bonus+=ev.damage*(activeCount()*.01);
    if(has(59)&&hostile(a)) bonus+=ev.damage*.15;
    if(has(62)&&AXES.some(x=>item.endsWith(x))) bonus+=3;
    if(has(68)&&idEnds(a,END_MOBS)) bonus+=ev.damage;
    if(has(69)&&idEnds(a,["wolf","iron_golem","snow_golem"])) bonus+=ev.damage;
    if(has(73)&&AXES.some(x=>item.endsWith(x))) bonus+=3;
    if(has(75)&&hostile(a)) bonus+=ev.damage*.5;
    if(has(82)&&idEnds(a,ILLAGERS)) bonus+=ev.damage*.25;
    if(has(83)&&idEnds(a,PASSIVE)) bonus+=ev.damage;
    if(has(88)&&a.location.y<-60&&hostile(a)) bonus+=ev.damage;
    if(has(99)&&id.endsWith("polar_bear")) bonus+=ev.damage;
    if(Number(v.getDynamicProperty("cursefall:pierced_until")||0)>system.currentTick) system.run(()=>safe(()=>v.applyDamage(Math.max(2,ev.damage*.5),{cause:EntityDamageCause.magic})));
    if(bonus>0&&ready(v,"extended_bonus",2)) extraDamage(v,bonus,a);
  }

  const launchPhysical = (owner,type,start,aim,speed=1.5) => safe(()=>{
    if(!valid(owner)||!valid(aim)) return;
    const projectile=owner.dimension.spawnEntity(type,start);
    const d=dir(start,{x:aim.location.x,y:aim.location.y+1,z:aim.location.z});
    const c=projectile.getComponent("minecraft:projectile");
    c.owner=owner; c.shoot({x:d.x*speed,y:d.y*speed,z:d.z*speed},{uncertainty:0});
  });
  const launchAtPoint = (owner,type,start,point,speed=1.5) => safe(()=>{
    if(!valid(owner)) return;
    const projectile=owner.dimension.spawnEntity(type,start),d=dir(start,point),c=projectile.getComponent("minecraft:projectile");
    c.owner=owner; c.shoot({x:d.x*speed,y:d.y*speed,z:d.z*speed},{uncertainty:0});
  });
  const shockwave = (owner,center,radius,damage) => safe(()=>{
    owner.dimension.spawnParticle("minecraft:mob_portal",center);
    owner.dimension.playSound("random.explode",center,{volume:1.4,pitch:.65});
    for(const p of owner.dimension.getPlayers({location:center,maxDistance:radius})){
      const d=dir(center,p.location);p.applyKnockback({x:d.x*2.2,z:d.z*2.2},.85);p.applyDamage(damage,{cause:EntityDamageCause.magic,damagingEntity:owner});
    }
  });

  function bossPatterns(e,target) {
    if(!idEnds(e,BOSS)||!valid(target)) return;
    const health=safe(()=>e.getComponent("minecraft:health"));
    const enraged=!!(has(80)&&health&&health.currentValue/health.effectiveMax<.5);
    const rate=enraged?60:120;
    if(has(53)&&e.typeId.endsWith("ender_dragon")&&ready(e,"dragon_pattern",rate)){
      const pattern=Math.floor(Math.random()*3);
      if(pattern===0){
        const mark={...target.location};safe(()=>{e.dimension.playSound("mob.enderdragon.growl",mark,{volume:1.5,pitch:.7});for(let i=0;i<12;i++){const a=i*Math.PI/6;e.dimension.spawnParticle("minecraft:mob_portal",{x:mark.x+Math.cos(a)*7,y:mark.y+.2,z:mark.z+Math.sin(a)*7});}});
        system.runTimeout(()=>{if(valid(e))shockwave(e,mark,8,14);},28);
      }
      if(pattern===1){
        const center={...target.location};
        for(let i=0;i<12;i++)system.runTimeout(()=>{if(!valid(e)||!valid(target))return;const a=i*Math.PI/6,start={x:center.x+Math.cos(a)*9,y:center.y+2+(i%3),z:center.z+Math.sin(a)*9};safe(()=>e.dimension.spawnParticle("minecraft:mob_portal",start));launchAtPoint(e,"cursefall:dragon_rift_orb",start,{x:center.x,y:center.y+1,z:center.z},1.15);},i*3);
      }
      if(pattern===2){
        for(let i=0;i<9;i++)system.runTimeout(()=>{if(!valid(e)||!valid(target))return;const start={x:e.location.x,y:e.location.y+2,z:e.location.z},lead={x:target.location.x+target.getVelocity().x*8,y:target.location.y+1+(i%3-1)*1.5,z:target.location.z+target.getVelocity().z*8};launchAtPoint(e,"cursefall:dragon_rift_orb",start,lead,1.8);safe(()=>e.dimension.playSound("mob.enderdragon.shoot",start,{pitch:.75+i*.03}));},i*4);
      }
    }
    if(has(78)&&e.typeId.endsWith("wither")&&ready(e,"wither_pattern",rate)){
      const pattern=Math.floor(Math.random()*3);
      if(pattern===0){const center={...target.location};for(let i=0;i<10;i++)system.runTimeout(()=>{if(!valid(e)||!valid(target))return;const a=i*Math.PI/5,start={x:center.x+Math.cos(a)*7,y:center.y+1.5,z:center.z+Math.sin(a)*7};launchAtPoint(e,"cursefall:wither_soul_lance",start,{x:center.x,y:center.y+1,z:center.z},1.45);safe(()=>e.dimension.spawnParticle("minecraft:basic_smoke_particle",start));},i*3);}
      if(pattern===1){const count=enraged?18:12;for(let i=0;i<count;i++)system.runTimeout(()=>{if(!valid(e)||!valid(target))return;const start={x:target.location.x+(Math.random()-.5)*12,y:target.location.y+10+Math.random()*5,z:target.location.z+(Math.random()-.5)*12};launchPhysical(e,"cursefall:wither_soul_lance",start,target,1.8);},i*3);}
      if(pattern===2){safe(()=>{e.dimension.playSound("mob.wither.ambient",e.location,{volume:1.4,pitch:.65});const d=dir(e.location,target.location);e.applyImpulse({x:d.x*1.8,y:.25,z:d.z*1.8});});for(let i=-2;i<=2;i++)system.runTimeout(()=>{if(!valid(e)||!valid(target))return;const start={x:e.location.x,y:e.location.y+1,z:e.location.z},a=Math.atan2(target.location.z-e.location.z,target.location.x-e.location.x)+i*.16;launchAtPoint(e,"cursefall:wither_soul_lance",start,{x:start.x+Math.cos(a)*20,y:target.location.y+1,z:start.z+Math.sin(a)*20},1.9);},10+Math.abs(i)*2);}
    }
    if(enraged) safe(()=>{e.addEffect("speed",60,{amplifier:2,showParticles:false});e.addEffect("strength",60,{amplifier:1,showParticles:false});});
  }

  function tickEntity(e,target) {
    if(!valid(e)) return;
    const id=e.typeId;
    if(has(54)&&isBowMob(id)&&!weaponMaxed(e,"bow",BOW_SPECS))equipEnchanted(e,"bow",BOW_SPECS);
    if(has(65)&&held(e)?.typeId.includes("crossbow")&&!weaponMaxed(e,"crossbow",CROSSBOW_SPECS))equipEnchanted(e,"crossbow",CROSSBOW_SPECS);
    if(has(52)&&e.hasTag("cursefall:shield_rusher")&&target&&ready(e,"shield_dash",55)){const d=dir(e.location,target.location);safe(()=>{e.addEffect("resistance",35,{amplifier:3,showParticles:false});e.applyImpulse({x:d.x*1.25,y:.12,z:d.z*1.25});e.dimension.playSound("item.shield.block",e.location);});}
    if(has(58)&&id.endsWith("ender_dragon")&&!e.hasTag("cursefall:dragon_health"))safe(()=>{e.triggerEvent("cursefall:triple_health");e.addTag("cursefall:dragon_health");});
    if(has(79)&&id.endsWith("wither")&&!e.hasTag("cursefall:wither_health"))safe(()=>{e.triggerEvent("cursefall:triple_health");e.addTag("cursefall:wither_health");});
    if(has(70)&&id.endsWith("snow_golem")&&!e.hasTag("cursefall:chaos_turret"))safe(()=>{e.triggerEvent("cursefall:chaos_turret");e.addTag("cursefall:chaos_turret");});
    if(has(90)&&id.endsWith("ghast")&&!e.hasTag("cursefall:ghast_salvo"))safe(()=>{e.triggerEvent("cursefall:enable_ghast_salvo");e.addTag("cursefall:ghast_salvo");});
    if(has(100)&&id.endsWith("iron_golem")&&!e.hasTag("cursefall:rapid_golem"))safe(()=>{e.triggerEvent("cursefall:rapid_attack");e.addTag("cursefall:rapid_golem");});
    if(has(67)&&id.endsWith("shulker")) for(const p of e.dimension.getPlayers({location:e.location,maxDistance:3})){p.addEffect("weakness",50,{amplifier:1});p.addEffect("blindness",50,{amplifier:0});}
    if(has(76)&&target&&idEnds(e,["skeleton","creeper"])&&dist(e.location,target.location)<1.7&&ready(e,"contact",20)) extraDamage(target,id.endsWith("creeper")?6:3,e);
    if(has(77)&&id.endsWith("warden")&&target&&dist(e.location,target.location)<7&&ready(e,"break",10)) safe(()=>{for(const o of [[1,0],[-1,0],[0,1],[0,-1]]){const b=e.dimension.getBlock({x:Math.floor(e.location.x+o[0]),y:Math.floor(e.location.y+1),z:Math.floor(e.location.z+o[1])});if(b&&!b.isAir&&!b.typeId.includes("bedrock")) b.setType("minecraft:air");}});
    if(has(85)&&!hasBoon(3)&&id.endsWith("sheep")&&target&&ready(e,"sheep_ram",30)){const d=dir(e.location,target.location);safe(()=>e.applyImpulse({x:d.x*.7,y:.15,z:d.z*.7}));if(dist(e.location,target.location)<2.2)extraDamage(target,4,e);}
    if(has(90)&&id.endsWith("ghast")&&target&&ready(e,"salvo_sound",50)) for(let i=0;i<3;i++)system.runTimeout(()=>{if(valid(e))safe(()=>e.dimension.playSound("cursefall.ghast_salvo",e.location,{pitch:.8+i*.12,volume:1.3}));},i*5);
    if(has(92)&&!hasBoon(3)&&id.endsWith("bat")&&target&&ready(e,"bat_bite",12)){const d=dir(e.location,target.location);safe(()=>e.applyImpulse({x:d.x*.45,y:d.y*.45,z:d.z*.45}));if(dist(e.location,target.location)<1.4)extraDamage(target,2,e);}
    if(has(96)&&id.endsWith("enderman")&&target&&dist(e.location,target.location)<24&&ready(target,"gaze",20)) safe(()=>{const view=target.getViewDirection(),to=dir(target.getHeadLocation(),e.getHeadLocation());if(view.x*to.x+view.y*to.y+view.z*to.z>.985)target.applyDamage(1,{cause:EntityDamageCause.magic,damagingEntity:e});});
    if(id==="cursefall:mutant"&&target){
      const count=activeCount(),previous=Number(e.getDynamicProperty("cursefall:mutant_curse_count")||0);
      if(count!==previous){safe(()=>{e.setDynamicProperty("cursefall:mutant_curse_count",count);e.nameTag=`§l§4THE MUTANT §c[${count}/100]§r`;if(count>0)e.addEffect("health_boost",20000000,{amplifier:Math.min(49,Math.ceil(count/2)-1),showParticles:false});});}
      if(count>=25)safe(()=>e.addEffect("speed",45,{amplifier:Math.min(3,Math.floor(count/25)-1),showParticles:false}));
      if(count>=50)safe(()=>e.addEffect("resistance",45,{amplifier:Math.min(2,Math.floor(count/40)-1),showParticles:false}));
      if(ready(e,"mutant_attack",Math.max(24,58-Math.floor(count/3)))){
        const p=Math.floor(Math.random()*4);
        if(p===0){safe(()=>{e.runCommand("playanimation @s animation.cursefall.mutant.slam");e.dimension.playSound("mob.warden.sonic_boom",e.location,{volume:1.2,pitch:.7});});for(let i=0;i<10;i++)system.runTimeout(()=>{if(valid(e))safe(()=>{const a=i*Math.PI/5;e.dimension.spawnParticle("minecraft:basic_smoke_particle",{x:e.location.x+Math.cos(a)*4,y:e.location.y+.2,z:e.location.z+Math.sin(a)*4});});},i);system.runTimeout(()=>{if(valid(e))shockwave(e,e.location,6,12+count*.08);},12);}
        if(p===1)for(let i=0;i<5;i++)system.runTimeout(()=>{if(valid(e)&&valid(target))launchPhysical(e,"cursefall:wither_soul_lance",{x:e.location.x,y:e.location.y+2,z:e.location.z},target,1.65);},i*4);
        if(p===2){const d=dir(e.location,target.location);safe(()=>{e.runCommand("playanimation @s animation.cursefall.mutant.slam");e.applyImpulse({x:d.x*1.5,y:.35,z:d.z*1.5});});system.runTimeout(()=>{if(valid(e))shockwave(e,e.location,4.5,9+count*.06);},10);}
        if(p===3)for(let i=0;i<8;i++){const a=i*Math.PI/4,start={x:e.location.x+Math.cos(a)*7,y:e.location.y+1.5,z:e.location.z+Math.sin(a)*7};launchAtPoint(e,"cursefall:dragon_rift_orb",start,{x:target.location.x,y:target.location.y+1,z:target.location.z},1.3);}
      }
      const h=safe(()=>e.getComponent("minecraft:health"));
      if(has(93)&&h&&h.currentValue<=h.effectiveMax/2&&!e.hasTag("cursefall:reinforcements")){e.addTag("cursefall:reinforcements");for(let i=0;i<4;i++)safe(()=>{const g=e.dimension.spawnEntity("cursefall:giant_zombie",{x:e.location.x+(i%2?3:-3),y:e.location.y,z:e.location.z+(i<2?3:-3)});armorSet(g,"netherite",4);commandEquip(g,"slot.weapon.mainhand","netherite_sword");});}
    }
    if(target) bossPatterns(e,target);
  }

  world.afterEvents.entityDie.subscribe(ev=>{if(has(84)&&ev.deadEntity.typeId.endsWith("zombie_villager"))safe(()=>ev.deadEntity.dimension.spawnItem(new ItemStack("minecraft:emerald",1+Math.floor(Math.random()*3)),ev.deadEntity.location));});
  const projectileBurst = ev => safe(()=>{
    const type=ev.projectile.typeId;
    if(type!=="cursefall:dragon_rift_orb"&&type!=="cursefall:wither_soul_lance")return;
    const radius=type.endsWith("dragon_rift_orb")?3.5:2.5,damage=type.endsWith("dragon_rift_orb")?5:4;
    ev.dimension.playSound(type.endsWith("dragon_rift_orb")?"mob.enderdragon.hit":"mob.wither.shoot",ev.location,{volume:1.1,pitch:.8});
    ev.dimension.spawnParticle(type.endsWith("dragon_rift_orb")?"minecraft:mob_portal":"minecraft:basic_smoke_particle",ev.location);
    for(const p of ev.dimension.getPlayers({location:ev.location,maxDistance:radius})){
      const options=valid(ev.source)?{cause:EntityDamageCause.magic,damagingEntity:ev.source}:{cause:EntityDamageCause.magic};
      p.applyDamage(damage,options);
      if(type.endsWith("wither_soul_lance"))p.addEffect("wither",100,{amplifier:1});
    }
  });
  world.afterEvents.projectileHitEntity.subscribe(projectileBurst);
  world.afterEvents.projectileHitBlock.subscribe(projectileBurst);

  return {onSpawn,onHit,onHurt,tickEntity};
}
