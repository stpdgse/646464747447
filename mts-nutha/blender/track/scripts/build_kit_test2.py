import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
from lib import *; import render, tk_mats, tk_props, random
reset(); rng = random.Random(3)
SCR = "/tmp/claude-0/s/222318570627/scratchpad/"
tk_props.ziel_gate("gate", 7.0, (0, 0, 0))
tk_props.marshal_post("mp", (6.5, -1.0, 0))
tk_props.round_bale("rb", rng, loc=(-5.0, -2.0, 0.62), rot=(math.pi/2, 0, 0.5))
tk_props.square_bale("b1", rng, loc=(-3.5, -2.0, 0.18)); tk_props.square_bale("b2", rng, loc=(-3.5, -2.0, 0.54), rot=(0,0,0.15))
render.setup(samples=24)
fl = bpy.data.objects["floor"]; fl.data.materials.clear(); fl.data.materials.append(tk_mats.sand())
sc = bpy.context.scene; sc.render.resolution_x = 1400; sc.render.resolution_y = 800
render.shot(SCR + "tk_gate.png", (1.5, -9.0, 2.0), target=(0.8, 0, 2.2), lens=28)
render.shot(SCR + "tk_marshal.png", (4.5, -4.5, 1.4), target=(6.5, -1.0, 1.0), lens=35)
