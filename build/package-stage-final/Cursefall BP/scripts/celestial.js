import { world, system, EntityDamageCause, EquipmentSlot, ItemStack } from "@minecraft/server";

const safe=fn=>{try{return fn();}catch(error){if(!["InvalidEntityError","LocationInUnloadedChunkError"].includes(error?.name))console.warn(`[Cursefall Celestial] ${error}`);}};
const valid=e=>safe(()=>e?.isValid)??false;
const now=()=>system.currentTick;
const cooldown=new Map(), pattern=new Map(), planets=new Map();
const ready=(e,key,ticks)=>{const k=`${e.id}:${key}`,until=cooldown.get(k)||0;if(until>now())return false;cooldown.set(k,now()+ticks);return true;};
const distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y,a.z-b.z);
const direction=(a,b)=>{const dx=b.x-a.x,dy=b.y-a.y,dz=b.z-a.z,m=Math.max(.001,Math.hypot(dx,dy,dz));return{x:dx/m,y:dy/m,z:dz/m};};
const targetFor=(e,r=64)=>safe(()=>e.dimension.getPlayers({location:e.location,maxDistance:r,closest:1})[0]);

function animation(entity,name){safe(()=>entity.playAnimation(name,{blendOutTime:.15}));}
function sound(entity,name,volume=1,pitch=1){safe(()=>entity.dimension.playSound(name,entity.location,{volume,pitch}));}
function particle(dimension,name,location){safe(()=>dimension.spawnParticle(name,location));}
function hurtPlayers(owner,center,radius,damage,launch=.35){
  for(const player of owner.dimension.getPlayers({location:center,maxDistance:radius})) safe(()=>{
    player.applyDamage(damage,{cause:EntityDamageCause.entityAttack,damagingEntity:owner});
    const d=direction(center,player.location); player.applyKnockback({x:d.x*1.5,z:d.z*1.5},launch);
  });
}
function shoot(owner,target,type="cursefall:celestial_laser",speed=1.8,uncertainty=0){safe(()=>{
  const start={x:owner.location.x,y:owner.location.y+2.0,z:owner.location.z}, aim={x:target.location.x,y:target.location.y+1,z:target.location.z};
  const projectile=owner.dimension.spawnEntity(type,start),component=projectile.getComponent("minecraft:projectile"),d=direction(start,aim);
  component.owner=owner; component.shoot({x:d.x*speed,y:d.y*speed,z:d.z*speed},{uncertainty});
  if(type==="cursefall:celestial_laser") sound(owner,"cursefall.celestial_laser",.8,.9+Math.random()*.2);
});}

