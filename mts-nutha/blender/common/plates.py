"""Shared race-trim helpers: oval number plates (text mesh) and tank mat."""
import math, bmesh, bpy
from mathutils import Vector
from lib import *
import attach

def _text_mesh(txt, size, rot, mat_, col):
    cu = bpy.data.curves.new("t_" + txt, 'FONT'); cu.body = txt; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.0006
    ob = bpy.data.objects.new("num_" + txt, cu); collection(col).objects.link(ob); ob.rotation_euler = rot
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects: o.select_set(False)
    ob.select_set(True)
    try: bpy.ops.object.convert(target='MESH')
    except Exception as e: print("text convert failed", e)
    ob.data.materials.append(mat_); return ob

def plate_oval(name, w, h, loc, number, facing, col="Race", ground=(0.80, 0.81, 0.82)):
    """oval aluminium plate; facing = +1/-1 along Y (side plates) or 'front' (+X)."""
    bm = bmesh.new(); n = 64
    ring = [bm.verts.new((0.5 * w * math.cos(2 * math.pi * i / n), 0, 0.5 * h * math.sin(2 * math.pi * i / n))) for i in range(n)]
    f = bm.faces.new(ring); r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.y += 0.0018
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.0007, segments=1, affect='EDGES')
    plate = finish(bm, name, mat("PlateAlu", ground, 0.9, 0.35), True, col, loc)
    ink = mat("PlateInk", (0.01, 0.01, 0.01), 0, 0.5)
    if facing == 'front':
        plate.rotation_euler = (0, 0, math.pi / 2)                      # outward normal -Y -> +X
        txt = _text_mesh(number, h * 0.62, (math.pi / 2, 0, 0), ink, col); txt.parent = plate; txt.location = (0, -0.0004, 0)
    elif facing < 0:
        txt = _text_mesh(number, h * 0.62, (math.pi / 2, 0, 0), ink, col); txt.parent = plate; txt.location = (0, -0.0004, 0)
        plate.location.y = loc.y - 0.0018
    else:
        txt = _text_mesh(number, h * 0.62, (math.pi / 2, 0, math.pi), ink, col); txt.parent = plate; txt.location = (0, 0.0022, 0)
    return plate, txt


def tank_mat(tank_ob, x_start, length, half_width=0.075, col="Race", nu=22, nv=10):
    """rubber tank mat draped on the tank top (inspection item)"""
    bm = bmesh.new(); grid = []
    for j in range(nv):
        row = []
        for i in range(nu):
            x = x_start + length * i / (nu - 1); y = -half_width + 2 * half_width * j / (nv - 1)
            loc, nor = attach.hit(tank_ob, (x, y + 0.0007, 1.3), (0.00002, 0, -1))
            if loc is None: bm.free(); return None
            row.append(bm.verts.new(loc + nor * 0.0012))
        grid.append(row)
    for j in range(nv - 1):
        for i in range(nu - 1): bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mt = finish(bm, "tank_mat", mat("TankMat", (0.015, 0.015, 0.016), 0, 0.85), True, col)
    m = mt.modifiers.new("Solid", 'SOLIDIFY'); m.thickness = 0.003; m.offset = 1
    return mt
