import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
from lib import *; import render, tk_mats, tk_build
reset()
tk_build.control_trailer("trailer", (0, 0, 0))
tk_build.registration_tent("reg", (-6, -1, 0)); tk_build.inspection_tent("insp", (7, 0, 0))
print("tris", tris())
render.setup(samples=24); sc = bpy.context.scene; sc.render.resolution_x = 1600; sc.render.resolution_y = 900
fl = bpy.data.objects["floor"]; fl.data.materials.clear(); fl.data.materials.append(tk_mats.sand())
S = "/tmp/claude-0/s/222318570627/scratchpad/"
render.shot(S + "tk_b1.png", (-1.0, -11.0, 2.2), target=(0.5, 0, 1.4), lens=30)
render.shot(S + "tk_b2.png", (-6.0, -6.0, 2.0), target=(-6, 0, 1.0), lens=30)
