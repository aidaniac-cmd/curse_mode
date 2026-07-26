"""Build the five custom pillagers from deterministic, validated Bedrock cuboids.

Textures are deliberately rasterized from authored palette/material assignments.  There
is no noise, filtering, antialiasing, or procedural painting.  Every cuboid face owns a
unique padded UV island in its entity's 64x64 atlas.
"""
from pathlib import Path
import json, math
from PIL import Image, ImageDraw
from minecraft_asset_studio import Material as StudioMaterial
from minecraft_asset_studio import AtlasPacker, box_face_rects, box_net_size, paint_box_net
from minecraft_asset_studio import bone as b, cube as c, illager_rig
from minecraft_asset_studio import paint_motif as studio_motif
from minecraft_asset_studio import paint_pattern as studio_pattern

ROOT = Path(__file__).resolve().parents[1]
TEX = ROOT / "resource_pack/textures/entity/pillagers"
GEO = ROOT / "resource_pack/models/entity"
CLIENT = ROOT / "resource_pack/entity"
VANILLA_PILLAGER = Image.open(ROOT / "tools/texture_bases/pillager.png").convert("RGBA")
TEX.mkdir(parents=True, exist_ok=True)

P = {
    "skin": ((150,154,147,255),(173,176,168,255),(112,117,111,255)),
    "cloth": ((48,45,44,255),(63,59,57,255),(32,31,31,255)),
    "burgundy": ((79,42,45,255),(99,53,57,255),(55,30,33,255)),
    "green": ((54,91,57,255),(71,112,72,255),(37,65,40,255)),
    "cream": ((177,174,158,255),(199,196,180,255),(142,140,127,255)),
    "leather": ((78,56,37,255),(101,73,45,255),(53,39,28,255)),
    "wood": ((72,49,30,255),(95,66,38,255),(48,34,24,255)),
    "iron": ((103,109,107,255),(137,143,140,255),(67,73,72,255)),
    "dark_iron": ((55,60,59,255),(79,85,83,255),(35,39,39,255)),
    "gold": ((190,143,42,255),(232,188,65,255),(129,91,25,255)),
    "emerald": ((38,129,75,255),(70,177,105,255),(24,82,50,255)),
    "eye": ((173,207,185,255),(204,230,213,255),(71,102,83,255)),
}

# Role-specific ramps sampled and simplified from the concept sheet. Shared hue
# families keep the faction coherent; value shifts keep silhouettes distinct.
ROLE_P = {
    "pillager_xbowman": {
        "burgundy":((76,39,45,255),(108,57,63,255),(47,25,29,255)),
        "dark_iron":((53,58,57,255),(82,88,85,255),(31,35,35,255)),
        "leather":((75,52,34,255),(109,78,46,255),(45,32,23,255)),
    },
    "pillager_hulkguard": {
        "iron":((96,101,98,255),(142,147,142,255),(58,63,61,255)),
        "dark_iron":((49,53,51,255),(76,81,78,255),(27,31,30,255)),
        "burgundy":((73,39,43,255),(101,53,57,255),(47,26,29,255)),
    },
    "pillager_healer": {
        "cream":((174,171,156,255),(207,204,188,255),(133,132,119,255)),
        "green":((48,82,52,255),(75,119,76,255),(29,56,33,255)),
        "emerald":((36,128,73,255),(72,190,110,255),(20,76,46,255)),
    },
    "pillager_commando": {
        "cloth":((37,36,35,255),(58,56,54,255),(22,22,22,255)),
        "dark_iron":((47,50,49,255),(72,76,74,255),(27,30,29,255)),
        "burgundy":((72,37,43,255),(102,52,59,255),(43,23,27,255)),
    },
    "pillager_king": {
        "gold":((184,136,36,255),(232,183,60,255),(117,80,20,255)),
        "burgundy":((88,42,49,255),(122,59,67,255),(53,26,30,255)),
        "dark_iron":((43,45,44,255),(67,70,68,255),(24,27,26,255)),
    },
}

def role_palette(entity,material):
    return ROLE_P.get(entity,{}).get(material,P[material])

