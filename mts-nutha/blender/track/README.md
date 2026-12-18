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
| Caravan | `tk_camp.py` `caravan` | 4.1k | Lofted rounded body, stripe, windows, door, awning on poles, drawbar, jockey wheel, jacks |
| Van | `van` | 4.4k | T4-style high-roof panel van, roof rack and box, recolourable |
| Dome tent | `dome_tent` | 0.7k | Fly, door panel, guy lines and pegs, recolourable |
| Camp set | `camp_set`, `cooler`, `camp_chair` | 0.8k+ | Table with benches, cans, plate, cooler, folding chair |
| Grill, fire bowl, gas bottle | `kettle_grill`, `fire_bowl`, `gas_bottle` | 1.8k | Kettle grill with lid, fire bowl with charcoal |
| Beer crates | `beer_crates` | 1.8k | Stackable red crates with bottles |
| Food stand | `food_stand` | 3.6k | Sales hut (BRATWURST / POMMES), flap awning, grill with sausages, menu board, fridge, gas bottle |
| Toilet row | `tk_misc.py` `toilet_row` | 0.5k each | Portable toilets in four colours, vents, lock indicator, wash station |
| Crowd barrier | `crowd_barrier` | 0.4k per 2 m | Steel Absperrgitter panels with feet |
| Signs | `road_sign`, `speed_sign` | 0.1k | FAHRERLAGER / PARKEN boards (text auto-fits), 10 km/h disc |
| Entrance | `entrance_gate` | 2k | Two ticket booths, red/white barrier pole, EINTRITT banner |
| Tractor | `tractor` | 1.5k | Green tractor with cab, big rear wheels |
| Ambulance | `ambulance` | 4.5k | Van with orange stripe, cross, blue light bar |
| Bike trailer | `bike_trailer` | 1.5k | Deck, rails, ramp, wheels, drawbar |
| Generator, light mast, bin, parasol, info board | same names | 0.3k to 2k | Floodlight mast with four lamps, ZEITPLAN board |

`build_scene4.py` composes the entrance, parking and utilities preview (`previews/entrance_*.png`). `build_scene3.py` composes the camp preview (`previews/camp_*.png`). `build_scene.py` (track) and `build_scene2.py` (fest ground) composes the preview scene (`previews/kit_*.png`). `export.py` writes `export/*.blend` and `*.fbx` (git-ignored, regenerate with `python3 -I scripts/export.py`).

Known limits: the tyre tread is real geometry only at LOD0. The sand and grass in the preview are flat procedural planes, not the final track.
Steps 2 (buildings), 3 (camp) and 4 (utilities) are done. Rennstall details (window count, roof shape, stage position) are generic, not measured from photos. Van and caravan bodies are generic lofts, not copies of a real model. Not yet built: crowd people (needs the human pipeline), spectator grandstand, mill, real track mesh. Parking has no marked bays yet.
