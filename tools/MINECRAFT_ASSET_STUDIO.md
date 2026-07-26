# Minecraft Asset Studio

This compiler produces native-resolution Bedrock geometry and RGBA texture atlases from authored JSON specs. Mob textures are hard-limited to **64x64 or smaller**. It uses deterministic UV packing, hard pixel edges, restrained palettes, corner occlusion, top-left lighting, material-specific wear, clustered detail, and semantic motifs. It never scales or antialiases final textures.

Specs can reference `asset_specs/minecraft_asset_studio.schema.json` through `$schema` for editor completion and validation of texture limits, materials, colors, patterns, bones, cubes, rotations, motifs, and reference regions.

## Model kit

Python builders can import `cube`, `bone`, `illager_rig`, and `geometry_bounds` directly.
`illager_rig()` returns a vanilla-proportioned hierarchy with separate head and nose,
mirrored arms and legs, boots, and optional articulated robe segments. Equipment bones
can then be attached with explicit pivots and rotations. The pillager production builder
uses this API, so the reusable kit and shipped assets cannot drift apart.

```python
from minecraft_asset_studio import bone, cube, geometry_bounds, illager_rig

bones = illager_rig({"body": "dark_iron", "arms": "burgundy"})
bones.append(bone("pauldrons", (0, 22, 0), [
    cube((-9, 19, -3), (6, 4, 6), "dark_iron"),
    cube((3, 19, -3), (6, 4, 6), "iron"),
], "body"))
print(geometry_bounds(bones))
```

Canonical contiguous box UVs are the default. Identical material/size/motif combinations reuse the same net (set `"uv_share": false` on a cube when it must be unique). Use `"uv_mode": "per_face"` only for oversized secondary props. A spec may declare a relative `reference_texture`; a cube can then use `reference_box: [x,y,width,height]` to stamp an exact, size-matched box net.

```powershell
$python = "C:\Users\aidan\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
& $python tools\minecraft_asset_studio.py compile tools\asset_specs\example_illager.json --output-root build\studio --preview
& $python tools\minecraft_asset_studio.py validate build\studio\models\entity\studio_example_illager.geo.json build\studio\textures\entity\studio_example_illager.png
& $python tools\minecraft_asset_studio.py audit resource_pack --report build\asset-audit.json
& $python tools\minecraft_asset_studio.py preview model.geo.json texture.png preview.png --identifier geometry.example.mob --scale 8
& $python tools\minecraft_asset_studio.py iso-preview model.geo.json texture.png iso-preview.png --identifier geometry.example.mob --scale 5 --view front-right
& $python tools\minecraft_asset_studio.py turntable model.geo.json texture.png turntable.png --identifier geometry.example.mob --scale 5
& $python tools\minecraft_asset_studio.py metrics texture.png
& $python tools\minecraft_asset_studio.py atlas-debug model.geo.json texture.png atlas-debug.png --identifier geometry.example.mob
& $python tools\minecraft_asset_studio.py model-metrics model.geo.json
& $python tools\minecraft_asset_studio.py palette concept.png --crop 100,150,300,650 --colors 16 --remove-background
& $python tools\minecraft_asset_studio.py quality-gate model.geo.json texture.png --identifier geometry.example.mob
```

Material patterns: `solid`, `skin`, `cloth`, `leather`, `wood`, `metal`, `armor`, `chainmail`, `bone`, `cracked`, `fur`, `scales`, `stone`, and `gem`.

Motifs: `illager_face`, `zombie_face`, `gold_trim`, `rivet_plate`, `vertical_trim`, `cloth_hem`, `belt_buckle`, `scar`, `fangs`, and `diamond_emblem`. Motifs are attached per cube face so facial features and ornamentation cannot drift away from their UV islands.

Validation rejects atlases above 64x64, overlapping/out-of-bounds UVs, transparent holes inside islands, semitransparent antialiasing, mismatched geometry dimensions, and palettes above 64 opaque colors.

The `quality-gate` production profile additionally requires a disciplined 8-48 color palette, singleton-pixel noise no worse than vanilla mobs, useful atlas occupancy, readable value contrast, an articulated bone hierarchy, and authored cuboid detail.

`build-addon.ps1` runs `validate_pillager_quality.py` automatically. A pillager can no longer enter the packaged addon if it regresses on UV integrity, palette discipline, cluster cleanliness, contrast, occupancy, articulation, or modeled detail.

The tool guarantees structural correctness and a disciplined vanilla-style pixel language. Final art quality still depends on the authored model proportions, palette, material assignment, and motifs in the spec.
