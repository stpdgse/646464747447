import _path, math
from mathutils import Vector
from lib import *
from calib_rt import *
from rt_body import BLACK, CHROME

def bellows(name, p0, p1, r, ridges, col, mat_):
    d = p1 - p0; L = d.length
    prof = [(0.0, 0.0)]
    n = ridges * 4
    for i in range(n + 1):
        t = i / n; z = L * t
        rr = r * (1.0 + 0.10 * math.sin(2 * math.pi * ridges * t)) if 0.04 < t < 0.96 else r * 0.9
        prof.append((rr, z))
    prof.append((0.0, L))
    ob = lathe(name, prof, 40, mat_, col, loc=p0, rot=(0, 0, 0))
    ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return ob

def build(col="Drive"):
    ch = CHROME(); bk = BLACK(); out = []
    rub = mat("BlackRubber", (0.012, 0.012, 0.012), 0, 0.6); alu = mat("AluCast", (0.50, 0.50, 0.52), 0.85, 0.52)
    steel = mat("SteelZinc", (0.55, 0.56, 0.58), 1.0, 0.3)
    # exhaust (right side, low): header + long tapered silencer
    path = [D(942, 562, -0.030), D(968, 612, -0.075), D(958, 690, -0.095), D(905, 758, -0.098), D(830, 784, -0.098), D(790, 782, -0.098)]
    out.append(tube("exhaust_header", path, 0.0185, 24, 12, mat_=ch, col=col))
    out.append(lathe("exhaust_flange", [(0.0185, 0), (0.026, 0), (0.026, 0.014), (0.0185, 0.014)], 8, steel, col, loc=D(942, 562, -0.030), rot=(math.radians(10), 0, 0)))
    x0 = D(790, 782, -0.098)
    prof = [(0, 0), (0.0185, 0), (0.0215, 0.020), (0.027, 0.090), (0.0305, 0.150), (0.0310, 0.420), (0.0295, 0.470), (0.0250, 0.560), (0.0200, 0.640), (0.0150, 0.715), (0.0125, 0.775), (0, 0.775)]
    out.append(lathe("exhaust_muffler", prof, 56, ch, col, loc=x0, rot=(0, -math.pi / 2, 0)))
    out.append(lathe("exhaust_seam", [(0.0305, 0.150), (0.0322, 0.150), (0.0322, 0.162), (0.0305, 0.162)], 56, ch, col, loc=x0, rot=(0, -math.pi / 2, 0)))
    out.append(lathe("exhaust_clamp", [(0.0312, 0.300), (0.0335, 0.300), (0.0335, 0.322), (0.0312, 0.322)], 40, steel, col, loc=x0, rot=(0, -math.pi / 2, 0)))
    out.append(tube("exhaust_hanger", [x0 + Vector((-0.31, 0, 0.032)), x0 + Vector((-0.31, 0.050, 0.090)), D(700, 700, -0.085)], 0.0060, 8, 6, mat_=bk, col=col))
    # final drive on the right: rubber chain case (bellows) + rear drum cover + torque arm
    out.append(bellows("chain_case", D(704, 652, -0.080), D(380, 655, -0.080), 0.046, 7, col, rub))
    out.append(lathe("rear_drum_cover", [(0, 0), (0.092, 0), (0.095, 0.004), (0.092, 0.012), (0.05, 0.016), (0, 0.018)][::-1], 64, alu, col, loc=REAR + Vector((0, -0.062, 0)), rot=(math.pi / 2, 0, 0)))
    out.append(tube("rear_brake_arm", [REAR + Vector((0, -0.088, 0)), REAR + Vector((-0.030, -0.092, -0.070)), REAR + Vector((-0.045, -0.094, -0.135))], 0.0062, 10, 8, mat_=ch, col=col))
    out.append(tube("rear_torque_rod", [REAR + Vector((0.01, -0.096, -0.02)), REAR + Vector((0.12, -0.100, -0.02)), REAR + Vector((0.30, -0.104, -0.01))], 0.0050, 8, 6, mat_=steel, col=col))
    return out
