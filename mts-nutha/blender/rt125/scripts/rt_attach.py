import _path, math
from mathutils import Vector
from lib import *
from calib_rt import *
from rt_body import BLACK, CHROME
import attach, bpy

def O(n): return bpy.data.objects[n]

def nearest_of(names, p):
    best = None
    for n in names:
        if n in bpy.data.objects:
            loc, nor, d = attach.nearest(O(n), p)
            if best is None or d < best[0]: best = (d, n, loc, nor)
    return best

def build(col="Mounts"):
    out = []; bk = BLACK(); ch = CHROME()
    rub = mat("MountRubber", (0.02, 0.02, 0.02), 0, 0.7); brass = mat("Brass", (0.75, 0.55, 0.2), 1.0, 0.3); fuel = mat("FuelLine", (0.85, 0.82, 0.55), 0, 0.25)
    tank = O("tank"); frame_names = ["top_tube", "tank_rail"]
    # rubber tank mounts: from the top tube up to the tank belly
    for k, (a, b) in enumerate([(1004, 410), (930, 428), (845, 440)]):
        p = D(a, b)
        loc, nor, dist = attach.nearest(tank, p + Vector((0, 0, 0.03)))
        out.append(tube(f"tank_mount_{k}", [Vector((p.x, 0.0, p.z)), loc - nor * 0.002], 0.011, 14, 2, mat_=rub, col=col, spline=False))
    # fuel tap on the tank belly (left), line to the carb bowl
    loc, nor = attach.hit(tank, (D(905, 410).x, 0.055, D(905, 410).z - 0.20), (0, 0, 1))
    if loc is not None:
        out.append(cyl("fuel_tap", 0.011, 0.034, loc + Vector((0, 0, -0.014)), (0, 0, 0), 16, brass, col))
        out.append(tube("fuel_tap_lever", [loc + Vector((0, 0.006, -0.026)), loc + Vector((-0.020, 0.036, -0.034))], 0.0028, 8, 4, mat_=brass, col=col, spline=False))
        cp_ = D(772, 548)
        bowl = O("carb_bowl"); bl, bn, bd = attach.nearest(bowl, cp_ + Vector((0.0, 0.07, -0.03)))
        out.append(tube("fuel_line", [loc + Vector((0, 0, -0.030)), D(880, 470, 0.075), D(800, 540, 0.070), bl - bn * 0.002], 0.0032, 8, 12, mat_=fuel, col=col))
    # air hose carb -> air-filter box, box strap to the top tube
    cp_ = D(772, 548); box = O("air_filter_box")
    bl, bn, bd = attach.nearest(box, cp_ + Vector((-0.06, 0, 0)))
    out.append(tube("air_hose", [cp_ + Vector((-0.040, 0, 0)), bl - bn * 0.003], 0.022, 20, 4, mat_=rub, col=col))
    top = attach.nearest(O("top_tube"), D(628, 500))
    ts = attach.nearest(box, top[0])
    out.append(tube("air_box_strap", [ts[0] - ts[1] * 0.002, top[0] - top[1] * 0.002], 0.009, 10, 2, mat_=ch, col=col, spline=False))
    # tail lamp on the rear fender (ray cast from behind onto the crown), small bracket
    fl, fn = attach.hit(O("rear_fender"), (-0.9, 0.004, 0.503), (1, 0, 0.01))
    if fl is not None:
        out.append(lathe("tail_housing", [(0, 0), (0.040, 0), (0.044, 0.012), (0.040, 0.034), (0.026, 0.048), (0, 0.052)], 40, bk, col, loc=fl + Vector((0.004, 0, 0)), rot=(0, -math.pi / 2, 0)))
        out.append(lathe("tail_lens", [(0, 0.050), (0.026, 0.048), (0.036, 0.040), (0, 0.044)][::-1], 40, mat("TailLens", (0.6, 0.02, 0.02), 0, 0.1, emit=(0.5, 0, 0)), col, loc=fl + Vector((0.004, 0, 0)), rot=(0, -math.pi / 2, 0)))
    # fender brackets: from the seat stays inwards/up to the rear fender underside
    for s in (-1, 1):
        for k, (a, b) in enumerate([(470, 458), (400, 462)]):
            p = D(a, b, 0.0); p.y = nearest_of([f"seat_stay_{s}"], D(a, b, 0.09 * s))[2].y
            ps = nearest_of([f"seat_stay_{s}"], D(a, b, 0.09 * s))[2]
            fl2, fnn, dd = attach.nearest(O("rear_fender"), ps)
            out.append(tube(f"fender_bracket_{s}_{k}", [ps, fl2 - fnn * 0.002], 0.0065, 10, 2, mat_=bk, col=col, spline=False))
    # tool-box lids on brackets to the nearest frame tube
    cands = [f"seat_tube_{-1}", f"seat_tube_{1}", "cradle_-1", "cradle_1", "swing_arm_-1", "swing_arm_1", "seat_stay_-1", "seat_stay_1", "top_tube"]
    for s in (-1, 1):
        lid = f"toolbox_lid_{s}"
        for k, (a, b) in enumerate([(615, 515), (672, 570)]):
            p = D(a, b, 0.108 * s)
            n = nearest_of([c for c in cands if (c.endswith(("-1", "_-1")) == (s < 0)) or c == "top_tube"], p)
            if n: out.append(tube(f"lid_bracket_{s}_{k}", [p, n[2] - n[3] * 0.002], 0.0055, 10, 2, mat_=bk, col=col, spline=False))
    return out
