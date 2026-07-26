"""Pack unique high-detail face UVs and paint concept-specific entity atlases."""
import json, math, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
from minecraft_asset_studio import turntable_preview

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"resource_pack"/"textures"/"entity"
BUILD=ROOT/"build"
SCALE=3
DEFAULT_ATLAS=512
TARGETS=[
 ("resource_pack/models/entity/mutant.geo.json","geometry.cursefall.mutant","mutant"),
 ("resource_pack/models/entity/void_skeleton.geo.json","geometry.cursefall.void_skeleton","void_skeleton"),
 ("resource_pack/models/entity/possessed_armor.geo.json","geometry.cursefall.possessed_armor","possessed_armor"),
 ("resource_pack/models/entity/celestial_boss.geo.json","geometry.cursefall.astraeus","astraeus"),
 ("resource_pack/models/entity/celestial_boss.geo.json","geometry.cursefall.helion","helion"),
 ("resource_pack/models/entity/celestial_boss.geo.json","geometry.cursefall.lunaris","lunaris"),
 ("resource_pack/models/entity/boon_master.geo.json","geometry.cursefall.boon_master","boon_master"),
]
ONLY=None
if "--only" in sys.argv:
 index=sys.argv.index("--only")
 if index+1>=len(sys.argv):raise SystemExit("--only requires an entity name")
 ONLY=sys.argv[index+1]
 TARGETS=[target for target in TARGETS if target[2]==ONLY]
 if not TARGETS:raise SystemExit(f"Unknown concept atlas target: {ONLY}")

PALETTES={
 "mutant":{
  "dark":((10,9,12),(42,39,46),(118,110,116)),"bone":((76,61,43),(202,181,138),(255,238,191)),
  "flesh":((63,16,23),(151,49,45),(226,104,82)),"green":((17,55,25),(73,145,58),(148,208,100)),
  "void":((8,4,19),(48,22,82),(173,86,238)),"gold":((79,45,7),(206,130,23),(255,201,66)),
  "glow":((105,4,10),(255,45,31),(255,204,83))},
 "void_skeleton":{"dark":((1,1,7),(12,7,31),(66,38,102)),"bone":((3,2,12),(27,15,50),(94,55,130)),"glow":((75,8,132),(190,34,255),(252,185,255))},
 "possessed_armor":{"metal":((6,13,17),(32,55,61),(120,139,140)),"silver":((61,70,72),(176,187,183),(244,244,226)),"glow":((1,62,68),(19,225,207),(181,255,246))},
 "astraeus":{"cosmic":((2,6,34),(9,29,94),(42,83,176)),"gold":((85,45,6),(235,156,27),(255,235,119)),"glow":((56,22,130),(171,80,255),(255,248,255))},
 "helion":{"plate":((79,64,47),(196,176,145),(255,251,220)),"gold":((116,52,3),(250,151,17),(255,241,106)),"flame":((143,22,1),(255,96,0),(255,249,105)),"cloth":((87,17,8),(187,46,12),(255,115,26))},
 "lunaris":{"silver":((43,44,73),(144,150,190),(249,252,255)),"cosmic":((13,14,57),(55,43,122),(128,91,215)),"cyan":((1,68,115),(12,205,250),(194,253,255)),"crystal":((39,23,118),(114,69,239),(202,154,255))},
 "boon_master":{
  "jade":((5,54,35),(26,177,93),(156,255,177)),
  "gold":((67,38,8),(190,121,29),(255,220,92)),
  "copper":((61,27,17),(157,70,38),(240,142,72)),
  "stone":((24,28,29),(67,73,72),(145,151,140)),
  "plum":((31,17,34),(76,38,73),(139,73,125)),
  "leather":((47,29,20),(103,66,39),(181,125,70)),
  "heart":((1,72,45),(17,229,126),(202,255,209))
 },
}

