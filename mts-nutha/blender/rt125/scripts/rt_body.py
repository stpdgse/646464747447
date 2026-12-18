import _path, math, bmesh, bpy
from mathutils import Vector
from lib import *
from shell import arch_shell
from calib_rt import *

BLACK = lambda: mat("EnamelBlack", (0.012, 0.012, 0.014), 0.0, 0.16, coat=1.0)
CHROME = lambda: mat("Chrome", (0.8, 0.8, 0.82), 1.0, 0.12)

def fenders(col="Body"):
    out = []
    n = 100
    ang = [208 - (208 - 46) * i / (n - 1) for i in range(n)]
    out.append(arch_shell("front_fender", FRONT, ang, lambda t: 0.342 + 0.012 * math.sin(t * math.pi), lambda t: 0.082 + 0.010 * math.sin(t * math.pi), lambda t: 0.105 + 0.015 * math.sin(t * math.pi), 0.0016, n, 27, BLACK(), col, bead=0.003, rim_roll=0.004))
    n = 140
    ang = [36 + (181 - 36) * i / (n - 1) for i in range(n)]
    out.append(arch_shell("rear_fender", REAR, ang, lambda t: 0.343 + 0.016 * math.sin(t * math.pi * 0.9), lambda t: 0.090 + 0.008 * math.sin(t * math.pi), lambda t: 0.115 + 0.012 * math.sin(t * math.pi), 0.0016, n, 29, BLACK(), col, bead=0.003, rim_roll=0.004))
    return out

def tank(col="Body"):
    out = []
    S = [(742, 346, 392, 0.034), (775, 320, 400, 0.070), (820, 294, 406, 0.092), (880, 272, 404, 0.100), (940, 264, 397, 0.100), (990, 270, 385, 0.094), (1020, 290, 352, 0.076), (1038, 316, 338, 0.044)]
    st = [(D(a, t).x, D(a, t).z, D(a, bt).z, w) for a, t, bt, w in S]
    out.append(loft("tank", st, BLACK(), col, n=40, expo=2.7, bottom_narrow=0.22, cap=0.5, subsurf=1))
    tk = out[0]
    import attach
    cl, cn = attach.hit(tk, (D(925, 200).x, 0.0, D(925, 200).z + 0.2), (0, 0, -1))
    if cl is not None:
        capm = lathe("tank_cap", [(0, 0), (0.030, 0), (0.033, 0.003), (0.033, 0.010), (0.026, 0.016), (0.012, 0.020), (0, 0.020)][::-1], 40, CHROME(), col, loc=cl + Vector((0, 0, -0.006)))
        out.append(capm)
    for s in (-1, 1):   # chrome trim ring + green round MZ badge + rubber knee pad, all placed ON the tank surface (ray cast)
        c = D(890, 336)
        loc, nor = attach.hit(tk, (c.x - 0.03, s * 0.30, c.z + 0.004), (0, -s, 0))
        if loc is None: continue
        ring = lathe(f"tank_trim_{s}", [(0.050, 0.0), (0.0525, 0.0), (0.0525, 0.0030), (0.050, 0.0030)], 48, CHROME(), col, loc=loc - nor * 0.0004)
        ring.scale = (1.0, 0.75, 1.0); attach.orient_z(ring, nor); out.append(ring)
        bd = lathe(f"tank_badge_{s}", [(0.0, 0.0), (0.021, 0.0), (0.0225, 0.0015), (0.0, 0.0035)][::-1], 32, mat("MZGreen", (0.02, 0.28, 0.12), 0.2, 0.25, coat=1.0), col, loc=loc - nor * 0.0004)
        attach.orient_z(bd, nor); out.append(bd)
        lk, nk = attach.hit(tk, (c.x + 0.090, s * 0.30, c.z - 0.028), (0, -s, 0))
        if lk is not None:
            pad = sphere(f"knee_pad_{s}", 0.040, lk - nk * 0.004, (1.30, 1.0, 0.85), 24, mat("KneeRubber", (0.02, 0.02, 0.02), 0, 0.7), col)
            pad.scale = (1.0, 1.0, 1.0)
            # flatten the pad along the tank normal: ellipsoid squashed in local Z then oriented to the normal
            pad.scale = (1.3, 0.85, 0.22); attach.orient_z(pad, nor); out.append(pad)
    return out

def saddle(col="Seat"):
    """Sprung solo saddle: lofted leather body (flat top, rolled edges), steel pan underneath, springs/rails added in rt_frame."""
    S = [(522, 288, 338, 0.112), (560, 294, 348, 0.120), (620, 306, 362, 0.112), (675, 318, 372, 0.086), (708, 324, 376, 0.056), (732, 327, 378, 0.032)]
    st = [(D(a, t).x, D(a, t).z, D(a, bt).z, w) for a, t, bt, w in S]
    vinyl = mat("SeatVinyl", (0.02, 0.02, 0.022), 0, 0.5)
    out = [loft("saddle_top", st, vinyl, col, n=36, expo=3.4, bottom_narrow=0.0, cap=0.6, subsurf=1)]
    pan = [(D(a, bt + 3).x, D(a, bt + 3).z, D(a, bt + 8).z, w * 0.82) for a, t, bt, w in S]
    out.append(loft("saddle_pan", pan, mat("SteelBlack", (0.03, 0.03, 0.03), 0.6, 0.4), col, n=24, expo=3.0, cap=0.7, subsurf=0))
    return out

def taillamp(col="Lights"):
    c = D(60, 492)
    out = [lathe("tail_housing", [(0, -0.040), (0.026, -0.038), (0.040, -0.026), (0.044, -0.004), (0.040, 0.012), (0.0, 0.012)], 40, BLACK(), col, loc=c, rot=(0, -math.pi / 2, 0))]
    out.append(lathe("tail_lens", [(0, 0.011), (0.034, 0.011), (0.036, 0.007), (0, 0.007)][::-1], 40, mat("TailLens", (0.6, 0.02, 0.02), 0, 0.1, emit=(0.5, 0, 0)), col, loc=c + Vector((-0.002, 0, 0)), rot=(0, -math.pi / 2, 0)))
    return out

def build():
    return fenders() + tank() + saddle()
