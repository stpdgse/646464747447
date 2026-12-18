import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
from lib import *; import render, tk_mats, tk_misc
reset()
tk_misc.toilet_row("wc", (-9, 0, 0), 4); tk_misc.crowd_barrier("bar", (-4, -3, 0), 4)
tk_misc.road_sign("s1", "FAHRERLAGER", (-1, -2, 0), (1.3, 0.45)); tk_misc.road_sign("s2", "PARKEN", (1.5, -2, 0), (1.0, 0.45), (0.1, 0.4, 0.2)); tk_misc.speed_sign("sp", (3.2, -2, 0), "10")
tk_misc.entrance_gate("ent", (6, -2, 0)); tk_misc.tractor("tr", (-8, 5, 0)); tk_misc.ambulance("amb", (-2, 5, 0)); tk_misc.bike_trailer("bt", (3, 5, 0))
tk_misc.generator("gen", (6, 5, 0)); tk_misc.light_mast("lm", (8, 5, 0)); tk_misc.waste_bin("bin", (9.5, 5, 0)); tk_misc.parasol("pa", (11, 5, 0)); tk_misc.info_board("ib", (-6, -3, 0))
print("tris", tris())
render.setup(samples=24); sc = bpy.context.scene; sc.render.resolution_x = 1600; sc.render.resolution_y = 900
fl = bpy.data.objects["floor"]; fl.data.materials.clear(); fl.data.materials.append(tk_mats.sand())
S = "/tmp/claude-0/s/222318570627/scratchpad/"
render.shot(S + "tk_m1.png", (0, -16, 4.0), target=(0, 0, 1.2), lens=30)
render.shot(S + "tk_m2.png", (1, -9, 3.5), target=(1, 5, 1.2), lens=30)