MUTANT_REFERENCE=Image.open(ROOT/"tools"/"concept_art"/"mutant_uv_refinement.png").convert("RGB")
MUTANT_REGIONS={
 "head":(12,10,397,252),
 "chest":(404,10,878,276),
 "void":(10,286,313,582),
 "flesh":(322,286,635,582),
 "dark":(644,286,933,582),
 "green":(943,286,1246,582),
 "bone":(10,596,430,882),
 "gold":(438,596,843,803),
 "dark_leg":(765,894,1189,1028),
 "green_leg":(403,894,753,1028),
}

def mutant_reference_region(bone,index,face):
 if bone=="head": return "head" if index==0 and face=="north" else ("bone" if 2<=index<=8 else "dark")
 if bone=="body": return "chest" if index==0 and face=="north" else ("flesh" if index in (2,3,4,5,6,7,8,9) else "dark")
 if bone=="rightShoulder": return "bone"
 if bone=="leftShoulder": return "gold"
 if bone=="rightArm": return "void"
 if bone=="leftArm": return "flesh" if index<2 else "green"
 if bone=="rightLeg": return "dark_leg"
 if bone=="leftLeg": return "green_leg"
 return "dark"

def paint_mutant_reference(image,rect,bone,index,face):
 region=MUTANT_REGIONS[mutant_reference_region(bone,index,face)]
 patch=MUTANT_REFERENCE.crop(region)
 if face in ("south","west","down"): patch=ImageOps.mirror(patch)
 patch=patch.resize((rect[2]-rect[0]+1,rect[3]-rect[1]+1),Image.Resampling.NEAREST)
 image.paste(patch,(rect[0],rect[1]))

def extrude_edge_pixels(image,rect):
 """Duplicate every UV edge into its one-pixel gutter to prevent seam bleed."""
 x0,y0,x1,y1=rect
 if x0>0:
  image.paste(image.crop((x0,y0,x0+1,y1+1)),(x0-1,y0))
 if x1+1<image.width:
  image.paste(image.crop((x1,y0,x1+1,y1+1)),(x1+1,y0))
 if y0>0:
  image.paste(image.crop((x0,y0,x1+1,y0+1)),(x0,y0-1))
 if y1+1<image.height:
  image.paste(image.crop((x0,y1,x1+1,y1+1)),(x0,y1+1))
 for x,y,sx,sy in ((x0-1,y0-1,x0,y0),(x1+1,y0-1,x1,y0),(x0-1,y1+1,x0,y1),(x1+1,y1+1,x1,y1)):
  if 0<=x<image.width and 0<=y<image.height:image.putpixel((x,y),image.getpixel((sx,sy)))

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
 if entity=="boon_master":
  if bone=="hat": return "plum" if index in (1,3) else "gold"
  if bone=="head": return "heart" if index in (2,3) else ("copper" if index>=4 else "stone")
  if bone=="body": return "heart" if index in (3,4) else ("leather" if index==2 else "stone")
  if bone=="coat": return "plum" if index<3 else "gold"
  if bone=="boiler": return "copper" if index else "gold"
  if bone in ("rightShoulder","leftShoulder"): return "gold" if index else "stone"
  if bone in ("rightArm","leftArm","rightLeg","leftLeg"):
   return "jade" if index in (2,3) else ("copper" if index==1 else "stone")
  return "stone"

def paint(draw,box,palette,seed,entity,face,bone,index):
 x0,y0,x1,y1=box; dark,mid,light=palette
 draw.rectangle(box,fill=mid+(255,))
 for y in range(y0,y1+1):
  for x in range(x0,x1+1):
   n=(x*17+y*31+seed*13+x*y)%43
   if n<3: draw.point((x,y),fill=dark+(255,))
   elif n>39: draw.point((x,y),fill=light+(255,))
   elif (x+y+seed)%11==0 and entity in ("astraeus","void_skeleton","lunaris"): draw.point((x,y),fill=light+(255,))
 draw.line((x0,y0,x1,y0),fill=light+(255,))
 draw.line((x0,y0,x0,y1),fill=tuple(max(0,c-18) for c in light)+(255,))
 draw.line((x0,y1,x1,y1),fill=dark+(255,))
 draw.line((x1,y0,x1,y1),fill=tuple(max(0,c-14) for c in dark)+(255,))
 if x1-x0>7 and y1-y0>7:
  draw.rectangle((x0+2,y0+2,x1-2,y1-2),outline=tuple(min(255,c+18) for c in mid)+(255,))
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
  elif entity=="boon_master":
   draw.line((x0+2,y0+2,cx,cy,x1-2,y0+2),fill=(255,219,72,255),width=1)
   draw.line((cx,y0+2,cx,y1-2),fill=(87,255,181,255),width=1)

