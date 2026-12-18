import _path, math
from mathutils import Vector
from lib import *
from calib_s51 import *
from s51_body import FRAMEBLACK, CHROME, RUBBER
import attach

def AX(y): return 1236 + (y - 400) * 0.5207          # steering axis x (disp) at height y (disp)

def build(col="Frame"):
    fb = FRAMEBLACK(); ch = CHROME(); out = []
    out.append(tube("head_tube", [D(AX(440), 440), D(AX(525), 525)], 0.0245, 24, 2, mat_=fb, col=col, spline=False))
    for s in (-1, 1):
        y = 0.058 * s
        out.append(tube(f"top_rail_{s}", [D(AX(528), 528, y * 0.3), D(1272, 604, y * 0.6), D(1236, 642, y * 0.85), D(1190, 672, y), D(1120, 696, y), D(1020, 696, y), D(920, 662, y), D(840, 626, y), D(700, 619, y), D(500, 619, y), D(380, 616, y), D(292, 610, y)], 0.0125, 14, 8, mat_=fb, col=col))
        out.append(tube(f"seat_stay_{s}", [D(700, 620, y * 0.9), D(735, 740, 0.048 * s), D(770, 850, 0.048 * s), D(782, 886, 0.050 * s), D(800, 925, 0.108 * s)], 0.0125, 12, 8, mat_=fb, col=col))
        out.append(tube(f"shock_post_{s}", [D(482, 622, 0.090 * s), D(455, 780, 0.112 * s), D(428, 900, 0.128 * s), D(414, 975, 0.136 * s)], 0.0095, 10, 8, mat_=fb, col=col))
    out.append(tube("down_tube", [D(AX(522), 522), D(1306, 580), D(1278, 640), D(1224, 686)], 0.0230, 18, 8, mat_=fb, col=col))
    for s in (-1, 1):
        out.append(tube(f"down_tube_{s}", [D(1224, 686, 0.0), D(1150, 722, 0.050 * s), D(1052, 762, 0.075 * s), D(965, 822, 0.075 * s), D(900, 890, 0.070 * s), D(858, 936, 0.068 * s)], 0.0115, 16, 8, mat_=fb, col=col))
    # lower pressed body (engine mounts, swing-arm bracket)
    lb = [(742, 905), (860, 885), (980, 890), (1004, 960), (988, 1020), (900, 1026), (790, 1004), (745, 960)]
    out.append(extrude("lower_body", chaikin([(D(a, b).x, D(a, b).z) for a, b in lb], 2), -0.070, 0.070, 0.010, 3, fb, col))
    # swing arm (long, two tubes) + cross tube at the pivot
    out.append(tube("swing_pivot_tube", [D(800, 925, -0.126), D(800, 925, 0.126)], 0.0150, 14, 2, mat_=fb, col=col, spline=False))
    for s in (-1, 1):
        out.append(tube(f"swing_arm_{s}", [D(800, 925, 0.126 * s), D(650, 940, 0.128 * s), D(500, 951, 0.130 * s), D(436, 955, 0.132 * s)], 0.0175, 16, 8, mat_=fb, col=col))
        out.append(tube(f"swing_brace_{s}", [D(786, 922, 0.126 * s), D(640, 904, 0.090 * s), D(520, 944, 0.130 * s)], 0.0100, 10, 8, mat_=fb, col=col))
    # rear shocks: lower eye on the swing arm, spring (coil), chrome rod, upper eye at the rail post
    for s in (-1, 1):
        yb = 0.150 * s
        lo = D(500, 962, yb); up = D(558, 646, yb)
        d = (up - lo); L = d.length; dn = d.normalized(); u = dn.orthogonal().normalized(); v = dn.cross(u)
        pts = []
        turns = 12; per = 14
        for i in range(int(turns * per) + 1):
            a = 2 * math.pi * i / per; t = 0.12 + 0.72 * i / (turns * per)
            pts.append(lo + dn * (L * t) + u * (0.0245 * math.cos(a)) + v * (0.0245 * math.sin(a)))
        out.append(tube(f"shock_spring_{s}", pts, 0.0032, 6, 2, mat_=mat("SpringBlack", (0.02, 0.02, 0.022), 0.8, 0.4), col=col, spline=False))
        out.append(tube(f"shock_body_{s}", [lo, lo + dn * (L * 0.16)], 0.0215, 20, 2, mat_=fb, col=col, spline=False))
        out.append(tube(f"shock_rod_{s}", [lo + dn * (L * 0.10), up], 0.0075, 14, 2, mat_=ch, col=col, spline=False))
        out.append(tube(f"shock_top_{s}", [up - dn * 0.02, up + dn * 0.010], 0.0160, 18, 2, mat_=fb, col=col, spline=False))
    return out
