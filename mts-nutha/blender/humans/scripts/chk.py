import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
import bpy, mpfb_boot
bpy.ops.wm.open_mainfile(filepath="/tmp/claude-0/s/222318570627/scratchpad/mpfb/p1.blend"); mpfb_boot.boot()
for o in bpy.data.objects: print(o.name, o.type, tuple(round(x,2) for x in o.dimensions), tuple(round(x,2) for x in o.location), o.hide_render, o.hide_viewport, o.parent.name if o.parent else None, [m.type for m in o.modifiers])
