import { world, system, EquipmentSlot, EntityDamageCause } from "@minecraft/server";

const safe=fn=>{try{return fn();}catch(error){if(!["InvalidEntityError","LocationInUnloadedChunkError"].includes(error?.name))console.warn(`[Cursefall Weapons] ${error}`);}};
const cooldown=new Map(), firing=new Set(), fallStart=new Map(), forwardState=new Map(), ancientBowGuard=new Set();
const held=(player,slot=EquipmentSlot.Mainhand)=>player.getComponent("minecraft:equippable")?.getEquipment(slot)?.typeId||"";
const ready=(player,key,ticks)=>{const id=`${player.id}:${key}`,until=cooldown.get(id)||0;if(until>system.currentTick){player.sendMessage(`§8${((until-system.currentTick)/20).toFixed(1)}s cooldown`);return false;}cooldown.set(id,system.currentTick+ticks);return true;};
const silentReady=(player,key,ticks)=>{const id=`${player.id}:${key}`,until=cooldown.get(id)||0;if(until>system.currentTick)return false;cooldown.set(id,system.currentTick+ticks);return true;};
const direction=player=>{const d=player.getViewDirection(),m=Math.max(.001,Math.hypot(d.x,d.y,d.z));return{x:d.x/m,y:d.y/m,z:d.z/m};};
const cannonCooldown=()=>{let active=[];safe(()=>active=JSON.parse(String(world.getDynamicProperty("cursefall:active_boons")||"[]")));return active.includes(10)?15:30;};

function shoot(player,type,speed=2,uncertainty=0){safe(()=>{
  const d=direction(player),start={x:player.location.x+d.x*.8,y:player.location.y+1.55+d.y*.4,z:player.location.z+d.z*.8};
  const projectile=player.dimension.spawnEntity(type,start),component=projectile.getComponent("minecraft:projectile");component.owner=player;component.shoot({x:d.x*speed,y:d.y*speed,z:d.z*speed},{uncertainty});
});}
function witherBurst(player){if(!ready(player,"wither_cannon",cannonCooldown()))return;player.playSound("mob.wither.shoot",{volume:1,pitch:.8});for(let i=0;i<4;i++)system.runTimeout(()=>{if(held(player)==="cursefall:wither_cannon")shoot(player,"cursefall:wither_cannon_skull",1.8,.025);},i*3);}
function dragonCluster(player){if(!ready(player,"dragon_cannon",cannonCooldown()))return;player.playSound("mob.enderdragon.shoot",{volume:1,pitch:.8});for(let i=0;i<9;i++)system.runTimeout(()=>{if(held(player)==="cursefall:dragon_cannon")shoot(player,"cursefall:dragon_cannon_orb",1.65,.035+i*.008);},i);}
function helionLunge(player){if(!ready(player,"helion_lunge",100))return;const d=direction(player);player.playSound("cursefall.helion_dash",{volume:1,pitch:1.1});player.applyImpulse({x:d.x*2.35,y:Math.max(.12,d.y*.35),z:d.z*2.35});const hit=new Set();
  for(let step=1;step<=10;step++){const point={x:player.location.x+d.x*step,y:player.location.y+1+d.y*step,z:player.location.z+d.z*step};for(const entity of player.dimension.getEntities({location:point,maxDistance:1.4})){if(entity.id===player.id||hit.has(entity.id)||entity.typeId==="minecraft:item"||entity.typeId.includes("projectile"))continue;hit.add(entity.id);safe(()=>{entity.applyDamage(45,{cause:EntityDamageCause.entityAttack,damagingEntity:player});entity.applyKnockback({x:d.x*3,z:d.z*3},.35);});}}
}
function useWeapon(player,id){if(player?.typeId!=="minecraft:player")return;if(id==="cursefall:wither_cannon")witherBurst(player);else if(id==="cursefall:dragon_cannon")dragonCluster(player);else if(id==="cursefall:helions_blade")helionLunge(player);else if(id==="cursefall:space_gun"&&silentReady(player,"space_gun",4)){shoot(player,"cursefall:space_gun_laser",2.4,.005);player.playSound("cursefall.celestial_laser",{volume:.55,pitch:1.35});}}

