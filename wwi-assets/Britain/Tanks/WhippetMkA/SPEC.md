# British Medium Mark A "Whippet" (1917-18)

Procedural bpy build (`build_whippet.py`, reuses helpers of the Mark IV script) -> `export/Whippet_MkA.fbx`. +Y front, +X right, Z up, 1 unit = 1 m.

## Cited
| Item | Value | Source |
|---|---|---|
| Length | ~6.10 m (20 ft) | https://m.ww2db.com/vehicle_spec.php?q=T486 ; https://historynet.com/medium-mark-a-whippet/ |
| Width | 2.62 m (8 ft 7 in) | historynet (above) |
| Height | 2.62-2.74 m (sources differ: 8.59 ft vs 9 ft) | ww2db / historynet |
| Weight | ~14 t | https://tankmuseum.org/?p=1044 |
| Crew / armament | 3 / four .303 Hotchkiss MGs | tankmuseum.org |
Wikipedia infobox could not be fetched; figures above are from search snippets.

## ESTIMATES
Track path shape and height (1.2 m), hull half-width 0.92 m, engine bay/fighting compartment outlines, plate pitch 0.169 m, MG port positions, sprocket radius 0.28 m.
Model bounds 3.42 x 6.84 x 2.92 m: width/length include projecting MG barrels, height includes roof unditching beam (hull itself 2.74 m, track width 2.62 m).

## Stats / rig
10,388 tris (within 8k-20k target), 162 bones (76 plates/side), 4 MG bones, Hatch, Door_Rear, Sprocket_L/R, Beam; 11 ATT_* empties, 3 COL_* boxes.
Clips (re-import verified by fixed-vertex tracking): Track_Drive, Track_L, Track_R, Hatches_Open/Close, Gun_Recoil, Engine_Idle (tiny amplitude). Not tested in Unity.
