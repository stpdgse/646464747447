import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, bpy
from lib import *
import render
def run(build, outdir, views=("q3", "side", "front"), samples=32, w=1400, h=900):
    reset(); build()
    render.setup(samples=samples)
    sc = bpy.context.scene; sc.render.resolution_x = w; sc.render.resolution_y = h
    V = {"q3": ((2.4, -2.6, 1.2), (0.62, 0, 0.42), 55), "q3b": ((-1.7, 2.3, 1.1), (0.55, 0, 0.42), 55), "side": ((0.6, -3.2, 0.45), (0.6, 0, 0.42), 50),
         "front": ((3.0, -0.4, 0.6), (0.6, 0, 0.42), 60), "rear": ((-2.5, -0.5, 0.8), (0.6, 0, 0.42), 55), "top": ((0.6, 0, 3.2), (0.6, 0, 0.0), 50),
         "engine": ((1.2, -1.15, 0.45), (0.65, 0, 0.30), 70), "cockpit": ((-0.3, -0.9, 1.15), (0.9, 0, 0.7), 45)}
    for v in views:
        for o in list(bpy.data.objects):
            if o.type == 'CAMERA': bpy.data.objects.remove(o)
        loc, tgt, lens = V[v]
        render.shot(f"{outdir}/{v}.png", loc, tgt, None, lens)
