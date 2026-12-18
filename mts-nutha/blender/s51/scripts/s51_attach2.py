import _path, math
from mathutils import Vector
from lib import *
from calib_s51 import *
from s51_body import FRAMEBLACK, RUBBER
import attach, bpy

def O(n): return bpy.data.objects[n]
def build(col="Mounts2"):
    out = []; fb = FRAMEBLACK()
    # front mud flap hangs from the front fender end; axle plates touch swing arm tubes (overlap by design)
    fl, fn, dd = attach.nearest(O("front_fender"), D(1262, 1030))
    for k, y in enumerate((-0.025, 0.025)):
        out.append(tube(f"flap_bracket_f{k}", [D(1266, 1040, y), fl + Vector((0, y * 0.4, 0)) - fn * 0.002], 0.0055, 8, 2, mat_=fb, col=col, spline=False))
    # reflector on the rear flap: bracket
    out.append(tube("reflector_bracket", [D(110, 776), D(110, 752)], 0.004, 8, 2, mat_=fb, col=col, spline=False))
    return out
