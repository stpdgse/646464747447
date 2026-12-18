"""Pressed-steel shells (fenders)."""
import math, bmesh, bpy
from mathutils import Vector
from lib import *

def arch_shell(name, hub, angles, radius, half_w, edge_drop, thick=0.0015, nu=None, nv=21, mat_=None, col="Body", crown=0.0, bead=0.0, rim_roll=0.0):
    bm = bmesh.new(); nu = nu or len(angles); grid = []
    for i in range(nu):
        t = i / (nu - 1); th = math.radians(angles[0] + (angles[-1] - angles[0]) * t)
        R = radius(t) if callable(radius) else radius; w = half_w(t) if callable(half_w) else half_w
        ed = edge_drop(t) if callable(edge_drop) else edge_drop
        row = []
        for j in range(nv):
            u = -1 + 2 * j / (nv - 1)
            rr = R - ed * (abs(u) ** 2.6) + crown * (1 - abs(u) ** 2)
            if bead and 0.55 < abs(u) < 0.62: rr -= bead * math.sin((abs(u) - 0.55) / 0.07 * math.pi)
            if rim_roll and abs(u) > 0.94: rr += rim_roll * (abs(u) - 0.94) / 0.06
            row.append(bm.verts.new(Vector((hub.x + math.cos(th) * rr, u * w, hub.z + math.sin(th) * rr))))
        grid.append(row)
    for i in range(nu - 1):
        for j in range(nv - 1): bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = finish(bm, name, mat_, True, col)
    m = ob.modifiers.new("Solid", 'SOLIDIFY'); m.thickness = -thick; m.offset = 0
    return ob
