# Minecraft Asset Studio changelog

## 2.1.0

- Replaced fragmented face-atlas generation with canonical contiguous box UV nets.
- Added deliberate UV sharing for mirrored limbs and repeated materials.
- Added a hybrid lower-density path for oversized secondary equipment.
- Added a reusable vanilla-proportioned articulated illager model kit.
- Added parent-cycle, duplicate-bone, finite-coordinate, and positive-cube validation.
- Added seam-aware top/north/side/bottom material lighting.
- Added skin, cloth, leather, wood, armor, metal, chainmail, bone, stone, fur, scales, gem, and cracked-surface painters.
- Added anatomical motifs for faces, scars, fangs, rivets, trim, hems, buckles, and emblems.
- Added exact reference-net stamping for carefully selected vanilla-compatible regions.
- Added role-specific material ramps derived from concept-art crops.
- Added background-aware weighted concept-palette extraction.
- Added front, rotation-aware isometric, four-quadrant turntable, and labeled atlas renderers.
- Added texture and model metrics plus a mandatory production quality gate.
- Added a 64×64-constrained JSON authoring schema.
- Added deterministic-output, renderer, palette, compiler, rig, and structural regression tests.
- Integrated pillager generation and quality validation into `build-addon.ps1`.
- Added automatic concept-vs-output and per-character turntable review artifacts.

## Production profile

The compiler rejects oversized atlases, antialiased alpha, invisible UV holes,
out-of-bounds or partially overlapping UVs, excessive palettes, malformed cuboids,
unknown/cyclic parents, insufficient contrast, noisy clusters, poor atlas occupancy,
and under-authored model structures.