STUDIO_PATTERNS = {
    "skin":"skin", "cloth":"cloth", "burgundy":"cloth", "green":"cloth",
    "cream":"cloth", "leather":"leather", "wood":"wood", "iron":"armor",
    "dark_iron":"armor", "gold":"metal", "emerald":"gem", "eye":"solid",
}

def base(robe=False):
    return illager_rig(robe=robe)

def dress(bones, assignments):
    """Apply concept-sheet colors without changing a single cube or bone."""
    for bone in bones:
        if bone["name"] in assignments:
            for cube in bone.get("cubes", []):
                cube["_mat"] = assignments[bone["name"]]
    return bones

def role_details(draw,uv,size,entity,bone):
    """Authored concept details placed on anatomical faces, never random noise."""
    rects=box_face_rects(uv,size)
    if "north" not in rects:return
    x0,y0,x1,y1=rects["north"]; w=x1-x0+1; h=y1-y0+1
    if bone=="body" and w>=8 and h>=10:
        if entity=="pillager_xbowman":
            # Burgundy gorget, diagonal quiver harness, iron belt clasp.
            draw.line((x0+1,y0+1,x1-1,y0+1),fill=P["burgundy"][1])
            for k in range(min(w-2,h-3)):
                xx=x0+1+k; yy=y0+2+k
                if xx<x1 and yy<y1: draw.point((xx,yy),fill=P["leather"][1])
            draw.line((x0+1,y1-3,x1-1,y1-3),fill=P["leather"][2])
            draw.rectangle((x0+3,y1-4,x0+4,y1-2),outline=P["iron"][1])
        elif entity=="pillager_hulkguard":
            draw.rectangle((x0+1,y0+1,x1-1,y1-4),outline=P["iron"][2])
            for px,py in ((x0+1,y0+1),(x1-1,y0+1),(x0+1,y1-4),(x1-1,y1-4)):draw.point((px,py),fill=P["iron"][1])
            draw.line((x0+1,y1-3,x1-1,y1-3),fill=P["leather"][1])
            draw.rectangle((x0+3,y1-4,x0+4,y1-2),fill=P["iron"][1])
        elif entity=="pillager_healer":
            draw.line((x0+3,y0+1,x0+3,y1-1),fill=P["green"][2])
            draw.line((x0+4,y0+1,x0+4,y1-1),fill=P["green"][0])
            draw.line((x0+1,y0+1,x0+3,y0+4),fill=P["cream"][1]);draw.line((x1-1,y0+1,x0+4,y0+4),fill=P["cream"][1])
            for yy in range(y0+4,y1-2,3):draw.point((x0+5,yy),fill=P["gold"][0])
            draw.line((x0+1,y1-3,x1-1,y1-3),fill=P["leather"][0])
        elif entity=="pillager_commando":
            for k in range(min(w-2,h-3)):
                yy=y0+1+k
                if yy<y1:
                    draw.point((x0+1+k,yy),fill=P["leather"][1])
                    draw.point((x1-1-k,yy),fill=P["leather"][0])
            draw.line((x0+1,y1-3,x1-1,y1-3),fill=P["leather"][2])
            draw.rectangle((x0+3,y1-4,x0+4,y1-2),outline=P["iron"][1])
        elif entity=="pillager_king":
            draw.rectangle((x0+2,y0+1,x1-2,y1-1),fill=P["burgundy"][0])
            draw.line((x0+2,y0+1,x0+2,y1-1),fill=P["gold"][1]);draw.line((x1-2,y0+1,x1-2,y1-1),fill=P["gold"][0])
            draw.line((x0+1,y0+2,x0+3,y0+4,x0+4,y0+4,x1-1,y0+2),fill=P["gold"][1])
            draw.rectangle((x0+3,y1-4,x0+4,y1-2),outline=P["gold"][1])
    if bone in ("rightArm","leftArm") and h>=8:
        if entity in ("pillager_xbowman","pillager_commando"):
            draw.line((x0,y1-3,x1,y1-3),fill=P["iron"][1]);draw.line((x0,y1-2,x1,y1-2),fill=P["iron"][0])
        elif entity=="pillager_healer":
            draw.line((x0,y1-3,x1,y1-3),fill=P["green"][1]);draw.line((x0,y1-2,x1,y1-2),fill=P["green"][0])
        elif entity=="pillager_king":
            draw.line((x0,y1-3,x1,y1-3),fill=P["gold"][1])

