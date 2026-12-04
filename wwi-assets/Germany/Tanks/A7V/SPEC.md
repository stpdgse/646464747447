# A7V Sturmpanzerwagen (Germany, 1918)

`build_a7v.py` (reuses Mark IV helpers) -> `export/A7V.fbx`. +Y front, +X right, Z up, 1 unit = 1 m.

## Cited (https://en.wikipedia.org/wiki/A7V ; https://tanks-encyclopedia.com/ww1/germany/sturmpanzerwagen_A7V.php)
Length 7.34 m, width ~3.1 m (sources: 3.0-3.1), height 3.3 m, battle weight ~31.5 t, crew 18 minimum (up to 25), 5.7 cm Maxim-Nordenfelt gun in front + 6 x 7.9 mm MGs. Model hull length ~7.27 m, hull+track width 2.9-3.1 m, height 3.37 m; bounds 4.72 x 8.82 x 3.37 include projecting gun/MG barrels (gun in front, MGs left/right/rear).

## ESTIMATES
Upper hull outline, cupola shape/position, track path (14.5 m loop, 66 plates/side, plate pitch 0.22 m), bogie wheel layout (decorative), MG port positions, sprocket radius 0.36 m, door/hatch sizes, exhaust placement. Interior/crew compartment not modelled.

## Stats / rig
12,344 tris, 145 bones. Bones: Hull, Gun, MG_L1/L2/R1/R2/B/F, Hatch_Roof, Hatch_Cupola, Door_Rear, Sprocket_L/R, plates.
Clips (re-import verified by vertex tracking for tracks/gun/recoil; hatch hinge vertex sits on its axis so tracking vertex stays put - hatch not separately proven): Track_Drive/L/R, Hatches_Open/Close, Gun_Elevate, Gun_Recoil, Engine_Idle. Not tested in Unity.
