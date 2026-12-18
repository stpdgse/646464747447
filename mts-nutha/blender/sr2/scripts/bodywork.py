"""Tank, fenders, saddle, side covers (pressed-steel look)."""
import math, bmesh, bpy
from mathutils import Vector
from lib import *
from calib import *

PAINT = lambda: mat("PaintBody", (0.50, 0.04, 0.03), 0.0, 0.18, coat=1.0)     # stock red
WORN = True
COLORS = {"red": (0.50, 0.04, 0.03), "beige": (0.62, 0.55, 0.42), "maroon": (0.25, 0.03, 0.05), "blue": (0.12, 0.30, 0.50)}
COLOR = "red"
PALETTE = {   # Rennate-copy race build: patina read from the ost-moped.de photos
    "PaintBody":  ((0.045, 0.14, 0.17), (0.20, 0.085, 0.04), 0.55),     # tank: teal-blue worn to rust
    "PaintFender": ((0.15, 0.065, 0.055), (0.21, 0.09, 0.045), 0.48),   # fenders: oxblood / primer
    "PaintFrame": ((0.03, 0.03, 0.032), (0.17, 0.08, 0.04), 0.40),      # frame: black primer
}
def paint(color=None, name="PaintBody"):
    if WORN and name in PALETTE:
        b, r, a = PALETTE[name]
        return patina(name + "_patina", b, r, a)
    return mat(name, color or COLORS[COLOR], 0.0, 0.18, coat=1.0)

def arch_shell(name, hub, angles, radius, half_w, edge_drop, thick=0.0015, nu=None, nv=21, mat_=None, col="Body", crown=0.0, flare=None, bead=0.0):
    """Fender shell around a wheel. angles: list of degrees; radius/half_w: callables(t) or floats; edge_drop: how far the edges curl toward the hub."""
    bm = bmesh.new()
    nu = nu or len(angles)
    grid = []
    for i in range(nu):
        t = i / (nu - 1)
        th = math.radians(angles[0] + (angles[-1] - angles[0]) * t)
        R = radius(t) if callable(radius) else radius
        w = half_w(t) if callable(half_w) else half_w
        ed = edge_drop(t) if callable(edge_drop) else edge_drop
        row = []
        for j in range(nv):
            u = -1 + 2 * j / (nv - 1)
            rr = R - ed * (abs(u) ** 2.6) + crown * (1 - abs(u) ** 2)
            if bead and 0.55 < abs(u) < 0.62:       # pressed rolled bead / stiffening groove
                rr -= bead * math.sin((abs(u) - 0.55) / 0.07 * math.pi)
            p = Vector((hub.x + math.cos(th) * rr, u * w, hub.z + math.sin(th) * rr))
            row.append(bm.verts.new(p))
        grid.append(row)
    for i in range(nu - 1):
        for j in range(nv - 1):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = finish(bm, name, mat_ or paint(), True, col)
    m = ob.modifiers.new("Solid", 'SOLIDIFY'); m.thickness = -thick; m.offset = 0
    return ob

def front_fender(col="Body", color=None):
    hub = FRONT
    n = 90
    angles = [191 - (191 - 62) * i / (n - 1) for i in range(n)]
    def R(t):
        return 0.318 + 0.004 * math.sin(t * math.pi * 0.9) + 0.004 * t
    def W(t):
        return 0.050 + 0.008 * math.sin(t * math.pi) 
    def E(t):
        return 0.078 + 0.018 * math.sin(t * math.pi)
    ob = arch_shell("front_fender", hub, angles, R, W, E, 0.0016, n, 25, paint(color, "PaintFender"), col, crown=0.0, bead=0.0035)
    return ob

def rear_fender(col="Body", color=None):
    hub = REAR
    n = 130
    angles = [26 + (182 - 26) * i / (n - 1) for i in range(n)]
    def R(t):
        return 0.318 + 0.030 * math.sin(t * math.pi * 0.85) 
    def W(t):
        return 0.080 + 0.012 * math.sin(t * math.pi)
    def E(t):
        return 0.094 + 0.014 * math.sin(t * math.pi)
    return arch_shell("rear_fender", hub, angles, R, W, E, 0.0016, n, 27, paint(color, "PaintFender"), col, bead=0.004)

def tank(color=None, col="Body"):
    """Teardrop tank lofted from the museum side photo; filler neck + cap placed on its top surface (ray cast)."""
    import os, sys
    sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "common"))
    import attach
    S = [(1062, 330, 358, 0.030), (1100, 270, 372, 0.070), (1150, 205, 380, 0.100), (1210, 160, 378, 0.116), (1260, 152, 365, 0.116), (1284, 172, 340, 0.094), (1298, 204, 308, 0.056)]
    st = [(D(a, t).x, D(a, t).z, D(a, bt).z, w) for a, t, bt, w in S]
    ob = loft("tank", st, paint(color, "PaintBody"), col, n=40, expo=2.5, bottom_narrow=0.18, cap=0.45, subsurf=1)
    loc, nor = attach.hit(ob, (D(1215, 100).x, 0.0031, D(1215, 100).z + 0.2), (0, 0.0003, -1))
    out = [ob]
    if loc is not None:
        out.append(cyl("tank_neck", 0.026, 0.020, loc + Vector((0, 0, -0.004)), seg=32, mat_=mat("Chrome", (0.8, 0.8, 0.82), 1, 0.12), col=col))
        out.append(lathe("tank_cap", [(0, 0), (0.022, 0), (0.026, 0.002), (0.026, 0.006), (0.020, 0.010), (0.014, 0.012), (0, 0.012)], 40, mat("Chrome"), col, loc + Vector((0, 0, 0.006))))
    return out

def saddle(col="Seat"):
    """Sprung leather saddle (Schwingsattel). Built as a lofted grid, x from nose to tail."""
    nose = D(640, 78); tail = D(895, 112)
    nu, nv = 40, 22
    bm = bmesh.new(); grid = []
    leather = mat("SeatVinyl", (0.02, 0.02, 0.022), 0, 0.5)
    for i in range(nu):
        t = i / (nu - 1)
        x = nose.x + (tail.x - nose.x) * t
        zc = nose.z + (tail.z - nose.z) * t
        w = 0.022 + 0.088 * (math.sin(min(t * 1.25, 1) * math.pi / 2) ** 0.8) * (1 - 0.18 * max(t - 0.85, 0) / 0.15)
        row = []
        for j in range(nv):
            u = -1 + 2 * j / (nv - 1)
            top = zc + 0.016 * (1 - abs(u) ** 2.5) * (0.5 + 0.8 * math.sin(t * math.pi * 0.9)) - 0.012 * (math.cos(t * math.pi) * 0.5 + 0.5) * 0   
            side_drop = 0.034 * (abs(u) ** 3) 
            row.append(bm.verts.new((x, u * w, top - side_drop - 0.012 * (1 - abs(u)) * 0)))
        grid.append(row)
    for i in range(nu - 1):
        for j in range(nv - 1):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = finish(bm, "saddle_top", leather, True, col)
    m = ob.modifiers.new("Solid", 'SOLIDIFY'); m.thickness = 0.022; m.offset = -1
    return ob
