"""Race-trim parts for the Rennate copy: number plates, flat bars."""
import math, bmesh, bpy
from mathutils import Vector
from lib import *
from calib import *

def _text_mesh(txt, size, loc, rot, mat_, col):
    cu = bpy.data.curves.new("t_" + txt, 'FONT'); cu.body = txt; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.0006
    ob = bpy.data.objects.new("num_" + txt, cu)
    collection(col).objects.link(ob); ob.location = loc; ob.rotation_euler = rot
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects: o.select_set(False)
    ob.select_set(True)
    try:
        bpy.ops.object.convert(target='MESH')
    except Exception as e:
        print("text convert failed", e)
    ob.data.materials.append(mat_)
    return ob

def plate_oval(name, w, h, loc, rot, number="48", col="Race", ground=(0.80, 0.81, 0.82), ink=(0.01, 0.01, 0.01), outward=-1):
    bm = bmesh.new()
    n = 64
    ring0 = [bm.verts.new((0.5 * w * math.cos(2 * math.pi * i / n), 0, 0.5 * h * math.sin(2 * math.pi * i / n))) for i in range(n)]
    f = bm.faces.new(ring0)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.y += 0.0018
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.0007, segments=1, affect='EDGES')
    plate = finish(bm, name, mat("PlateAlu", ground, 0.9, 0.35), True, col, loc, rot)
    if outward < 0:
        txt = _text_mesh(number, h * 0.62, (0, 0, 0), (math.pi / 2, 0, 0), mat("PlateInk", ink, 0, 0.5), col)
        txt.parent = plate; txt.location = (0, -0.0004, 0)
    else:
        txt = _text_mesh(number, h * 0.62, (0, 0, 0), (math.pi / 2, 0, math.pi), mat("PlateInk", ink, 0, 0.5), col)
        txt.parent = plate; txt.location = (0, 0.0022, 0)
    return plate, txt

def plates():
    out = []
    steel = mat("SteelZinc")
    for s in (-1, 1):
        c = REAR + Vector((-0.040, 0.100 * s, 0.205))
        p, t = plate_oval(f"plate_rear_{s}", 0.31, 0.215, c, (0, 0, 0.0), "48", outward=(1 if s > 0 else -1))
        if s > 0: p.location.y = c.y   # plate body extends +y from its origin: outward for left side
        else: p.location.y = c.y - 0.0018
        out += [p, t]
        for k in (-1, 1):
            out.append(tube(f"plate_stay_{s}_{k}", [c + Vector((0.07 * k, -0.002 * s, -0.01)), c + Vector((0.07 * k, -0.034 * s, -0.01)), REAR + Vector((0.07 * k - 0.05, 0.086 * s, 0.30))], 0.0035, 8, 6, mat_=steel, col="Race"))
    # front plate on the bars
    c = Vector((1.075, 0.0, 0.925))
    p, t = plate_oval("plate_front", 0.25, 0.19, c, (0, 0, 0), "48", ground=(0.85, 0.85, 0.83), outward=-1)
    p.rotation_euler = (0.0, -0.10, math.pi / 2); p.location = c + Vector((0.0009, 0, 0))
    out += [p, t]
    out.append(tube("plate_bracket", [D(1236, 40) + Vector((0, 0, -0.005)), c + Vector((-0.01, 0, -0.05))], 0.0045, 10, 4, mat_=steel, col="Race"))
    return out
