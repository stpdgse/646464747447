# SMS Emden (1908, Dresden-class light cruiser, Germany)

`build_emden.py` (hull/rig pattern from the V-class script) -> `export/SMS_Emden.fbx`. +Y bow, +X starboard, Z up, waterline z=0, origin amidships.

## Cited (https://en.wikipedia.org/wiki/SMS_Emden ; https://en.wikipedia.org/wiki/Dresden-class_cruiser - read via a fetch subagent report, partly model-summarised, so treat as lightly verified)
Length 118.3 m (model 119.2 incl. rudder/props overhang), beam 13.5 m (model 13.4), draft 5.53 m (model 5.58), displacement 3,664 t / 4,268 t full load (not in mesh), 3 funnels, 2 pole masts, 10 x 10.5 cm SK L/40 single mounts (2 forecastle side by side, 3 + 3 broadside, 2 aft side by side - modelled exactly so), 8 x 5.2 cm SK L/55 (positions estimated), 2 x 45 cm torpedo tubes below the waterline (only the hull ports are modelled; torpedo count disagrees between pages: 4 vs 5), twin screws, speed 23.5-24 kn, armoured deck up to 80 mm (not modelled).

## ESTIMATES
Hull lines (scaled from the V-class lines: not Emden's real sections), freeboard/deck height 3.4 m, funnel height 11.5 m, bridge and deckhouse shapes, mast heights (34 m foremast), boat placement, gun mount shapes (generic shield mounts), propeller size. The dummy fourth funnel used during the Indian Ocean raid is not modelled.

## Stats / rig
4,708 tris (below hero target - flagged). Bones: Root, 10 x Turn_/Barrel_, Rudder, Propeller_L/R. Clips (re-import verified by vertex tracking): Prop_Spin, Rudder_Left/Right, Guns_Traverse_Left/Right, Guns_Elevate, Guns_Recoil. 16 ATT_*, 1 COL box. Not tested in Unity.
