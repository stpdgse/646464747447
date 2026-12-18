import _path, math
from mathutils import Vector
from lib import *
from calib_rt import *
from rt_body import BLACK, CHROME

def build(col="Frame"):
    fm = BLACK(); ch = CHROME(); out = []
    out.append(tube("head_tube", [D(1038, 212), D(1082, 308)], 0.0245, 24, 2, mat_=fm, col=col, spline=False))
    out.append(tube("top_tube", [D(1052, 302), D(985, 352), D(900, 396), D(800, 426), D(700, 446), D(625, 462), D(580, 480)], 0.0190, 18, 8, mat_=fm, col=col))
    out.append(tube("tank_rail", [D(1048, 330), D(960, 392), D(850, 418)], 0.0100, 12, 8, mat_=fm, col=col))
    for s in (-1, 1):
        y = 0.050 * s
        out.append(tube(f"seat_tube_{s}", [D(570, 310, y), D(586, 400, y * 0.9), D(598, 478, y * 0.6)], 0.0125, 14, 8, mat_=fm, col=col))
        out.append(tube(f"seat_stay_{s}", [D(592, 440, y * 1.2), D(480, 458, y * 1.6), D(372, 462, y * 2.0)], 0.0115, 14, 8, mat_=fm, col=col))
        out.append(tube(f"fender_stay_{s}", [D(300, 392, y * 1.7), D(292, 470, y * 1.7), D(304, 560, y * 1.7)], 0.0085, 10, 8, mat_=fm, col=col))
        # swing arm + telescopic damper
        y2 = 0.100 * s
        out.append(tube(f"swing_arm_{s}", [D(692, 650, y2), D(560, 668, y2), D(440, 662, y2), D(348, 655, y2)], 0.0165, 16, 8, mat_=fm, col=col))
        out.append(cyl(f"swing_pivot_{s}", 0.019, 0.020, D(692, 650, y2 * 1.15), (math.pi / 2, 0, 0), 20, ch, col))
        yd = 0.122 * s
        out.append(cyl(f"damper_body_{s}", 0.0205, 0.150, D(352, 600, yd), (0, 0, 0), 28, fm, col))
        out.append(cyl(f"damper_rod_{s}", 0.0115, 0.120, D(366, 510, yd), (0, 0, 0), 20, ch, col))
        out.append(cyl(f"damper_top_{s}", 0.0185, 0.018, D(372, 452, yd), (0, 0, 0), 20, fm, col))
        out.append(cyl(f"damper_boot_{s}", 0.0175, 0.060, D(358, 548, yd), (0, 0, 0), 20, mat("BootRubber", (0.02, 0.02, 0.02), 0, 0.7), col))
    out.append(tube("rear_cross_tube", [D(372, 462, -0.20), D(372, 462, 0.20)], 0.0105, 14, 2, mat_=fm, col=col, spline=False))
    # down tube and cradle
    out.append(tube("down_tube", [D(1042, 322), D(1020, 430), D(985, 540), D(955, 625)], 0.0185, 16, 8, mat_=fm, col=col))
    for s in (-1, 1):
        y = 0.075 * s
        out.append(tube(f"cradle_{s}", [D(955, 625, y * 0.3), D(925, 685, y), D(850, 712, y), D(760, 716, y), D(690, 690, y), D(660, 660, y)], 0.0150, 16, 8, mat_=fm, col=col))
    # footrests
    rub = mat("PegRubber", (0.02, 0.02, 0.02), 0, 0.7)
    for s in (-1, 1):
        out.append(tube(f"footpeg_{s}", [D(668, 668, 0.090 * s), D(668, 670, 0.205 * s)], 0.0085, 10, 2, mat_=ch, col=col, spline=False))
        out.append(tube(f"footpeg_rubber_{s}", [D(668, 670, 0.150 * s), D(668, 672, 0.215 * s)], 0.0155, 14, 2, mat_=rub, col=col, spline=False))
    # centre stand (folded)
    for s in (-1, 1):
        out.append(tube(f"stand_leg_{s}", [D(702, 708, 0.095 * s), D(650, 748, 0.105 * s), D(578, 770, 0.105 * s)], 0.0095, 10, 8, mat_=fm, col=col))
    out.append(tube("stand_cross", [D(702, 708, -0.095), D(702, 708, 0.095)], 0.0105, 10, 2, mat_=fm, col=col, spline=False))
    return out