export function installWeaponSystem(){
  world.afterEvents.itemUse.subscribe(event=>useWeapon(event.source,event.itemStack?.typeId));
  safe(()=>world.afterEvents.itemStartUse?.subscribe(event=>{if(event.source?.typeId==="minecraft:player"&&event.itemStack?.typeId==="cursefall:space_gun")firing.add(event.source.id);}));
  safe(()=>world.afterEvents.itemStopUse?.subscribe(event=>{if(event.source?.typeId==="minecraft:player")firing.delete(event.source.id);}));
  world.afterEvents.entityHurt.subscribe(event=>{const attacker=event.damageSource?.damagingEntity;if(attacker?.typeId!=="minecraft:player"||held(attacker)!=="cursefall:mutant_mace")return;const fall=Math.max(0,(fallStart.get(attacker.id)||attacker.location.y)-attacker.location.y);if(fall<1.5)return;const bonus=Math.floor((fall-1.5)*5),center=event.hurtEntity.location;if(bonus>0)system.run(()=>safe(()=>event.hurtEntity.applyDamage(bonus,{cause:EntityDamageCause.entityAttack,damagingEntity:attacker})));safe(()=>{attacker.addEffect("slow_falling",5,{amplifier:0,showParticles:false});event.hurtEntity.dimension.playSound("random.anvil_land",center,{volume:1,pitch:.7});for(const entity of event.hurtEntity.dimension.getEntities({location:center,maxDistance:3.5})){if(entity.id===attacker.id)continue;const dx=entity.location.x-center.x,dz=entity.location.z-center.z,m=Math.max(.01,Math.hypot(dx,dz));entity.applyKnockback({x:dx/m*1.5,z:dz/m*1.5},.45);}});fallStart.delete(attacker.id);});
  world.afterEvents.entityHurt.subscribe(event=>{const attacker=event.damageSource?.damagingEntity,victim=event.hurtEntity,projectile=event.damageSource?.damagingProjectile;if(attacker?.typeId!=="minecraft:player"||!projectile||held(attacker)!=="cursefall:ancient_bow"||ancientBowGuard.has(victim.id))return;ancientBowGuard.add(victim.id);system.run(()=>{safe(()=>victim.applyDamage(event.damage,{cause:EntityDamageCause.magic,damagingEntity:attacker}));ancientBowGuard.delete(victim.id);});});
  safe(()=>world.afterEvents.projectileHitEntity?.subscribe(event=>{if(event.projectile?.typeId==="cursefall:wither_cannon_skull")event.getEntityHit()?.entity?.addEffect("wither",100,{amplifier:1});}));
  system.runInterval(()=>{for(const player of world.getAllPlayers())safe(()=>{
    const velocity=player.getVelocity();if(velocity.y<-.08&&!fallStart.has(player.id))fallStart.set(player.id,player.location.y);else if(Math.abs(velocity.y)<.02)fallStart.delete(player.id);
    if(firing.has(player.id)&&held(player)==="cursefall:space_gun"&&silentReady(player,"space_gun",4)){shoot(player,"cursefall:space_gun_laser",2.4,.005);player.playSound("cursefall.celestial_laser",{volume:.55,pitch:1.35});}
    const shield=held(player,EquipmentSlot.Offhand)==="cursefall:shield_of_the_cosmos"||held(player)==="cursefall:shield_of_the_cosmos";
    const movement=safe(()=>player.inputInfo?.getMovementVector());const forward=shield&&movement&&movement.y>.72;const state=forwardState.get(player.id)||{down:false,last:-100};
    if(forward&&!state.down){if(system.currentTick-state.last<=8&&ready(player,"cosmos_dash",30)){const d=direction(player);player.applyImpulse({x:d.x*1.85,y:.12,z:d.z*1.85});player.playSound("mob.shulker.shoot",{volume:.75,pitch:1.4});state.last=-100;}else state.last=system.currentTick;}state.down=!!forward;forwardState.set(player.id,state);
  });},1);
}
