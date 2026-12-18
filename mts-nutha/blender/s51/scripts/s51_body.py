import _path, math, bmesh, bpy
from mathutils import Vector
from lib import *
from shell import arch_shell
from calib_s51 import *
import attach

def PAINT(): return mat("PaintS51", (0.66, 0.65, 0.58), 0.0, 0.16, coat=1.0)
def FRAMEBLACK(): return mat("FrameBlack", (0.012, 0.012, 0.014), 0.2, 0.35)
def CHROME(): return mat("Chrome", (0.8, 0.8, 0.82), 1.0, 0.12)
def RUBBER(): return mat("BlackRubber", (0.012, 0.012, 0.012), 0, 0.6)

def fenders(col="Body"):
    out = []
    n = 100
    ang = [197 - (197 - 44) * i / (n - 1) for i in range(n)]
    out.append(arch_shell("front_fender", FRONT, ang, lambda t: 0.286 + 0.034 * (1 - t) ** 2 + 0.004 * math.sin(t * math.pi), lambda t: 0.060 + 0.010 * math.sin(t * math.pi), lambda t: 0.046 + 0.010 * math.sin(t * math.pi), 0.0016, n, 25, PAINT(), col, bead=0.0025, rim_roll=0.003))
    n = 130
    ang = [38 + (162 - 38) * i / (n - 1) for i in range(n)]
    out.append(arch_shell("rear_fender", REAR, ang, lambda t: 0.346 + 0.012 * math.sin(t * math.pi), lambda t: 0.080 + 0.008 * math.sin(t * math.pi), lambda t: 0.070 + 0.010 * math.sin(t * math.pi), 0.0016, n, 27, PAINT(), col, bead=0.003, rim_roll=0.003))
    # black rubber mud flap + licence plate holder hanging from the rear fender end
    poly = [(D(a, b).x, D(a, b).z) for a, b in [(168, 742), (132, 744), (46, 870), (62, 884), (118, 880), (172, 790)]]
    out.append(extrude("rear_flap", chaikin(poly, 2), -0.075, 0.075, 0.003, 2, RUBBER(), col))
    return out

def tank(col="Body"):
    S = [(850, 486, 612, 0.120), (900, 484, 640, 0.132), (1000, 480, 662, 0.134), (1100, 478, 665, 0.134), (1180, 480, 648, 0.130), (1240, 486, 616, 0.118), (1276, 520, 588, 0.098)]
    st = [(D(a, t).x, D(a, t).z, D(a, bt).z, w) for a, t, bt, w in S]
    ob = loft("tank", st, PAINT(), col, n=48, expo=3.6, bottom_narrow=0.10, cap=0.55, subsurf=1)
    out = [ob]
    loc, nor = attach.hit(ob, (D(1095, 440).x, 0.0031, 1.2), (0, 0.0002, -1))
    if loc is not None:
        out.append(cyl("tank_neck", 0.031, 0.016, loc + Vector((0, 0, -0.004)), seg=36, mat_=PAINT(), col=col))
        out.append(lathe("tank_cap", [(0, 0), (0.028, 0), (0.031, 0.002), (0.031, 0.006), (0.026, 0.010), (0.016, 0.012), (0, 0.012)], 40, mat("AluCap", (0.72, 0.72, 0.74), 0.9, 0.3), col, loc + Vector((0, 0, 0.003))))
    return out

def seat(col="Seat"):
    S = [(272, 470, 600, 0.088), (300, 438, 600, 0.126), (350, 440, 600, 0.134), (420, 470, 600, 0.136), (520, 493, 601, 0.138), (660, 498, 602, 0.138), (776, 502, 603, 0.128), (826, 516, 604, 0.100)]
    st = [(D(a, t).x, D(a, t).z, D(a, bt).z, w) for a, t, bt, w in S]
    vinyl = mat("SeatVinyl", (0.018, 0.018, 0.02), 0, 0.5)
    out = [loft("seat_top", st, vinyl, col, n=40, expo=3.2, cap=0.6, subsurf=1)]
    pan = [(D(a, bt - 4).x, D(a, bt - 4).z, D(a, bt + 4).z, w * 0.90) for a, t, bt, w in S]
    out.append(loft("seat_pan", pan, mat("SteelBlack", (0.03, 0.03, 0.03), 0.6, 0.4), col, n=24, expo=3.0, cap=0.7, subsurf=0))
    return out

COVER_POLY = [(700, 650), (760, 636), (830, 632), (900, 640), (940, 672), (956, 742), (942, 812), (900, 860), (820, 872), (732, 862), (692, 802), (684, 722)]
def side_covers(col="Body"):
    out = []
    cp = [(D(a, b).x, D(a, b).z) for a, b in COVER_POLY]
    for s in (-1, 1):
        y0 = 0.066 * s; y1 = 0.112 * s
        out.append(extrude(f"side_cover_{s}", chaikin(cp, 3), min(y0, y1), max(y0, y1), 0.014, 4, PAINT(), col))
        # raised rim bead around the cover edge
        inner = [(D(683, 752).x + (p[0] - D(683, 752).x) * 0.97, D(683, 752).z + (p[1] - D(683, 752).z) * 0.97) for p in chaikin(cp, 2)]
    return out

def rack(col="Rack"):
    ch = CHROME(); out = []
    for s in (-1, 1):
        out.append(tube(f"rack_rail_{s}", [D(300, 614, 0.070 * s), D(235, 596, 0.074 * s), D(160, 568, 0.078 * s), D(98, 540, 0.082 * s)], 0.0050, 10, 8, mat_=ch, col=col))
        out.append(tube(f"rack_loop_{s}", [D(98, 540, 0.082 * s), D(84, 548, 0.080 * s), D(84, 566, 0.074 * s), D(110, 574, 0.070 * s)], 0.0050, 10, 6, mat_=ch, col=col))
    out.append(tube("rack_cross_rear", [D(98, 540, -0.082), D(98, 540, 0.082)], 0.0050, 10, 2, mat_=ch, col=col, spline=False))
    out.append(tube("rack_cross_mid", [D(200, 585, -0.076), D(200, 585, 0.076)], 0.0045, 10, 2, mat_=ch, col=col, spline=False))
    return out

def taillight(col="Lights"):
    bk = RUBBER(); out = []
    c = D(112, 668)
    out.append(lathe("tail_housing", [(0, 0), (0.046, 0), (0.049, 0.010), (0.049, 0.040), (0.043, 0.054)], 40, bk, col, loc=c, rot=(0, -math.pi / 2, 0)))
    out.append(lathe("tail_lens", [(0, 0.058), (0.030, 0.056), (0.043, 0.048), (0, 0.052)][::-1], 40, mat("TailLens", (0.65, 0.03, 0.03), 0, 0.1, emit=(0.5, 0, 0)), col, loc=c, rot=(0, -math.pi / 2, 0)))
    for s in (-1, 1):
        ci = D(176, 636, 0.092 * s)
        out.append(lathe(f"rear_ind_housing_{s}", [(0, 0), (0.026, 0), (0.028, 0.008), (0.028, 0.026), (0.022, 0.036)], 32, bk, col, loc=ci, rot=(0, -math.pi / 2, 0)))
        out.append(lathe(f"rear_ind_lens_{s}", [(0, 0.036), (0.020, 0.035), (0.026, 0.030), (0, 0.033)][::-1], 32, mat("IndOrange", (0.9, 0.35, 0.02), 0, 0.15, emit=(0.6, 0.15, 0)), col, loc=ci, rot=(0, -math.pi / 2, 0)))
    return out

def build():
    return fenders() + tank() + seat() + side_covers() + rack() + taillight()
