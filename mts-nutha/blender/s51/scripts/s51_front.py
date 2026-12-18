import _path, math
from mathutils import Vector
from lib import *
from calib_s51 import *
from s51_body import FRAMEBLACK, CHROME, RUBBER, PAINT
from s51_frame import AX
import attach

def bellows(name, p0, p1, r, ridges, col, mat_):
    d = p1 - p0; L = d.length; prof = [(0.0, 0.0)]; n = ridges * 4
    for i in range(n + 1):
        t = i / n; prof.append((r * (1.0 + 0.09 * math.sin(2 * math.pi * ridges * t)) if 0.02 < t < 0.98 else r * 0.92, L * t))
    prof.append((0.0, L))
    ob = lathe(name, prof, 36, mat_, col, loc=p0)
    ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return ob

def bar_pts(s):
    b = D(AX(331), 331)
    return [Vector((b.x - 0.003, 0.018 * s, b.z)), Vector((b.x - 0.020, 0.100 * s, b.z + 0.008)), Vector((b.x - 0.062, 0.210 * s, b.z + 0.008)), Vector((b.x - 0.100, 0.290 * s, b.z - 0.004)), Vector((b.x - 0.116, 0.322 * s, b.z - 0.012))]

def build(col="Front"):
    ch = CHROME(); fb = FRAMEBLACK(); rub = RUBBER(); out = []
    alu = mat("AluCast", (0.50, 0.50, 0.52), 0.85, 0.52)
    T = D(AX(331), 331)
    out.append(tube("steer_stem", [T, D(AX(528), 528)], 0.0125, 18, 2, mat_=ch, col=col, spline=False))
    out.append(tube("upper_yoke", [D(AX(433), 433, -0.088), D(AX(433), 433, 0.0), D(AX(433), 433, 0.088)], 0.0150, 16, 6, mat_=fb, col=col))
    out.append(tube("lower_yoke", [D(AX(522), 522, -0.088), D(AX(522), 522, 0.0), D(AX(522), 522, 0.088)], 0.0150, 16, 6, mat_=fb, col=col))
    for s in (-1, 1):
        y = 0.088 * s
        P = lambda yy: D(AX(yy), yy, y)
        out.append(tube(f"fork_stanchion_{s}", [P(425), P(610)], 0.0165, 20, 2, mat_=ch, col=col, spline=False))
        out.append(bellows(f"fork_gaiter_{s}", P(596), P(800), 0.0240, 11, col, rub))
        out.append(tube(f"fork_slider_{s}", [P(790), P(955)], 0.0205, 22, 2, mat_=ch, col=col, spline=False))
        out.append(cyl(f"fork_axle_lug_{s}", 0.0260, 0.014, P(955) + Vector((0, 0.018 * s, 0)), (math.pi / 2, 0, 0), 24, alu, col))
        out.append(cyl(f"fork_top_cap_{s}", 0.0190, 0.014, P(425) + Vector((0, 0, 0.004)), (0, 0, 0), 20, fb, col))
    # handlebar, grips, controls
    for s in (-1, 1):
        pts = bar_pts(s); pc = attach.bar_path(pts, 12)
        out.append(tube(f"handlebar_{s}", pts, 0.0112, 16, 12, mat_=ch, col=col))
        out.append(tube(f"grip_{s}", attach.bar_segment(pc, 0.70, 1.0, 10), 0.0165, 18, 2, mat_=rub, col=col, spline=False))
        out.append(sphere(f"grip_end_{s}", 0.0165, attach.bar_at(pc, 1.0)[0], seg=16, mat_=rub, col=col))
        pp, tan = attach.bar_at(pc, 0.58)
        out.append(tube(f"perch_{s}", attach.bar_segment(pc, 0.52, 0.64, 6), 0.0160, 18, 2, mat_=fb, col=col, spline=False))
        out.append(cyl(f"perch_lug_{s}", 0.0085, 0.020, pp + Vector((0.026, 0.0, 0.008)), (math.pi / 2, 0, 0), 14, fb, col))
        lev = [pp + Vector((0.026, 0.0, 0.008)), pp + Vector((0.058, 0.024 * s, 0.020)), pp + Vector((0.092, 0.070 * s, 0.010)), pp + Vector((0.104, 0.108 * s, -0.008))]
        out.append(tube(f"lever_{s}", lev, 0.0045, 10, 8, mat_=ch, col=col))
        out.append(sphere(f"knob_lever_{s}", 0.0085, lev[-1], seg=14, mat_=rub, col=col))
        if s < 0:
            out.append(tube("throttle_housing", attach.bar_segment(pc, 0.66, 0.72, 6), 0.0185, 18, 2, mat_=fb, col=col, spline=False))
        else:
            out.append(tube("switch_housing", attach.bar_segment(pc, 0.64, 0.71, 6), 0.0190, 18, 2, mat_=fb, col=col, spline=False))
        # long mirror stalk clamped to the bar, round mirror head
        mp, mt = attach.bar_at(pc, 0.40)
        top = mp + Vector((-0.030, 0.030 * s, 0.250))
        out.append(cyl(f"mirror_clamp_{s}", 0.0150, 0.020, mp, (math.pi / 2, 0, 0), 16, ch, col))
        hc = top + Vector((-0.004, 0.0, 0.034))
        out.append(tube(f"mirror_stalk_{s}", [mp, mp + Vector((-0.004, 0.004 * s, 0.090)), mp + Vector((-0.016, 0.016 * s, 0.180)), top, hc], 0.0042, 10, 8, mat_=ch, col=col))
        out.append(sphere(f"mirror_head_{s}", 0.052, hc, (0.20, 1.0, 0.82), 28, fb, col, rot=(0, 0.35, 0)))
    out.append(cyl("bar_clamp", 0.019, 0.060, T + Vector((0, 0, 0.002)), (math.pi / 2, 0, 0), 20, ch, col))
    # headlamp (chrome bezel, black shell, glass), speedometer housing, front indicators, horn
    c = D(1385, 458)
    out.append(lathe("lamp_shell", [(0, -0.085), (0.030, -0.082), (0.050, -0.070), (0.058, -0.045), (0.060, -0.015), (0.061, 0.0), (0.057, 0.004)], 64, fb, col, loc=c, rot=(0, math.pi / 2, 0)))
    out.append(lathe("lamp_ring", [(0.0570, -0.002), (0.0640, -0.002), (0.0655, 0.006), (0.0640, 0.016), (0.0590, 0.017), (0.0570, 0.011)], 64, ch, col, loc=c, rot=(0, math.pi / 2, 0)))
    out.append(lathe("lamp_lens", [(0, 0.018), (0.030, 0.0205), (0.052, 0.0185), (0.057, 0.011), (0.057, 0.004), (0, 0.006)][::-1], 64, mat("Lens", (0.9, 0.95, 1.0), 0, 0.02, coat=1.0), col, loc=c, rot=(0, math.pi / 2, 0)))
    out.append(lathe("speedo_housing", [(0, 0), (0.036, 0), (0.038, 0.004), (0.038, 0.046), (0.034, 0.054), (0, 0.056)], 40, fb, col, loc=D(1316, 346), rot=(0, math.pi / 2 + 0.45, 0)))
    out.append(lathe("speedo_face", [(0, 0.054), (0.030, 0.0535), (0.033, 0.050), (0, 0.052)][::-1], 40, mat("SpeedoWhite", (0.85, 0.85, 0.82), 0, 0.4), col, loc=D(1316, 346), rot=(0, math.pi / 2 + 0.45, 0)))
    for s in (-1, 1):
        ci = D(1352, 440, 0.098 * s)
        out.append(lathe(f"front_ind_housing_{s}", [(0, 0), (0.024, 0), (0.027, 0.008), (0.027, 0.028), (0.021, 0.038)], 32, fb, col, loc=ci, rot=(0, math.pi / 2, 0)))
        out.append(lathe(f"front_ind_lens_{s}", [(0, 0.038), (0.020, 0.037), (0.026, 0.032), (0, 0.035)][::-1], 32, mat("IndOrange", (0.9, 0.35, 0.02), 0, 0.15, emit=(0.6, 0.15, 0)), col, loc=ci, rot=(0, math.pi / 2, 0)))
    out.append(lathe("horn_dome", [(0, 0), (0.034, 0), (0.040, 0.012), (0.040, 0.034), (0.026, 0.046), (0, 0.050)], 40, fb, col, loc=D(1418, 572, -0.080), rot=(0, math.pi / 2, 0)))
    # front brake torque arm + cable lug
    out.append(tube("front_torque_arm", [FRONT + Vector((0, -0.058, 0)), FRONT + Vector((-0.040, -0.066, 0.045)), FRONT + Vector((-0.075, -0.088, 0.085))], 0.0055, 10, 8, mat_=ch, col=col))
    return out