def add_signature(draw,rect,entity,bone,index,face):
 if bone=="head":
  if index not in (0,1) or face!="north": return
 elif index!=0 or face!="north": return
 x0,y0,x1,y1=rect; w=x1-x0+1; h=y1-y0+1
 if bone=="head":
  eye=(255,54,41,255) if entity=="mutant" else ((216,79,255,255) if entity=="void_skeleton" else ((71,255,235,255) if entity=="possessed_armor" else ((255,118,12,255) if entity=="helion" else (111,209,255,255))))
  ey=int(y0+h*.48); ew=max(2,w//7)
  draw.rectangle((x0+w//5,ey,x0+w//5+ew,ey+2),fill=eye); draw.rectangle((x1-w//5-ew,ey,x1-w//5,ey+2),fill=eye)
  draw.rectangle((x0+w//5-1,ey-1,x0+w//5+ew+1,ey+3),outline=eye)
  draw.rectangle((x1-w//5-ew-1,ey-1,x1-w//5+1,ey+3),outline=eye)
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
  elif entity=="boon_master":
   draw.polygon([(cx,cy-7),(cx+6,cy),(cx,cy+7),(cx-6,cy)],fill=(20,232,172,255),outline=(255,219,85,255))
   draw.line((cx,y0+2,cx,y1-2),fill=(122,255,195,255),width=2)

for relative,identifier,entity in TARGETS:
 ATLAS=1024 if entity in ("astraeus","helion","lunaris","boon_master") else DEFAULT_ATLAS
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
    key=material(entity,bone["name"],index)
    if entity=="mutant":
     paint_mutant_reference(image,rect,bone["name"],index,face)
    else:
     paint(draw,rect,PALETTES[entity][key],seed,entity,face,bone["name"],index)
     add_signature(draw,rect,entity,bone["name"],index,face)
    extrude_edge_pixels(image,rect)
    mappings[face]={"uv":[cursor_x,cursor_y],"uv_size":[fw,fh]}
    cursor_x+=fw+2; row_h=max(row_h,fh); seed+=1
   cube["uv"]=mappings
 path.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
 image.save(OUT/f"{entity}.png")
 print(f"Painted {entity}: {seed} unique face textures")

BUILD.mkdir(parents=True,exist_ok=True)
preview_paths=[]
for relative,identifier,entity in TARGETS:
 preview=BUILD/f"{entity}-boss-turntable.png"
 turntable_preview(ROOT/relative,OUT/f"{entity}.png",preview,identifier,3)
 preview_paths.append((entity,preview))
rows=math.ceil(len(preview_paths)/3)
if not ONLY:
 sheet=Image.new("RGBA",(1200,80+rows*350),(18,20,21,255))
 draw=ImageDraw.Draw(sheet)
 draw.text((24,18),"Cursefall Boss Concept-Fidelity Review",fill=(236,236,226,255))
 for index,(entity,path) in enumerate(preview_paths):
  image=Image.open(path).convert("RGBA")
  image.thumbnail((360,220),Image.Resampling.LANCZOS)
  x=24+(index%3)*392; y=58+(index//3)*350
  sheet.alpha_composite(image,(x+(360-image.width)//2,y))
  draw.text((x,y+230),entity.replace("_"," ").title(),fill=(221,224,216,255))
  draw.text((x,y+252),"clean UVs, transparent atlas, concept material signatures",fill=(146,154,150,255))
 sheet.save(BUILD/"boss-concept-review.png")
 print("Wrote build/boss-concept-review.png")
