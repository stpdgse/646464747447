"""Nutha race trim for the S51: no lamps/indicators/mirrors/speedo/horn/rack/stand, oval number plates (fender sides + front), tank mat."""
import _path, math, bpy, fnmatch
from mathutils import Vector
from lib import *
from calib_s51 import *
import attach, plates

NUMBER = "48"
REMOVE = ["lamp_*", "speedo_*", "front_ind_*", "ind_stalk_*", "rear_ind_*", "bracket_rear_ind_*", "tail_*", "bracket_tail_housing", "horn_*", "mirror_*", "rack_*", "stand_*", "rear_reflector", "reflector_bracket"]

def apply(number=None, col="Race"):
    number = number or NUMBER
    for ob in list(bpy.data.objects):
        if any(fnmatch.fnmatch(ob.name, p) for p in REMOVE): bpy.data.objects.remove(ob, do_unlink=True)
    steel = mat("SteelZinc"); O = bpy.data.objects; out = []
    for s in (-1, 1):
        c = REAR + Vector((-0.062, 0.0, 0.205)); c.y = 0.090 * s
        p, t = plates.plate_oval(f"plate_rear_{s}", 0.30, 0.21, c, number, s, col); out += [p, t]
        for k in (-1, 1):
            q = Vector((c.x + 0.07 * k, 0.090 * s, c.z - 0.005)); fl, fn, dd = attach.nearest(O["rear_fender"], q)
            out.append(tube(f"plate_bracket_{s}_{k}", [q, fl - fn * 0.002], 0.0035, 8, 2, mat_=steel, col=col, spline=False))
    c = D(1395, 462)
    p, t = plates.plate_oval("plate_front", 0.25, 0.19, Vector((c.x + 0.02, 0.0, c.z + 0.02)), number, 'front', col, ground=(0.85, 0.85, 0.83)); out += [p, t]
    for s in (-1, 1):
        q = Vector((c.x + 0.02, 0.070 * s, c.z + 0.012)); best = None
        for nm in (f"fork_stanchion_{s}", f"fork_gaiter_{s}", "lower_yoke", "upper_yoke"):
            if nm in O:
                loc, nor, d = attach.nearest(O[nm], q)
                if best is None or d < best[0]: best = (d, loc, nor)
        if best: out.append(tube(f"plate_arm_{s}", [q, best[1] - best[2] * 0.002], 0.0055, 8, 2, mat_=steel, col=col, spline=False))
    m = plates.tank_mat(O["tank"], D(900, 480).x, 0.20, 0.080, col)
    if m: out.append(m)
    return out
