# Canon de 75 modèle 1897 (France)

`build_canon75.py` uses the shared `tools/field_gun_gen.py` (new `box_trail` option added for the single box-section trail) -> `export/Canon75M1897.fbx`. Ground z=0, +Y = muzzle. Rig: Carriage > Wheels, Upper (traverse) > Cradle (elevation) > Barrel (recoil) > Breech.

## Cited (https://en.wikipedia.com/wiki/75_mm_gun_M1897 ; https://www.historyofwar.org/articles/weapons_canon_de_75_mle_1897.html ; https://ordnancesociety.org.uk/wp-content/uploads/2016/11/wwi-french-artillery.pdf)
Calibre 75 mm; barrel ~2.69 m (L/36; other sources 2.59-2.72); hydro-pneumatic recoil, barrel recoil ~1.05 m; elevation -11 to +18 deg (original carriage; other sources differ: 0-40 deg, US M2 carriage -10/+45); in-action mass ~1,140 kg (the 1,544 kg figure belongs to travelling/US-adapted versions - mass is not in the mesh).

## ESTIMATES (nothing found in sources)
Wheel radius 0.65 m, track 1.50 m, trunnion height 1.05 m, trail length 2.30 m, shield 1.00 x 0.90 m, traverse +/-3 deg (the real carriage had a very small traverse; value unverified), box-trail section sizes. Seat/aiming-gear detail is generic (shared generator).

## Stats
2,598 tris (below hero target - flagged), 7 parts. Clips from the generator (Elevate, Depress, Traverse L/R, Fire_Recoil etc.). Not tested in Unity.
