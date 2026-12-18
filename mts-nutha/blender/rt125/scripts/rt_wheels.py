import _path, math
from mathutils import Vector
from lib import *
import wheels
from calib_rt import *

wheels.RIM_R_SEAT = 0.4826 / 2; wheels.TYRE_R_OUT = 0.31; wheels.TYRE_W = 0.070; wheels.RIM_W = 0.040

def hub(name, front, col="Wheels"):
    """125 x 20 mm full-width drum-brake hubs (cast alu, finned drum), chromed axle nuts."""
    alu = mat("AluCast", (0.50, 0.50, 0.52), 0.85, 0.52); steel = mat("SteelZinc", (0.55, 0.56, 0.58), 1.0, 0.3); dark = mat("AluDark", (0.30, 0.31, 0.32), 0.9, 0.45)
    out = []
    w = 0.050 if front else 0.054
    prof = [(0.014, -w - 0.006), (0.030, -w - 0.004), (0.058, -w), (0.067, -w + 0.006), (0.069, -w + 0.016), (0.0705, -0.020), (0.0705, 0.020), (0.069, w - 0.016), (0.067, w - 0.006), (0.058, w), (0.030, w + 0.004), (0.014, w + 0.006)]
    out.append(lathe(name + "_drum", prof, 72, alu, col))
    # cooling ribs around the drum
    for k in range(-2, 3):
        out.append(lathe(f"{name}_rib{k}", [(0.0695, k * 0.014 - 0.0022), (0.0725, k * 0.014 - 0.0016), (0.0725, k * 0.014 + 0.0016), (0.0695, k * 0.014 + 0.0022)], 72, alu, col))
    for s in (-1, 1):
        fl = lathe(f"{name}_flange{s}", [(0.052, s * (w - 0.002)), (0.059, s * (w - 0.002)), (0.060, s * (w + 0.002)), (0.059, s * (w + 0.006)), (0.052, s * (w + 0.006))], 72, alu, col)
        out.append(fl)
        out.append(lathe(f"{name}_cover{s}", [(0.0, s * (w + 0.006)), (0.040, s * (w + 0.006)), (0.045, s * (w + 0.010)), (0.0, s * (w + 0.014))][::(1 if s > 0 else -1)], 48, dark, col))
    out.append(cyl(name + "_axle", 0.0075, 0.31, seg=16, mat_=steel, col=col))
    for s in (-1, 1):
        out.append(cyl(f"{name}_nut{s}", 0.0125, 0.016, (0, 0, s * (w + 0.098 if not front else w + 0.030)), seg=6, mat_=steel, col=col))
    return out

def build():
    wheels.make_wheel("rear", False, REAR, hub, rf=0.0575, fz=0.046)
    wheels.make_wheel("front", True, FRONT, hub, rf=0.0575, fz=0.044)
