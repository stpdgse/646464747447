"""Final pass: everything that must sit ON a surface or be bolted to something is placed here after all bodies exist."""
import os, sys, math
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "common"))
import bpy
from mathutils import Vector
from lib import *
from calib import *
import attach

def O(n): return bpy.data.objects[n]
def helix_along(p0, p1, r, turns, per=14):
    d = (p1 - p0); L = d.length; d.normalize(); u = d.orthogonal().normalized(); v = d.cross(u)
    return [p0 + d * (L * i / (turns * per)) + u * (r * math.cos(2 * math.pi * i / per)) + v * (r * math.sin(2 * math.pi * i / per)) for i in range(int(turns * per) + 1)]

def build(col="Mounts"):
    out = []
    rub = mat("MountRubber", (0.02, 0.02, 0.02), 0, 0.7); brass = mat("Brass", (0.75, 0.55, 0.2), 1.0, 0.3); chrome = mat("Chrome")
    steel = mat("SteelZinc"); fuel = mat("FuelLine", (0.85, 0.82, 0.55), 0, 0.25); black = mat("BlackRubber")
    tank = O("tank"); spine = O("spine")
    # rubber tank mounts spine -> tank
    for k, a in enumerate([1230, 1160, 1100]):
        sl, sn, sd = attach.nearest(spine, D(a, 300))
        tl, tn, td = attach.nearest(tank, sl)
        out.append(tube(f"tank_mount_{k}", [sl - sn * 0.002, tl - tn * 0.002], 0.009, 12, 2, mat_=rub, col=col, spline=False))
    # fuel tap on the tank belly (left), line to the carb bowl
    loc, nor = attach.hit(tank, (D(1170, 330).x, 0.045, 0.30), (0, 0, 1))
    if loc is not None:
        out.append(cyl("fuel_tap_body", 0.0085, 0.030, loc + Vector((0, 0, -0.012)), (0, 0, 0), 14, brass, col))
        out.append(tube("fuel_tap_lever", [loc + Vector((0, 0.006, -0.022)), loc + Vector((0.020, 0.036, -0.030))], 0.0028, 8, 4, mat_=brass, col=col, spline=False))
        out.append(sphere("fuel_tap_knob", 0.0065, loc + Vector((0.020, 0.036, -0.030)), seg=10, mat_=black, col=col))
        bl, bn, bd = attach.nearest(O("float_bowl"), D(1060, 500, 0.03))
        out.append(tube("fuel_line", [loc + Vector((0, 0, -0.028)), D(1110, 440, 0.040), D(1070, 480, 0.035), bl - bn * 0.002], 0.0030, 8, 12, mat_=fuel, col=col))
    # bolts / rivets / screws placed on the real panel surfaces
    for s in (1, -1):
        side = -1 if s == 1 else 1
        panel = O(f"lower_box_{s}")
        for k, (bx, bz) in enumerate([(520, 575), (700, 632), (820, 600), (850, 560)]):
            p = D(bx, bz); l, n = attach.hit(panel, (p.x, side * 0.30, p.z), (0, -side, 0))
            if l is not None:
                b = cyl(f"lower_box_bolt_{s}_{k}", 0.0048, 0.005, l + n * 0.0005, (0, 0, 0), 6, steel, col); attach.orient_z(b, n); out.append(b)
        tw = O("seat_tower")
        for k, (bx, bz) in enumerate([(700, 292), (760, 330), (800, 400)]):
            p = D(bx, bz); l, n = attach.hit(tw, (p.x, side * 0.30, p.z), (0, -side, 0))
            if l is not None:
                b = cyl(f"tower_rivet_{s}_{k}", 0.0036, 0.004, l + n * 0.0004, (0, 0, 0), 8, steel, col); attach.orient_z(b, n); out.append(b)
    cc = O("clutch_cover"); import engine as eng
    for i in range(6):
        a = i * math.pi / 3 + 0.3
        px, pz = eng.CRANK.x + 0.012 + 0.074 * math.cos(a), eng.CRANK.z + 0.004 + 0.062 * math.sin(a)
        l, n = attach.hit(cc, (px, -0.30, pz), (0, 1, 0))
        if l is not None:
            b = cyl(f"cover_screw_{i}", 0.0042, 0.004, l + n * 0.0004, (0, 0, 0), 6, chrome, col); attach.orient_z(b, n); out.append(b)
    # saddle springs between the seat rails and the saddle underside
    sd = O("saddle_top")
    for s in (-1, 1):
        for k, (a, b, r_, t_) in enumerate([(838, 150, 0.017, 5.5), (690, 150, 0.0125, 5.5)]):
            pr = attach.nearest(O(f"seat_rail_{s}"), D(a, b, 0.052 * s))[0]
            l, n = attach.hit(sd, (pr.x, pr.y, pr.z - 0.002), (0, 0, 1))
            if l is not None and (l - pr).length > 0.012:
                out.append(tube(f"seat_spring_{s}_{k}", helix_along(pr, l, r_, t_), 0.0021, 6, 2, mat_=steel, col=col, spline=False))
    # tail lamp on the fender surface
    fl, fn = attach.hit(O("rear_fender"), (-0.9, 0.004, 0.452), (1, 0, 0.01))
    if fl is not None:
        out.append(lathe("tail_housing", [(0, 0), (0.026, 0), (0.030, 0.008), (0.030, 0.030), (0.022, 0.044), (0, 0.048)], 32, chrome, col, loc=fl + Vector((0.004, 0, 0)), rot=(0, -math.pi / 2, 0)))
        out.append(lathe("tail_lens", [(0, 0.046), (0.022, 0.044), (0.027, 0.036), (0, 0.040)][::-1], 32, mat("TailLens", (0.6, 0.02, 0.02), 0, 0.1, emit=(0.5, 0, 0)), col, loc=fl + Vector((0.004, 0, 0)), rot=(0, -math.pi / 2, 0)))
    # number plates: brackets to the rear fender / bar clamp
    if "plate_rear_1" in bpy.data.objects:
        for s in (-1, 1):
            c = REAR + Vector((-0.040, 0, 0.205))
            for k in (-1, 1):
                p = Vector((c.x + 0.07 * k, 0.1005 * s, c.z - 0.01))
                fl2, fn2, dd = attach.nearest(O("rear_fender"), p)
                out.append(tube(f"plate_bracket_{s}_{k}", [p, fl2 - fn2 * 0.002], 0.0035, 8, 2, mat_=steel, col=col, spline=False))
        pc = O("bar_clamp").location.copy(); pl_, pn_, pd_ = attach.nearest(O("plate_front"), pc)
        out.append(tube("plate_bracket_front", [pc, pl_ - pn_ * 0.002], 0.0045, 10, 2, mat_=steel, col=col, spline=False))
    return out
