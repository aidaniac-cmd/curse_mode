import { world, system, ItemStack, EquipmentSlot } from "@minecraft/server";

import { EntityDamageCause } from "@minecraft/server";

const UNLOCKED="cursefall:ascended_raids_unlocked";
const active=new Map();
const adjustedShots=new Map();
let nextId=1;
const safe=fn=>{try{return fn();}catch(e){console.warn(`[Cursefall raid] ${e}`);}};

const V="minecraft:vindicator",P="minecraft:pillager",E="minecraft:evocation_illager",R="minecraft:ravager",W="minecraft:witch";
const X="cursefall:pillager_xbowman",H="cursefall:pillager_hulkguard",L="cursefall:pillager_healer",C="cursefall:pillager_commando",K="cursefall:pillager_king";
const n=(id,count,gear="")=>({id,count,gear});
const UNSAFE_GROUND=["leaves","water","lava","cactus","magma","campfire","fire","powder_snow"];
const waves={
  6:[
    [n(V,10,"axe"),n(W,4)],
    [n(V,10,"axe"),n(P,10),n(X,2)],
    [n(E,2),n(R,2),n(P,5),n(V,5,"full"),n(X,2)],
    [n(E,4),n(R,2),n(V,5,"full"),n(X,4)],
    [n(E,4),n(R,2),n(V,5,"full"),n(X,4),n(H,1)]
  ],
  7:[
    [n(V,10,"full"),n(L,2),n(E,2),n(X,5)],
    [n(V,8,"full"),n(L,2),n(E,2),n(H,2),n(X,5)],
    [n(R,5),n(H,3),n(L,4),n(X,5)],
    [n(R,5),n(H,4),n(E,4),n(L,2),n(X,6)],
    [n(C,1),n(E,4),n(L,2),n(X,5),n(H,4),n(W,4),n(R,3)]
  ],
  8:[
    [n(H,4),n(X,6),n(E,4),n(V,6,"full")],
    [n(H,5),n(L,5),n(E,4),n(V,10,"full")],
    [n(H,6),n(X,6),n(E,4),n(L,4),n(R,4)],
    [n(H,6),n(X,6),n(E,4),n(L,4),n(R,4),n(C,1)],
    [n(H,6),n(X,6),n(E,4),n(L,4),n(R,4),n(C,1),n(K,1)]
  ]
};

function equip(entity,slot,id){safe(()=>entity.getComponent("minecraft:equippable")?.setEquipment(slot,new ItemStack(id,1)));}
function clearForRaider(block){return !!block&&!block.isLiquid&&!block.isSolid;}
function safeGround(block){return !!block&&block.isSolid&&!block.isLiquid&&!UNSAFE_GROUND.some(id=>block.typeId.includes(id));}
function raidSpawn(dimension,x,z,nearY){
  const bx=Math.floor(x),bz=Math.floor(z),top=Math.floor(nearY)+14,bottom=Math.floor(nearY)-12;
  for(let y=top;y>=bottom;y--){
    const ground=dimension.getBlock({x:bx,y:y-1,z:bz});
    const feet=dimension.getBlock({x:bx,y,z:bz});
    const head=dimension.getBlock({x:bx,y:y+1,z:bz});
    if(safeGround(ground)&&clearForRaider(feet)&&clearForRaider(head))return{x:bx+.5,y,z:bz+.5};
  }
  const surface=safe(()=>dimension.getTopmostBlock({x:bx,z:bz}));
  if(surface&&safeGround(surface)&&clearForRaider(surface.above())&&clearForRaider(surface.above(2)))return{x:bx+.5,y:surface.location.y+1,z:bz+.5};
  return{x:bx+.5,y:Math.floor(nearY)+1,z:bz+.5};
}
function arm(entity,gear){
  if(entity.typeId===V&&(gear==="axe"||gear==="full"))equip(entity,EquipmentSlot.Mainhand,"minecraft:netherite_axe");
  if(entity.typeId===V&&gear==="full"){
    equip(entity,EquipmentSlot.Head,"minecraft:netherite_helmet");equip(entity,EquipmentSlot.Chest,"minecraft:netherite_chestplate");
    equip(entity,EquipmentSlot.Legs,"minecraft:netherite_leggings");equip(entity,EquipmentSlot.Feet,"minecraft:netherite_boots");
  }
  if(entity.typeId===X){entity.nameTag="\u00a7l\u00a7cPillager X-bowman\u00a7r";}
  if(entity.typeId===H){entity.nameTag="\u00a7l\u00a78Pillager Hulkguard\u00a7r";entity.addEffect("resistance",20000000,{amplifier:1,showParticles:false});}
  if(entity.typeId===L){entity.nameTag="\u00a7aPillager Healer\u00a7r";}
  if(entity.typeId===C){entity.nameTag="\u00a7l\u00a74PILLAGER COMMANDO\u00a7r";}
  if(entity.typeId===K){entity.nameTag="\u00a7l\u00a76PILLAGER KING\u00a7r";}
}

