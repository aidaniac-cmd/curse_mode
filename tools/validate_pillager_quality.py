"""Production gate for every custom pillager model/texture pair."""
from pathlib import Path
import copy
import json
import hashlib
from PIL import Image,ImageDraw

from minecraft_asset_studio import STUDIO_VERSION,isometric_preview,quality_gate,turntable_preview

ROOT=Path(__file__).resolve().parents[1]
RESOURCE=ROOT/"resource_pack"
NAMES=("pillager_xbowman","pillager_hulkguard","pillager_healer","pillager_commando","pillager_king")
THREE_BLOCK_MOBS={"pillager_xbowman","pillager_hulkguard"}
concept_path=ROOT/"tools/concept_art/custom_pillager_lineup.png"
report={
    "studio_version":STUDIO_VERSION,
    "concept_sha256":hashlib.sha256(concept_path.read_bytes()).hexdigest(),
    "review_images":{
        "concept_review":"build/pillager-concept-review.png",
        "scale_pose_review":"build/pillager-model-scale-review.png",
        "turntables":"build/pillager_review/*-turntable.png"
    },
    "assets":{}
}
review=ROOT/"build/pillager_review";review.mkdir(parents=True,exist_ok=True)
ANIMATIONS=json.loads((RESOURCE/"animations/pillagers.animation.json").read_text(encoding="utf-8-sig"))["animations"]

def geometry(name):
    data=json.loads((RESOURCE/"models/entity"/f"{name}.geo.json").read_text(encoding="utf-8"))
    return data["minecraft:geometry"][0]

def client_scale(name):
    data=json.loads((RESOURCE/"entity"/f"{name}.entity.json").read_text(encoding="utf-8"))
    return float(data["minecraft:client_entity"]["description"].get("scripts",{}).get("scale",1.0))

def collision_height(name):
    data=json.loads((ROOT/"entities"/f"{name}.json").read_text(encoding="utf-8"))
    return float(data["minecraft:entity"]["components"]["minecraft:collision_box"]["height"])

def bone_by_name(geo,name):
    for item in geo["bones"]:
        if item["name"]==name:
            return item
    raise KeyError(name)

def hold_animation_name(name):
    data=json.loads((RESOURCE/"entity"/f"{name}.entity.json").read_text(encoding="utf-8"))
    return data["minecraft:client_entity"]["description"]["animations"]["hold"]

def posed_model_path(name):
    """Write a review-only geometry with the entity's hold animation baked in."""
    data=json.loads((RESOURCE/"models/entity"/f"{name}.geo.json").read_text(encoding="utf-8-sig"))
    posed=copy.deepcopy(data)
    animation=ANIMATIONS.get(hold_animation_name(name),{})
    rotations={bone:payload.get("rotation") for bone,payload in animation.get("bones",{}).items() if isinstance(payload.get("rotation"),list)}
    for geo in posed["minecraft:geometry"]:
        for bone in geo["bones"]:
            rotation=rotations.get(bone["name"])
            if rotation and all(isinstance(value,(int,float)) for value in rotation):
                bone["rotation"]=rotation
    output=review/f"{name}-hold.geo.json"
    output.write_text(json.dumps(posed,indent=2)+"\n",encoding="utf-8")
    return output

def main_body_height_pixels(geo):
    tracked=("rightLeg","leftLeg","body","head")
    values=[]
    for bone in geo["bones"]:
        if bone["name"] in tracked:
            for cube in bone.get("cubes",[]):
                inflate=cube.get("inflate",0)
                values.append(cube["origin"][1]-inflate)
                values.append(cube["origin"][1]+cube["size"][1]+inflate)
    return max(values)-min(values)

def box(cube):
    inflate=cube.get("inflate",0)
    minimum=[cube["origin"][axis]-inflate for axis in range(3)]
    maximum=[cube["origin"][axis]+cube["size"][axis]+inflate for axis in range(3)]
    return minimum,maximum

def overlaps(a,b):
    amin,amax=box(a);bmin,bmax=box(b)
    return all(min(amax[axis],bmax[axis])>=max(amin[axis],bmin[axis]) for axis in range(3))

def maximum_z(bone):
    return max(cube["origin"][2]+cube["size"][2]+cube.get("inflate",0) for cube in bone.get("cubes",[]))

def pose_gate(name):
    geo=geometry(name)
    checks={}
    details={
        "client_scale":client_scale(name),
        "main_body_height_pixels":round(main_body_height_pixels(geo),3),
    }
    details["visual_main_body_height_pixels"]=round(details["main_body_height_pixels"]*details["client_scale"],3)
    if name in THREE_BLOCK_MOBS:
        details["collision_height_blocks"]=collision_height(name)
        checks["three_block_collision_box"]=abs(details["collision_height_blocks"]-3.0)<0.01
        checks["three_block_visual_scale"]=47.5<=details["visual_main_body_height_pixels"]<=48.5
    if name=="pillager_xbowman":
        details["crossbow_max_z"]=round(maximum_z(bone_by_name(geo,"giant_crossbow")),3)
        checks["crossbow_stays_in_front_of_torso"]=details["crossbow_max_z"]<=-5.0
    if name=="pillager_hulkguard":
        right_hand=bone_by_name(geo,"rightArm")["cubes"][0]
        left_hand=bone_by_name(geo,"leftArm")["cubes"][0]
        mace=bone_by_name(geo,"heavy_mace")
        shield=bone_by_name(geo,"tower_shield")
        details["mace_parent"]=mace.get("parent")
        details["shield_parent"]=shield.get("parent")
        checks["mace_parented_to_weapon_arm"]=details["mace_parent"]=="rightArm"
        checks["shield_parented_to_shield_arm"]=details["shield_parent"]=="leftArm"
        checks["mace_grip_intersects_hand"]=any(overlaps(right_hand,cube) for cube in mace.get("cubes",[]))
        checks["shield_grip_intersects_hand"]=any(overlaps(left_hand,cube) for cube in shield.get("cubes",[]))
    return {"passed":all(checks.values()),"checks":checks,"details":details}

