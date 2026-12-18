import _path, math
from mathutils import Vector
from lib import *
import wheels
from calib_s51 import *
wheels.RIM_R_SEAT = 0.4064 / 2; wheels.TYRE_R_OUT = 0.2655; wheels.TYRE_W = 0.068; wheels.RIM_W = 0.034

def hub(name, front, col="Wheels"):
    alu = mat("AluCast", (0.50, 0.50, 0.52), 0.85, 0.52); steel = mat("SteelZinc", (0.55, 0.56, 0.58), 1.0, 0.3); dark = mat("AluDark", (0.30, 0.31, 0.32), 0.9, 0.45)
    out = []; w = 0.044
    prof = [(0.014, -w - 0.006), (0.028, -w - 0.004), (0.046, -w), (0.052, -w + 0.006), (0.054, -w + 0.014), (0.0545, -0.018), (0.0545, 0.018), (0.054, w - 0.014), (0.052, w - 0.006), (0.046, w), (0.028, w + 0.004), (0.014, w + 0.006)]
    out.append(lathe(name + "_drum", prof, 64, alu, col))
    for s in (-1, 1):
        out.append(lathe(f"{name}_flange{s}", [(0.040, s * (w - 0.004)), (0.049, s * (w - 0.004)), (0.0505, s * w), (0.049, s * (w + 0.004)), (0.040, s * (w + 0.004))], 64, alu, col))
        out.append(lathe(f"{name}_cover{s}", [(0.0, s * (w + 0.006)), (0.030, s * (w + 0.006)), (0.034, s * (w + 0.010)), (0.0, s * (w + 0.013))][::(1 if s > 0 else -1)], 40, dark, col))
    out.append(cyl(name + "_sleeve", 0.0125, 2 * (w + 0.008), seg=20, mat_=steel, col=col))
    out.append(cyl(name + "_axle", 0.0060, 0.26, seg=16, mat_=steel, col=col))
    for s in (-1, 1):
        out.append(cyl(f"{name}_nut{s}", 0.0100, 0.014, (0, 0, s * (w + 0.034)), seg=6, mat_=steel, col=col))
    return out

def build():
    wheels.make_wheel("rear", False, REAR, hub, rf=0.047, fz=0.040)
    wheels.make_wheel("front", True, FRONT, hub, rf=0.047, fz=0.040)
