import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
import bpy, render, people, gear, math
bpy.ops.wm.read_factory_settings(use_empty=True); people.mpfb_boot.boot()
sp = people.random_spec(77, gender="m", age=0.5); sp.update(outfit=[], shoes=None, hat=None, hair="short02", muscle=0.6, weight=0.45, height=0.5)
arm, body = people.build_person(sp, "rider"); bpy.context.view_layer.update()
objs = gear.race_gear(arm, body)
print("GEAR", [(o.name, len(o.data.vertices)) for o in objs])
render.setup(samples=32, w=1200, h=1200)
S = "/home/user/646464747447/mts-nutha/blender/humans/previews/"
render.shot(S + "rider_front.png", (0.0, -3.0, 1.15), target=(0, 0, 0.9), lens=50)
