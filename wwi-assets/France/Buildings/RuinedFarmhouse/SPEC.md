# Ruined French farmhouse (enterable) — spec
No single surveyed building was used: all dimensions are **design values** typical of rural northern-French masonry houses, chosen for gameplay and human scale (not researched from a cited plan; flagged as estimates).
- Footprint 10.0 x 7.0 m, outer walls 0.5 m thick (stone ground floor, brick upper floor), partition 0.3 m.
- Ground-floor ceiling 2.6 m, first-floor slab at 2.85 m, eaves 5.45 m, ridge 7.5 m. Doors 0.95 x 2.05 m; windows 0.9 x 1.3 m with 0.9 m sills; stairs 15 risers (0.19 m) x 0.165 m treads, 0.95 m wide.
- Interior (1:1): west kitchen (table, 4 chairs, cast-iron range + chimney, dresser, water barrel), east room tiled (bed, wardrobe, rug, toppled furniture), stairs to a partly intact upper floor (bed, trunk, chest) over the west room; east side of the upper floor and roof collapsed, ragged wall crowns, rubble piles.
- Texture patterns added to tools/wwi_lib.py: 'brick' and 'stone' (256x256, 5-bit palette).
- Rig: Root, Door_Front, Door_Back, Door_Inner, Shutter_Front_L/R. Clips: Door_Front_Open, Door_Back_Open, Door_Inner_Open, Shutters_Open. 4,302 tris (below the 8k target — interior wall plaster, window glass/frames and roof tiles are a later detail pass). 52 COL_ box colliders (walls split around openings, floors, stairs), ATT_* spawn/cover/sniper/light/loot/smoke points.
- Damage-ready split parts: Walls_Ground, Walls_Upper, Floors, Stairs, Roof_Remnants, Furniture(_Upper), Rubble, doors/shutters.
