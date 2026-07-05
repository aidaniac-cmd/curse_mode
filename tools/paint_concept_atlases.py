"""Pack unique high-detail face UVs and paint concept-specific entity atlases."""
import json, math
from pathlib import Path
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"resource_pack"/"textures"/"entity"
SCALE=3
DEFAULT_ATLAS=512
TARGETS=[
 ("resource_pack/models/entity/mutant.geo.json","geometry.cursefall.mutant","mutant"),
 ("resource_pack/models/entity/void_skeleton.geo.json","geometry.cursefall.void_skeleton","void_skeleton"),
 ("resource_pack/models/entity/possessed_armor.geo.json","geometry.cursefall.possessed_armor","possessed_armor"),
 ("resource_pack/models/entity/celestial_boss.geo.json","geometry.cursefall.astraeus","astraeus"),
 ("resource_pack/models/entity/celestial_boss.geo.json","geometry.cursefall.helion","helion"),
 ("resource_pack/models/entity/celestial_boss.geo.json","geometry.cursefall.lunaris","lunaris"),
]

PALETTES={
 "mutant":{
  "dark":((13,12,15),(48,46,52),(103,96,103)),"bone":((91,75,56),(196,175,135),(255,235,190)),
  "flesh":((57,19,26),(135,55,55),(204,94,79)),"green":((21,56,27),(65,132,57),(127,191,91)),
  "void":((12,6,22),(45,24,70),(148,70,211)),"gold":((74,41,9),(181,115,24),(255,183,52)),
  "glow":((91,4,12),(246,37,35),(255,185,82))},
 "void_skeleton":{"dark":((2,1,7),(15,8,29),(57,34,87)),"bone":((4,2,11),(22,13,42),(78,46,111)),"glow":((68,9,111),(173,27,255),(242,170,255))},
 "possessed_armor":{"metal":((5,14,17),(33,52,58),(112,126,127)),"silver":((58,67,68),(164,175,171),(230,231,218)),"glow":((3,54,59),(22,200,190),(157,255,244))},
 "astraeus":{"cosmic":((2,7,34),(8,27,83),(34,67,151)),"gold":((75,42,7),(221,148,30),(255,230,119)),"glow":((50,21,116),(156,72,255),(255,245,255))},
 "helion":{"plate":((74,62,49),(185,170,146),(255,249,222)),"gold":((104,48,4),(236,139,17),(255,239,111)),"flame":((126,22,2),(255,91,5),(255,244,115)),"cloth":((79,18,10),(166,43,14),(239,102,24))},
 "lunaris":{"silver":((42,43,70),(132,138,177),(239,244,255)),"cosmic":((14,15,53),(50,42,111),(111,83,193)),"cyan":((2,61,105),(15,191,241),(185,251,255)),"crystal":((36,22,104),(105,66,224),(186,144,255))},
}

def material(entity,bone,index):
 if entity=="mutant":
  if bone=="rightArm": return "void"
  if bone=="leftArm": return "green" if index else "flesh"
  if bone=="rightShoulder": return "bone"
  if bone=="leftShoulder": return "gold" if index==0 else "bone"
  if bone=="rightLeg": return "dark"
  if bone=="leftLeg": return "green"
  if bone=="head": return "bone" if 2<=index<=8 else "dark"
  if bone=="body" and index==1:return "glow"
  if bone=="body" and 2<=index<=9:return "bone"
  return "dark"
 if entity=="void_skeleton":
  return "glow" if (bone=="body" and index in (1,2)) else "bone"
 if entity=="possessed_armor":
  if bone=="head" and index in (2,3,4,5): return "silver"
  if bone=="body" and index in (4,5): return "glow"
  return "silver" if index%4==1 else "metal"
 if entity=="astraeus":
  if bone=="aegis": return "gold" if index>=3 else "cosmic"
  if bone=="head" and index>0: return "gold"
  if index in (1,4,5): return "gold"
  return "cosmic"
 if entity=="helion":
  if bone=="head" and index>=5:return "flame"
  if bone=="body" and index>=9:return "cloth"
  return "gold" if index in (1,2,4,5) else "plate"
 if entity=="lunaris":
  if bone=="crystals":return "crystal"
  if bone in ("rightArm","leftArm") and index>=2:return "cyan"
  if bone=="body" and index>=5:return "cosmic"
  return "silver" if bone in ("head","rightLeg","leftLeg") else "cosmic"

def paint(draw,box,palette,seed,entity,face,bone,index):
 x0,y0,x1,y1=box; dark,mid,light=palette
 draw.rectangle(box,fill=mid+(255,))
 for y in range(y0,y1+1):
  for x in range(x0,x1+1):
   n=(x*17+y*31+seed*13+x*y)%43
   if n<4: draw.point((x,y),fill=dark+(255,))
   elif n>39: draw.point((x,y),fill=light+(255,))
 draw.line((x0,y0,x1,y0),fill=light+(255,)); draw.line((x0,y1,x1,y1),fill=dark+(255,))
 # Engraving/material language unique to each concept.
 if x1-x0>5 and y1-y0>5:
  cx=(x0+x1)//2; cy=(y0+y1)//2
  if entity=="astraeus":
   draw.point((x0+2,y0+2),fill=(255,255,236,255)); draw.point((x1-2,y0+3),fill=(245,198,74,255))
   draw.line((x0+2,cy,cx,y0+2,x1-2,cy,cx,y1-2,x0+2,cy),fill=(222,152,42,255),width=1)
  elif entity=="possessed_armor":
   draw.line((x0+2,y0+2,cx,cy,x1-2,y0+2),fill=(179,190,186,255),width=1)
   for px,py in ((x0+2,y0+2),(x1-2,y0+2)): draw.point((px,py),fill=(231,232,219,255))
  elif entity=="void_skeleton":
   draw.line((x0+2,y0+2,cx,cy,x0+3,y1-2,x1-2,cy),fill=(165,31,247,255),width=1)
  elif entity=="mutant":
   draw.line((x0+2,y0+3,cx,cy,x1-2,y1-3),fill=light+(255,),width=1)
  elif entity=="helion":
   draw.line((x0+2,y1-2,cx,y0+2,x1-2,y1-2),fill=(255,210,62,255),width=1)
  elif entity=="lunaris":
   draw.arc((x0+2,y0+2,x1-2,y1-2),70,290,fill=(184,225,255,255),width=1)

