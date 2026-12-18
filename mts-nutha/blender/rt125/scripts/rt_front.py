import _path, math
from mathutils import Vector
from lib import *
from calib_rt import *
from rt_body import BLACK, CHROME

def helix_along(p0, p1, r, turns, per=14):
    d = (p1 - p0); L = d.length; d.normalize()
    u = d.orthogonal().normalized(); v = d.cross(u)
    pts = []
    for i in range(int(turns * per) + 1):
        a = 2 * math.pi * i / per; s = i / (turns * per)
        pts.append(p0 + d * (L * s) + u * (r * math.cos(a)) + v * (r * math.sin(a)))
    return pts

def build(col="Front"):
    ch = CHROME(); bk = BLACK(); out = []
    rub = mat("BlackRubber", (0.012, 0.012, 0.012), 0, 0.6)
    steel = mat("SpringSteel", (0.05, 0.05, 0.055), 0.9, 0.4)
    alu = mat("AluCast", (0.50, 0.50, 0.52), 0.85, 0.52)
    T0 = D(1066, 232); A = FRONT
    out.append(tube("steer_stem", [D(1050, 190), D(1082, 330)], 0.0125, 16, 2, mat_=ch, col=col, spline=False))
    out.append(tube("upper_yoke", [D(1066, 232, -0.098), D(1068, 236, 0.0), D(1066, 232, 0.098)], 0.0135, 16, 6, mat_=ch, col=col))
    out.append(tube("lower_yoke", [D(1098, 322, -0.092), D(1100, 326, 0.0), D(1098, 322, 0.092)], 0.0155, 16, 6, mat_=bk, col=col))
    for s in (-1, 1):
        y = 0.092 * s
        P = lambda t: Vector((T0.x + (A.x - T0.x) * t, y, T0.z + (A.z - T0.z) * t))
        out.append(tube(f"fork_stanchion_{s}", [P(0.0), P(0.44)], 0.0185, 20, 2, mat_=ch, col=col, spline=False))
        out.append(tube(f"fork_spring_{s}", helix_along(P(0.20), P(0.66), 0.0275, 15), 0.0033, 6, 2, mat_=steel, col=col, spline=False))
        out.append(tube(f"fork_slider_{s}", [P(0.66), P(1.0) + Vector((0, 0, 0.002))], 0.0225, 22, 2, mat_=ch, col=col, spline=False))
        out.append(cyl(f"fork_axle_lug_{s}", 0.0275, 0.016, P(1.0) + Vector((0, 0.020 * s, 0)), (math.pi / 2, 0, 0), 24, alu, col))
        out.append(cyl(f"fork_top_cap_{s}", 0.0215, 0.016, P(0.0) + Vector((0, 0, 0.008)), (0, 0, 0), 20, ch, col))
        # lamp ears / shell brackets
        out.append(tube(f"lamp_bracket_{s}", [P(0.07), P(0.07) + Vector((0.05, 0.0, 0.0)), D(1162, 250, 0.068 * s) + Vector((0.043, 0, 0))], 0.0072, 10, 6, mat_=bk, col=col))
    # front brake: full width drum with torque arm + cable lug
    out.append(tube("front_torque_arm", [FRONT + Vector((0, -0.060, 0)), FRONT + Vector((-0.06, -0.070, 0.07)), FRONT + Vector((-0.115, -0.092, 0.120))], 0.0062, 10, 8, mat_=ch, col=col))
    # headlamp (black shell, chrome rim, glass)
    c = D(1162, 246) + Vector((0.043, 0, 0))
    out.append(lathe("lamp_shell", [(0, -0.115), (0.040, -0.110), (0.060, -0.092), (0.069, -0.060), (0.072, -0.020), (0.073, 0.0), (0.0695, 0.004)], 64, bk, col, loc=c, rot=(0, math.pi / 2, 0)))
    out.append(lathe("lamp_ring", [(0.0690, -0.002), (0.0775, -0.002), (0.0790, 0.008), (0.0770, 0.020), (0.0705, 0.022), (0.0690, 0.014)], 64, ch, col, loc=c, rot=(0, math.pi / 2, 0)))
    out.append(lathe("lamp_lens", [(0, 0.022), (0.035, 0.0245), (0.060, 0.021), (0.0690, 0.014), (0.0690, 0.004), (0, 0.006)][::-1], 64, mat("Lens", (0.9, 0.95, 1.0), 0, 0.02, coat=1.0), col, loc=c, rot=(0, math.pi / 2, 0)))
    out.append(lathe("lamp_cluster", [(0, 0), (0.026, 0), (0.026, 0.010), (0, 0.010)], 32, mat("SpeedoCream", (0.74, 0.70, 0.55), 0, 0.5), col, loc=c + Vector((-0.045, 0, 0.0715)), rot=(0, 0.25, 0)))
    # handlebar, grips, levers, mirror
    b0 = D(1066, 212)
    for s in (-1, 1):
        pts = [Vector((b0.x - 0.002, 0.020 * s, b0.z + 0.010)), Vector((b0.x - 0.020, 0.12 * s, b0.z + 0.040)), Vector((b0.x - 0.070, 0.24 * s, b0.z + 0.036)), Vector((b0.x - 0.125, 0.325 * s, b0.z + 0.008)), Vector((b0.x - 0.140, 0.345 * s, b0.z - 0.004))]
        out.append(tube(f"handlebar_{s}", pts, 0.0112, 16, 10, mat_=ch, col=col))
        out.append(tube(f"grip_{s}", [Vector((b0.x - 0.128, 0.265 * s, b0.z + 0.012)), Vector((b0.x - 0.141, 0.352 * s, b0.z - 0.004))], 0.0165, 18, 2, mat_=rub, col=col, spline=False))
        lev = [Vector((b0.x - 0.100, 0.240 * s, b0.z + 0.040)), Vector((b0.x - 0.060, 0.262 * s, b0.z + 0.050)), Vector((b0.x - 0.018, 0.305 * s, b0.z + 0.032)), Vector((b0.x - 0.002, 0.335 * s, b0.z + 0.012))]
        out.append(tube(f"lever_{s}", lev, 0.0042, 10, 8, mat_=ch, col=col))
        out.append(sphere(f"lever_ball_{s}", 0.0078, lev[-1], seg=14, mat_=rub, col=col))
        out.append(cyl(f"perch_{s}", 0.0150, 0.044, Vector((b0.x - 0.100, 0.238 * s, b0.z + 0.036)), (math.pi / 2, 0, 0), 20, ch, col))
    out.append(cyl("bar_clamp", 0.019, 0.060, b0 + Vector((0, 0, 0.002)), (math.pi / 2, 0, 0), 20, ch, col))
    m0 = Vector((b0.x - 0.100, -0.320, b0.z + 0.018))
    out.append(tube("mirror_stalk", [m0, m0 + Vector((0.015, -0.020, 0.050)), m0 + Vector((0.025, -0.030, 0.090))], 0.0042, 10, 8, mat_=ch, col=col))
    out.append(sphere("mirror_head", 0.048, m0 + Vector((0.030, -0.038, 0.115)), (0.18, 1.0, 0.80), 28, ch, col, rot=(0, 0.3, 0)))
    return out
