"""Front end: steering stem, leading-link fork, bars, grips, levers, headlamp, mud flap."""
import math, bmesh, bpy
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
    # silver cast fork-foot covers (Schwinghebelkappen)
    for s in (-1, 1):
        cap = lathe(f"fork_cap_{s}", [(0, 0), (0.030, 0), (0.038, 0.006), (0.038, 0.016), (0.030, 0.024), (0, 0.026)], 40, alu, col,
                    loc=pivot + Vector((0.030, 0.062 * s + (0.014 * s), -0.050)), rot=(math.pi / 2 * (1 if s > 0 else -1), 0, 0))
        cap.scale = (1.0, 1.0, 1.0); out.append(cap)
    # handlebar: swept-back, raised
    b0 = top
    for s in (-1, 1):
        pts = [Vector((b0.x - 0.002, 0.012 * s, b0.z + 0.01)), Vector((b0.x - 0.010, 0.10 * s, b0.z + 0.035)), Vector((b0.x - 0.040, 0.20 * s, b0.z + 0.030)),
               Vector((b0.x - 0.085, 0.285 * s, b0.z + 0.000)), Vector((b0.x - 0.105, 0.325 * s, b0.z - 0.020))]
        out.append(tube(f"handlebar_{s}", pts, 0.0112, 16, 10, mat_=chrome, col=col))
        gp = [pts[-1] + Vector((0.020, -0.050 * s, 0.020)), pts[-1] + Vector((0.004, 0.003 * s, 0.002))]
        out.append(tube(f"grip_{s}", [Vector((gp[0].x + 0.010, 0.255 * s, b0.z + 0.012)), Vector((gp[1].x, 0.325 * s, b0.z - 0.020))], 0.0155, 16, 2, mat_=black, col=col, spline=False))
    out.append(cyl("bar_clamp", 0.017, 0.045, b0 + Vector((0, 0, -0.012)), (math.pi / 2, 0, 0), 20, chrome, col))
    return out

def headlamp(col="Frontend"):
    chrome = mat("Chrome"); alu = mat("AluCast", (0.50, 0.50, 0.52), 0.85, 0.52)
    glass = mat("Lens", (0.9, 0.95, 1.0), 0.0, 0.02, coat=1.0)
    c = D(1388, 118)
    body = lathe("lamp_shell", [(0, -0.100), (0.030, -0.099), (0.055, -0.090), (0.066, -0.070), (0.068, -0.030), (0.069, 0.0), (0.066, 0.01), (0.0615, 0.012)], 64, alu, col, loc=c, rot=(0, math.pi / 2, 0))
    ring = lathe("lamp_ring", [(0.0615, 0.0), (0.0695, 0.0), (0.0715, 0.008), (0.0685, 0.017), (0.064, 0.019), (0.0615, 0.014)], 64, chrome, col, loc=c + Vector((0.0, 0, 0)), rot=(0, math.pi / 2, 0))
    lens = lathe("lamp_lens", [(0, 0.018), (0.040, 0.0215), (0.0615, 0.0135), (0.0615, 0.008), (0, 0.010)][::-1], 64, glass, col, loc=c + Vector((0.0, 0, 0)), rot=(0, math.pi / 2, 0))
    return [body, ring, lens]

def mudflap(col="Frontend"):
    rub = mat("RubberFlap", (0.55, 0.48, 0.38), 0, 0.7)
    hub = FRONT
    angles = [191 + 17 * i / 11 for i in range(12)]
    return arch_shell("mudflap", hub, angles, 0.322, 0.050, 0.045, 0.004, 12, 15, rub, col)
