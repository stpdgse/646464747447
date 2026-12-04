# Škoda 30.5 cm Mörser M.11 (Austria-Hungary siege howitzer)

Procedural Blender/bpy build (`build_skoda305.py`) -> `export/Skoda_305_M11.fbx` (1 unit = 1 m, +Y = firing direction, Z up).

## Cited dimensions
| Item | Value | Source |
|---|---|---|
| Calibre | 305 mm | https://en.wikipedia.org/wiki/%C5%A0koda_305_mm_Model_1911 |
| Barrel length | 3.05 m (L/10) | same |
| Weight in action | 20,830 kg | same |
| Shell | 287 kg / 384 kg | same |
| Max range | 11,300 m | same |
| Crew | 15-17 | same; https://3dhistory.de/wordpress/photos/imperial-war-museum/czech-skoda-guns/skoda-30-5-cm-morser-m11/ |

## ESTIMATES (not verified - no source found)
Platform size (4.4 x 4.4 m), trunnion height (1.9 m), carriage/cheek/shield dimensions, bind elevation 55 deg, animation limits (+20/-12 deg elevation, +/-20 deg traverse), recoil stroke 0.55 m. Modelled barrel visible length is ~3.15 m (tube + breech block).
Real M.11 was broken into transport loads and fired from a prepared platform; this model is the emplaced configuration only.

## Stats
1,208 tris (below the 8k-20k hero target - flagged), 5 meshes, 6 ATT_* empties, 1 COL_Howitzer box, vertex AO + 6 x 256 px textures.
Bounds 4.9 x 4.8 x 3.76 m.

## Rig / clips
Bones Root > Carriage > Cradle > Barrel. Clips: Elevate, Depress, Traverse_Left, Traverse_Right, Fire_Recoil (re-import verified by fixed-vertex tracking; all move the barrel as expected).
Attachments: ATT_Muzzle, ATT_Breech, ATT_Crew_Loader, ATT_Crew_Layer, ATT_Shell_Hoist, ATT_Smoke. Not tested in Unity.
