import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
from lib import *; import render, tk_mats, tk_build
reset(); tk_build.rennstall("rs", (0, 0, 0))
print("tris", tris())
render.setup(samples=24); sc = bpy.context.scene; sc.render.resolution_x = 1600; sc.render.resolution_y = 900
fl = bpy.data.objects["floor"]; fl.data.materials.clear(); fl.data.materials.append(tk_mats.sand())
S = "/tmp/claude-0/s/222318570627/scratchpad/"
render.shot(S + "tk_h1.png", (-2.0, -24.0, 5.0), target=(0.0, 0, 2.5), lens=28)
render.shot(S + "tk_h2.png", (-23.0, -12.0, 4.0), target=(-10, 0, 2.0), lens=30)

