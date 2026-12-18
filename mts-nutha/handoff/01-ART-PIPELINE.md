# Art pipeline handoff

All Blender work is Python (`bpy` 5.3.1 as a module, CPU Cycles for previews), generator scripts plus exports. Run scripts with `python3 -I`. Units are metres. Bikes face +X, left is +Y, up is +Z. The cloud container was CPU-only, so previews are quick; **final texturing, UVs, LODs, baking and 4K work are meant to be done on your PC** (that was your decision).

## Folder map

```
blender/common/     shared helpers (lib, shell, wheels, render, shots, attach, clipcheck, plates, overlay)
blender/sr2/        Simson SR2 (hero, Rennate race copy + stock trim)
blender/rt125/      MZ RT 125/2 (stock + race trim)
blender/s51/        Simson S51 (stock + race trim, real tank logos as decals)
blender/track/      fest kit, buildings, camp, utilities, the oval, the whole site (build_world.py), layout.json
blender/humans/     MPFB people generator, rider gear, rider poses
<each>/previews/    PNG renders of every stage (committed)
<each>/export/      .blend and .fbx (git-ignored, in the exports zip)
```

## Models and how to regenerate

| Asset | Command (from the model folder) | Output |
|---|---|---|
| SR2 | `python3 -I scripts/export.py` | `export/sr2_stock|race.{blend,fbx}` |
| RT 125 | `python3 -I scripts/export.py` | `export/rt125_stock|race.{blend,fbx}` |
| S51 | `python3 -I scripts/export.py` (needs `textures/`, `refs/`; `tools/fetch_logos.py` + `tools/process_decals.py` rebuild the tank logos) | `export/s51_stock|race.{blend,fbx}` |
| Fest kit (27 assets) | `python3 -I scripts/export.py` in `blender/track` | `export/<asset>.{blend,fbx}` |
| Floating-part check | `python3 -I scripts/check_kit.py` | prints loose parts per asset (all green) |
| Whole site | `python3 -I scripts/build_world.py` | previews, `layout.json`, `export/track_surface.fbx` |
| Rider on a bike | `python3 -I scripts/rider_bike.py <s51|sr2|rt125>` in `blender/humans` | previews |
| People export | `python3 -I scripts/export_people.py all` | `export/riders/*.fbx`, `export/people/person_*.fbx` + `.json` |

Rules learned (they bit us, keep them): one bpy process per FBX export (a second reset+export crashes); symmetric seams at y=0 need a small offset for ray casts; bmesh UV layers must be created after the faces (`uv.verify()`); Mix-node sockets are addressed by index; open lens profiles (no front cap) or lights look grey.

## Quality checks that exist

- **Bikes:** clip detector (BVH, tolerance 6 mm, per-bike whitelist of intended joints), floating-part touch graph from the head tube, must-touch checks (throttle on the bar, etc.). All green for stock and race trims (SR2 216/205 meshes, RT 214/205, S51 291/258).
- **Kit:** `check_kit.py` floating-part check on all assets, green.
- **Track:** composed previews only (no automatic check).

## What the PC must still do

1. **Materials/textures:** every procedural Blender material must be rebuilt in URP/Lit (the FBX carries geometry and in some cases embedded images only). Reusable art: `blender/s51/textures/` (tank logo, side badge, IFA diamond, cover decal), the Blender shader recipes in `blender/track/scripts/tk_mats.py` as guidance for sand, straw, wood, rubber, brick, painted metal.
2. **UVs and bake:** bikes have functional UVs for decals only; do proper unwrap and baking (AO, curvature, weathering) for 4K hero textures.
3. **LODs:** hero bike 150-250k tris is the budget; the S51 stock is 188k, race 183k. Make LOD1 and LOD2 for bikes and every kit piece. The tyre wall pieces have a high-detail stack (65k per 3 tyres) and a light wall (30k per 2.4 m); use the light one, instanced.
4. **Instancing:** `layout.json` lists 351 placements (asset name, position, yaw). Rebuild them as prefabs; use GPU instancing for tyres, bales, fence panels, trees.
5. **Colliders and zones:** track surface mesh (`track_surface.fbx`) carries a `loose` vertex colour (0 packed to 1 loose); drive the sand grip and dust from it. The physics core samples the same function analytically (`OvalTrack.SurfaceAt`).
6. **Lighting:** bake the site (sun + sky), lightmap the Rennstall, mill and tents.
7. **Dust, smoke, sparks:** particles; not built.

## Bikes at a glance

| Bike | Notes |
|---|---|
| SR2 (Rennate-style) | calibrated to museum photo ref11; ZT sport exhaust, patina, number plates, 2-speed hand shift, pedals. Wheel radius 0.30 m and wheelbase 1.15 m in the physics preset are estimates |
| RT 125/2 | calibrated to a 2ri.de side photo; telescopic fork with exposed springs, swing arm with telescopic dampers; wheelbase 1.212 m is photo-derived |
| S51 | calibrated to a near-orthographic photo (904 px/m), wheelbase 1.209 m; real shop logos draped on tank and covers; IFA seat diamond, pleated seat |

Each bike folder README lists parts, trims, checks and open issues. Rear lights and indicators were rebuilt with open profiles after the "grey ring" complaint.

## People (blender/humans)

- Generated with **MPFB 2.0.18** (GPL add-on) and the **CC0 MakeHuman asset packs** (skins, eyes, hair, everyday clothes). Re-download with `python3 blender/humans/tools/fetch_mpfb.py` (about 600 MB); the packs are not in the zips.
- `people.py`: `random_spec(seed)` -> plausible fest visitor; `build_person(spec)` -> rigged person (game-engine rig, bone names like the Unreal mannequin, Unity Humanoid maps). 24 crowd examples are exported.
- `gear.py`: rider kit derived from the body mesh (jacket with accent sleeves and collar, trousers, gloves, boots, open-face helmet with peak, goggles). Fits any body.
- `rider_bike.py`: IK pose (pelvis on seat, torso lean, hands to grips, feet to pegs/pedals) from measured landmarks of each bike; exports baked posed riders.
- Known limits: generic faces, no lip-sync or expressions wired, children not done, jacket accent edge ragged, boots show the foot shape, one static pose per bike. **Eichi and the 10-15 hero NPCs** are not made: plan is MPFB base plus hand-sculpt, or MetaHuman if you install Unreal (the Eichi reference photos and notes are in `media/images/eichi-reference/`).

## Rejected/changed along the way (so you do not redo it)

- Gray rear lights on all bikes -> fixed with open lens profiles. Tank and seat on the RT looked bad -> rebuilt as lofted bodies. Throttle off the bar and floating parts -> attach/bar-path code and the clip detector.
- Tyre tread looked like crude dents -> sharper profile and chevron blocks; sand looked pink -> darker, more orange tint; relaxation length in the tyre model destabilised the test rider -> kept near zero.
