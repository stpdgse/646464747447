# Renault FT (FT-17) light tank, octagonal-turret type with 37 mm Puteaux

`build_renault_ft.py` (reuses Mark IV helper classes) -> `export/Renault_FT.fbx`. +Y front, +X right, Z up, 1 unit = 1 m.

## Cited (https://en.wikipedia.org/wiki/Renault_FT ; https://tankmuseum.org/?p=1047 ; https://m.ww2db.com/vehicle_spec.php?q=a294)
Length 5.00 m with tail (model 4.99), width 1.74 m (model 1.78), height 2.14 m (model 2.18), mass 6.5 t, crew 2 (driver + commander/gunner), fully rotating turret, 37 mm Puteaux SA 1918 or 8 mm Hotchkiss MG, armour 8-22 mm. Sources disagree on width (1.47 vs 1.74 m) - 1.74 used.

## ESTIMATES
Track path, plate pitch, track width 0.29 m, hull/turret outlines, rivet layout, idler/sprocket radii, tail-skid frame, door sizes. Berliet cast and round-turret variants and the MG-armed version are NOT built; only the octagonal 37 mm turret.

## Stats / rig
7,006 tris (below 8k hero target - flagged), 113 bones (52 plates/side), bones Hull, Turret, Gun, Cupola_Hatch, Door_L/R, Tail, Sprocket_L/R. 9 ATT_* and 4 COL_* objects.
Clips (re-import verified by vertex tracking): Track_Drive/L/R, Hatches_Open/Close, Turret_Traverse (+/-90 deg), Gun_Elevate, Gun_Recoil, Engine_Idle (very small). Not tested in Unity.
