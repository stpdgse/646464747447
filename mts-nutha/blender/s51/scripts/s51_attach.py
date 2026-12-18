import _path, math
from mathutils import Vector
from lib import *
from calib_s51 import *
from s51_body import FRAMEBLACK, CHROME, RUBBER
import attach, bpy

def O(n): return bpy.data.objects[n]
def nearest_of(names, p):
    best = None
    for n in names:
        if n in bpy.data.objects:
            loc, nor, d = attach.nearest(O(n), p)
            if best is None or d < best[0]: best = (d, n, loc, nor)
    return best
def helix_along(p0, p1, r, turns, per=14):
    d = (p1 - p0); L = d.length; d.normalize(); u = d.orthogonal().normalized(); v = d.cross(u)
    return [p0 + d * (L * i / (turns * per)) + u * (r * math.cos(2 * math.pi * i / per)) + v * (r * math.sin(2 * math.pi * i / per)) for i in range(int(turns * per) + 1)]

def build(col="Mounts"):
    out = []; fb = FRAMEBLACK(); ch = CHROME(); rub = mat("MountRubber", (0.02, 0.02, 0.02), 0, 0.7); steel = mat("SteelZinc", (0.55, 0.56, 0.58), 1.0, 0.3)
    brass = mat("Brass", (0.75, 0.55, 0.2), 1.0, 0.3); fuel = mat("FuelLine", (0.85, 0.82, 0.55), 0, 0.25); cable = mat("CableBlack", (0.01, 0.01, 0.012), 0.2, 0.45)
    rails = [f"top_rail_{s}" for s in (-1, 1)]
    def link(name, p0, target_names, r=0.0065, m=None, sink=0.002):
        n = nearest_of(target_names, p0)
        if n: out.append(tube(name, [p0, n[2] - n[3] * sink], r, 8, 2, mat_=m or fb, col=col, spline=False))
    # tank: rubber mounts rails -> tank belly, seat: rubber studs rails -> seat pan
    for k, a in enumerate([1150, 1020, 900]):
        for s in (-1, 1):
            p = nearest_of([f"top_rail_{s}"], D(a, 605, 0.05 * s))[2]
            loc, nor, d = attach.nearest(O("tank"), p + Vector((0, 0, 0.02)))
            out.append(tube(f"tank_mount_{s}_{k}", [p + Vector((0, 0, 0.004)), loc - nor * 0.002], 0.008, 12, 2, mat_=rub, col=col, spline=False))
    for k, a in enumerate([760, 560, 380]):
        for s in (-1, 1):
            p = nearest_of([f"top_rail_{s}"], D(a, 617, 0.058 * s))[2]
            loc, nor, d = attach.nearest(O("seat_pan"), p + Vector((0, 0, 0.02)))
            out.append(tube(f"seat_stud_{s}_{k}", [p + Vector((0, 0, 0.004)), loc - nor * 0.002], 0.0075, 12, 2, mat_=rub, col=col, spline=False))
    # side covers hang on brackets from the frame tubes
    for s in (-1, 1):
        cov = O(f"side_cover_{s}")
        for k, (a, b) in enumerate([(780, 660), (900, 790), (740, 840)]):
            p = D(a, b, 0.066 * s)
            link(f"cover_bracket_{s}_{k}", p, [f"seat_stay_{s}", f"top_rail_{s}", "down_tube", f"swing_arm_{s}"], 0.0055)
    # fenders: front on the fork sliders, rear on the rails / seat stays; mud flap to the rear fender
    for s in (-1, 1):
        for k, yy in enumerate([700, 850]):
            p = D(1440 + 0 * k, yy, 0.088 * s); p = D(__import__("s51_frame").AX(yy), yy, 0.088 * s)
            fl, fn, dd = attach.nearest(O("front_fender"), p)
            out.append(tube(f"ffender_bracket_{s}_{k}", [p, fl - fn * 0.002], 0.0065, 10, 2, mat_=fb, col=col, spline=False))
        for k, a in enumerate([620, 480, 360]):
            p = nearest_of([f"top_rail_{s}", f"shock_post_{s}"], D(a, 640, 0.06 * s))[2]
            fl, fn, dd = attach.nearest(O("rear_fender"), p)
            out.append(tube(f"rfender_bracket_{s}_{k}", [p, fl - fn * 0.002], 0.0065, 10, 2, mat_=fb, col=col, spline=False))
    fl, fn, dd = attach.nearest(O("rear_fender"), D(160, 760))
    out.append(tube("flap_bracket_0", [D(150, 744, 0.04), fl - fn * 0.002], 0.006, 8, 2, mat_=fb, col=col, spline=False))
    out.append(tube("flap_bracket_1", [D(150, 744, -0.04), fl - fn * 0.002], 0.006, 8, 2, mat_=fb, col=col, spline=False))
    # tail light + rear indicators on stalks to the rear fender
    for nme in ["tail_housing", "rear_ind_housing_-1", "rear_ind_housing_1"]:
        o = O(nme); c = o.location.copy(); nn = nearest_of(["top_rail_-1", "top_rail_1", "rack_rail_-1", "rack_rail_1", "rear_fender", "rear_flap"], c)
        out.append(tube(f"bracket_{nme}", [c + Vector((-0.01, 0, 0)), nn[2] - nn[3] * 0.002], 0.008, 10, 2, mat_=fb, col=col, spline=False))
    # lamp, indicators, speedometer, horn on brackets to the yokes / fork
    ls = O("lamp_shell")
    for s in (-1, 1):
        p = D(__import__("s51_frame").AX(522), 522, 0.088 * s)
        ll, ln, ld = attach.nearest(ls, p)
        out.append(tube(f"lamp_bracket_{s}", [p, ll - ln * 0.002], 0.0085, 10, 2, mat_=fb, col=col, spline=False))
        ih = O(f"front_ind_housing_{s}"); ic = ih.location.copy(); ll2, ln2, ld2 = attach.nearest(ls, ic)
        out.append(tube(f"ind_stalk_{s}", [ic, ll2 - ln2 * 0.002], 0.006, 10, 2, mat_=fb, col=col, spline=False))
    sp = O("speedo_housing"); sc = sp.location.copy(); n = nearest_of(["upper_yoke", "steer_stem", "head_tube"], sc)
    out.append(tube("speedo_bracket", [sc, n[2] - n[3] * 0.002], 0.010, 10, 2, mat_=fb, col=col, spline=False))
    hh = O("horn_dome"); hc = hh.location.copy(); n = nearest_of(["fork_stanchion_-1", "fork_gaiter_-1", "lower_yoke"], hc)
    out.append(tube("horn_bracket", [hc, n[2] - n[3] * 0.002], 0.008, 10, 2, mat_=fb, col=col, spline=False))
    # fuel tap under the tank + line (via amber filter) to the carb bowl
    loc, nor = attach.hit(O("tank"), (D(1020, 660).x, 0.060, 0.1), (0.0, 0.0, 1))
    if loc is not None:
        out.append(cyl("fuel_tap", 0.0115, 0.034, loc + Vector((0, 0, -0.014)), (0, 0, 0), 16, brass, col))
        out.append(tube("fuel_tap_lever", [loc + Vector((0, 0.006, -0.026)), loc + Vector((-0.020, 0.040, -0.034))], 0.0028, 8, 4, mat_=brass, col=col, spline=False))
        ff = O("fuel_filter"); fc = ff.location + Vector((0, 0, 0.040))
        out.append(tube("fuel_line_up", [loc + Vector((0, 0, -0.030)), D(1000, 720, 0.050), fc], 0.0032, 8, 12, mat_=fuel, col=col))
        bl, bn, bd = attach.nearest(O("carb_bowl"), ff.location + Vector((0, 0.03, 0)))
        out.append(tube("fuel_line_down", [ff.location, ff.location + Vector((0.0, 0.030, -0.02)), bl - bn * 0.002], 0.0032, 8, 10, mat_=fuel, col=col))
    # cables: throttle (right grip -> carb), brake (right lever -> front drum), clutch (left lever -> gearbox)
    pr = O("perch_-1").location if False else None
    def cab(name, pts, r=0.0027): out.append(tube(name, pts, r, 8, 12, mat_=cable, col=col))
    lev_r = O("lever_-1"); lev_l = O("lever_1")
    sc = O("steer_stem")
    cab("cable_brake", [D(1190, 330, -0.040), D(1236, 420, -0.100), D(1330, 600, -0.104), D(1440, 800, -0.104), FRONT + Vector((-0.075, -0.088, 0.085))])
    cp = D(962, 800)
    cab("cable_throttle", [D(1170, 336, -0.075), D(1215, 420, -0.050), D(1150, 560, -0.045), D(1020, 690, -0.040), D(970, 760, -0.020), cp + Vector((0, 0, 0.070))], 0.0024)
    cab("cable_clutch", [D(1170, 336, 0.075), D(1215, 420, 0.060), D(1180, 560, 0.090), D(1060, 700, 0.090), D(1000, 900, 0.085)], 0.0030)
    # stand pivot links to the lower body; shock top brackets to the rails
    for s in (-1, 1):
        n = nearest_of(["lower_body"], D(850, 1088, 0.165 * s)); out.append(tube(f"stand_bracket_{s}", [D(850, 1088, 0.165 * s), n[2] - n[3] * 0.002], 0.008, 8, 2, mat_=steel, col=col, spline=False))
        up = D(558, 646, 0.150 * s); n = nearest_of([f"top_rail_{s}"], up); out.append(tube(f"shock_bracket_{s}", [up, n[2] - n[3] * 0.002], 0.008, 8, 2, mat_=fb, col=col, spline=False))
    # muffler hanger to the swing-arm bracket, chain guard to the swing arm
    ec = O("exhaust_clamp"); n = nearest_of(["swing_brace_-1", "swing_arm_-1", "shock_post_-1", "lower_body"], D(560, 1020, -0.102))
    out.append(tube("exhaust_hanger", [D(560, 1034, -0.102), n[2] - n[3] * 0.002], 0.0065, 8, 2, mat_=steel, col=col, spline=False))
    n2 = nearest_of(["swing_arm_1"], D(560, 936, 0.100))
    out.append(tube("chain_guard_bracket", [D(560, 936, 0.098), n2[2] - n2[3] * 0.002], 0.0065, 8, 2, mat_=fb, col=col, spline=False))
    return out
