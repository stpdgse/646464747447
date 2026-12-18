import _path, math
from mathutils import Vector
from lib import *
from calib_s51 import *
from s51_body import FRAMEBLACK, CHROME, RUBBER
import attach

CRANK = D(1050, 948)
LEAN = math.radians(28)

def EBLACK(): return mat("EngineBlack", (0.02, 0.02, 0.022), 0.6, 0.45)

def build(col="Engine"):
    eb = EBLACK(); ch = CHROME(); rub = RUBBER(); out = []
    alu = mat("AluCast", (0.50, 0.50, 0.52), 0.85, 0.52); zinc = mat("CarbZinc", (0.58, 0.60, 0.62), 0.9, 0.38); brass = mat("Brass", (0.75, 0.55, 0.2), 1.0, 0.3)
    # crankcase + gearbox casting
    cc = [(925, 886), (1010, 872), (1095, 900), (1118, 955), (1095, 1010), (1010, 1026), (930, 1006), (915, 950)]
    out.append(extrude("crankcase", chaikin([(D(a, b).x, D(a, b).z) for a, b in cc], 2), -0.068, 0.068, 0.012, 4, eb, col))
    # right clutch cover (round, with raised ring and screws) and left ignition cover
    cx, cz = CRANK.x, CRANK.z
    out.append(lathe("clutch_cover", [(0, 0), (0.060, 0), (0.064, 0.003), (0.064, 0.012), (0.056, 0.018), (0.030, 0.021), (0, 0.021)][::-1], 64, eb, col, loc=(cx, -0.068, cz), rot=(math.pi / 2, 0, 0)))
    out.append(lathe("clutch_ring", [(0.0415, 0.019), (0.0440, 0.019), (0.0440, 0.0225), (0.0415, 0.0225)], 64, alu, col, loc=(cx, -0.068, cz), rot=(math.pi / 2, 0, 0)))
    out.append(lathe("magneto_cover", [(0, 0), (0.056, 0), (0.060, 0.003), (0.060, 0.010), (0.050, 0.016), (0, 0.018)][::-1], 56, eb, col, loc=(cx - 0.02, 0.068, cz + 0.006), rot=(-math.pi / 2, 0, 0)))
    # cylinder block: rectangular fins (horizontal), tilted forward
    cb = D(1080, 884); ax = Vector((math.sin(LEAN), 0, math.cos(LEAN)))
    nf = 9
    out.append(box("cyl_core", (0.094, 0.080, 0.130), cb + ax * 0.068, (0, LEAN, 0), 0.010, 3, eb, col))
    for i in range(nf):
        z = 0.010 + i * 0.0125
        out.append(box(f"cyl_fin_{i}", (0.120, 0.104, 0.0036), cb + ax * z, (0, LEAN, 0), 0.0016, 1, eb, col))
    zt = 0.010 + nf * 0.0125
    out.append(box("head_core", (0.108, 0.092, 0.060), cb + ax * (zt + 0.020), (0, LEAN, 0), 0.012, 3, eb, col))
    for i in range(3):
        z = zt + i * 0.0120
        out.append(box(f"head_fin_{i}", (0.126, 0.104, 0.0036), cb + ax * z, (0, LEAN, 0), 0.0016, 1, eb, col))
    out.append(box("head_cover", (0.098, 0.090, 0.012), cb + ax * (zt + 0.056), (0, LEAN, 0), 0.004, 2, mat("AluHead", (0.45, 0.45, 0.47), 0.85, 0.45), col))
    # spark plug + cap (orange-brown) on the head's front-top
    top = cb + ax * (zt + 0.040)
    out.append(tube("plug_body", [top + Vector((0.012, 0.0, -0.010)), top + Vector((0.040, 0.0, 0.024))], 0.0075, 16, 2, mat_=mat("Ceramic", (0.9, 0.9, 0.85), 0, 0.3), col=col, spline=False))
    out.append(tube("plug_cap", [top + Vector((0.036, 0.0, 0.020)), top + Vector((0.062, 0.0, 0.050))], 0.0105, 16, 2, mat_=mat("PlugCapBrown", (0.35, 0.16, 0.06), 0, 0.4), col=col, spline=False))
    out.append(tube("plug_lead", [top + Vector((0.062, 0.0, 0.050)), top + Vector((0.040, 0.030, 0.090)), top + Vector((-0.040, 0.050, 0.020))], 0.0034, 8, 12, mat_=rub, col=col))
    # carburettor (round slide, bowl, cap) on a manifold behind the cylinder + air hose
    cp = D(962, 800)
    out.append(tube("intake_stub", [cb + Vector((-0.040, 0, 0.050)), cp + Vector((0.050, 0, -0.004)), cp + Vector((0.022, 0, 0.0))], 0.0165, 18, 6, mat_=alu, col=col))
    out.append(lathe("carb_body", [(0, -0.034), (0.0170, -0.034), (0.0185, -0.028), (0.0185, 0.030), (0.0170, 0.036), (0, 0.036)], 36, zinc, col, loc=cp, rot=(0, math.pi / 2, 0)))
    out.append(cyl("carb_slide", 0.0150, 0.046, cp + Vector((0, 0, 0.034)), (0, 0, 0), 28, zinc, col))
    out.append(cyl("carb_cap", 0.0165, 0.016, cp + Vector((0, 0, 0.060)), (0, 0, 0), 28, mat("CarbCap", (0.35, 0.35, 0.37), 0.8, 0.5), col))
    out.append(cyl("carb_bowl", 0.0200, 0.040, cp + Vector((0, 0, -0.030)), (0, 0, 0), 32, zinc, col))
    out.append(tube("air_hose", [cp + Vector((-0.034, 0, 0)), cp + Vector((-0.070, 0, 0.002)), cp + Vector((-0.104, 0, -0.004))], 0.0215, 22, 6, mat_=rub, col=col))
    out.append(lathe("fuel_filter", [(0, 0), (0.0085, 0), (0.0085, 0.040), (0, 0.040)], 16, mat("FuelFilterAmber", (0.8, 0.45, 0.08), 0, 0.2), col, loc=cp + Vector((0.010, 0, 0.012)), rot=(0, 0, 0)))
    return out
