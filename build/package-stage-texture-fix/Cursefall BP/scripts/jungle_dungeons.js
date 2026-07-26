import { world, system, ItemStack } from "@minecraft/server";

const UNLOCKED = "cursefall:jungle_dungeons_unlocked";
const SITES = "cursefall:jungle_dungeon_sites";
const busy = new Set();
const safe = fn => { try { return fn(); } catch (e) { console.warn(`[Cursefall dungeon] ${e}`); } };
const levelY = (surface, level) => surface - 7 - (level - 1) * 9;
const rand = (a,b) => a + Math.floor(Math.random() * (b-a+1));

const loot = [
  [["minecraft:iron_ingot",8,18],["minecraft:gold_ingot",4,10],["minecraft:emerald",2,7],["minecraft:arrow",16,40],["minecraft:golden_apple",1,2]],
  [["minecraft:diamond",2,6],["minecraft:gold_ingot",8,18],["minecraft:experience_bottle",6,14],["cursefall:armor_polish",1,2],["minecraft:enchanted_book",1,1]],
  [["minecraft:diamond",4,9],["minecraft:netherite_scrap",1,3],["minecraft:emerald",10,24],["cursefall:void_shard",2,5],["minecraft:totem_of_undying",1,1]],
  [["minecraft:netherite_ingot",1,2],["minecraft:diamond",8,16],["minecraft:enchanted_golden_apple",1,1],["cursefall:mutant_core",1,3],["cursefall:void_shard",5,10]],
  [["minecraft:netherite_ingot",2,4],["minecraft:diamond",16,28],["minecraft:enchanted_golden_apple",1,2],["cursefall:mutant_core",4,8],["cursefall:celestial_sigil",1,1]]
];
const enemies = [
  ["minecraft:zombie","minecraft:skeleton","minecraft:spider"],
  ["minecraft:husk","minecraft:stray","minecraft:cave_spider"],
  ["minecraft:pillager","minecraft:vindicator","minecraft:witch"],
  ["cursefall:possessed_armor","cursefall:void_skeleton","minecraft:evocation_illager","minecraft:ravager"]
];

function cmd(dim,text){ safe(()=>dim.runCommand(text)); }
function fill(dim,a,b,block){ cmd(dim,`fill ${a.x} ${a.y} ${a.z} ${b.x} ${b.y} ${b.z} ${block}`); }
function block(dim,x,y,z,type){ cmd(dim,`setblock ${x} ${y} ${z} ${type}`); }

function chest(dim,location,tier){
  block(dim,location.x,location.y,location.z,"minecraft:chest");
  safe(()=>{
    const inventory=dim.getBlock(location)?.getComponent("minecraft:inventory")?.container;
    if(!inventory)return;
    for(let i=0;i<5+tier*2;i++){
      const [id,min,max]=loot[tier-1][rand(0,loot[tier-1].length-1)];
      inventory.addItem(new ItemStack(id,rand(min,max)));
    }
  });
}

function buildLevel(dim,cx,y,cz,level){
  const r=16,wall=level<3?"minecraft:mossy_stone_bricks":"minecraft:deepslate_bricks";
  const trim=level<3?"minecraft:mossy_stone_brick_stairs":"minecraft:polished_deepslate_stairs";
  fill(dim,{x:cx-r,y:y-1,z:cz-r},{x:cx+r,y:y+6,z:cz+r},wall);
  fill(dim,{x:cx-r+1,y,z:cz-r+1},{x:cx+r-1,y:y+5,z:cz+r-1},"minecraft:air");
  fill(dim,{x:cx-r+2,y:y-1,z:cz-r+2},{x:cx+r-2,y:y-1,z:cz+r-2},level===5?"minecraft:polished_blackstone_bricks":"minecraft:cracked_stone_bricks");
  fill(dim,{x:cx-r+3,y:y,z:cz-r+3},{x:cx-r+4,y:y+4,z:cz-r+4},level===5?"minecraft:gilded_blackstone":"minecraft:chiseled_stone_bricks");
  fill(dim,{x:cx+r-4,y:y,z:cz-r+3},{x:cx+r-3,y:y+4,z:cz-r+4},level===5?"minecraft:gilded_blackstone":"minecraft:chiseled_stone_bricks");
  fill(dim,{x:cx-r+3,y:y,z:cz+r-4},{x:cx-r+4,y:y+4,z:cz+r-3},level===5?"minecraft:gilded_blackstone":"minecraft:chiseled_stone_bricks");
  fill(dim,{x:cx+r-4,y:y,z:cz+r-4},{x:cx+r-3,y:y+4,z:cz+r-3},level===5?"minecraft:gilded_blackstone":"minecraft:chiseled_stone_bricks");
  for(let i=-10;i<=10;i+=5){block(dim,cx+i,y,cz-r+2,trim);block(dim,cx+i,y,cz+r-2,trim);block(dim,cx-r+2,y,cz+i,trim);block(dim,cx+r-2,y,cz+i,trim);}
  if(level<5){
    fill(dim,{x:cx-1,y,z:cz-r+1},{x:cx+1,y:y+3,z:cz-4},wall);
    fill(dim,{x:cx-1,y,z:cz+4},{x:cx+1,y:y+3,z:cz+r-1},wall);
    fill(dim,{x:cx-r+1,y,z:cz-1},{x:cx-4,y:y+3,z:cz+1},wall);
    fill(dim,{x:cx+4,y,z:cz-1},{x:cx+r-1,y:y+3,z:cz+1},wall);
  }
  for(const [dx,dz] of [[-12,-12],[12,-12],[-12,12],[12,12]]){
    block(dim,cx+dx,y,cz+dz,"minecraft:soul_lantern");
    block(dim,cx+dx,y-1,cz+dz,level===5?"minecraft:ochre_froglight":"minecraft:sea_lantern");
    if(level<5)chest(dim,{x:cx+dx,y,z:cz+dz+(dz<0?2:-2)},level);
  }
  fill(dim,{x:cx-1,y:y-1,z:cz-1},{x:cx+1,y:y+7,z:cz+1},"minecraft:air");
  for(let yy=y;yy<=y+7;yy++)block(dim,cx-1,yy,cz,"minecraft:ladder");
}