for name in NAMES:
    result=quality_gate(
        RESOURCE/"models/entity"/f"{name}.geo.json",
        RESOURCE/"textures/entity/pillagers"/f"{name}.png",
        f"geometry.cursefall.{name}",
    )
    result["pose"]=pose_gate(name)
    result["model_sha256"]=hashlib.sha256((RESOURCE/"models/entity"/f"{name}.geo.json").read_bytes()).hexdigest()
    result["texture_sha256"]=hashlib.sha256((RESOURCE/"textures/entity/pillagers"/f"{name}.png").read_bytes()).hexdigest()
    report["assets"][name]=result
    if not result["passed"]:
        failures=[key for key,value in result["checks"].items() if not value]
        raise SystemExit(f"{name} failed art quality gates: {', '.join(failures)}")
    if not result["pose"]["passed"]:
        failures=[key for key,value in result["pose"]["checks"].items() if not value]
        raise SystemExit(f"{name} failed model pose gates: {', '.join(failures)}")
    review_model=posed_model_path(name)
    isometric_preview(
        review_model,RESOURCE/"textures/entity/pillagers"/f"{name}.png",
        review/f"{name}-hero.png",f"geometry.cursefall.{name}",4,"front-right")
    turntable_preview(
        review_model,RESOURCE/"textures/entity/pillagers"/f"{name}.png",
        review/f"{name}-turntable.png",f"geometry.cursefall.{name}",4)
(ROOT/"build").mkdir(exist_ok=True)
(ROOT/"build/pillager-quality.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
# A single concept-vs-output sheet makes visual drift obvious during every build.
concept=Image.open(concept_path).convert("RGBA")
concept.thumbnail((1000,560),Image.Resampling.LANCZOS)
sheet=Image.new("RGBA",(1000,concept.height+300),(18,20,21,255));sheet.alpha_composite(concept,((1000-concept.width)//2,0));draw=ImageDraw.Draw(sheet)
for index,name in enumerate(NAMES):
    image=Image.open(review/f"{name}-hero.png").convert("RGBA");image.thumbnail((180,235),Image.Resampling.NEAREST)
    x=index*200+(200-image.width)//2;y=concept.height+38+(235-image.height)//2
    sheet.alpha_composite(image,(x,y));draw.text((index*200+8,concept.height+12),name.replace("pillager_","").upper(),fill=(220,222,217,255))
sheet.save(ROOT/"build/pillager-concept-review.png")
# A second sheet preserves the client-side scale relationship. The concept sheet
# above normalizes thumbnails; this one makes the three-block mobs visibly larger.
scale_sheet=Image.new("RGBA",(1120,420),(18,20,21,255));draw=ImageDraw.Draw(scale_sheet)
baseline=330
draw.line((20,baseline,1100,baseline),fill=(76,80,78,255))
draw.text((24,20),"PILLAGER MODEL SCALE / POSE REVIEW",fill=(224,226,220,255))
for index,name in enumerate(NAMES):
    image=Image.open(review/f"{name}-hero.png").convert("RGBA")
    pose=report["assets"][name]["pose"]["details"]
    render_scale=float(pose["client_scale"])
    scaled=image.resize((max(1,round(image.width*render_scale)),max(1,round(image.height*render_scale))),Image.Resampling.NEAREST)
    max_h=285
    if scaled.height>max_h:
        factor=max_h/scaled.height
        scaled=scaled.resize((max(1,round(scaled.width*factor)),max(1,round(scaled.height*factor))),Image.Resampling.NEAREST)
    x=index*220+(220-scaled.width)//2
    y=baseline-scaled.height
    scale_sheet.alpha_composite(scaled,(x,y))
    label=name.replace("pillager_","").upper()
    draw.text((index*220+14,baseline+14),label,fill=(220,222,217,255))
    draw.text((index*220+14,baseline+32),f"visual body: {pose['visual_main_body_height_pixels']:.1f}px",fill=(176,181,176,255))
    if name in THREE_BLOCK_MOBS:
        draw.text((index*220+14,baseline+50),"target: 48px / 3 blocks",fill=(120,216,146,255))
scale_sheet.save(ROOT/"build/pillager-model-scale-review.png")
print("All five pillagers passed UV, palette, cluster, contrast, occupancy, and model-detail gates.")
