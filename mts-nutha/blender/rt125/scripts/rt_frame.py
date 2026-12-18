import _path, math
from mathutils import Vector
from lib import *
from calib_rt import *
from rt_body import BLACK, CHROME

def build(col="Frame"):
    fm = BLACK(); ch = CHROME(); out = []
    out.append(tube("head_tube", [D(1038, 212), D(1086, 338)], 0.0245, 24, 2, mat_=fm, col=col, spline=False))
    out.append(tube("top_tube", [D(1060, 352), D(992, 404), D(900, 436), D(800, 444), D(700, 462), D(625, 474), D(580, 486)], 0.0190, 18, 8, mat_=fm, col=col))
    out.append(tube("tank_rail", [D(1060, 352), D(975, 420), D(870, 448)], 0.0100, 12, 8, mat_=fm, col=col))
    for s in (-1, 1):
        y = 0.050 * s
        out.append(tube(f"seat_tube_{s}", [D(574, 388, y), D(588, 440, y * 0.9), D(598, 488, y * 0.6)], 0.0125, 14, 8, mat_=fm, col=col))
        out.append(tube(f"seat_stay_{s}", [D(592, 440, y * 1.2), D(480, 458, y * 1.6), D(372, 462, y * 2.0)], 0.0115, 14, 8, mat_=fm, col=col))
        out.append(tube(f"fender_stay_{s}", [D(300, 392, y * 1.7), D(292, 470, y * 1.7), D(304, 560, y * 1.7)], 0.0085, 10, 8, mat_=fm, col=col))
        # swing arm + telescopic damper
        y2 = 0.100 * s
        out.append(tube(f"swing_arm_{s}", [D(692, 694, 0.138 * s), D(560, 676, 0.136 * s), D(440, 664, 0.135 * s), D(348, 655, 0.135 * s)], 0.0165, 16, 8, mat_=fm, col=col))
        out.append(cyl(f"swing_pivot_{s}", 0.014, 0.012, D(692, 694, 0.148 * s), (math.pi / 2, 0, 0), 20, ch, col))
        yd = 0.168 * s
        out.append(cyl(f"damper_body_{s}", 0.0205, 0.150, D(352, 610, yd), (0, 0, 0), 28, fm, col))
        out.append(cyl(f"damper_rod_{s}", 0.0115, 0.085, D(364, 500, yd), (0, 0, 0), 20, ch, col))
        out.append(cyl(f"damper_top_{s}", 0.0185, 0.018, D(372, 452, yd), (0, 0, 0), 20, fm, col))
        out.append(cyl(f"damper_boot_{s}", 0.0235, 0.050, D(360, 548, yd), (0, 0, 0), 20, mat("BootRubber", (0.02, 0.02, 0.02), 0, 0.7), col))
    # down tube and cradle
    out.append(tube("down_tube", [D(1062, 346), D(1030, 450), D(990, 548), D(955, 625)], 0.0185, 16, 8, mat_=fm, col=col))
    for s in (-1, 1):
        y = 0.105 * s
        out.append(tube(f"cradle_{s}", [D(955, 625, 0.0), D(962, 665, y * 0.6), D(950, 702, y * 0.95), D(900, 724, y), D(850, 728, y), D(760, 732, y), D(700, 714, y), D(670, 696, y)], 0.0150, 16, 8, mat_=fm, col=col))
    # footrests
    rub = mat("PegRubber", (0.02, 0.02, 0.02), 0, 0.7)
    for s in (-1, 1):
        out.append(tube(f"footpeg_{s}", [D(668, 676, 0.100 * s), D(668, 678, 0.205 * s)], 0.0085, 10, 2, mat_=ch, col=col, spline=False))
        out.append(tube(f"footpeg_rubber_{s}", [D(668, 678, 0.160 * s), D(668, 680, 0.225 * s)], 0.0155, 14, 2, mat_=rub, col=col, spline=False))
    # centre stand (folded)
    for s in (-1, 1):
        out.append(tube(f"stand_leg_{s}", [D(702, 744, 0.150 * s), D(650, 762, 0.150 * s), D(578, 776, 0.150 * s)], 0.0095, 10, 8, mat_=fm, col=col))
    out.append(tube("stand_cross", [D(702, 744, -0.150), D(702, 744, 0.150)], 0.0105, 10, 2, mat_=fm, col=col, spline=False))
    return out
