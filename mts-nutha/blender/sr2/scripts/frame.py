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
        sil = [(812, 418), (850, 445), (935, 445), (1030, 420), (1080, 388), (1112, 398), (1108, 455), (1092, 525), (1030, 545), (900, 548), (852, 528), (836, 472)]
        out.append(panel(f"engine_shield_{s}", P(sil), 0.060 * side, 0.0016, 0.030 * side, 0.04, alu, col))
        tower = [(648, 292), (692, 262), (712, 270), (790, 412), (796, 440), (768, 428), (742, 404), (656, 322)]
        out.append(panel(f"tower_cover_{s}", P(tower), 0.040 * side, 0.0015, 0.014 * side, 0.03, fm, col))
        low = [(455, 590), (500, 548), (700, 552), (860, 572), (872, 610), (845, 655), (700, 658), (520, 658), (462, 630)]
        out.append(panel(f"lower_box_{s}", P(low), 0.058 * side, 0.0016, 0.016 * side, 0.03, fm, col))
    # tower core between both covers
    out.append(tube("seat_tower", [D(768, 232), D(790, 320), D(812, 420), D(830, 520)], 0.030, 18, 8, ratio=0.9, mat_=fm, col=col))
    return out
