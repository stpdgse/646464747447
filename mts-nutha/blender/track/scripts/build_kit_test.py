import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
from lib import *; import render, tk_mats, tk_props, random
reset(); rng = random.Random(3)
SCR = "/tmp/claude-0/s/222318570627/scratchpad/"
tk_props.fence("fence", 6.0, rng=rng)
for o in bpy.data.objects:
    if o.name.startswith("fence"): o.location.y += 3.0
b = tk_props.square_bale("bale", rng, loc=(0.0, 0.0, 0.18)); 
rb = tk_props.round_bale("rb", rng, loc=(-1.6, 0.0, 0.62), rot=(math.pi / 2, 0, 0))
tk_props.flag("fl", "chequer", (1.3, -0.3, 0), (0, 0, 0.3))
tk_props.flag_stand("rack", (2.0, 0.3, 0))
tk_props.ziel_gate("gate", 7.0, (3.5, 6.0, 0))
tk_props.marshal_post("mp", (-4.0, 2.0, 0))
print("tris", tris())
render.setup(samples=24)
fl = bpy.data.objects["floor"]; fl.data.materials.clear(); fl.data.materials.append(tk_mats.sand())
sc = bpy.context.scene; sc.render.resolution_x = 1400; sc.render.resolution_y = 800
render.shot(SCR + "tk_kit.png", (1.0, -5.5, 2.2), target=(0.5, 3.0, 1.2), lens=32)