function summon(raid,entry,index){
  for(let i=0;i<entry.count;i++)safe(()=>{
    const angle=(index*1.7+i*.83+raid.wave)*1.9,radius=20+(i%4)*2;
    const entity=raid.dimension.spawnEntity(entry.id,raidSpawn(raid.dimension,raid.center.x+Math.cos(angle)*radius,raid.center.z+Math.sin(angle)*radius,raid.center.y));
    entity.addTag(`cursefall:raid_${raid.id}`);entity.addTag("cursefall:ascended_raider");arm(entity,entry.gear);
  });
}
function spawnWave(raid){
  raid.wave++;raid.waiting=false;
  world.sendMessage(`§4[Ascended Raid]§r §eTier ${raid.tier}, Wave ${raid.wave}/5§r has begun!`);
  waves[raid.tier][raid.wave-1].forEach((entry,index)=>summon(raid,entry,index));
}
function start(player,tier){
  const id=nextId++,raid={id,tier,wave:0,waiting:true,dimension:player.dimension,center:{x:Math.floor(player.location.x),y:Math.floor(player.location.y),z:Math.floor(player.location.z)}};
  active.set(id,raid);safe(()=>player.removeEffect("bad_omen"));safe(()=>player.removeEffect("raid_omen"));
  world.sendMessage(`§4§l[ASCENDED RAID]§r §cTier ${tier} is attacking ${player.name}'s village!§r`);
  system.runTimeout(()=>spawnWave(raid),100);
}
function villageOmen(player){
  const omen=safe(()=>player.getEffect("raid_omen"))||safe(()=>player.getEffect("bad_omen"));if(!omen)return;
  const villagers=[...player.dimension.getEntities({type:"minecraft:villager_v2",location:player.location,maxDistance:48}),...player.dimension.getEntities({type:"minecraft:villager",location:player.location,maxDistance:48})];
  if(!villagers.length)return;
  const amplifier=Number(omen.amplifier||0),tier=amplifier>=4?8:amplifier>=2?7:6;
  if([...active.values()].some(r=>r.dimension.id===player.dimension.id&&Math.hypot(r.center.x-player.location.x,r.center.z-player.location.z)<160))return;
  start(player,tier);
}

function raidTick(){
  if(!world.getDynamicProperty(UNLOCKED))return;
  for(const player of world.getAllPlayers())villageOmen(player);
  for(const [id,raid] of active){
    const alive=raid.dimension.getEntities({tags:[`cursefall:raid_${id}`]}).length;
    if(alive||raid.waiting)continue;
    if(raid.wave>=5){world.sendMessage(`§6[Ascended Raid]§r §aTier ${raid.tier} defeated! The village has survived.§r`);active.delete(id);continue;}
    raid.waiting=true;world.sendMessage(`§4[Ascended Raid]§r §7Wave ${raid.wave} cleared. The next assault approaches...`);
    system.runTimeout(()=>{if(active.has(id))spawnWave(raid);},120);
  }
}

function archetypeTick(){
  const dim=world.getDimension("overworld");
  for(const healer of dim.getEntities({type:L}))safe(()=>{
    if(system.currentTick%80!==0)return;
    for(const ally of dim.getEntities({location:healer.location,maxDistance:12,tags:["cursefall:ascended_raider"]}))if(ally.id!==healer.id){ally.addEffect("regeneration",80,{amplifier:2});ally.addEffect("absorption",100,{amplifier:1});}
  });
  for(const commando of dim.getEntities({type:C}))safe(()=>{
    const health=commando.getComponent("minecraft:health");
    if(health.currentValue<=health.effectiveMax/2&&!commando.hasTag("cursefall:reinforcements")){
      commando.addTag("cursefall:reinforcements");world.sendMessage("§4Pillager Commando: §cALL UNITS, MOVE IN!§r");
      const tag=commando.getTags().find(t=>t.startsWith("cursefall:raid_"));
      for(let i=0;i<10;i++){const a=i*Math.PI/5;const p=dim.spawnEntity(P,raidSpawn(dim,commando.location.x+Math.cos(a)*8,commando.location.z+Math.sin(a)*8,commando.location.y));if(tag)p.addTag(tag);p.addTag("cursefall:ascended_raider");}
    }
    if(system.currentTick%100===0)for(const p of dim.getPlayers({location:commando.location,maxDistance:10}))
      p.applyDamage(12,{cause:EntityDamageCause.entityAttack,damagingEntity:commando});
  });
  for(const king of dim.getEntities({type:K}))safe(()=>{
    const last=Number(king.getDynamicProperty("cursefall:last_royal_summon")||0);if(system.currentTick-last<2400)return;
    king.setDynamicProperty("cursefall:last_royal_summon",system.currentTick);const pool=[P,V,X,H,L,E],tag=king.getTags().find(t=>t.startsWith("cursefall:raid_"));
    for(let i=0;i<4;i++){const a=i*Math.PI/2,type=pool[Math.floor(Math.random()*pool.length)],m=dim.spawnEntity(type,raidSpawn(dim,king.location.x+Math.cos(a)*7,king.location.z+Math.sin(a)*7,king.location.y));if(tag)m.addTag(tag);m.addTag("cursefall:ascended_raider");arm(m,type===V?"full":"");}
    world.sendMessage("§6The Pillager King calls four royal guards into battle!§r");
  });
}

export function installAscendedRaidSystem(){
  world.afterEvents.entityDie.subscribe(ev=>{
    if(ev.deadEntity.typeId!=="cursefall:mutant"||world.getDynamicProperty(UNLOCKED))return;
    world.setDynamicProperty(UNLOCKED,true);
    system.runTimeout(()=>world.sendMessage("§4[Cursefall]§r §cThe Mutant's defeat has empowered the illagers—Tier 6, 7, and 8 raids can now occur!§r"),4);
  });
  world.afterEvents.entityHurt.subscribe(ev=>{
    const attacker=ev.damageSource?.damagingEntity;if(attacker?.typeId!==X)return;
    if(adjustedShots.get(ev.hurtEntity.id)===system.currentTick)return;
    const extra=Math.max(0,50-ev.damage);if(extra>0){adjustedShots.set(ev.hurtEntity.id,system.currentTick+1);system.run(()=>safe(()=>ev.hurtEntity.applyDamage(extra,{cause:EntityDamageCause.projectile,damagingEntity:attacker})));}
  });
  system.runInterval(raidTick,20);system.runInterval(archetypeTick,20);
}