function populate(dim,cx,y,cz,level){
  if(level===5){
    const boss=safe(()=>dim.spawnEntity("cursefall:boon_master",{x:cx+.5,y,z:cz+.5}));
    if(boss){boss.nameTag="§l§5BOON MASTER§r";boss.addTag("cursefall:dungeon_guardian");}
    chest(dim,{x:cx,y,z:cz+11},5); return;
  }
  const count=[6,10,16,24][level-1],pool=enemies[level-1];
  for(let i=0;i<count;i++)safe(()=>{
    const angle=i/count*Math.PI*2,radius=6+(i%3)*3;
    const mob=dim.spawnEntity(pool[i%pool.length],{x:cx+Math.cos(angle)*radius,y,z:cz+Math.sin(angle)*radius});
    mob.addTag(`cursefall:dungeon_layer_${level}`);mob.addTag("cursefall:dungeon_guardian");
    mob.addEffect("strength",20000000,{amplifier:Math.max(0,level-2),showParticles:false});
    mob.addEffect("resistance",20000000,{amplifier:Math.max(0,level-2),showParticles:false});
    if(level>=3)mob.addEffect("speed",20000000,{amplifier:level-3,showParticles:false});
  });
}

function generate(player){
  const dim=player.dimension,cx=Math.floor(player.location.x/64)*64+32,cz=Math.floor(player.location.z/64)*64+32,key=`${cx},${cz}`;
  if(busy.has(key))return;
  let sites=[];safe(()=>sites=JSON.parse(String(world.getDynamicProperty(SITES)||"[]")));
  if(sites.some(s=>Math.hypot(s.x-cx,s.z-cz)<640))return;
  busy.add(key);sites.push({x:cx,z:cz});world.setDynamicProperty(SITES,JSON.stringify(sites.slice(-32)));
  const surface=Math.max(54,Math.min(112,Math.floor(player.location.y)));
  world.sendMessage(`§2[Cursefall]§r §aThe jungle trembles... an Ancient Boon Dungeon has formed near §e${cx}, ${cz}§a.`);
  fill(dim,{x:cx-5,y:surface-1,z:cz-5},{x:cx+5,y:surface+5,z:cz+5},"minecraft:mossy_cobblestone");
  fill(dim,{x:cx-3,y:surface,z:cz-3},{x:cx+3,y:surface+4,z:cz+3},"minecraft:air");
  fill(dim,{x:cx-7,y:surface-1,z:cz-7},{x:cx+7,y:surface-1,z:cz+7},"minecraft:moss_block");
  for(const [dx,dz] of [[-6,-6],[6,-6],[-6,6],[6,6]]){block(dim,cx+dx,surface,cz+dz,"minecraft:chiseled_stone_bricks");block(dim,cx+dx,surface+1,cz+dz,"minecraft:jungle_leaves");}
  for(let i=-2;i<=2;i++)block(dim,cx+i,surface,cz-5,"minecraft:mossy_stone_brick_stairs");
  block(dim,cx,surface+5,cz,"minecraft:ochre_froglight");
  fill(dim,{x:cx-1,y:levelY(surface,5),z:cz-1},{x:cx+1,y:surface,z:cz+1},"minecraft:air");
  for(let y=levelY(surface,5);y<=surface+3;y++)block(dim,cx-1,y,cz,"minecraft:ladder");
  for(let level=1;level<=5;level++)buildLevel(dim,cx,levelY(surface,level),cz,level);
  system.runTimeout(()=>{for(let level=1;level<=5;level++)populate(dim,cx,levelY(surface,level),cz,level);busy.delete(key);},40);
}

function inJungle(player){
  const biome=safe(()=>player.dimension.getBiome(player.location));
  return !!biome&&["minecraft:jungle","minecraft:bamboo_jungle","minecraft:sparse_jungle"].includes(biome.id);
}

function dungeonAnchor(ev){
  const killer=ev.damageSource?.damagingEntity;
  if(killer?.typeId==="minecraft:player"&&killer.dimension.id==="minecraft:overworld")return killer;
  return world.getAllPlayers().find(player=>player.dimension.id==="minecraft:overworld");
}

export function installJungleDungeonSystem(){
  world.afterEvents.entityDie.subscribe(ev=>{
    if(ev.deadEntity.typeId!=="cursefall:mutant"||world.getDynamicProperty(UNLOCKED))return;
    world.setDynamicProperty(UNLOCKED,true);
    system.runTimeout(()=>world.sendMessage("§2[Cursefall]§r §aAncient Boon Dungeons can now spawn in jungle biomes!§r"),2);
    system.runTimeout(()=>{const player=dungeonAnchor(ev);if(player)generate(player);},40);
  });
  system.runInterval(()=>{
    if(!world.getDynamicProperty(UNLOCKED))return;
    for(const player of world.getAllPlayers())if(player.dimension.id==="minecraft:overworld"&&inJungle(player)&&Math.random()<0.08)generate(player);
  },200);
}