function astraeusSlam(boss){
  animation(boss,"animation.cursefall.astraeus.slam"); sound(boss,"cursefall.astraeus_charge",1.2,.7);
  for(let delay=0;delay<=30;delay+=5) system.runTimeout(()=>{if(valid(boss))particle(boss.dimension,"minecraft:knockback_roar_particle",boss.location);},delay);
  system.runTimeout(()=>{if(!valid(boss)||boss.hasTag("cursefall:celestial_shielded"))return;sound(boss,"cursefall.celestial_impact",1.4,.65);hurtPlayers(boss,boss.location,7,16,.8);safe(()=>boss.runCommand("camerashake add @a[r=12] 0.75 1.1 positional"));},30);
}
function astraeusPlanet(boss,target){
  const impact={x:target.location.x,y:target.location.y,z:target.location.z}; sound(boss,"cursefall.astraeus_charge",1,.55);
  for(let delay=0;delay<=55;delay+=5) system.runTimeout(()=>{if(valid(boss)){particle(boss.dimension,"minecraft:mob_portal",impact);particle(boss.dimension,"minecraft:critical_hit_emitter",{x:impact.x,y:impact.y+.2,z:impact.z});}},delay);
  system.runTimeout(()=>safe(()=>{if(!valid(boss)||boss.hasTag("cursefall:celestial_shielded"))return;const planet=boss.dimension.spawnEntity("cursefall:celestial_planet",{x:impact.x,y:impact.y+22,z:impact.z});planets.set(planet.id,{entity:planet,owner:boss,impact,ticks:0});sound(boss,"cursefall.planet_fall",1.3,.7);}),15);
}
function astraeusLasers(boss,target){
  animation(boss,"animation.cursefall.astraeus.cast");
  for(let i=0;i<10;i++)system.runTimeout(()=>{if(valid(boss)&&valid(target)&&!boss.hasTag("cursefall:celestial_shielded")){shoot(boss,target,"cursefall:celestial_laser",1.65,.025);particle(boss.dimension,"minecraft:mob_portal",{x:boss.location.x,y:boss.location.y+2,z:boss.location.z});}},i*4);
}
function beginConvergence(boss){safe(()=>{
  boss.addTag("cursefall:convergence_started");boss.addTag("cursefall:celestial_shielded");boss.triggerEvent("cursefall:shield_on");
  const helion=boss.dimension.spawnEntity("cursefall:helion",{x:boss.location.x+5,y:boss.location.y,z:boss.location.z});
  const lunaris=boss.dimension.spawnEntity("cursefall:lunaris",{x:boss.location.x-5,y:boss.location.y+3,z:boss.location.z});
  helion.setDynamicProperty("cursefall:astraeus_parent",boss.id);lunaris.setDynamicProperty("cursefall:astraeus_parent",boss.id);
  safe(()=>helion.getComponent("minecraft:equippable")?.setEquipment(EquipmentSlot.Mainhand,new ItemStack("minecraft:netherite_sword",1)));
  sound(boss,"cursefall.astraeus_convergence",1.5,.75);world.sendMessage("§9[Astraeus]§r §bThe Solar and Lunar Thrones answer the Convergence! Astraeus is shielded until Helion and Lunaris fall.§r");
});}
function astraeusTick(boss,target){
  const health=safe(()=>boss.getComponent("minecraft:health"));if(!health)return;
  if(health.currentValue<=health.effectiveMax/2&&!boss.hasTag("cursefall:convergence_started"))return beginConvergence(boss);
  if(boss.hasTag("cursefall:celestial_shielded")){
    particle(boss.dimension,"minecraft:mob_portal",{x:boss.location.x,y:boss.location.y+2,z:boss.location.z});
    const alive=[...boss.dimension.getEntities({type:"cursefall:helion"}),...boss.dimension.getEntities({type:"cursefall:lunaris"})].some(e=>String(e.getDynamicProperty("cursefall:astraeus_parent")||"")===boss.id);
    if(!alive){safe(()=>boss.triggerEvent("cursefall:shield_off"));boss.removeTag("cursefall:celestial_shielded");sound(boss,"cursefall.shield_break",1.4,.8);world.sendMessage("§9[Astraeus]§r §cThe twin thrones are broken. Astraeus's shield collapses!§r");cooldown.set(`${boss.id}:attack`,now()+40);}
    return;
  }
  if(!target||!ready(boss,"attack",105))return;
  const next=((pattern.get(boss.id)||0)+1)%3;pattern.set(boss.id,next);
  if(next===0)astraeusSlam(boss);else if(next===1)astraeusPlanet(boss,target);else astraeusLasers(boss,target);
}
function helionTick(boss,target){
  if(!target||!ready(boss,"attack",70))return;const next=((pattern.get(boss.id)||0)+1)%3;pattern.set(boss.id,next);
  if(next===0){animation(boss,"animation.cursefall.helion.cast");for(let i=0;i<6;i++)system.runTimeout(()=>{if(valid(boss)&&valid(target))shoot(boss,target,"cursefall:helion_fireball",1.15,.09);},i*5);}
  else if(next===1){animation(boss,"animation.cursefall.helion.dash");sound(boss,"cursefall.helion_dash",1.1,1);system.runTimeout(()=>safe(()=>{if(!valid(boss)||!valid(target))return;const d=direction(boss.location,target.location);boss.applyImpulse({x:d.x*2.2,y:.22,z:d.z*2.2});}),12);system.runTimeout(()=>{if(valid(boss))hurtPlayers(boss,boss.location,4,14,.55);},20);}
  else if(distance(boss.location,target.location)<5){animation(boss,"animation.cursefall.helion.slash");system.runTimeout(()=>{if(valid(boss))hurtPlayers(boss,boss.location,3.5,12,.35);},10);}else shoot(boss,target,"cursefall:helion_fireball",1.2,.04);
}
function holdLunarisAltitude(boss){safe(()=>{
  const {x,y,z}=boss.location;let ground;
  for(let by=Math.floor(y);by>=Math.floor(y)-64;by--){const block=boss.dimension.getBlock({x:Math.floor(x),y:by,z:Math.floor(z)});if(block&&!block.isAir&&!block.isLiquid){ground=by+1;break;}}
  if(ground===undefined)return;
  const desired=ground+8,delta=desired-y;
  if(Math.abs(delta)>.08)boss.teleport({x,y:y+Math.max(-.65,Math.min(.65,delta)),z},{keepVelocity:false});
});}
function lunarisTick(boss,target){
  holdLunarisAltitude(boss);if(!target)return;const health=safe(()=>boss.getComponent("minecraft:health"));if(!health)return;
  const ratio=Math.max(0,health.currentValue/health.effectiveMax),interval=Math.round(10+ratio*32);
  if(!ready(boss,"laser",interval))return;animation(boss,"animation.cursefall.lunaris.cast");shoot(boss,target,"cursefall:celestial_laser",2.15,.012);
  if(ratio<.35)system.runTimeout(()=>{if(valid(boss)&&valid(target))shoot(boss,target,"cursefall:celestial_laser",2.1,.025);},5);
}
function planetTick(){
  for(const [id,state] of planets){const {entity,owner,impact}=state;if(!valid(entity)||!valid(owner)){planets.delete(id);continue;}state.ticks+=5;
    if(state.ticks>=50||entity.location.y<=impact.y+2){sound(entity,"cursefall.celestial_impact",1.6,.5);particle(entity.dimension,"minecraft:huge_explosion_emitter",impact);hurtPlayers(owner,impact,8,22,1);safe(()=>entity.dimension.createExplosion(impact,3,{breaksBlocks:false,causesFire:false,source:owner}));safe(()=>entity.remove());planets.delete(id);continue;}
    safe(()=>entity.teleport({x:impact.x,y:entity.location.y-2.2,z:impact.z}));particle(entity.dimension,"minecraft:mob_portal",entity.location);
  }
}

export function installCelestialSystem(){
  world.afterEvents.entitySpawn.subscribe(event=>{const e=event.entity;if(e.typeId==="cursefall:astraeus")world.sendMessage("§9[Celestial Event]§r §dThe heavens fracture. Astraeus, Sovereign of Stars, descends.§r");});
  system.runInterval(()=>{
    for(const dimensionName of ["overworld","nether","the_end"]){const dimension=world.getDimension(dimensionName);
      for(const boss of dimension.getEntities({type:"cursefall:astraeus"}))astraeusTick(boss,targetFor(boss));
      for(const boss of dimension.getEntities({type:"cursefall:helion"}))helionTick(boss,targetFor(boss));
      for(const boss of dimension.getEntities({type:"cursefall:lunaris"}))lunarisTick(boss,targetFor(boss));
    }planetTick();
  },5);
}
