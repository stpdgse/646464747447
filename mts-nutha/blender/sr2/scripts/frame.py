"""Frame: steering head, spine, seat tower, swinging arm / lower box, stays, pressed covers."""
import math, bmesh, bpy
from mathutils import Vector
from lib import *
from calib import *
from bodywork import paint

def P(pts): return [(D(a, b).x, D(a, b).z) for a, b in pts]

def frame(col="Frame", color=None):
    fm = paint(color, "PaintFrame")
    alu = mat("AluPanel", (0.70, 0.71, 0.73), 0.9, 0.32)
    out = []
    out.append(tube("head_tube", [D(1318, 214), D(1366, 312)], 0.0195, 24, 2, mat_=fm, col=col, spline=False))
    out.append(tube("spine", [D(1352, 318), D(1290, 362), D(1200, 386), D(1100, 396), D(1000, 392), D(900, 398), D(815, 418)], 0.0155, 16, 8, ratio=0.85, mat_=fm, col=col))
    out.append(tube("seat_post", [D(768, 232), D(752, 150)], 0.0115, 16, 2, mat_=mat("Chrome"), col=col, spline=False))
    out.append(tube("down_tube", [D(1352, 332), D(1330, 410), D(1266, 462), D(1150, 530)], 0.0125, 14, 8, mat_=fm, col=col))
    for s in (-1, 1):
        y = -0.066 * s   # s=1 -> right side (-Y)
        side = -1 if s == 1 else 1
        # swing arm tubes + rear stays
        out.append(tube(f"swing_arm_{s}", [D(388, 598, y), D(455, 590, y), D(620, 596, y), D(790, 604, y)], 0.0145, 14, 8, ratio=0.9, mat_=fm, col=col))
        out.append(tube(f"rear_stay_{s}", [D(640, 345, y * 0.8), D(545, 420, y), D(445, 520, y), D(392, 588, y)], 0.0085, 12, 8, mat_=fm, col=col))
        # pressed panels
        sil = [(812, 418), (850, 445), (935, 445), (1030, 420), (1075, 380), (1090, 395), (1062, 445), (1042, 510), (1030, 548), (900, 548), (852, 528), (836, 472)]
        y0 = 0.058 * side
        sh = extrude(f"engine_shield_{s}", chaikin(P(sil), 3), min(y0, y0 + 0.0035 * side), max(y0, y0 + 0.0035 * side), 0.0012, 2, alu, col)
        out.append(sh)
        # pressed relief beads + oval cut-out look (raised oval boss) on the shield
        out.append(extrude(f"shield_boss_{s}", chaikin([(D(930,470).x, D(930,470).z), (D(975,470).x, D(975,470).z), (D(975,525).x, D(975,525).z), (D(930,525).x, D(930,525).z)], 3), y0 + 0.0035 * side if side>0 else y0 - 0.0035 * side - 0.0025, y0 + 0.0035 * side + 0.0025 if side>0 else y0 - 0.0035 * side, 0.0008, 1, mat("AluDark", (0.30, 0.31, 0.32), 0.9, 0.45), col))
        low = [(455, 590), (500, 548), (700, 552), (860, 572), (872, 610), (845, 655), (700, 658), (520, 658), (462, 630)]
        out.append(panel(f"lower_box_{s}", P(low), 0.058 * side, 0.0016, 0.016 * side, 0.03, fm, col))
    # pinstripe beads, bolts and rivets on the pressed lower box
    steelb = mat("SteelZinc")
    for s in (-1, 1):
        side = -1 if s == 1 else 1
        yb = 0.058 * side + 0.0165 * side
        cx_, cz_ = D(660, 605).x, D(660, 605).z
        bead = [(cx_ + (p[0] - cx_) * 0.84, cz_ + (p[1] - cz_) * 0.72) for p in P(low)]
        out.append(tube(f"lower_box_bead_{s}", [Vector((p[0], yb, p[1])) for p in bead], 0.0013, 6, 4, mat_=fm, col=col, closed=True))
        for k, (bx, bz) in enumerate([(520, 575), (700, 632), (820, 600), (850, 560)]):
            p = D(bx, bz)
            out.append(cyl(f"lower_box_bolt_{s}_{k}", 0.0048, 0.004, (p.x, yb + 0.002 * side, p.z), (math.pi / 2, 0, 0), 6, steelb, col))
        for k, (bx, bz) in enumerate([(700, 292), (760, 330), (800, 400)]):
            p = D(bx, bz)
            out.append(cyl(f"tower_rivet_{s}_{k}", 0.0035, 0.003, (p.x, 0.045 * side + 0.0015 * side, p.z), (math.pi / 2, 0, 0), 8, steelb, col))
    # tower core between both covers
    tower = [(655, 300), (695, 268), (752, 228), (790, 232), (822, 330), (840, 420), (836, 470), (790, 440), (742, 404), (660, 326)]
    out.append(extrude("seat_tower", P(tower), -0.045, 0.045, 0.009, 3, fm, col))
    out.append(tube("seat_tower_core", [D(768, 232), D(790, 320), D(812, 420), D(830, 520)], 0.030, 18, 8, ratio=0.9, mat_=fm, col=col))
    return out
