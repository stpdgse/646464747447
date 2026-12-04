"""Albatros D.V (Germany, 1917; derived from the D.VII build with V-type interplane struts) - procedural Blender build for Unity.

Run:  /opt/venvs/wwi/bin/python -I build_albatros_dv.py [--preview]
Outputs (next to this file):
    export/Albatros_DV.fbx   mesh + rig + animation clips (Unity: Generic rig)
    export/textures/*.png    256x256 PS1-style textures (import in Unity with Filter Mode = Point)
    export/previews/*.png    Cycles preview renders (with --preview)

Authoring pose: thrust line level, nose = +Y, up = +Z, right wing = +X, origin on the ground under the axle line
(wheel centre z = wheel radius).  Clip "Pose_Parked" pitches the Body bone ~12.5 deg nose-up about the axle, which is the
real three-point ground attitude.  All dimensions are metres, see SPEC.md.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import bpy  # noqa: E402  (must precede bmesh/mathutils users)
import numpy as np  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
import wwi_lib as L  # noqa: E402

OUT = os.path.join(HERE, 'export')
TEXD = os.path.join(OUT, 'textures')
PREV = os.path.join(OUT, 'previews')

# ------------------------------------------------------------------ dimensions (see SPEC.md)
SPAN_U, SPAN_L = 9.05, 8.00
CH_U, CH_L = 1.60, 1.21
GAP, STAGGER = 1.45, 0.40
Z_U = 2.30                      # upper wing chord-line height
Z_L = Z_U - GAP                 # lower wing chord-line height
Y_LE_U = 0.95                   # upper wing leading edge
Y_LE_L = Y_LE_U - STAGGER
WHEEL_R, WHEEL_W, TRACK = 0.375, 0.10, 1.80
AXLE_Y = 0.15
PROP_D = 2.75
HUB_Y = 2.74
HUB_Z = 1.24
PARK_PITCH = math.radians(12.5)


def V(*a):
    return Vector(a)


def mirror(p):
    return Vector((-p[0], p[1], p[2]))


# ------------------------------------------------------------------ textures / materials
def gauge_texture(path):
    """256x256 atlas: 4x4 grid of 64px cells -> cream dial faces with ticks and a needle; cell 15 = wood board."""
    img = Image.new('RGB', (256, 256), (70, 52, 36))
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(7)
    for gy in range(4):
        for gx in range(4):
            cx, cy = gx * 64 + 32, gy * 64 + 32
            d.ellipse((cx - 29, cy - 29, cx + 29, cy + 29), fill=(36, 34, 30))
            d.ellipse((cx - 26, cy - 26, cx + 26, cy + 26), fill=(206, 198, 170))
            for k in range(13):
                a = math.radians(-150 + k * 25)
                r0, r1 = (19, 25) if k % 3 == 0 else (22, 25)
                d.line((cx + r0 * math.sin(a), cy - r0 * math.cos(a), cx + r1 * math.sin(a), cy - r1 * math.cos(a)),
                       fill=(40, 36, 30), width=2)
            a = math.radians(rng.uniform(-120, 90))
            d.line((cx, cy, cx + 20 * math.sin(a), cy - 20 * math.cos(a)), fill=(150, 30, 24), width=2)
            d.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill=(30, 30, 30))
    img = img.resize((256, 256), Image.NEAREST)
    img.save(path)


def marking_texture(path):
    """RGBA 256x256: late-style black Balkenkreuz with white edge, 64x64 art scaled up (point filtered)."""
    s = 64
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    arm_w, arm_l = 9, 29
    for col, grow in (((226, 222, 208, 255), 2), ((22, 22, 22, 255), 0)):
        g = grow
        d.rectangle((s // 2 - arm_l - g, s // 2 - arm_w // 2 - g, s // 2 + arm_l + g, s // 2 + arm_w // 2 + g), fill=col)
        d.rectangle((s // 2 - arm_w // 2 - g, s // 2 - arm_l - g, s // 2 + arm_w // 2 + g, s // 2 + arm_l + g), fill=col)
    # worn
    px = im.load()
    rng = np.random.default_rng(11)
    for _ in range(140):
        x, y = rng.integers(0, s, 2)
        r, g_, b, a = px[x, y]
        if a:
            px[x, y] = (min(255, r + 60), min(255, g_ + 60), min(255, b + 55), a)
    im.resize((256, 256), Image.NEAREST).save(path)


def make_materials():
    M = {}
    spec = {
        # name: (texname, base rgb, kwargs, roughness, metallic)
        'lozenge': ('t_lozenge', (112, 112, 98), dict(pattern='lozenge', grime=0.7, mud=0.35, streak=0.5, seed=5), 0.95, 0.0),
        'fuse_fabric': ('t_fuse', (122, 126, 100), dict(pattern='canvas', grime=0.8, mud=0.55, streak=0.9, seed=9), 0.95, 0.0),
        'tail_white': ('t_tailwhite', (176, 172, 158), dict(pattern='canvas', grime=0.8, mud=0.25, streak=0.6, seed=13), 0.95, 0.0),
        'cowl': ('t_cowl', (150, 154, 142), dict(pattern='metal', grime=0.8, mud=0.45, panel_lines=4, seed=21, wear=0.5), 0.55, 0.45),
        'steel': ('t_steel', (84, 86, 86), dict(pattern='metal', grime=0.6, mud=0.2, seed=22, wear=0.4), 0.6, 0.6),
        'engine': ('t_engine', (74, 76, 74), dict(pattern='metal', grime=0.9, mud=0.1, seed=23, wear=0.3), 0.5, 0.6),
        'brass': ('t_brass', (146, 120, 72), dict(pattern='metal', grime=0.6, seed=24), 0.5, 0.7),
        'wood': ('t_wood', (128, 92, 58), dict(pattern='wood', grime=0.5, mud=0.1, seed=25), 0.8, 0.0),
        'ply': ('t_ply', (150, 126, 90), dict(pattern='plywood', grime=0.7, mud=0.15, seed=26), 0.85, 0.0),
        'leather': ('t_leather', (94, 64, 42), dict(pattern='canvas', grime=0.8, seed=27), 0.7, 0.0),
        'rubber': ('t_rubber', (34, 34, 32), dict(pattern=None, grime=0.8, mud=0.7, seed=28), 0.95, 0.0),
        'strut': ('t_strut', (128, 132, 118), dict(pattern='wood', grime=0.7, mud=0.3, streak=0.5, seed=29), 0.8, 0.0),
        'rad': ('t_rad', (84, 74, 56), dict(pattern='metal', grime=0.8, panel_lines=16, seed=30), 0.6, 0.5),
        'webbing': ('t_webbing', (120, 108, 84), dict(pattern='canvas', grime=0.7, seed=31), 0.9, 0.0),
    }
    for key, (tn, rgb, kw, rough, metal) in spec.items():
        path = L.make_texture(tn, rgb, TEXD, **kw)
        M[key] = L.make_material('M_' + key, path, roughness=rough, metallic=metal)
    gp = os.path.join(TEXD, 't_gauges.png')
    os.makedirs(TEXD, exist_ok=True)
    gauge_texture(gp)
    M['gauge'] = L.make_material('M_gauge', gp, roughness=0.4)
    mp = os.path.join(TEXD, 't_marking.png')
    marking_texture(mp)
    M['marking'] = L.make_material('M_marking', mp, roughness=0.9, use_alpha=True)
    M['collider'] = bpy.data.materials.new('_collider')
    return M


# ------------------------------------------------------------------ geometry helpers
AF_X = [0.0, 0.012, 0.04, 0.12, 0.3, 0.5, 0.7, 0.9, 1.0]
AF_TOP = [0.030, 0.062, 0.088, 0.112, 0.118, 0.100, 0.068, 0.028, 0.008]   # fraction of chord (cambered, thick)
AF_BOT = [0.030, 0.012, 0.000, -0.010, -0.012, -0.006, 0.002, 0.006, 0.008]
AF_SYM_TOP = [0.0, 0.03, 0.045, 0.058, 0.058, 0.046, 0.030, 0.014, 0.004]
AF_SYM_BOT = [-t for t in AF_SYM_TOP]
NS = 6   # samples per surface


def section(y_le, z, chord, f0, f1, thick=1.0, sym=False):
    """Ring of Vector (x filled by caller) for aerofoil part f0..f1 of chord; returns list of (y, z)."""
    top = AF_SYM_TOP if sym else AF_TOP
    bot = AF_SYM_BOT if sym else AF_BOT
    fs = np.linspace(f0, f1, NS)
    bottom = [(y_le - f * chord, z + np.interp(f, AF_X, bot) * chord * thick) for f in fs]
    topp = [(y_le - f * chord, z + np.interp(f, AF_X, top) * chord * thick) for f in fs[::-1]]
    return bottom + topp


def wing_half(mb, mat, side, x0, x1, y_le, z, chord, f0=0.0, f1fun=None, tip_len=0.65, thick=1.0, sym=False,
              le_sweep=0.35, stations=None, dihedral=0.0):
    """Loft one wing half (side=+1 right / -1 left) from x0 to x1 (positive magnitudes)."""
    if stations is None:
        n_flat = 5
        stations = list(np.linspace(x0, x1 - tip_len, n_flat))
        for s_ in (0.8, 0.55, 0.32, 0.12):   # elliptical tip: remaining fraction of tip_len
            stations.append(x1 - tip_len * s_ * 0.0 - tip_len * (1 - (1 - s_)))
    rings = []
    for x in stations:
        rem = x1 - x
        sc = 1.0
        shift = 0.0
        if rem < tip_len:
            u = rem / tip_len
            sc = max(0.14, math.sqrt(max(0.0, 1 - (1 - u) ** 2)))
            shift = (1 - sc) * chord * le_sweep
        c = chord * sc
        f1 = f1fun(x) if f1fun else 1.0
        pts = section(y_le - shift, z + dihedral * x, c, f0, f1, thick * (0.55 + 0.45 * sc), sym)
        rings.append([Vector((side * x, py, pz)) for py, pz in pts])
    mb.tube_ring_frame(rings, mat, flat=False, uvscale=1.0 if mat.name != 'M_lozenge' else 1.0)


def streamline(mb, mat, p0, p1, chord, thick):
    """Streamlined strut/fairing between two points; chord axis stays close to world Y."""
    p0, p1 = Vector(p0), Vector(p1)
    a = (p1 - p0).normalized()
    u = (Vector((0, 1, 0)) - a * a.dot(Vector((0, 1, 0))))
    if u.length < 1e-4:
        u = Vector((1, 0, 0))
    u.normalize()
    v = a.cross(u)
    prof = [(-0.5, 0), (-0.25, 0.5), (0.25, 0.5), (0.5, 0), (0.25, -0.5), (-0.25, -0.5)]
    rings = [[p + u * (cu * chord) + v * (cv * thick) for cu, cv in prof] for p in (p0, p1)]
    mb.tube_ring_frame(rings, mat, flat=True)


def tube(mb, mat, p0, p1, r=0.014, segs=5):
    mb.cylinder(p0, p1, r, r, mat, segs=segs, flat=True)


def fus_ring(y, hw, zb, zt, k=1.0):
    H = zt - zb
    pts = [(0, zt), (0.55 * hw, zt - 0.02 * H), (hw, zt - 0.20 * H), (hw, zb + 0.38 * H),
           (0.62 * hw, zb + 0.07 * H), (0, zb)]
    right = [Vector((x * k, y, z)) for x, z in pts]               # top .. bottom (idx 0..5)
    left = [Vector((-x * k, y, z)) for x, z in reversed(pts[1:5])]  # idx 6..9 : D', C', B', A'
    return right + left   # 10 verts: 0 top,1 A,2 B,3 C,4 D,5 bottom,6 D',7 C',8 B',9 A'


# fuselage station table: y, half width, z bottom, z top
FUS = {
    'cowl': [(2.62, 0.30, 0.93, 1.56), (2.30, 0.345, 0.88, 1.60), (1.80, 0.37, 0.86, 1.62), (1.30, 0.375, 0.85, 1.62),
             (0.95, 0.37, 0.84, 1.60)],
    'front': [(0.95, 0.37, 0.84, 1.60), (0.62, 0.35, 0.83, 1.56)],
    'cockpit': [(0.62, 0.35, 0.83, 1.56), (0.30, 0.335, 0.82, 1.52), (-0.02, 0.32, 0.82, 1.50),
                (-0.38, 0.30, 0.83, 1.48)],
    'rear': [(-0.38, 0.30, 0.83, 1.48), (-1.2, 0.26, 0.86, 1.44), (-2.0, 0.205, 0.91, 1.36), (-2.8, 0.13, 0.97, 1.26),
             (-3.35, 0.065, 1.00, 1.18), (-3.60, 0.02, 1.02, 1.12)],
}


def build_fuselage(M, col):
    parts = {}
    # --- main fuselage: front deck + cockpit U-shell (double sided) + rear
    mb = L.MeshBuilder('Fuselage')
    mb.tube_ring_frame([fus_ring(*r) for r in FUS['front']], M['ply'], flat=False, close_ends=False)
    cock = [fus_ring(*r) for r in FUS['cockpit']]
    u_rings = [[ring[i] for i in (1, 2, 3, 4, 5, 6, 7, 8, 9)] for ring in cock]
    mb.tube_ring_frame(u_rings, M['fuse_fabric'], flat=False, closed_ring=False, double_sided=True)
    mb.tube_ring_frame([fus_ring(*r) for r in FUS['rear']], M['fuse_fabric'], flat=False)
    # padded leather coaming around the cockpit opening (both sides + front/back)
    for sgn in (-1, 1):
        for a_, b_ in zip(cock[:-1], cock[1:]):
            tube(mb, M['leather'], a_[1 if sgn > 0 else 9] + V(0, 0, 0.012), b_[1 if sgn > 0 else 9] + V(0, 0, 0.012), 0.028, 6)
    tube(mb, M['leather'], V(-0.33, 0.62, 1.565), V(0.33, 0.62, 1.565), 0.026, 6)
    tube(mb, M['leather'], V(-0.285, -0.38, 1.49), V(0.285, -0.38, 1.49), 0.026, 6)
    # 3-ply turtle decking behind the cockpit (raised hump)
    mb.box((0, -0.80, 1.50), (0.34, 0.85, 0.06), M['ply'], taper=(0.6, 1.0))
    # tail post
    tube(mb, M['steel'], V(0, -3.55, 1.02), V(0, -3.62, 1.14), 0.02, 6)
    parts['Fuselage'] = mb.build(col)

    # --- cowl (split so the panels can detach): lower/sides, top-left, top-right
    cow = [fus_ring(*r) for r in FUS['cowl']]
    mb = L.MeshBuilder('Cowl_Lower')
    mb.tube_ring_frame([[r[i] for i in (2, 3, 4, 5, 6, 7, 8)] for r in cow], M['cowl'], flat=False, closed_ring=False,
                       double_sided=True)
    # radiator surround + front plate
    front = cow[0]
    mb.tube_ring_frame([[r[i] for i in range(10)] for r in (cow[0], tuple(v * 0.0 + Vector((v.x * 0.94, v.y + 0.015, 1.245 + (v.z - 1.245) * 0.94)) for v in cow[0]))],
                       M['cowl'], flat=True, close_ends=False)
    # louvres on both side panels (3 + 2 slits), dark steel
    for sgn in (-1, 1):
        for i, yy in enumerate((1.55, 1.42, 1.29)):
            mb.box((sgn * 0.378, yy, 1.18), (0.012, 0.075, 0.015), M['steel'])
        for i, yy in enumerate((1.50, 1.36)):
            mb.box((sgn * 0.378, yy, 1.32), (0.012, 0.075, 0.015), M['steel'])
        mb.box((sgn * 0.381, 1.00, 1.05), (0.012, 0.28, 0.20), M['cowl'])   # maintenance door
    parts['Cowl_Lower'] = mb.build(col)

    for nm, ids in (('Cowl_Top_R', (0, 1, 2)), ('Cowl_Top_L', (0, 9, 8))):
        mb = L.MeshBuilder(nm)
        rings = [[r[i] + (V(0, 0, 0.004)) for i in ids] for r in cow]
        mb.tube_ring_frame(rings, M['cowl'], flat=False, closed_ring=False, double_sided=True)
        # gun trough: raised rails
        sgn = 1 if nm.endswith('R') else -1
        mb.box((sgn * 0.115, 1.35, 1.625), (0.012, 1.3, 0.02), M['steel'])
        mb.box((sgn * 0.185, 1.35, 1.625), (0.012, 1.3, 0.02), M['steel'])
        parts[nm] = mb.build(col)
    return parts


def build_radiator(M, col):
    mb = L.MeshBuilder('Radiator')
    mb.box((0, 2.555, 1.245), (0.56, 0.09, 0.60), M['rad'], uvscale=2.0)
    mb.cylinder(V(0, 2.50, 1.54), V(0, 2.50, 1.60), 0.04, 0.045, M['brass'], segs=8)   # filler cap neck
    mb.cylinder(V(0, 2.50, 1.60), V(0, 2.50, 1.625), 0.052, 0.052, M['brass'], segs=8)
    return mb.build(col)


def build_engine(M, col):
    """Mercedes D.IIIa inline six, simplified but fully 3D: crankcase, six cylinders with water jackets,
    valve gear covers, manifolds, magnetos, carburettors, sump."""
    mb = L.MeshBuilder('Engine')
    zc = 1.02
    mb.box((0, 1.70, zc - 0.04), (0.50, 1.50, 0.24), M['engine'])                    # crankcase
    mb.box((0, 1.70, zc - 0.20), (0.34, 1.35, 0.14), M['engine'], taper=(0.85, 1.0))   # sump
    for i in range(6):
        y = 2.30 - i * 0.21
        mb.cylinder(V(0, y, zc + 0.08), V(0, y, zc + 0.40), 0.062, 0.062, M['steel'], segs=8)  # cylinder jacket
        mb.cylinder(V(0, y, zc + 0.40), V(0, y, zc + 0.44), 0.07, 0.05, M['engine'], segs=8)   # head
        for sx in (-1, 1):
            mb.box((sx * 0.075, y, zc + 0.34), (0.03, 0.08, 0.14), M['brass'])                  # valve/rocker tower
            tube(mb, M['steel'], V(sx * 0.10, y, zc + 0.30), V(sx * 0.19, y, zc + 0.22), 0.012, 5)  # intake/exhaust stubs
    mb.box((0, 1.70, zc + 0.50), (0.10, 1.30, 0.05), M['engine'])                       # camshaft cover
    # magnetos (two, rear left/right) + carb
    for sx in (-1, 1):
        mb.cylinder(V(sx * 0.19, 1.10, zc + 0.05), V(sx * 0.19, 0.95, zc + 0.05), 0.075, 0.075, M['brass'], segs=8)
    mb.box((-0.17, 1.55, zc - 0.02), (0.10, 0.14, 0.14), M['brass'])                       # carburettor
    # inlet manifold along left, exhaust manifold along right
    tube(mb, M['steel'], V(-0.19, 2.25, zc + 0.20), V(-0.19, 1.05, zc + 0.20), 0.022, 6)
    tube(mb, M['steel'], V(0.19, 2.25, zc + 0.22), V(0.19, 1.05, zc + 0.22), 0.026, 6)
    # propeller shaft + flange
    mb.cylinder(V(0, 2.62, HUB_Z), V(0, 2.40, HUB_Z), 0.035, 0.05, M['steel'], segs=8)
    # engine bearers (steel tube, both sides, fore-aft)
    for sx in (-1, 1):
        tube(mb, M['steel'], V(sx * 0.19, 2.40, zc - 0.20), V(sx * 0.19, 0.98, zc - 0.20), 0.022, 6)
    # firewall + fuel tank behind the engine
    mb.box((0, 0.92, 1.18), (0.70, 0.02, 0.62), M['cowl'])
    mb.box((0, 0.80, 1.26), (0.52, 0.24, 0.26), M['steel'])   # tank / instrument plinth
    return mb.build(col)


def build_exhaust(M, col):
    mb = L.MeshBuilder('Exhaust')
    for i in range(6):
        y = 2.30 - i * 0.21
        tube(mb, M['steel'], V(0.19, y, 1.24), V(0.40, y, 1.20), 0.022, 6)
    tube(mb, M['steel'], V(0.40, 2.30, 1.20), V(0.40, 0.30, 1.20), 0.045, 8)
    mb.cylinder(V(0.40, 0.30, 1.20), V(0.40, 0.05, 1.19), 0.045, 0.032, M['steel'], segs=8)
    return mb.build(col)


# ------------------------------------------------------------------ cockpit
def dial(mb, mat, cx, y, cz, r, cell, n=10):
    """Flat dial disc facing the pilot (-Y) textured with one cell of the 4x4 gauge atlas."""
    gx, gy = cell % 4, cell // 4
    uc, vc = (gx * 64 + 32) / 256.0, 1.0 - (gy * 64 + 32) / 256.0
    verts, angs = [], []
    for k in range(n):
        a = 2 * math.pi * k / n
        angs.append(a)
        verts.append(mb.bm.verts.new(Vector((cx + r * math.cos(a), y, cz + r * math.sin(a)))))
    f = mb.bm.faces.new(verts)
    f.material_index = mb.slot(mat)
    f.smooth = False
    for lp, a in zip(f.loops, angs):
        lp[mb.uv].uv = (uc + (27 / 256.0) * math.cos(a), vc + (27 / 256.0) * math.sin(a))
    return f


def build_cockpit(M, col):
    mb = L.MeshBuilder('Cockpit_Interior')
    # floor boards + seat tub
    mb.box((0, 0.10, 0.905), (0.50, 1.20, 0.025), M['ply'])
    mb.box((0, -0.28, 1.00), (0.44, 0.10, 0.28), M['leather'], rot=(math.radians(-12), 0, 0))    # seat back
    mb.box((0, -0.12, 0.96), (0.44, 0.36, 0.06), M['leather'])                                    # seat base
    mb.box((0, -0.34, 1.26), (0.40, 0.05, 0.22), M['leather'], rot=(math.radians(-8), 0, 0))      # headrest pad
    # instrument panel (board with gauges) on the rear face of the plinth, y = 0.66
    mb.box((0, 0.665, 1.36), (0.52, 0.025, 0.30), M['ply'])
    # gauges: cylinders facing the pilot (-Y). UV uses atlas via per-gauge quads
    gauge_pos = [(-0.17, 1.44), (0.0, 1.44), (0.17, 1.44), (-0.09, 1.30), (0.09, 1.30)]
    for i, (gx, gz) in enumerate(gauge_pos):
        mb.cylinder(V(gx, 0.652, gz), V(gx, 0.640, gz), 0.052, 0.050, M['steel'], segs=10)   # bezel
        dial(mb, M['gauge'], gx, 0.6355, gz, 0.046, i)                                        # dial face
    # switch box + magneto switch + hand pump (left wall)
    mb.box((0.18, 0.64, 1.24), (0.09, 0.05, 0.06), M['engine'])
    mb.cylinder(V(0.18, 0.60, 1.24), V(0.18, 0.62, 1.24), 0.012, 0.012, M['brass'], segs=6)
    mb.cylinder(V(-0.30, 0.15, 1.12), V(-0.30, 0.45, 1.12), 0.022, 0.022, M['steel'], segs=6)    # fuel pressure pump barrel
    mb.cylinder(V(-0.30, 0.10, 1.12), V(-0.30, 0.15, 1.12), 0.035, 0.035, M['brass'], segs=6)    # pump handle knob
    # compass (low, left)
    mb.cylinder(V(-0.24, 0.62, 0.98), V(-0.24, 0.52, 0.98), 0.06, 0.05, M['brass'], segs=10)
    # clock
    mb.cylinder(V(0.24, 0.652, 1.30), V(0.24, 0.640, 1.30), 0.037, 0.036, M['brass'], segs=8)
    dial(mb, M['gauge'], 0.24, 0.6355, 1.30, 0.032, 5)
    # lap belt (webbing) + buckle
    mb.box((-0.26, -0.10, 1.00), (0.05, 0.35, 0.012), M['webbing'], rot=(0, 0, 0.0))
    mb.box((0.26, -0.10, 1.00), (0.05, 0.35, 0.012), M['webbing'])
    mb.box((0.0, 0.04, 1.00), (0.07, 0.05, 0.015), M['brass'])
    # gun breech blocks + charging handles poking into the cockpit
    for sx in (-1, 1):
        mb.box((sx * 0.115, 0.76, 1.50), (0.075, 0.30, 0.13), M['engine'])
        mb.cylinder(V(sx * 0.115, 0.61, 1.50), V(sx * 0.115, 0.60, 1.50), 0.015, 0.015, M['brass'], segs=6)
        mb.box((sx * 0.115, 0.70, 1.575), (0.02, 0.06, 0.03), M['steel'])    # charging handle
    # rudder bar mount + foot straps (the bar itself is its own object)
    mb.box((0, 0.57, 0.945), (0.12, 0.10, 0.04), M['steel'])
    # cable bell-crank / control rods running down the floor
    tube(mb, M['steel'], V(-0.10, 0.50, 0.93), V(-0.10, -0.60, 0.93), 0.008, 4)
    tube(mb, M['steel'], V(0.10, 0.50, 0.93), V(0.10, -0.60, 0.93), 0.008, 4)
    # tubular reflector-less ring & bead gunsight on the front deck
    tube(mb, M['steel'], V(0.0, 0.92, 1.60), V(0.0, 0.92, 1.76), 0.012, 5)
    mb.cylinder(V(0, 0.92, 1.76), V(0, 0.905, 1.76), 0.045, 0.045, M['steel'], segs=10)
    mb.cylinder(V(0, 0.905, 1.76), V(0, 0.90, 1.76), 0.033, 0.033, M['engine'], segs=10)     # ring hole filler (dark)
    mb.box((0.0, 1.55, 1.675), (0.01, 0.01, 0.05), M['steel'])                                # foresight
    return mb.build(col)


def build_frame(M, col):
    """Welded steel-tube fuselage structure (box girder) visible inside the cockpit and under the fabric aft."""
    mb = L.MeshBuilder('Fuselage_Frame')
    st = [(0.95, 0.335, 0.885, 1.535), (0.62, 0.31, 0.875, 1.485), (0.30, 0.295, 0.865, 1.445), (-0.02, 0.28, 0.865, 1.425),
          (-0.38, 0.265, 0.875, 1.405), (-1.0, 0.225, 0.905, 1.365), (-1.6, 0.185, 0.935, 1.315), (-2.2, 0.145, 0.965, 1.265),
          (-2.8, 0.10, 0.99, 1.215), (-3.3, 0.055, 1.015, 1.155), (-3.55, 0.02, 1.03, 1.10)]
    # longerons
    for sx in (-1, 1):
        for zi in (2, 3):   # 2: bottom of bay, 3: top of bay
            pts = [V(sx * s[1], s[0], s[zi]) for s in st]
            for a_, b_ in zip(pts[:-1], pts[1:]):
                tube(mb, M['steel'], a_, b_, 0.016, 5)
    # cross frames + side diagonals every bay
    for k, s in enumerate(st):
        y, hw, zb, zt = s
        tube(mb, M['steel'], V(-hw, y, zt), V(hw, y, zt), 0.013, 5)
        tube(mb, M['steel'], V(-hw, y, zb), V(hw, y, zb), 0.013, 5)
        for sx in (-1, 1):
            tube(mb, M['steel'], V(sx * hw, y, zb), V(sx * hw, y, zt), 0.013, 5)
    for sx in (-1, 1):
        for a_, b_ in zip(st[:-1], st[1:]):
            d = 1 if (st.index(a_) % 2 == 0) else -1
            pa = V(sx * a_[1], a_[0], a_[2] if d > 0 else a_[3])
            pb = V(sx * b_[1], b_[0], b_[3] if d > 0 else b_[2])
            tube(mb, M['steel'], pa, pb, 0.008, 4)
    return mb.build(col)


def build_stick(M, col):
    mb = L.MeshBuilder('Control_Stick')
    tube(mb, M['steel'], V(0, 0.20, 0.93), V(0, 0.20, 1.30), 0.015, 6)
    mb.cylinder(V(0, 0.20, 1.30), V(0, 0.20, 1.40), 0.026, 0.032, M['wood'], segs=8)          # grip
    mb.box((0, 0.22, 1.37), (0.03, 0.03, 0.05), M['brass'])                                    # gun trigger lever pair
    mb.box((0, 0.18, 1.34), (0.03, 0.03, 0.04), M['brass'])
    return mb.build(col)


def build_rudder_bar(M, col):
    mb = L.MeshBuilder('Rudder_Bar')
    tube(mb, M['wood'], V(-0.24, 0.55, 0.97), V(0.24, 0.55, 0.97), 0.022, 6)
    for sx in (-1, 1):
        mb.box((sx * 0.17, 0.53, 0.99), (0.08, 0.10, 0.02), M['leather'])   # foot straps
    return mb.build(col)


def build_throttle(M, col):
    mb = L.MeshBuilder('Throttle_Lever')
    mb.box((-0.295, 0.20, 1.12), (0.02, 0.18, 0.025), M['steel'])    # quadrant plate
    tube(mb, M['steel'], V(-0.295, 0.20, 1.12), V(-0.295, 0.20, 1.25), 0.008, 4)
    mb.cylinder(V(-0.295, 0.20, 1.25), V(-0.295, 0.20, 1.29), 0.016, 0.016, M['brass'], segs=6)
    return mb.build(col)


# ------------------------------------------------------------------ guns
def build_guns(M, col):
    out = []
    for nm, sx in (('Gun_L', -1), ('Gun_R', 1)):
        mb = L.MeshBuilder(nm)
        x = sx * 0.15
        z = 1.655
        mb.box((x, 0.95, z), (0.075, 0.36, 0.11), M['engine'])                                  # receiver
        mb.cylinder(V(x, 1.13, z + 0.01), V(x, 1.78, z + 0.01), 0.040, 0.040, M['steel'], segs=10)  # cooling jacket
        for yy in (1.22, 1.32, 1.42, 1.52, 1.62, 1.72):
            mb.box((x, yy, z + 0.055), (0.03, 0.03, 0.012), M['engine'])                        # jacket ventilation ribs
        mb.cylinder(V(x, 1.78, z + 0.01), V(x, 1.98, z + 0.01), 0.012, 0.012, M['engine'], segs=6)   # barrel
        mb.cylinder(V(x, 1.98, z + 0.01), V(x, 2.02, z + 0.01), 0.02, 0.016, M['engine'], segs=6)    # muzzle booster
        mb.box((x, 0.80, z - 0.01), (0.07, 0.10, 0.08), M['steel'])                              # backplate
        mb.box((x, 0.98, z - 0.085), (0.05, 0.16, 0.06), M['engine'])                            # feed block / ammo chute
        mb.box((x, 1.20, z - 0.10), (0.05, 0.40, 0.04), M['steel'])
        out.append(mb.build(col))
    return out


# ------------------------------------------------------------------ wings
def build_wings(M, col):
    parts = {}
    # upper wing halves (ailerons are separate parts)
    fh = 0.74
    def f1u(x):
        if x < 0.9:
            return 0.80 + 0.20 * (x / 0.9)      # curved trailing-edge cut-out over the pilot
        return 1.0 if x < 1.05 else fh
    for nm, side in (('Wing_Upper_R', 1), ('Wing_Upper_L', -1)):
        mb = L.MeshBuilder(nm)
        st = [0.0, 0.45, 0.9, 1.049, 1.051, 2.1, 3.2, 3.8]
        # add tip stations
        tip_len = 0.65
        x1 = SPAN_U / 2
        st += [x1 - tip_len * u for u in (0.75, 0.5, 0.28, 0.1, 0.0)]
        wing_half(mb, M['lozenge'], side, 0.0, x1, Y_LE_U, Z_U, CH_U, 0.0, f1u, tip_len, 1.0, stations=st)
        parts[nm] = mb.build(col)
    for nm, side in (('Aileron_R', 1), ('Aileron_L', -1)):
        mb = L.MeshBuilder(nm)
        x1 = SPAN_U / 2
        tip_len = 0.65
        st = [1.06, 2.1, 3.2, 3.8] + [x1 - tip_len * u for u in (0.75, 0.5, 0.28, 0.1, 0.0)]
        wing_half(mb, M['lozenge'], side, 1.05, x1, Y_LE_U, Z_U, CH_U, fh, None, tip_len, 1.0, stations=st)
        # steel tube frame ribs / control horn
        mb.box((side * 2.6, Y_LE_U - CH_U * 0.80, Z_U + 0.045), (0.02, 0.10, 0.07), M['steel'])
        parts[nm] = mb.build(col)
    # lower wings
    tip_len = 0.60
    x1 = SPAN_L / 2
    for nm, side in (('Wing_Lower_R', 1), ('Wing_Lower_L', -1)):
        mb = L.MeshBuilder(nm)
        st = [0.30, 0.9, 1.6, 2.2, 2.7] + [x1 - tip_len * u for u in (0.75, 0.5, 0.28, 0.1, 0.0)]
        wing_half(mb, M['lozenge'], side, 0.30, x1, Y_LE_L, Z_L, CH_L, 0.0, None, tip_len, 0.9, stations=st)
        parts[nm] = mb.build(col)
    return parts


def build_struts(M, col):
    out = {}
    # spar y positions
    yfu = lambda f: Y_LE_U - f * CH_U
    yfl = lambda f: Y_LE_L - f * CH_L
    XS = 2.25
    mb = L.MeshBuilder('Interplane_Struts_R')
    mbl = L.MeshBuilder('Interplane_Struts_L')
    for b, sx in ((mb, 1), (mbl, -1)):
        for fu, fl in ((0.20, 0.43), (0.63, 0.43)):
            top = V(sx * XS, yfu(fu), Z_U - 0.03)
            bot = V(sx * XS, yfl(fl), Z_L + 0.03)
            streamline(b, M['strut'], bot, top, 0.12, 0.045)
            # steel fittings
            b.box(tuple(top), (0.07, 0.07, 0.04), M['steel'])
            b.box(tuple(bot), (0.07, 0.07, 0.04), M['steel'])
        # cross bracing wires (X) between the two struts, in the strut plane
        for (fa, fb) in ((0.20, 0.65), (0.63, 0.22)):
            a_ = V(sx * XS, yfu(fa), Z_U - 0.04)
            b_ = V(sx * XS, yfl(fb), Z_L + 0.04)
            tube(b, M['steel'], a_, b_, 0.005, 3)
        # flying wire: strut bottom to cabane top (root)
        tube(b, M['steel'], V(sx * XS, yfl(0.22), Z_L + 0.05), V(sx * 0.55, yfu(0.20), Z_U - 0.06), 0.005, 3)
        tube(b, M['steel'], V(sx * XS, yfl(0.65), Z_L + 0.05), V(sx * 0.55, yfu(0.63), Z_U - 0.06), 0.005, 3)
        # landing wire: strut top down to the lower wing root at the fuselage
        tube(b, M['steel'], V(sx * XS, yfu(0.20), Z_U - 0.06), V(sx * 0.34, yfl(0.22), Z_L), 0.005, 3)
        tube(b, M['steel'], V(sx * XS, yfu(0.63), Z_U - 0.06), V(sx * 0.34, yfl(0.65), Z_L), 0.005, 3)
    out['Interplane_Struts_R'] = mb.build(col)
    out['Interplane_Struts_L'] = mbl.build(col)
    # cabane
    mb = L.MeshBuilder('Cabane')
    for sx in (-1, 1):
        # front cabane strut: from fuselage top out to front spar
        streamline(mb, M['strut'], V(sx * 0.20, yfu(0.20), 1.57), V(sx * 0.62, yfu(0.20), Z_U - 0.05), 0.10, 0.038)
        # rear cabane strut: nearly vertical
        streamline(mb, M['strut'], V(sx * 0.31, yfu(0.63), 1.49), V(sx * 0.50, yfu(0.63), Z_U - 0.05), 0.10, 0.038)
        for yy_, xx_ in ((yfu(0.20), 0.62), (yfu(0.63), 0.50)):
            mb.box((sx * xx_, yy_, Z_U - 0.03), (0.07, 0.07, 0.045), M['steel'])
    # centre-section X wires across the cabane
    tube(mb, M['steel'], V(-0.62, yfu(0.20), Z_U - 0.06), V(0.20, yfu(0.20), 1.57), 0.005, 3)
    tube(mb, M['steel'], V(0.62, yfu(0.20), Z_U - 0.06), V(-0.20, yfu(0.20), 1.57), 0.005, 3)
    out['Cabane'] = mb.build(col)
    return out


# ------------------------------------------------------------------ tail
def build_tail(M, col):
    parts = {}
    zt = 1.09
    # tailplane (fixed), elevators separate
    mb = L.MeshBuilder('Tailplane')
    hs = 1.50
    for side in (-1, 1):
        wing_half(mb, M['tail_white'], side, 0.0, hs, -3.00, zt, 1.0, 0.0, lambda x: 0.45, 0.45, 1.0, sym=True,
                  le_sweep=0.5, stations=[0.0, 0.6, 1.05, 1.17, 1.30, 1.42, 1.50])
    parts['Tailplane'] = mb.build(col)
    for nm, side in (('Elevator_L', -1), ('Elevator_R', 1)):
        mb = L.MeshBuilder(nm)
        wing_half(mb, M['tail_white'], side, 0.07, hs, -3.00, zt, 1.0, 0.45, None, 0.45, 1.0, sym=True, le_sweep=0.5,
                  stations=[0.07, 0.6, 1.05, 1.17, 1.30, 1.42, 1.50])
        # balance horn on the outer end (forward extension)
        mb.box((side * 1.40, -3.00 - 0.40, zt + 0.0), (0.18, 0.20, 0.025), M['tail_white'])
        parts[nm] = mb.build(col)
    # fin (fixed triangular)
    mb = L.MeshBuilder('Fin')
    mb.polygon_prism([(-3.00, 1.11), (-3.58, 1.11), (-3.58, 1.62), (-3.20, 1.42)], -0.025, 0.025, M['tail_white'], plane='YZ')
    # rudder (balanced), hinge at y=-3.60
    parts['Fin'] = mb.build(col)
    mb = L.MeshBuilder('Rudder')
    outline = [(-3.60, 1.10), (-3.60, 1.88), (-3.78, 1.95), (-3.94, 1.88), (-4.05, 1.62), (-4.05, 1.18), (-3.92, 1.04)]
    # horn (balance area forward of hinge at the top)
    mb.polygon_prism(outline, -0.022, 0.022, M['tail_white'], plane='YZ')
    mb.polygon_prism([(-3.60, 1.62), (-3.60, 1.88), (-3.42, 1.80), (-3.42, 1.66)], -0.022, 0.022, M['tail_white'], plane='YZ')
    parts['Rudder'] = mb.build(col)
    # tail bracing wires + control horns
    mb = L.MeshBuilder('Tail_Rigging')
    for sx in (-1, 1):
        tube(mb, M['steel'], V(sx * 1.05, -3.4, zt + 0.03), V(0.0, -3.50, 1.50), 0.004, 3)
        tube(mb, M['steel'], V(sx * 1.05, -3.4, zt - 0.03), V(0.0, -3.50, 1.00), 0.004, 3)
        mb.box((sx * 0.25, -3.62, zt - 0.06), (0.03, 0.12, 0.11), M['steel'])       # elevator horn
    mb.box((0.0, -3.62, 1.00), (0.03, 0.10, 0.10), M['steel'])                      # rudder horn
    parts['Tail_Rigging'] = mb.build(col)
    # tail skid (sprung wooden skid with steel shoe)
    mb = L.MeshBuilder('Tail_Skid')
    streamline(mb, M['wood'], V(0, -3.42, 0.99), V(0, -3.80, 0.72), 0.09, 0.05)
    mb.box((0, -3.83, 0.70), (0.06, 0.14, 0.04), M['steel'], rot=(math.radians(40), 0, 0))
    mb.cylinder(V(0, -3.40, 0.97), V(0, -3.44, 0.95), 0.03, 0.03, M['rubber'], segs=6)       # shock cord wrap
    parts['Tail_Skid'] = mb.build(col)
    return parts


# ------------------------------------------------------------------ undercarriage + prop
def build_gear(M, col):
    parts = {}
    zc = WHEEL_R
    # axle in aerofoil fairing between the wheels, on the "Gear" bone
    mb = L.MeshBuilder('Axle_Fairing')
    x = TRACK / 2 - 0.10
    wing_half(mb, M['fuse_fabric'], 1, 0.0, x, AXLE_Y + 0.20, zc, 0.40, 0.0, None, 0.30, 0.9, sym=True,
              le_sweep=0.2, stations=[0.0, 0.3, 0.6, 0.85, 0.7 + 0.0, 0.76, 0.80, 0.84])
    wing_half(mb, M['fuse_fabric'], -1, 0.0, x, AXLE_Y + 0.20, zc, 0.40, 0.0, None, 0.30, 0.9, sym=True,
              le_sweep=0.2, stations=[0.0, 0.3, 0.6, 0.85, 0.7 + 0.0, 0.76, 0.80, 0.84])
    for sx in (-1, 1):
        tube(mb, M['steel'], V(sx * (x - 0.02), AXLE_Y, zc), V(sx * (TRACK / 2 + 0.05), AXLE_Y, zc), 0.022, 8)  # axle stub
        for k in range(5):   # rubber shock-cord wraps where the legs attach
            yy = sx * 0 + AXLE_Y - 0.0
            mb.cylinder(V(sx * (0.62 + 0.02 * k), AXLE_Y, zc + 0.015), V(sx * (0.62 + 0.02 * k), AXLE_Y, zc + 0.015), 0.01, 0.01, M['rubber'], segs=3)
    parts['Axle_Fairing'] = mb.build(col)
    # undercarriage V-struts (fixed to the fuselage; streamlined), fore and aft leg per side
    mb = L.MeshBuilder('Gear_Struts')
    for sx in (-1, 1):
        for yy_top, yy_bot in ((0.55, AXLE_Y + 0.18), (-0.05, AXLE_Y - 0.15)):
            streamline(mb, M['strut'], V(sx * 0.31, yy_top, 0.90), V(sx * (TRACK / 2 - 0.12), yy_bot, zc + 0.06), 0.10, 0.04)
        # horizontal spreader across the leg tops
    tube(mb, M['steel'], V(-0.30, 0.55, 0.90), V(0.30, 0.55, 0.90), 0.02, 6)
    tube(mb, M['steel'], V(-0.30, -0.05, 0.90), V(0.30, -0.05, 0.90), 0.02, 6)
    parts['Gear_Struts'] = mb.build(col)
    # wheels (rotate about X) incl. fabric cover discs
    for nm, sx in (('Wheel_L', -1), ('Wheel_R', 1)):
        mb = L.MeshBuilder(nm)
        cx = sx * TRACK / 2
        # tyre: cylinder along X
        mb.cylinder(V(cx - WHEEL_W / 2, AXLE_Y, zc), V(cx + WHEEL_W / 2, AXLE_Y, zc), WHEEL_R, WHEEL_R, M['rubber'], segs=16)
        # rim ring + fabric covers (slightly convex discs on both sides)
        for side_ in (-1, 1):
            xx = cx + side_ * (WHEEL_W / 2 + 0.004)
            mb.cylinder(V(xx, AXLE_Y, zc), V(xx + side_ * 0.012, AXLE_Y, zc), WHEEL_R * 0.88, WHEEL_R * 0.80, M['fuse_fabric'], segs=16)
        mb.cylinder(V(cx - 0.07, AXLE_Y, zc), V(cx + 0.07, AXLE_Y, zc), 0.04, 0.04, M['steel'], segs=8)   # hub cap
        # valve-cover rectangle (Albatros-built detail)
        mb.box((cx + sx * 0.062, AXLE_Y, zc + WHEEL_R * 0.78), (0.02, 0.05, 0.06), M['steel'])
        parts[nm] = mb.build(col)
    return parts


def build_prop(M, col):
    mb = L.MeshBuilder('Propeller')
    R = PROP_D / 2
    r0 = 0.12
    rs = [r0, 0.28, 0.5, 0.8, 1.1, R]
    chords = [0.20, 0.24, 0.25, 0.23, 0.18, 0.12]
    thick = [0.050, 0.044, 0.036, 0.028, 0.022, 0.016]
    twist = [38, 30, 22, 16, 12, 9]
    for sgn in (1, -1):
        rings = []
        for r, c, t, a in zip(rs, chords, thick, twist):
            ang = math.radians(a)
            ca, sa = math.cos(ang), math.sin(ang)
            ring = []
            for u_, v_ in ((-0.5, 0), (-0.25, 0.5), (0.25, 0.5), (0.5, 0), (0.25, -0.5), (-0.25, -0.5)):
                u, v = u_ * c, v_ * t
                ring.append(Vector((u * ca - v * sa, HUB_Y + u * sa + v * ca, HUB_Z + sgn * r)))
            rings.append(ring)
        mb.tube_ring_frame(rings, M['wood'], flat=False)
        # brass leading-edge / tip cap
        mb.box((0, HUB_Y + 0.004, HUB_Z + sgn * (R - 0.04)), (0.12, 0.016, 0.07), M['brass'])
    # hub: two plates + bolts + retaining nut
    mb.cylinder(V(0, HUB_Y - 0.03, HUB_Z), V(0, HUB_Y + 0.04, HUB_Z), 0.09, 0.09, M['steel'], segs=12)
    mb.cylinder(V(0, HUB_Y + 0.04, HUB_Z), V(0, HUB_Y + 0.16, HUB_Z), 0.065, 0.04, M['steel'], segs=10)   # nose cap (reaches y=2.90)
    for k in range(6):
        a = k * math.pi / 3
        mb.cylinder(V(0.07 * math.cos(a), HUB_Y + 0.04, HUB_Z + 0.07 * math.sin(a)),
                    V(0.07 * math.cos(a), HUB_Y + 0.06, HUB_Z + 0.07 * math.sin(a)), 0.011, 0.011, M['brass'], segs=5)
    return mb.build(col)


def build_markings(M, col):
    """Balkenkreuz decals as thin alpha quads (fuselage sides, rudder, wing top / bottom)."""
    mb = L.MeshBuilder('Markings')
    def decal(cx, cy, cz, s, normal_axis, flip=1.0):
        h = s / 2
        if normal_axis == 'x':
            pts = [V(cx, cy - h, cz - h), V(cx, cy + h, cz - h), V(cx, cy + h, cz + h), V(cx, cy - h, cz + h)]
        else:
            pts = [V(cx - h, cy, cz - h), V(cx + h, cy, cz - h), V(cx + h, cy, cz + h), V(cx - h, cy, cz + h)]
        if flip < 0:
            pts = pts[::-1]
        if normal_axis == 'z':
            pts = [V(cx - h, cy - h, cz), V(cx + h, cy - h, cz), V(cx + h, cy + h, cz), V(cx - h, cy + h, cz)]
            if flip < 0:
                pts = pts[::-1]
        f = mb.quad(*pts, M['marking'], flat=True)
        # explicit 0..1 UVs
        for face in f:
            for lp, uv in zip(face.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
                lp[mb.uv].uv = uv
    for sx in (-1, 1):
        decal(sx * (0.28 + 0.004), -2.30, 1.14, 0.62, 'x', sx)                       # fuselage
    decal(0.026, -3.85, 1.50, 0.40, 'x', 1)
    decal(-0.026, -3.85, 1.50, 0.40, 'x', -1)                                      # rudder
    for sx in (-1, 1):
        decal(sx * 3.40, Y_LE_U - 0.80, Z_U + 0.125, 0.90, 'z', 1)                 # upper wing top
        decal(sx * 2.60, Y_LE_L - 0.60, Z_L - 0.085, 0.80, 'z', -1)                # lower wing underside
    return mb.build(col)


# ------------------------------------------------------------------ rig, parenting, animation
BONES = [
    # name, head, tail, parent
    ('Root', (0, 0, 0), (0, 0, 0.25), None),
    ('Body', (0, AXLE_Y, WHEEL_R), (0, AXLE_Y, WHEEL_R + 0.25), 'Root'),
    ('Prop', (0, HUB_Y, HUB_Z), (0, HUB_Y + 0.2, HUB_Z), 'Body'),
    ('Aileron_L', (-1.05, Y_LE_U - CH_U * 0.74, Z_U), (-4.30, Y_LE_U - CH_U * 0.74, Z_U), 'Body'),
    ('Aileron_R', (1.05, Y_LE_U - CH_U * 0.74, Z_U), (4.30, Y_LE_U - CH_U * 0.74, Z_U), 'Body'),
    ('Elevator_L', (-0.07, -3.45, 1.09), (-1.5, -3.45, 1.09), 'Body'),
    ('Elevator_R', (0.07, -3.45, 1.09), (1.5, -3.45, 1.09), 'Body'),
    ('Rudder', (0, -3.60, 1.04), (0, -3.60, 1.90), 'Body'),
    ('Stick', (0, 0.20, 0.93), (0, 0.20, 1.40), 'Body'),
    ('RudderBar', (0, 0.55, 0.90), (0, 0.55, 1.05), 'Body'),
    ('Throttle', (-0.295, 0.20, 1.12), (-0.295, 0.20, 1.30), 'Body'),
    ('Gear', (0, AXLE_Y, WHEEL_R), (0, AXLE_Y, WHEEL_R + 0.2), 'Body'),
    ('Wheel_L', (-TRACK / 2 - 0.12, AXLE_Y, WHEEL_R), (-TRACK / 2 + 0.12, AXLE_Y, WHEEL_R), 'Gear'),
    ('Wheel_R', (TRACK / 2 - 0.12, AXLE_Y, WHEEL_R), (TRACK / 2 + 0.12, AXLE_Y, WHEEL_R), 'Gear'),
    ('Tail_Skid', (0, -3.42, 0.99), (0, -3.80, 0.72), 'Body'),
]


def make_rig():
    data = bpy.data.armatures.new('Albatros_DV_Rig')
    arm = bpy.data.objects.new('Albatros_DV_Rig', data)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for name, head, tail, parent in BONES:
        b = data.edit_bones.new(name)
        b.head, b.tail = Vector(head), Vector(tail)
        if parent:
            b.parent = eb[parent]
        eb[name] = b
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.view_layer.update()
    return arm


def parent_to_bone(ob, arm, bone_name):
    pb = arm.pose.bones[bone_name]
    ob.parent = arm
    ob.parent_type = 'BONE'
    ob.parent_bone = bone_name
    tail_m = arm.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.length, 0))
    ob.matrix_parent_inverse = tail_m.inverted()


def key(arm, bone, frame, **rot_or_loc):
    pb = arm.pose.bones[bone]
    pb.rotation_mode = 'XYZ'
    if 'rot' in rot_or_loc:
        pb.rotation_euler = tuple(math.radians(a) for a in rot_or_loc['rot'])
        pb.keyframe_insert('rotation_euler', frame=frame)
    if 'loc' in rot_or_loc:
        pb.location = rot_or_loc['loc']
        pb.keyframe_insert('location', frame=frame)


def reset_pose(arm):
    for pb in arm.pose.bones:
        pb.rotation_mode = 'XYZ'
        pb.rotation_euler = (0, 0, 0)
        pb.location = (0, 0, 0)


def new_action(arm, name, frame_end):
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm.animation_data_create()
    arm.animation_data.action = act
    reset_pose(arm)
    act.use_frame_range = True
    act.frame_start, act.frame_end = 0, frame_end
    return act


def make_animations(arm):
    D = 30
    # --- loops
    new_action(arm, 'Prop_Spin', 8)
    for f, a in ((0, 0), (8, 360)):
        key(arm, 'Prop', f, rot=(0, a, 0))
    new_action(arm, 'Wheels_Roll', 20)
    for f, a in ((0, 0), (20, 360)):
        key(arm, 'Wheel_L', f, rot=(0, a, 0))
        key(arm, 'Wheel_R', f, rot=(0, a, 0))
    # --- control clips (neutral -> full -> neutral); surface + cockpit control move together
    def control_clip(name, surfaces):
        new_action(arm, name, D)
        for f, s in ((0, 0.0), (D // 2, 1.0), (D, 0.0)):
            for bone, rot in surfaces:
                key(arm, bone, f, rot=tuple(r * s for r in rot))
    control_clip('Control_Roll_Left', [('Aileron_L', (0, -25, 0)), ('Aileron_R', (0, 25, 0)), ('Stick', (0, 0, -18))])
    control_clip('Control_Roll_Right', [('Aileron_L', (0, 25, 0)), ('Aileron_R', (0, -25, 0)), ('Stick', (0, 0, 18))])
    control_clip('Control_Pitch_Up', [('Elevator_L', (0, -28, 0)), ('Elevator_R', (0, 28, 0)), ('Stick', (-18, 0, 0))])
    control_clip('Control_Pitch_Down', [('Elevator_L', (0, 28, 0)), ('Elevator_R', (0, -28, 0)), ('Stick', (18, 0, 0))])
    control_clip('Control_Yaw_Left', [('Rudder', (0, -30, 0)), ('RudderBar', (0, 0, 20))])
    control_clip('Control_Yaw_Right', [('Rudder', (0, 30, 0)), ('RudderBar', (0, 0, -20))])
    # --- throttle
    new_action(arm, 'Throttle_Sweep', D)
    for f, a in ((0, 0), (D // 2, 40), (D, 0)):
        key(arm, 'Throttle', f, rot=(a, 0, 0))
    # --- gear / skid compression bounce (shock-cord axle travels up, skid pivots)
    new_action(arm, 'Gear_Compress', D)
    for f, z, sk in ((0, 0.0, 0), (8, 0.07, 10), (16, 0.0, 0), (24, 0.025, 4), (D, 0.0, 0)):
        key(arm, 'Gear', f, loc=(0, 0, z))
        key(arm, 'Tail_Skid', f, rot=(sk, 0, 0))
    # --- static poses (2-frame holds)
    new_action(arm, 'Pose_Flight', 1)
    for f in (0, 1):
        key(arm, 'Body', f, rot=(0, 0, 0))
    new_action(arm, 'Pose_Parked', 1)
    for f in (0, 1):
        key(arm, 'Body', f, rot=(math.degrees(PARK_PITCH), 0, 0))
    reset_pose(arm)
    arm.animation_data.action = bpy.data.actions['Pose_Parked']


# ------------------------------------------------------------------ attachments / colliders
def build_attachments(arm, col):
    pts = {
        'ATT_Muzzle_L': (-0.15, 2.03, 1.665, 'Body'),
        'ATT_Muzzle_R': (0.15, 2.03, 1.665, 'Body'),
        'ATT_Seat_Pilot': (0.0, -0.12, 1.12, 'Body'),
        'ATT_Exhaust': (0.40, 0.04, 1.19, 'Body'),
        'ATT_Engine_Smoke': (0.0, 1.70, 1.60, 'Body'),
        'ATT_Engine_Fire': (0.0, 1.70, 1.30, 'Body'),
        'ATT_Fuel_Leak': (0.0, 0.80, 0.84, 'Body'),
        'ATT_Cockpit_Cam': (0.0, -0.22, 1.40, 'Body'),
        'ATT_Wingtip_L': (-4.45, Y_LE_U - 0.5, Z_U, 'Body'),
        'ATT_Wingtip_R': (4.45, Y_LE_U - 0.5, Z_U, 'Body'),
        'ATT_Tail_Smoke': (0.0, -4.05, 1.10, 'Body'),
        'ATT_Prop_Hub': (0.0, 2.90, HUB_Z, 'Prop'),
        'ATT_Wheel_Dust_L': (-TRACK / 2, AXLE_Y, 0.02, 'Wheel_L'),
        'ATT_Wheel_Dust_R': (TRACK / 2, AXLE_Y, 0.02, 'Wheel_R'),
        'ATT_CoG': (0.0, 0.35, 1.25, 'Body'),
    }
    out = []
    for nm, (x, y, z, bone) in pts.items():
        e = L.empty(nm, (x, y, z), size=0.12, col=col)
        parent_to_bone(e, arm, bone)
        out.append(e)
    return out


def build_colliders(arm, col):
    boxes = {
        'COL_Fuselage': ((0, -0.7, 1.20), (0.72, 6.6, 0.82)),
        'COL_Wing_Upper': ((0, Y_LE_U - 0.8, Z_U), (SPAN_U, CH_U, 0.16)),
        'COL_Wing_Lower': ((0, Y_LE_L - 0.6, Z_L), (SPAN_L, CH_L, 0.12)),
        'COL_Tail': ((0, -3.55, 1.25), (3.0, 1.2, 0.75)),
        'COL_Gear_L': ((-TRACK / 2, AXLE_Y, WHEEL_R), (0.12, 0.75, 0.75)),
        'COL_Gear_R': ((TRACK / 2, AXLE_Y, WHEEL_R), (0.12, 0.75, 0.75)),
    }
    out = []
    for nm, (c, s) in boxes.items():
        ob = L.collision_box(nm, c, s, col=col)
        bone = 'Wheel_L' if nm.endswith('Gear_L') else 'Wheel_R' if nm.endswith('Gear_R') else 'Body'
        parent_to_bone(ob, arm, bone)
        out.append(ob)
    return out


# ------------------------------------------------------------------ main
def main(preview=False):
    L.reset_scene()
    os.makedirs(OUT, exist_ok=True)
    col = L.collection('Albatros_DV')
    M = make_materials()
    arm = make_rig()

    visible = []
    bone_of = {}

    def add(ob, bone):
        bone_of[ob.name] = bone
        visible.append(ob)

    fus = build_fuselage(M, col)
    for nm, ob in fus.items():
        add(ob, 'Body')
    add(build_radiator(M, col), 'Body')
    add(build_engine(M, col), 'Body')
    add(build_exhaust(M, col), 'Body')
    add(build_cockpit(M, col), 'Body')
    add(build_frame(M, col), 'Body')
    add(build_stick(M, col), 'Stick')
    add(build_rudder_bar(M, col), 'RudderBar')
    add(build_throttle(M, col), 'Throttle')
    for g in build_guns(M, col):
        add(g, 'Body')
    for nm, ob in build_wings(M, col).items():
        add(ob, nm if nm.startswith('Aileron') else 'Body')
    for nm, ob in build_struts(M, col).items():
        add(ob, 'Body')
    for nm, ob in build_tail(M, col).items():
        add(ob, nm if nm in ('Elevator_L', 'Elevator_R', 'Rudder', 'Tail_Skid') else 'Body')
    for nm, ob in build_gear(M, col).items():
        add(ob, nm if nm.startswith('Wheel') else 'Gear' if nm == 'Axle_Fairing' else 'Body')
    add(build_prop(M, col), 'Prop')
    add(build_markings(M, col), 'Body')

    # ambient occlusion baked into vertex colours (all parts see each other)
    L.bake_vertex_ao(visible, samples=20, max_dist=0.7, strength=0.8)

    for ob in visible:
        parent_to_bone(ob, arm, bone_of[ob.name])
    att = build_attachments(arm, col)
    cols = build_colliders(arm, col)
    make_animations(arm)

    tris = L.triangle_count(visible)
    print(f'VISIBLE MESH OBJECTS: {len(visible)}  TRIANGLES: {tris}  COLLIDERS: {len(cols)}  ATTACH: {len(att)}')

    export_objs = [arm] + visible + att + cols
    L.export_fbx(os.path.join(OUT, 'Albatros_DV.fbx'), export_objs, with_anim=True)
    # bounds sanity check against SPEC dimensions
    mn = Vector((1e9,) * 3)
    mx = Vector((-1e9,) * 3)
    reset_pose(arm)
    arm.animation_data.action = bpy.data.actions['Pose_Flight']
    bpy.context.scene.frame_set(0)
    bpy.context.view_layer.update()
    for ob in visible:
        for c in ob.bound_box:
            w = ob.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))
    print('BOUNDS size (x=span,y=length,z=height):', tuple(round(v, 3) for v in (mx - mn)), 'min', tuple(round(v, 3) for v in mn),
          'max', tuple(round(v, 3) for v in mx))
    if preview:
        for c_ in cols:          # collision boxes are export-only helpers, keep them out of the renders
            c_.hide_render = True
        os.makedirs(PREV, exist_ok=True)
        reset_pose(arm)
        arm.animation_data.action = bpy.data.actions['Pose_Parked']
        bpy.context.scene.frame_set(0)
        bpy.context.view_layer.update()
        views = (('front3q', (0.75, 1.0, 0.35)), ('rear3q', (-0.8, -1.0, 0.4)), ('side', (1.0, 0.02, 0.1)),
                 ('top', (0.02, 0.15, 1.0)))
        L.render_preview(os.path.join(PREV, 'albatros_dv.png'), visible, size=(1100, 650), views=views)
        hide = ('Wing', 'Aileron', 'Interplane', 'Cabane', 'Cowl_Top', 'Markings', 'Tail', 'Elevator', 'Rudder', 'Fin',
                'Gear', 'Axle', 'Wheel', 'Prop', 'Radiator', 'Exhaust', 'Gun')
        for ob in visible:
            if ob.name.startswith(hide):
                ob.hide_render = True
        reset_pose(arm)
        arm.animation_data.action = bpy.data.actions['Pose_Flight']
        bpy.context.scene.frame_set(0)
        bpy.context.view_layer.update()
        shown = [ob for ob in visible if not ob.hide_render]
        L.render_preview(os.path.join(PREV, 'albatros_dv_cockpit.png'), shown, size=(1100, 650),
                         views=(('rear_high', (0.35, -1.0, 0.95)), ('side_cut', (1.0, -0.2, 0.25))),
                         target=Vector((0, 0.35, 1.25)), dist_mult=1.5)


if __name__ == '__main__':
    main(preview='--preview' in sys.argv)
