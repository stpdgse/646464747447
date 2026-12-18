import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
import bpy, render, people, gear, math
bpy.ops.wm.read_factory_settings(use_empty=True); people.mpfb_boot.boot()
sp = people.random_spec(77, gender="m", age=0.5); sp.update(outfit=[], shoes=None, hat=None, hair="short02", muscle=0.6, weight=0.45, height=0.5)
arm, body = people.build_person(sp, "rider"); bpy.context.view_layer.update()
objs = gear.race_gear(arm, body)
cols = {"jacket": (1,0,0), "trousers": (0,1,0), "boots_l": (0,0,1), "boots_r": (0,0,1), "gloves_l": (1,1,0), "gloves_r": (1,1,0)}
for o in objs:
    if o.name in cols:
        m = bpy.data.materials.new(o.name+"_dbg"); m.diffuse_color = (*cols[o.name], 1); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*cols[o.name], 1)
        o.data.materials.clear(); o.data.materials.append(m)
for o in objs:
    vs = [o.matrix_world @ v.co for v in o.data.vertices]
    print("DIM", o.name, [round(min(v[i] for v in vs),2) for i in range(3)], [round(max(v[i] for v in vs),2) for i in range(3)])
render.setup(samples=16, w=900, h=1100)
render.shot("/tmp/claude-0/s/222318570627/scratchpad/dbg.png", (2.2, -2.2, 1.0), target=(0, 0, 0.85), lens=45)