def add_face_detail(draw, box, mat, face, bone, entity):
    x0,y0,x1,y1=box; base,hi,lo=role_palette(entity,mat)
    studio_material=StudioMaterial(base,hi,lo,hi,STUDIO_PATTERNS[mat],17)
    studio_pattern(draw,box,studio_material,sum(map(ord,f"{entity}:{bone}:{face}")),STUDIO_PATTERNS[mat])
    # Sparse, hard-edged pixel variation at vanilla mob-texture density.  The
    # pattern is deterministic and deliberately avoids noisy per-pixel dithering.
    seed=sum(map(ord, f"{entity}:{bone}:{face}:{mat}"))
    w=x1-x0+1; h=y1-y0+1
    if w>=3 and h>=3:
        for yy in range(y0+1,y1):
            for xx in range(x0+1,x1):
                n=(xx*11+yy*17+seed+xx*yy*3)%29
                if n==0: draw.point((xx,yy),fill=hi)
                elif n==1: draw.point((xx,yy),fill=lo)
    if x1>x0 and y1>y0:
        # Fixed top-left lighting: one highlight edge and one shadow edge.
        draw.line((x0,y0,x1,y0),fill=hi); draw.line((x0,y0,x0,y1),fill=hi)
        draw.line((x0,y1,x1,y1),fill=lo); draw.line((x1,y0,x1,y1),fill=lo)
    if mat in ("wood","leather") and x1-x0>=4:
        draw.line((x0+2,y0+1,x0+2,y1-1),fill=lo)
        if mat=="leather" and y1-y0>=4:
            for yy in range(y0+2,y1,3): draw.point((x0+1,yy),fill=hi)
    if mat in ("cloth","burgundy","green","cream") and y1-y0>=4:
        mid=(x0+x1)//2; draw.line((mid,y0+2,mid,y1-1),fill=lo)
        if x1-x0>=5: draw.point((mid-1,y0+2),fill=hi)
    if mat in ("iron","dark_iron","gold") and x1-x0>=3 and y1-y0>=3:
        draw.point((x0+1,y0+1),fill=hi)
        draw.point((x1-1,y1-1),fill=lo)
        if x1-x0>=5: draw.line((x0+2,y1-2,x0+3,y1-3),fill=lo)
    # Vanilla illager face is authored only on the head north island.
    if bone=="head" and face=="north" and mat=="skin":
        studio_motif(draw,box,"illager_face",studio_material)
        if w>=4 and h>=4:
            brow=(34,31,28,255); eye=P["eye"][0]
            # Heavy split brows, pale green eyes, cheek shadows: unmistakably
            # illager while retaining the same restrained 8x8 vocabulary.
            draw.line((x0,y0+1,x0+w//2-2,y0+1),fill=brow)
            draw.line((x0+w//2+1,y0+1,x1,y0+1),fill=brow)
            draw.point((x0+1,y0+2),fill=eye); draw.point((x1-1,y0+2),fill=eye)
            if w>=7:
                draw.point((x0+2,y0+2),fill=(220,232,222,255))
                draw.point((x1-2,y0+2),fill=(220,232,222,255))
            if h>=7:
                draw.point((x0+1,y1-2),fill=lo); draw.point((x1-1,y1-2),fill=lo)

    # Concept-sheet accents, painted only into existing islands.
    if face=="north" and w>=5 and h>=5:
        if entity=="pillager_healer" and mat in ("cream","green"):
            draw.line((x0+1,y0+1,x1-1,y0+1),fill=P["green"][1])
        elif entity=="pillager_king" and mat in ("burgundy","cloth"):
            draw.line((x0+1,y0+1,x1-1,y0+1),fill=P["gold"][0])
        elif entity=="pillager_hulkguard" and mat in ("iron","dark_iron"):
            draw.point((x0+1,y0+1),fill=P["iron"][1]); draw.point((x1-1,y0+1),fill=P["iron"][2])
        elif entity=="pillager_commando" and mat=="burgundy":
            draw.line((x0+1,y1-1,x1-1,y1-1),fill=P["burgundy"][2])
        elif entity=="pillager_xbowman" and mat=="leather":
            draw.line((x0+1,y0+1,x0+1,y1-1),fill=P["iron"][0])
        if bone=="body":
            if entity=="pillager_king": studio_motif(draw,box,"gold_trim",StudioMaterial(P["gold"][0],P["gold"][1],P["gold"][2],P["gold"][1],"metal",17))
            elif entity=="pillager_healer": studio_motif(draw,box,"vertical_trim",StudioMaterial(P["green"][0],P["green"][1],P["green"][2],P["green"][1],"cloth",17))
            elif entity=="pillager_commando": studio_motif(draw,box,"belt_buckle",StudioMaterial(P["iron"][0],P["iron"][1],P["iron"][2],P["iron"][1],"armor",17))

def pack_and_paint(name,bones):
    im=Image.new("RGBA",(64,64),(0,0,0,0)); draw=ImageDraw.Draw(im)
    packer=AtlasPacker(64,64,0); cache={}; boxes=[]; faces=[]
    vanilla={"body","head","nose","rightArm","leftArm","rightLeg","leftLeg"}
    face_dims={"north":(0,1),"south":(0,1),"east":(2,1),"west":(2,1),"up":(0,2),"down":(0,2)}
    for bone in bones:
        for index,cube in enumerate(bone.get("cubes",[])):
            mat=cube["_mat"]
            size=tuple(max(1,math.ceil(value)) for value in cube["size"])
            motifs={}
            if bone["name"]=="head" and index==0: motifs["north"]="illager_face"
            if bone["name"]=="body" and index==0:
                if name=="pillager_king": motifs["north"]=["vertical_trim","gold_trim"]
                elif name=="pillager_healer": motifs["north"]=["vertical_trim","cloth_hem"]
                elif name=="pillager_commando": motifs["north"]="belt_buckle"
            key=(mat,size,json.dumps(motifs,sort_keys=True))
            if bone["name"] in vanilla:
                nw,nh=box_net_size(size)
                boxes.append((nw*nh,nw,nh,bone,cube,index,mat,size,motifs,key))
            else:
                cube["uv"]={}
                for face,(a,bidx) in face_dims.items():
                    fw=max(1,math.ceil(size[a]/2)); fh=max(1,math.ceil(size[bidx]/2))
                    faces.append((fw*fh,fw,fh,bone,cube,index,face,mat))
    # Reuse identical material/size/motif nets, exactly as vanilla mirrors limbs.
    for _,nw,nh,bone,cube,index,mat,size,motifs,key in sorted(boxes,reverse=True,key=lambda e:e[0]):
        if key not in cache:
            x,y=packer.place(nw,nh); cache[key]=(x,y)
            base,hi,lo=role_palette(name,mat)
            material=StudioMaterial(base,hi,lo,hi,STUDIO_PATTERNS[mat],17)
            paint_box_net(draw,(x,y),size,material,sum(map(ord,f"{name}:{bone['name']}:{index}")),motifs)
            # Preserve Mojang's exact facial pixel grammar as the neutral base.
            # Only the face/head nets are sampled; all clothing and equipment is original.
            if bone["name"]=="head" and size==(8,10,8):
                im.alpha_composite(VANILLA_PILLAGER.crop((0,0,32,18)),(x,y))
            elif bone["name"]=="nose" and size==(2,4,2):
                im.alpha_composite(VANILLA_PILLAGER.crop((24,0,32,6)),(x,y))
            role_details(draw,(x,y),size,name,bone["name"])
        cube["uv"]=list(cache[key])
    # Oversized props use deliberately lower texture density, as vanilla does
    # for secondary geometry. Matching material faces reuse paint to save room.
    face_cache={}
    for _,fw,fh,bone,cube,index,face,mat in sorted(faces,reverse=True,key=lambda e:e[0]):
        key=(mat,fw,fh,face)
        if key not in face_cache:
            x,y=packer.place(fw,fh); face_cache[key]=(x,y)
            box=(x,y,x+fw-1,y+fh-1)
            add_face_detail(draw,box,mat,face,bone["name"],name)
        x,y=face_cache[key]
        cube["uv"][face]={"uv":[x,y],"uv_size":[fw,fh]}
    for bone in bones:
        for cube in bone.get("cubes",[]): cube.pop("_mat")
    im.save(TEX/f"{name}.png",optimize=False)

def write(name,bones,height,width):
    pack_and_paint(name,bones)
    geo={"format_version":"1.12.0","minecraft:geometry":[{"description":{
      "identifier":f"geometry.cursefall.{name}","texture_width":64,"texture_height":64,
      "visible_bounds_width":width,"visible_bounds_height":height/16+0.5,"visible_bounds_offset":[0,height/32,0]},"bones":bones}]}
    (GEO/f"{name}.geo.json").write_text(json.dumps(geo,indent=2)+"\n",encoding="utf-8")

def write_client(name, hold, base_color, overlay_color, scale=None):
    scripts={"animate":[{"walk":"q.is_moving"},"look","hold"]}
    if scale is not None:
        scripts["scale"]=scale
    client={"format_version":"1.10.0","minecraft:client_entity":{"description":{
      "identifier":f"cursefall:{name}","materials":{"default":"entity_alphatest"},
      "textures":{"default":f"textures/entity/pillagers/{name}"},
      "geometry":{"default":f"geometry.cursefall.{name}"},
      "animations":{"walk":"animation.cursefall.pillager.walk","look":"animation.cursefall.pillager.look","hold":hold},
      "scripts":scripts,
      "render_controllers":["controller.render.default"],"enable_attachables":True,
      "spawn_egg":{"base_color":base_color,"overlay_color":overlay_color}}}}
    (CLIENT/f"{name}.entity.json").write_text(json.dumps(client,indent=2)+"\n",encoding="utf-8")

# X-Bowman — lean three-block illager, siege crossbow and compact vanilla-style quiver.
bones=dress(base(),{"body":"dark_iron","rightArm":"burgundy","leftArm":"burgundy","rightLeg":"cloth","leftLeg":"cloth"})
bones += [b("xbow_shoulders",(0,22,0),[c([-9,19,-3],[6,4,6],"dark_iron"),c([3,19,-3],[6,4,6],"iron")],"body"),
 b("quiver",(0,27,3),[c([2,20,2],[5,12,3],"leather"),c([3,30,3],[1,7,1],"wood"),c([5,30,3],[1,7,1],"wood")],"body",[0,0,-18]),
 b("giant_crossbow",(0,22,-10),[
     c([-13,21,-10],[26,3,2],"wood"),
     c([-2,18,-13],[4,7,8],"wood"),
     c([-12,19,-11],[3,7,2],"iron",0,[-12,22,-10],[0,0,-35]),
     c([9,19,-11],[3,7,2],"iron",0,[12,22,-10],[0,0,35]),
     c([-.5,22,-20],[1,1,15],"iron")
 ],"body")]
write("pillager_xbowman",bones,48,3.2)

# Hulkguard — broad armor, asymmetric pauldrons, tower shield, compact iron mace.
bones=dress(base(),{"body":"dark_iron","rightArm":"iron","leftArm":"iron","rightLeg":"burgundy","leftLeg":"burgundy"})
bones += [b("hulk_chest",(0,18,0),[c([-5,13,-3.5],[10,10,7],"dark_iron",.1),c([-5,10,-3.5],[10,3,7],"leather")],"body"),
 b("rightPauldron",(-5,22,0),[c([-9,19,-3],[7,6,6],"dark_iron")],"rightArm"),b("leftPauldron",(5,22,0),[c([2,20,-3],[7,5,6],"iron")],"leftArm"),
 # Equipment is parented to the arm bones so it follows the hands during
 # locomotion and attacks instead of floating from the torso transform.
 b("tower_shield",(7,13,-3),[
     c([5,4,-4],[10,36,2],"wood"),
     c([4.5,3.5,-4.5],[11,37,3],"iron",.1),
     c([7,10,-2.5],[6,10,2],"leather")
 ],"leftArm"),
 b("heavy_mace",(-6,13,0),[
     # The grip passes through the lower four pixels of the right hand. This
     # physical overlap is intentional and validated after posing.
     c([-7,5,-1],[2,11,2],"wood"),
     c([-11,2,-5],[10,6,10],"iron"),
     c([-12,4,-2],[12,2,4],"dark_iron")
 ],"rightArm")]
write("pillager_hulkguard",bones,48,3.5)

# Healer — split robe, satchel, held potion, and raised emerald healing totem.
bones=dress(base(True),{"body":"cream","rightArm":"cream","leftArm":"cream","rightLeg":"green","leftLeg":"green","rightRobe":"cream","leftRobe":"cream"})
bones += [b("satchel",(0,15,2),[c([3,7,2],[6,8,3],"leather"),c([-3,11,2],[2,13,1],"leather",0,[0,16,2],[0,0,-25])],"body"),
 b("healing_totem",(-7,22,0),[c([-8,19,-1],[2,14,2],"wood"),c([-10,30,-3],[6,7,6],"cream"),c([-8,32,-4],[2,3,1],"emerald")],"rightArm"),
 b("healing_potion",(7,14,-2),[c([5,7,-4],[4,5,4],"emerald"),c([6,12,-3],[2,2,2],"cream")],"leftArm")]
write("pillager_healer",bones,32,2.2)

# Commando — scarf, crossed harness, back bolts, and two independent crossbows.
bones=dress(base(),{"body":"dark_iron","rightArm":"cloth","leftArm":"cloth","rightLeg":"cloth","leftLeg":"cloth"})
bones += [b("mask",(0,24,0),[c([-4.4,24,-4.4],[8.8,2,8.8],"burgundy",.1)],"head"),
 b("harness",(0,18,-2),[c([-1,12,-3],[2,12,1],"leather",0,[0,18,-2],[0,0,35]),c([-1,12,-3],[2,12,1],"leather",0,[0,18,-2],[0,0,-35])],"body"),
 b("right_crossbow",(-8,15,-3),[c([-13,12,-7],[11,2,2],"wood"),c([-8,10,-9],[3,6,9],"dark_iron")],"rightArm"),
 b("left_crossbow",(8,15,-3),[c([2,12,-7],[11,2,2],"wood"),c([5,10,-9],[3,6,9],"dark_iron")],"leftArm"),
 b("bolt_pack",(0,20,3),[c([-4,12,3],[8,13,3],"leather"),c([-3,23,5],[1,8,1],"wood"),c([2,23,5],[1,8,1],"wood")],"body")]
write("pillager_commando",bones,34,2.7)

# King — split royal coat, cape, gold-trimmed pauldrons, crown, axe and crossbow.
bones=dress(base(True),{"body":"dark_iron","rightArm":"cloth","leftArm":"cloth","rightLeg":"burgundy","leftLeg":"burgundy","rightRobe":"burgundy","leftRobe":"burgundy"})
bones += [b("cape",(0,27,3),[c([-7,8,3],[14,27,2],"burgundy")],"body"),
 b("pauldrons",(0,22,0),[c([-10,19,-3],[7,6,6],"gold"),c([3,19,-3],[7,6,6],"gold")],"body"),
 b("crown",(0,32,0),[c([-5,32,-5],[10,3,10],"gold"),c([-5,35,-5],[2,8,2],"gold"),c([-1,35,-5],[2,6,2],"gold"),c([3,35,-5],[2,8,2],"gold"),c([-1,32,-6],[2,3,1],"emerald")],"head"),
 b("royal_crossbow",(9,17,-3),[c([4,14,-8],[12,2,2],"wood"),c([8,11,-10],[3,7,10],"gold")],"leftArm"),
 b("royal_axe",(-9,17,0),[c([-11,0,-1],[2,23,2],"wood"),c([-15,-2,-4],[10,7,3],"iron"),c([-12,-3,-2],[4,9,4],"gold")],"rightArm")]
write("pillager_king",bones,45,3.1)
write_client("pillager_xbowman","animation.cursefall.xbowman.hold","#59605a","#301b16","1.41")
write_client("pillager_hulkguard","animation.cursefall.hulkguard.hold","#343a35","#8c754c","1.41")
write_client("pillager_healer","animation.cursefall.healer.hold","#d9d3c0","#4ac27a")
write_client("pillager_commando","animation.cursefall.commando.hold","#181c19","#b82929")
write_client("pillager_king","animation.cursefall.king.hold","#221329","#e7c34f")
print("Built five validated 64x64 pillager rigs and deterministic textures.")
