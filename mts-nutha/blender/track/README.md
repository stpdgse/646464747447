# Track kit (fest step 1)

Procedural props for the Mühlenring Nutha weekend, built with `bpy` (all scripts run with `python3 -I`). Units are metres, +Z up. Materials are procedural previews only; Unity rebuilds them with real textures.

| Asset | Script | Tris | Notes |
|---|---|---|---|
| Tyre stack (black / white-painted) | `tk_tyre.py` `stack` | 65k for 3 tyres (LOD0) | Real tread chevrons, bead and shoulder; mixed sizes 54–74 cm |
| Tyre wall 2.4 m | `tk_tyre.py` `wall_segment` | 30k (LOD1) | 3 high, about 45 % painted white. Use this for the track, not LOD0 |
| Fence 6 m | `tk_props.py` `fence` | 2k | Posts every 2 m, three sagging wires, pastel bunting |
| Hay bale, square | `square_bale` | 0.9k | Lumpy straw, twine bands |
| Hay bale, round | `round_bale` | 5.8k | Net wrap, lies on its side |
| Flag (chequered / coloured) | `flag` | 0.8k | Wooden stick, wavy cloth, UV for the checker |
| Marshal flag rack | `flag_stand` | 5k | Six flags in a red bucket |
| ZIEL gate | `ziel_gate` | 2.3k | Two posts with guy wires, bunting, black ZIEL board, street lamp |
| Marshal post | `marshal_post` | 6.4k | Roofed shelter, bench, flag rack, extinguisher, number board |
| Control trailer | `tk_build.py` `control_trailer` | 3k | White 6 m trailer, "Mühlen·Ring·Nutha" lettering, serving flap, steps, jacks, roof horns |
| Registration tent | `registration_tent` | 2k | 3x3 pavilion, table, papers, laptop, chairs, ANMELDUNG sign |
| Inspection tent | `inspection_tent` | 3k | 4x3 pavilion, bench, tool wall, ramp, dB meter, ABNAHME sign |
| Rennstall | `rennstall` | 11k | 16x9 m brick hall; open stage end with truss, banner, PA, lights; bar lean-to with taps, shelves, fridge, kegs, beer benches |

`build_scene.py` (track) and `build_scene2.py` (fest ground) composes the preview scene (`previews/kit_*.png`). `export.py` writes `export/*.blend` and `*.fbx` (git-ignored, regenerate with `python3 -I scripts/export.py`).

Known limits: the tyre tread is real geometry only at LOD0. The sand and grass in the preview are flat procedural planes, not the final track.
Step 2 (buildings) is done. Rennstall details (window count, roof shape, stage position) are generic, not measured from photos. Next: step 3 (caravans, vans, tents, camp furniture, food stand).
