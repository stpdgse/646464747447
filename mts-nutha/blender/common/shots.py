import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, bpy
from lib import *
import render
def run(build, outdir, views=("q3", "side", "front"), samples=32, w=1400, h=900):
    import os
    w = int(os.environ.get('RW', w)); h = int(os.environ.get('RH', h)); samples = int(os.environ.get('RS', samples))
    reset(); build()
    render.setup(samples=samples)
    sc = bpy.context.scene; sc.render.resolution_x = w; sc.render.resolution_y = h
    V = {"q3": ((2.4, -2.6, 1.2), (0.62, 0, 0.42), 55), "q3b": ((-1.7, 2.3, 1.1), (0.55, 0, 0.42), 55), "side": ((0.6, -3.2, 0.45), (0.6, 0, 0.42), 50),
         "front": ((3.6, 0.0, 0.65), (0.6, 0, 0.5), 38), "rear": ((-3.0, 0.0, 0.7), (0.6, 0, 0.5), 38), "top": ((0.6, 0, 3.2), (0.6, 0, 0.0), 50),
         "engine": ((1.2, -1.15, 0.45), (0.65, 0, 0.30), 70), "cockpit2": ((0.15, -0.95, 1.25), (0.82, 0, 0.84), 50), "rearq": ((-1.3, -1.4, 0.85), (0.1, 0, 0.45), 50), "rearl": ((-1.2, 1.5, 0.85), (0.1, 0, 0.45), 50), "cockpit3": ((0.05, -0.85, 1.25), (0.85, 0, 0.95), 50), "engine3": ((1.6, -0.9, 0.40), (0.68, 0, 0.32), 55), "tail": ((-1.0, -0.55, 0.60), (-0.35, 0, 0.55), 70), "front_l": ((2.0, -0.6, 0.95), (1.0, 0, 0.85), 70), "carb": ((0.15, -0.55, 0.80), (0.58, 0, 0.47), 70), "foot": ((1.7, -0.9, 0.35), (1.17, 0, 0.29), 60), "rearhub": ((-0.5, -0.8, 0.35), (0.05, 0, 0.28), 60), "cockpit": ((-0.3, -0.9, 1.15), (0.9, 0, 0.7), 45)}
    for v in views:
        for o in list(bpy.data.objects):
            if o.type == 'CAMERA': bpy.data.objects.remove(o)
        loc, tgt, lens = V[v]
        render.shot(f"{outdir}/{v}.png", loc, tgt, None, lens)
