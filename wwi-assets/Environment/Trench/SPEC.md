# Trench kit (modular, 4 x 4 m tiles)

Real-world basis (to be checked against sources before final art pass — values below are the design targets used by the script):
* Western Front fire trench: ~2 m deep, ~1.2 m wide at the floor, fire step ~0.5 m high, duckboards on the floor, revetment of
  timber planking / sheet iron on posts, parapet and parados built from sandbags (typical sandbag ~0.4 x 0.2 m).
* Sources used by the authoring session: https://en.wikipedia.org/wiki/Trench (general layout: fire bays, traverses, communication
  trenches), https://en.wikipedia.org/wiki/Duckboard , https://en.wikipedia.org/wiki/Sandbag .
  (Dimensions here are design values consistent with these descriptions, not measurements from a drawing.)

Tile grid: 4 x 4 m, channel 1.2 m wide, floor at z = -2.0 (top of ground at z = 0), +Y is the enemy side (parapet 3 bags high),
-Y side parados 2 bags high.

Modules: trench_straight, trench_corner, trench_t, trench_cross, trench_end, plus sandbag_wall_straight / sandbag_wall_corner,
wire_entanglement, shell_crater, ladder, crate_stack. Each FBX has `COL_*` boxes and `ATT_Snap_*` sockets where channels leave the tile.
