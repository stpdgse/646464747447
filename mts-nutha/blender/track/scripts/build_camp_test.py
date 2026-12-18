import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
from lib import *; import render, tk_mats, tk_camp, random
reset(); rng = random.Random(2)
tk_camp.caravan("cv1", (0, 0, 0)); tk_camp.caravan("cv2", (-7, 1, 0), color=(0.9, 0.9, 0.9), stripe=(0.15, 0.4, 0.2), awning=False); bpy.data.objects["cv2"].rotation_euler = (0, 0, 0.2)
tk_camp.van("van", (6.5, 0, 0)); tk_camp.dome_tent("tent", (-3, -6, 0)); tk_camp.dome_tent("tent2", (-6, -7, 0), (0.8, 0.5, 0.1), rot=0.5)
tk_camp.camp_set("set", (1.2, -4.8, 0)); tk_camp.kettle_grill("grill", (3.5, -4.6, 0)); tk_camp.fire_bowl("fire", (-0.2, -6.5, 0))
tk_camp.cooler("cool", (2.4, -6.4, 0)); tk_camp.beer_crates("crates", (4.4, -6.3, 0), 3, rng=rng); tk_camp.gas_bottle("gas", (4.9, -4.6, 0))
tk_camp.food_stand("food", (10, -4, 0))
print("tris", tris())
render.setup(samples=24); sc = bpy.context.scene; sc.render.resolution_x = 1600; sc.render.resolution_y = 900
fl = bpy.data.objects["floor"]; fl.data.materials.clear(); fl.data.materials.append(tk_mats.sand())
S = "/tmp/claude-0/s/222318570627/scratchpad/"
render.shot(S + "tk_c1.png", (-2, -17, 4.5), target=(1, -2, 1.0), lens=32)
render.shot(S + "tk_c2.png", (7, -13, 2.0), target=(7.5, -2, 1.2), lens=30)
