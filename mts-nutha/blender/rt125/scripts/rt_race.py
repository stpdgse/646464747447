"""Nutha race trim for the RT 125: stripped (no lamps, mirror, stand, tool boxes), oval number plates, tank mat.
usage: build_rt.build(trim='race') or env RT_TRIM=race. The rider chooses the number (NUMBER)."""
import _path, math, bmesh, bpy, fnmatch
from mathutils import Vector
from lib import *
from calib_rt import *
from rt_body import BLACK, CHROME
import attach

NUMBER = "48"
REMOVE = ["lamp_*", "mirror_*", "tail_*", "toolbox_*", "lid_bracket_*", "stand_*", "cable_*"]   # cables are rebuilt below without the lamp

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

def apply(number=None, col="Race"):
    number = number or NUMBER
    for ob in list(bpy.data.objects):
        if any(fnmatch.fnmatch(ob.name, p) for p in REMOVE): bpy.data.objects.remove(ob, do_unlink=True)
    bk = BLACK(); steel = mat("SteelZinc"); rub = mat("MountRubber", (0.02, 0.02, 0.02), 0, 0.7); cable = mat("CableBlack", (0.01, 0.01, 0.012), 0.2, 0.45)
    out = []
    O = bpy.data.objects
    # rear plates on the fender sides, brackets to the fender
    for s in (-1, 1):
        c = REAR + Vector((-0.040, 0.0, 0.215)); c.y = 0.104 * s
        p, t = plate_oval(f"plate_rear_{s}", 0.31, 0.215, c, number, s, col)
        out += [p, t]
        inner_y = 0.104 * s
        for k in (-1, 1):
            q = Vector((c.x + 0.07 * k, inner_y, c.z - 0.005)); fl, fnn, dd = attach.nearest(O["rear_fender"], q)
            out.append(tube(f"plate_bracket_{s}_{k}", [q, fl - fnn * 0.002], 0.0035, 8, 2, mat_=steel, col=col, spline=False))
    # front plate where the lamp was: on a bracket between the fork legs
    c = D(1170, 252)
    p, t = plate_oval("plate_front", 0.25, 0.19, Vector((c.x + 0.045, 0.0, c.z + 0.02)), number, 'front', col, ground=(0.85, 0.85, 0.83))
    out += [p, t]
    for s in (-1, 1):
        q = Vector((c.x + 0.044, 0.07 * s, c.z + 0.01)); n = None
        for nm in (f"fork_stanchion_{s}", "lower_yoke", "upper_yoke"):
            if nm in O:
                loc, nor, d = attach.nearest(O[nm], q)
                if n is None or d < n[0]: n = (d, loc, nor)
        if n: out.append(tube(f"plate_arm_{s}", [q, n[1] - n[2] * 0.002], 0.0055, 8, 2, mat_=steel, col=col, spline=False))
    # tank mat (rubber sheet, inspection requirement) draped on the tank top
    tk = O["tank"]; nu, nv = 22, 10; bm = bmesh.new(); grid = []
    x0 = D(940, 300).x; x1 = D(1010, 300).x
    for j in range(nv):
        row = []
        for i in range(nu):
            x = x0 + (x1 - x0) * i / (nu - 1) - 0.07 + 0.07; y = -0.075 + 0.150 * j / (nv - 1)
            x = D(905, 300).x + 0.130 * i / (nu - 1)
            loc, nor = attach.hit(tk, (x, y + 0.0007, 1.2), (0.00002, 0, -1))
            if loc is None: bm.free(); grid = None; break
            row.append(bm.verts.new(loc + nor * 0.0012))
        if grid is None: break
        grid.append(row)
    if grid:
        for j in range(nv - 1):
            for i in range(nu - 1): bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mt = finish(bm, "tank_mat", mat("TankMat", (0.015, 0.015, 0.016), 0, 0.85), True, col)
        m = mt.modifiers.new("Solid", 'SOLIDIFY'); m.thickness = 0.003; m.offset = 1
        out.append(mt)
    # cables again (brake, clutch, throttle) - same routes as the stock bike, lamp wiring omitted
    import rt_details
    built = rt_details.build(col="Race")
    for o in built:
        if o.name.startswith(("toolbox_", "ht_lead")) and o.name in bpy.data.objects: bpy.data.objects.remove(o, do_unlink=True)
    return out
