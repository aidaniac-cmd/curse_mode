"""Install concept-faithful structural geometry before UV packing."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def cube(origin,size,rotation=None,pivot=None,inflate=None):
 c={"origin":origin,"size":size,"uv":[0,0]}
 if rotation is not None:c["rotation"]=rotation
 if pivot is not None:c["pivot"]=pivot
 if inflate is not None:c["inflate"]=inflate
 return c

mutant_path=ROOT/"resource_pack/models/entity/mutant.geo.json"
md=json.loads(mutant_path.read_text(encoding="utf-8-sig")); mg=md["minecraft:geometry"][0]
body=next(b for b in mg["bones"] if b["name"]=="body")
# Replace the flat rib bars with paired ribs that project and angle around the red core.
body["cubes"]=body["cubes"][:2]+[
 cube([-7,29,-6.3],[6,1.5,2],[0,0,-10],[-1,29,-5]),cube([1,29,-6.3],[6,1.5,2],[0,0,10],[1,29,-5]),
 cube([-7,25.5,-6.5],[6,1.5,2],[0,0,-15],[-1,26,-5]),cube([1,25.5,-6.5],[6,1.5,2],[0,0,15],[1,26,-5]),
 cube([-6.5,22,-6.5],[5.5,1.5,2],[0,0,-20],[-1,23,-5]),cube([1,22,-6.5],[5.5,1.5,2],[0,0,20],[1,23,-5]),
 cube([-5.5,18.5,-6.2],[4.5,1.5,2],[0,0,-24],[-1,20,-5]),cube([1,18.5,-6.2],[4.5,1.5,2],[0,0,24],[1,20,-5]),
 cube([-1.2,17,-6.7],[2.4,14,2]),cube([-3,7,-5.2],[6,10,1])
]
head=next(b for b in mg["bones"] if b["name"]=="head")
# Compact concept crown and lowered jaw: the eye line remains completely open.
head["cubes"]=[
 cube([-5,36,-4],[10,10,8]),
 cube([-5.25,43,-4.65],[10.5,1.5,1]),
 cube([-5.3,35,-4.45],[1.5,5,2.2],[0,0,-3],[-4.5,39,-3]),
 cube([3.8,35,-4.45],[1.5,5,2.2],[0,0,3],[4.5,39,-3]),
 cube([-3.5,34.5,-4.7],[1.25,4.5,1.5],[0,0,-2],[-2.8,38,-3.5]),
 cube([-1.8,34,-4.75],[1.25,5,1.5],[0,0,-1],[-1.2,38,-3.5]),
 cube([-0.6,33.7,-4.8],[1.2,5.3,1.5]),
 cube([0.55,34,-4.75],[1.25,5,1.5],[0,0,1],[1.2,38,-3.5]),
 cube([2.25,34.5,-4.7],[1.25,4.5,1.5],[0,0,2],[2.8,38,-3.5]),
 cube([-4.8,45.5,-3],[1.5,4.5,1.5],[0,0,-5],[-4,46,-2]),
 cube([-2.8,46,-3],[1.5,4.5,1.5],[0,0,-2],[-2,46,-2]),
 cube([-0.75,45.7,-3],[1.5,4.8,1.5]),
 cube([1.3,46,-3],[1.5,4.5,1.5],[0,0,2],[2,46,-2]),
 cube([3.3,45.5,-3],[1.5,4.5,1.5],[0,0,5],[4,46,-2]),
 cube([-4.5,45.5,0.5],[1.5,4,1.5],[-5,0,-4],[-3.8,46,1]),
 cube([-2.4,46,1.7],[1.5,4,1.5],[-5,0,-2],[-1.7,46,2]),
 cube([-0.75,45.7,1.8],[1.5,4.5,1.5],[-5,0,0],[0,46,2]),
 cube([0.9,46,1.7],[1.5,4,1.5],[-5,0,2],[1.7,46,2]),
 cube([3,45.5,0.5],[1.5,4,1.5],[-5,0,4],[3.8,46,1]),
 cube([-5.5,37,-0.5],[1,4,2]),cube([4.5,37,-0.5],[1,4,2])
]
mutant_path.write_text(json.dumps(md,indent=2)+"\n",encoding="utf-8")

path=ROOT/"resource_pack/models/entity/celestial_boss.geo.json"
data=json.loads(path.read_text(encoding="utf-8-sig"))

def helion():
 return [
  {"name":"root","pivot":[0,0,0]},
  {"name":"body","parent":"root","pivot":[0,25,0],"cubes":[
   cube([-7,16,-4],[14,19,8]),cube([-8,29,-4.8],[16,6,9.6]),cube([-6,25,-5],[12,5,2],[-5,0,0],[0,28,-4]),
   cube([-5,19,-5.4],[10,7,2],[5,0,0],[0,25,-4]),cube([-4,20,-6],[8,8,1],[0,0,45],[0,24,-5]),
   cube([-7,14,-4.5],[14,3,9]),cube([-6,5,-4.8],[5,10,1],[0,0,5],[-3,15,-4]),cube([1,5,-4.8],[5,10,1],[0,0,-5],[3,15,-4]),
   cube([-2.5,2,-5],[5,13,1]),cube([-7,5,4],[14,29,1]),cube([-8,3,4.2],[5,15,1],[0,0,-5],[-5,17,4]),cube([3,3,4.2],[5,15,1],[0,0,5],[5,17,4])]},
  {"name":"head","parent":"body","pivot":[0,35,0],"cubes":[
   cube([-5,35,-5],[10,10,10]),cube([-5.5,40,-5.6],[11,5,2]),cube([-4.5,35,-5.7],[2,6,2]),cube([2.5,35,-5.7],[2,6,2]),cube([-2.5,34,-5.7],[5,2,2]),
   cube([-1,45,-2],[2,11,2]),cube([-5,44,-1],[2,8,2],[0,0,-20],[-4,44,0]),cube([3,44,-1],[2,8,2],[0,0,20],[4,44,0]),
   cube([-8,46,-1],[2,7,2],[0,0,-30],[-5,46,0]),cube([6,46,-1],[2,7,2],[0,0,30],[5,46,0]),cube([-3,47,1],[2,7,2],[-12,0,-8],[-2,46,1]),cube([1,47,1],[2,7,2],[-12,0,8],[2,46,1])]},
  {"name":"rightArm","parent":"body","pivot":[-9,30,0],"cubes":[
   cube([-13,9,-4],[8,19,8]),cube([-15,27,-5],[11,7,10]),cube([-16,31,-5.5],[12,4,11],[0,0,-9],[-5,32,0]),cube([-14,15,-5],[10,6,10]),cube([-14.5,12,-5.5],[11,3,11]),cube([-14,7,-4.5],[10,5,9])]},
  {"name":"leftArm","parent":"body","pivot":[9,30,0],"cubes":[
   cube([5,9,-4],[8,19,8]),cube([4,27,-5],[11,7,10]),cube([4,31,-5.5],[12,4,11],[0,0,9],[5,32,0]),cube([4,15,-5],[10,6,10]),cube([3.5,12,-5.5],[11,3,11]),cube([4,7,-4.5],[10,5,9])]},
  {"name":"rightLeg","parent":"root","pivot":[-4,16,0],"cubes":[cube([-8,-1,-4],[7,17,7]),cube([-8.5,9,-4.7],[8,7,8.4]),cube([-9,-3,-6],[9,5,11]),cube([-9.5,-3.5,-6.5],[10,2,12])]},
  {"name":"leftLeg","parent":"root","pivot":[4,16,0],"cubes":[cube([1,-1,-4],[7,17,7]),cube([0.5,9,-4.7],[8,7,8.4]),cube([0,-3,-6],[9,5,11]),cube([-0.5,-3.5,-6.5],[10,2,12])]}
 ]

def lunaris():
 return [
  {"name":"root","pivot":[0,0,0]},
  {"name":"body","parent":"root","pivot":[0,25,0],"cubes":[
   cube([-7,17,-4],[14,18,8]),cube([-8,29,-4.7],[16,6,9.4]),cube([-6,22,-5],[12,8,2]),cube([-3.5,23,-5.7],[7,7,1],[0,0,45],[0,26,-5]),
   cube([-7.5,14,-4.3],[15,3,8.6]),cube([-7,3,-4.8],[5.5,12,1],[0,0,6],[-4,15,-4]),cube([1.5,3,-4.8],[5.5,12,1],[0,0,-6],[4,15,-4]),cube([-2.5,0,-5],[5,15,1]),
   cube([-8,4,4],[16,29,1]),cube([-9,0,4.2],[5,17,1],[0,0,-5],[-6,16,4]),cube([4,0,4.2],[5,17,1],[0,0,5],[6,16,4])]},
  {"name":"head","parent":"body","pivot":[0,35,0],"cubes":[
   cube([-5,35,-5],[10,10,10]),cube([-5.5,40,-5.6],[11,5,2]),cube([-4.5,35,-5.7],[2,6,2]),cube([2.5,35,-5.7],[2,6,2]),cube([-2.5,34,-5.7],[5,2,2]),
   cube([-7,44,-1],[2,10,2],[0,0,-27],[-5,44,0]),cube([-9,50,-1],[2,8,2],[0,0,-38],[-6,50,0]),cube([5,44,-1],[2,10,2],[0,0,27],[5,44,0]),cube([7,50,-1],[2,8,2],[0,0,38],[6,50,0]),
   cube([-5,53,-1],[2,6,2],[0,0,22],[-4,53,0]),cube([3,53,-1],[2,6,2],[0,0,-22],[4,53,0]),cube([-1,51,-1],[2,5,2])]},
  {"name":"rightArm","parent":"body","pivot":[-9,30,0],"cubes":[cube([-13,9,-4],[8,20,8]),cube([-15,27,-5],[11,7,10]),cube([-14,13,-5],[10,7,10]),cube([-15,7,-5.5],[11,7,11]),cube([-14,3,-4.5],[2,5,2]),cube([-11,2,-5],[2,6,2]),cube([-8,2,-5],[2,6,2])]},
  {"name":"leftArm","parent":"body","pivot":[9,30,0],"cubes":[cube([5,9,-4],[8,20,8]),cube([4,27,-5],[11,7,10]),cube([4,13,-5],[10,7,10]),cube([4,7,-5.5],[11,7,11]),cube([12,3,-4.5],[2,5,2]),cube([9,2,-5],[2,6,2]),cube([6,2,-5],[2,6,2])]},
  {"name":"rightLeg","parent":"root","pivot":[-4,16,0],"cubes":[cube([-7,3,-3],[6,13,6]),cube([-7.5,1,-3.5],[7,3,7])]},
  {"name":"leftLeg","parent":"root","pivot":[4,16,0],"cubes":[cube([1,3,-3],[6,13,6]),cube([0.5,1,-3.5],[7,3,7])]},
  {"name":"crystals","parent":"root","pivot":[0,0,0],"cubes":[cube([-11,-5,-1],[3,7,3]),cube([8,-4,1],[3,6,3]),cube([-5,-7,2],[3,6,3]),cube([3,-8,-2],[3,8,3]),cube([-1,-11,1],[3,9,3])]}
 ]

for g in data["minecraft:geometry"]:
 ident=g["description"]["identifier"]
 if ident=="geometry.cursefall.helion": g["bones"]=helion(); g["description"].update(texture_width=1024,texture_height=1024,visible_bounds_width=5.5,visible_bounds_height=7,visible_bounds_offset=[0,2.8,0])
 elif ident=="geometry.cursefall.lunaris": g["bones"]=lunaris(); g["description"].update(texture_width=1024,texture_height=1024,visible_bounds_width=5.5,visible_bounds_height=7.5,visible_bounds_offset=[0,2.8,0])
path.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
print("Installed mutant ribs and concept geometry for Helion and Lunaris.")
