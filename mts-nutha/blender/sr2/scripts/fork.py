"""Front end: steering stem, leading-link fork, bars, grips, levers, headlamp, mud flap."""
import math, bmesh, bpy, os, sys
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'common'))
from mathutils import Vector
from lib import *
from calib import *
from bodywork import paint, arch_shell

def fork(col="Frontend", color=None):
    fm = paint(color, "PaintFrame")
    chrome = mat("Chrome", (0.8, 0.8, 0.82), 1.0, 0.12)
    alu = mat("AluCast", (0.50, 0.50, 0.52), 0.85, 0.52)
    black = mat("BlackRubber", (0.012, 0.012, 0.012), 0, 0.6)
    out = []
    top = D(1236, 40); low = D(1366, 322)
    out.append(tube("steer_stem", [top, low], 0.0115, 20, 2, mat_=chrome, col=col, spline=False))
    out.append(tube("upper_crown", [D(1352, 280, -0.062), D(1356, 288, 0), D(1352, 280, 0.062)], 0.0105, 14, 6, mat_=fm, col=col))
    # fork blades and leading links
    pivot = D(1452, 522); axle = FRONT
    for s in (-1, 1):
        y = 0.072 * s
        out.append(tube(f"fork_blade_{s}", [D(1356, 300, y * 0.9), D(1400, 400, y), pivot + Vector((0, y, 0)), ], 0.0118, 16, 8, mat_=fm, col=col))
        out.append(tube(f"fork_link_{s}", [pivot + Vector((0, y, 0)), D(1486, 560, y), axle + Vector((0, y * 0.95, 0))], 0.0115, 14, 8, mat_=fm, col=col))
        out.append(cyl(f"link_pivot_{s}", 0.014, 0.020, pivot + Vector((0, y, 0)), (math.pi / 2, 0, 0), 24, alu, col))
    # silver cast fork-foot covers (Schwinghebelkappen): teardrop shape, screw boss and raised bead (from museum photo)
    cap_poly = [(1418, 500), (1452, 494), (1474, 514), (1500, 556), (1506, 598), (1480, 614), (1424, 616), (1396, 596), (1396, 548)]
    cp = [(D(a, b).x, D(a, b).z) for a, b in cap_poly]
    for s in (-1, 1):
        y0 = 0.083 * s
        yy = (y0, y0 + 0.013 * s)
        out.append(extrude(f"fork_cap_{s}", chaikin(cp, 3), min(yy), max(yy), 0.0055, 3, alu, col))
        boss = D(1424, 596)
        out.append(cyl(f"fork_cap_boss_{s}", 0.0085, 0.0045, (boss.x, y0 + 0.0155 * s, boss.z), (math.pi / 2, 0, 0), 20, alu, col))
        bead = [(D(1440, 588).x, D(1440, 588).z), (D(1488, 580).x, D(1488, 580).z), (D(1490, 592).x, D(1490, 592).z), (D(1442, 600).x, D(1442, 600).z)]
        out.append(extrude(f"fork_cap_bead_{s}", chaikin(bead, 3), min(y0 + 0.012 * s, y0 + 0.0165 * s), max(y0 + 0.012 * s, y0 + 0.0165 * s), 0.0012, 1, alu, col))
    # handlebar (swept back, raised): grips are built ALONG the bar path so they sit on the tube
    import attach
    for s in (-1, 1):
        pts = bar_pts(s); pc = attach.bar_path(pts, 12)
        out.append(tube(f"handlebar_{s}", pts, 0.0112, 16, 12, mat_=chrome, col=col))
        u_in = 0.70 if s > 0 else 0.76      # left = longer twist-shifter sleeve
        out.append(tube(f"grip_{s}", attach.bar_segment(pc, u_in, 1.0, 10), 0.0160, 18, 2, mat_=black, col=col, spline=False))
        out.append(sphere(f"grip_end_{s}", 0.0160, attach.bar_at(pc, 1.0)[0], seg=16, mat_=black, col=col))
    out.append(cyl("bar_clamp", 0.017, 0.045, BAR0 + Vector((0, 0, 0.002)), (math.pi / 2, 0, 0), 20, chrome, col))
    return out

BAR0 = D(1236, 40)
def bar_pts(s):
    b0 = BAR0
    return [Vector((b0.x - 0.002, 0.012 * s, b0.z + 0.012)), Vector((b0.x - 0.006, 0.10 * s, b0.z + 0.034)), Vector((b0.x - 0.022, 0.20 * s, b0.z + 0.032)),
            Vector((b0.x - 0.050, 0.285 * s, b0.z + 0.010)), Vector((b0.x - 0.068, 0.325 * s, b0.z - 0.004))]

def headlamp(col="Frontend"):
    """Die-cast silver bucket: tapered towards the rear, visor bulge on top, slim chrome rim, convex lens, cream switch knob."""
    chrome = mat("Chrome"); alu = mat("LampSilver", (0.62, 0.63, 0.65), 0.9, 0.38)
    glass = mat("Lens", (0.9, 0.95, 1.0), 0.0, 0.02, coat=1.0)
    cream = mat("SwitchCream", (0.78, 0.74, 0.62), 0.0, 0.45)
    black = mat("BlackRubber")
    c = D(1388, 118)
    body = lathe("lamp_shell", [(0, -0.098), (0.020, -0.097), (0.038, -0.090), (0.050, -0.078), (0.058, -0.060), (0.064, -0.038), (0.0675, -0.015), (0.0685, 0.0), (0.0645, 0.004)], 64, alu, col, loc=c, rot=(0, math.pi / 2, 0))
    ring = lathe("lamp_ring", [(0.0645, 0.0), (0.0700, 0.0), (0.0712, 0.006), (0.0700, 0.013), (0.0655, 0.0145), (0.0640, 0.010)], 64, chrome, col, loc=c, rot=(0, math.pi / 2, 0))
    lens = lathe("lamp_lens", [(0, 0.016), (0.030, 0.0185), (0.050, 0.0165), (0.0645, 0.0105), (0.0645, 0.004), (0, 0.006)][::-1], 64, glass, col, loc=c, rot=(0, math.pi / 2, 0))
    visor = sphere("lamp_visor", 0.045, c + Vector((-0.020, 0, 0.050)), (1.15, 0.95, 0.28), 32, alu, col)
    sw_base = cyl("lamp_switch_base", 0.0115, 0.008, c + Vector((-0.030, 0, 0.066)), (0, 0, 0), 20, chrome, col)
    sw = cyl("lamp_switch", 0.0075, 0.014, c + Vector((-0.030, 0, 0.074)), (0, 0, 0), 16, cream, col)
    gland = cyl("lamp_gland", 0.011, 0.012, c + Vector((-0.080, 0, -0.030)), (0, math.radians(35), 0), 14, black, col)
    return [body, ring, lens, visor, sw_base, sw, gland]

def mudflap(col="Frontend"):
    rub = mat("RubberFlap", (0.55, 0.48, 0.38), 0, 0.7)
    hub = FRONT
    angles = [191 + 17 * i / 11 for i in range(12)]
    return arch_shell("mudflap", hub, angles, 0.322, 0.050, 0.045, 0.004, 12, 15, rub, col)