def add_signature(draw,rect,entity,bone,index,face):
 if bone=="head":
  if index not in (0,1) or face not in ("north","south"): return
 elif index!=0 or face!="north": return
 x0,y0,x1,y1=rect; w=x1-x0+1; h=y1-y0+1
 if bone=="head":
  eye=(255,54,41,255) if entity=="mutant" else ((216,79,255,255) if entity=="void_skeleton" else ((71,255,235,255) if entity=="possessed_armor" else ((255,118,12,255) if entity=="helion" else (111,209,255,255))))
  ey=int(y0+h*.48); ew=max(2,w//7)
  draw.rectangle((x0+w//5,ey,x0+w//5+ew,ey+2),fill=eye); draw.rectangle((x1-w//5-ew,ey,x1-w//5,ey+2),fill=eye)
  draw.point((x0+w//5+1,ey),fill=(255,232,196,255)); draw.point((x1-w//5-1,ey),fill=(255,232,196,255))
  if entity=="mutant":
   for k in range(5):
    xx=x0+2+k*max(1,(w-5)//5); draw.line((xx,y0+h*2//3,xx,min(y1,y0+h*2//3+4)),fill=(224,207,167,255))
  elif entity=="possessed_armor": draw.line((x0+1,ey-2,x1-1,ey-2),fill=(223,225,216,255),width=1)
 if bone=="body":
  cx=(x0+x1)//2; cy=(y0+y1)//2
  if entity=="mutant":
   draw.ellipse((cx-3,cy-3,cx+3,cy+3),fill=(126,5,11,255),outline=(255,73,43,255)); draw.line((cx,y0+2,cx,y1-2),fill=(240,67,45,255),width=2)
  elif entity=="void_skeleton": draw.polygon([(cx,cy-4),(cx+4,cy),(cx,cy+4),(cx-4,cy)],fill=(171,28,255,255),outline=(239,164,255,255))
  elif entity=="possessed_armor": draw.polygon([(cx,cy-4),(cx+4,cy),(cx,cy+4),(cx-4,cy)],fill=(28,219,204,255),outline=(185,255,246,255))
  elif entity=="astraeus":
   draw.ellipse((cx-5,cy-5,cx+5,cy+5),fill=(75,27,151,255),outline=(245,187,58,255)); draw.ellipse((cx-2,cy-2,cx+2,cy+2),fill=(255,242,255,255))
  elif entity=="helion":
   draw.ellipse((cx-5,cy-5,cx+5,cy+5),fill=(255,91,4,255),outline=(255,225,91,255)); draw.ellipse((cx-2,cy-2,cx+2,cy+2),fill=(255,255,225,255))
  elif entity=="lunaris":
   draw.arc((cx-6,cy-6,cx+6,cy+6),55,305,fill=(225,242,255,255),width=3); draw.point((cx+1,cy),fill=(145,248,255,255))

for relative,identifier,entity in TARGETS:
 ATLAS=1024 if entity in ("astraeus","helion","lunaris") else DEFAULT_ATLAS
 path=ROOT/relative; data=json.loads(path.read_text(encoding="utf-8-sig"))
 geometry=next(g for g in data["minecraft:geometry"] if g["description"]["identifier"]==identifier)
 geometry["description"]["texture_width"]=ATLAS; geometry["description"]["texture_height"]=ATLAS
 image=Image.new("RGBA",(ATLAS,ATLAS),(0,0,0,0)); draw=ImageDraw.Draw(image)
 cursor_x=1; cursor_y=1; row_h=0; seed=0
 for bone in geometry["bones"]:
  for index,cube in enumerate(bone.get("cubes",[])):
   sx,sy,sz=[max(1,int(math.ceil(v*SCALE))) for v in cube["size"]]
   dims={"north":(sx,sy),"south":(sx,sy),"east":(sz,sy),"west":(sz,sy),"up":(sx,sz),"down":(sx,sz)}
   mappings={}
   for face,(fw,fh) in dims.items():
    if cursor_x+fw+1>=ATLAS:
     cursor_x=1; cursor_y+=row_h+2; row_h=0
    if cursor_y+fh+1>=ATLAS: raise RuntimeError(f"{entity} atlas overflow")
    rect=(cursor_x,cursor_y,cursor_x+fw-1,cursor_y+fh-1)
    key=material(entity,bone["name"],index); paint(draw,rect,PALETTES[entity][key],seed,entity,face,bone["name"],index)
    add_signature(draw,rect,entity,bone["name"],index,face)
    mappings[face]={"uv":[cursor_x,cursor_y],"uv_size":[fw,fh]}
    cursor_x+=fw+2; row_h=max(row_h,fh); seed+=1
   cube["uv"]=mappings
 path.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
 image.save(OUT/f"{entity}.png")
 print(f"Painted {entity}: {seed} unique face textures")
