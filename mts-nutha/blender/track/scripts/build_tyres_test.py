import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
from lib import *; import render, tk_tyre, tk_mats, random
reset()
objs = tk_tyre.stack("hero", 3, random.Random(7), painted=False, lod=0, base=(-0.9, 0, 0))
objs += tk_tyre.stack("hero2", 4, random.Random(8), painted=True, lod=0, base=(0.0, 0, 0))
objs += tk_tyre.wall_segment("wall", 2.4, 3, random.Random(2), lod=1)
for o in bpy.data.objects:
    if o.name.startswith("wall"): o.location.x += 0.8; o.location.y -= 1.2
print("tris", tris())
render.setup(samples=24)
fl = bpy.data.objects["floor"]; fl.data.materials.clear(); fl.data.materials.append(tk_mats.sand())
sc = bpy.context.scene; sc.render.resolution_x = 1400; sc.render.resolution_y = 800
render.shot("/tmp/claude-0/s/222318570627/scratchpad/tk_tyres.png", (1.6, -2.4, 0.9), target=(0.1, -0.2, 0.35), ortho=None, lens=45)
