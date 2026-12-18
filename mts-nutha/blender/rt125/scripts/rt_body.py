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
    path = catmull([D(748, 384), D(810, 330), D(890, 290), D(965, 280), D(1018, 292), D(1044, 326)], 14)
    def rad(t): return 0.098 * (math.sin(min(max(t, 0), 1) * math.pi) ** 0.5) * (0.80 + 0.20 * t) + 0.004
    bm = bmesh.new(); sweep(bm, path, rad, 32, lambda t: 0.80 + 0.12 * (1 - t), True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    out.append(finish(bm, "tank", BLACK(), True, col))
    cap_c = D(925, 262)
    out.append(lathe("tank_cap", [(0, 0), (0.030, 0), (0.033, 0.003), (0.033, 0.010), (0.026, 0.016), (0.012, 0.020), (0, 0.020)][::-1], 40, CHROME(), col, loc=cap_c + Vector((0, 0, -0.006))))
    for s in (-1, 1):   # chrome trim ring + green round MZ badge, rubber knee pads
        c = D(900, 338)
        yy = s * 0.0925
        ring = lathe(f"tank_trim_{s}", [(0.052, 0.0), (0.0545, 0.0), (0.0545, 0.0035), (0.052, 0.0035)], 48, CHROME(), col, loc=(c.x - 0.03, yy, c.z + 0.006), rot=(s * math.pi / 2, 0, 0))
        ring.scale = (1.35, 1.0, 1.0); out.append(ring)
        bd = lathe(f"tank_badge_{s}", [(0.0, 0.0), (0.021, 0.0), (0.0225, 0.0015), (0.0, 0.0035)][::-1], 32, mat("MZGreen", (0.02, 0.28, 0.12), 0.2, 0.25, coat=1.0), col, loc=(c.x - 0.03, yy + s * 0.0005, c.z + 0.006), rot=(s * math.pi / 2, 0, 0))
        out.append(bd)
        out.append(sphere(f"knee_pad_{s}", 0.040, (c.x + 0.075, s * 0.093, c.z - 0.020), (1.30, 0.20, 0.85), 24, mat("KneeRubber", (0.02, 0.02, 0.02), 0, 0.7), col))
    return out

def saddle(col="Seat"):
    """Sprung solo saddle (black vinyl with piping), lofted grid."""
    nose = D(520, 292); tail = D(752, 336); nu, nv = 44, 24
    vinyl = mat("SeatVinyl", (0.02, 0.02, 0.022), 0, 0.5)
    bm = bmesh.new(); grid = []
    for i in range(nu):
        t = i / (nu - 1); x = nose.x + (tail.x - nose.x) * t; zc = nose.z + (tail.z - nose.z) * t
        w = 0.026 + 0.092 * (math.sin(min(t * 1.2, 1) * math.pi / 2) ** 0.8)
        row = []
        for j in range(nv):
            u = -1 + 2 * j / (nv - 1)
            top = zc + 0.020 * (1 - abs(u) ** 2.6) * (0.55 + 0.7 * math.sin(t * math.pi * 0.9)) - 0.040 * abs(u) ** 3 - 0.018 * math.sin(t * math.pi) * (1 - abs(u))
            row.append(bm.verts.new((x, u * w, top)))
        grid.append(row)
    for i in range(nu - 1):
        for j in range(nv - 1): bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = finish(bm, "saddle_top", vinyl, True, col)
    m = ob.modifiers.new("Solid", 'SOLIDIFY'); m.thickness = 0.026; m.offset = -1
    return ob

def taillamp(col="Lights"):
    c = D(60, 492)
    out = [lathe("tail_housing", [(0, -0.040), (0.026, -0.038), (0.040, -0.026), (0.044, -0.004), (0.040, 0.012), (0.0, 0.012)], 40, BLACK(), col, loc=c, rot=(0, -math.pi / 2, 0))]
    out.append(lathe("tail_lens", [(0, 0.011), (0.034, 0.011), (0.036, 0.007), (0, 0.007)][::-1], 40, mat("TailLens", (0.6, 0.02, 0.02), 0, 0.1, emit=(0.5, 0, 0)), col, loc=c + Vector((-0.002, 0, 0)), rot=(0, -math.pi / 2, 0)))
    return out

def build():
    return fenders() + tank() + [saddle()] + taillamp()
