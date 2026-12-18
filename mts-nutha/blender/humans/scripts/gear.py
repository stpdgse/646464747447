"""Rider gear generated from the body mesh itself (so it fits every body and follows the same rig weights):
jacket, trousers, gloves, boots, open-face helmet, goggles. Units: metres; body in armature space (facing -Y)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
import bpy, bmesh, math
from mathutils import Vector
from lib import mat

def _evaluated_body(body):
    """rest-pose mesh with the shape keys (macro targets) mixed in, vertex groups intact, no modifiers"""
    me = body.data.copy(); sk = body.data.shape_keys
    if sk:
        n = len(me.vertices); basis = sk.key_blocks[0].data; co = [v.co.copy() for v in basis]
        for kb in sk.key_blocks[1:]:
            if kb.mute or kb.value == 0.0: continue
            for i in range(n):
                co[i] += (kb.data[i].co - basis[i].co) * kb.value
        me.shape_keys.user_clear() if False else None
        for i in range(n): me.vertices[i].co = co[i]
    return me

def _dominant(me, groups, names_ok):
    """index of the strongest allowed bone group for each vertex (None if none)"""
    gi = {g.index: g.name for g in groups}; out = []
    for v in me.vertices:
        best, bw, helper = None, 0.0, False
        for ge in v.groups:
            n = gi.get(ge.group)
            if n in ("HelperGeometry", "JointCubes") or (n and n.startswith("helper")) and ge.weight > 0.3: helper = True
            if n in names_ok and ge.weight > bw: best, bw = n, ge.weight
        out.append(None if helper else best)
    return out

def _leather(name, color, rough=0.45):
    m = mat(name, color, rough=rough, metal=0.0); return m

def derive(body, arm, name, include, offset, material, z_range=None, near=None, accent=None, accent_groups=(), solid=0.004, clip_below=None, clip_above=None, smooth_iter=0):
    """faces of the body whose vertices are dominated by `include` bone groups -> shell offset along normals. near=(point, radius) limits extra bone-based selection spatially."""
    me = _evaluated_body(body); names = [b.name for b in arm.data.bones]
    dom = _dominant(me, body.vertex_groups, set(names))
    bm = bmesh.new(); bm.from_mesh(me)
    dl = bm.verts.layers.deform.verify()
    keep_v = set()
    for v in bm.verts:
        d = dom[v.index]
        ok = d is not None and d in include
        if ok and z_range and not (z_range[0] <= v.co.z <= z_range[1]): ok = False
        if ok and near and (v.co - near[0]).length > near[1]: ok = False
        if ok: keep_v.add(v.index)
    for f in list(bm.faces):
        if sum(1 for v in f.verts if v.index in keep_v) * 2 < len(f.verts) + 1: bm.faces.remove(f)   # keep faces that are mostly inside (closes the holes at joints)
    for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
    bm.normal_update()
    for v in bm.verts: v.co += v.normal * offset
    if smooth_iter: bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True) if smooth_iter == 1 else [bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True) for _ in range(smooth_iter)]
    for z, below in ((clip_below, True), (clip_above, False)):
        if z is None: continue
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_inner=below, clear_outer=not below)
        for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
    # material slots: accent for faces dominated by accent groups
    idx = {v.index: v for v in bm.verts}
    new = bpy.data.meshes.new(name); bm.to_mesh(new)
    # vertex groups (same names) - the bm deform layer survives to_mesh when the new mesh gets the groups
    obj = bpy.data.objects.new(name, new); bpy.context.scene.collection.objects.link(obj)
    for g in body.vertex_groups: obj.vertex_groups.new(name=g.name)
    for p in new.polygons: p.use_smooth = True
    obj.data.materials.append(material)
    if accent is not None:
        obj.data.materials.append(accent)
        gnames = {g.index: g.name for g in obj.vertex_groups}
        for p in new.polygons:
            cnt = 0
            for vi in p.vertices:
                w = sum(g.weight for g in new.vertices[vi].groups if gnames.get(g.group) in accent_groups)
                if w > 0.5: cnt += 1
            if cnt * 2 > len(p.vertices): p.material_index = 1
        _majority(new, 3)
    bm.free(); bpy.data.meshes.remove(me)
    obj.parent = arm; m = obj.modifiers.new("Armature", 'ARMATURE'); m.object = arm
    if solid:
        s = obj.modifiers.new("Solidify", 'SOLIDIFY'); s.thickness = solid; s.offset = 1.0
    return obj

def _majority(me, passes):
    """smooth the accent/main material split: a polygon takes the material most of its edge neighbours have"""
    nb = {}
    for p in me.polygons:
        for k in p.edge_keys: nb.setdefault(k, []).append(p.index)
    for _ in range(passes):
        new = [p.material_index for p in me.polygons]
        for p in me.polygons:
            ns = [q for k in p.edge_keys for q in nb[k] if q != p.index]
            if ns:
                a = sum(1 for q in ns if me.polygons[q].material_index == 1)
                new[p.index] = 1 if a * 2 > len(ns) else (0 if a * 2 < len(ns) else p.material_index)
        for p in me.polygons: p.material_index = new[p.index]

def head_info(body, arm):
    me = _evaluated_body(body); names = {b.name for b in arm.data.bones}; dom = _dominant(me, body.vertex_groups, names); pts = []
    for v in me.vertices:
        if dom[v.index] == 'head': pts.append(v.co.copy())
    bpy.data.meshes.remove(me)
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx

def helmet(arm, body, color=(0.78, 0.10, 0.08), open_face=True, name="helmet"):
    mn, mx = head_info(body, arm); c = (mn + mx) / 2; w, d, h = (mx.x - mn.x), (mx.y - mn.y), (mx.z - mn.z)
    # cranium only: head group also holds the neck/jaw; use the upper 62 %
    zc = mn.z + 0.58 * h; rz = 0.46 * h * 1.0; rx = 0.5 * w * 1.10; ry = 0.5 * d * 1.08
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=22, radius=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * rx, v.co.y * ry, v.co.z * rz))
    # open face: remove lower-front faces (front = -Y)
    cut = []
    for f in bm.faces:
        cen = f.calc_center_median()
        if cen.y < -0.30 * ry and cen.z < 0.30 * rz and cen.z > -0.95 * rz: cut.append(f)
    bmesh.ops.delete(bm, geom=cut, context='FACES')
    bm.normal_update()
    for v in bm.verts:   # lower rim flare and slight shell offset so it covers hair
        if v.co.z < -0.2 * rz: v.co.x *= 1.04; v.co.y *= 1.02
    for v in bm.verts: v.co += Vector((c.x, c.y + 0.012, zc))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(obj)
    for p in me.polygons: p.use_smooth = True
    obj.data.materials.append(mat(name + "_paint", color, rough=0.22, coat=0.8))
    vg = obj.vertex_groups.new(name="head"); vg.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
    obj.parent = arm; m = obj.modifiers.new("Armature", 'ARMATURE'); m.object = arm
    s = obj.modifiers.new("Solidify", 'SOLIDIFY'); s.thickness = 0.012; s.offset = -1.0
    out = [obj]
    # peak / brim and chin strap (small separate meshes, rigid to the head)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=rx * 0.9, radius2=rx * 0.78, depth=0.012)
    for v in bm.verts: v.co = Vector((v.co.x, v.co.y * (ry / rx) * 1.0, v.co.z))
    for v in bm.verts: v.co += Vector((c.x, c.y - ry * 0.55, zc + 0.30 * rz))
    for v in bm.verts:
        if v.co.y < c.y - ry * 0.55 - 0.001: v.co.y -= 0.03
    me2 = bpy.data.meshes.new(name + "_peak"); bm.to_mesh(me2); bm.free(); peak = bpy.data.objects.new(name + "_peak", me2); bpy.context.scene.collection.objects.link(peak)
    peak.data.materials.append(mat(name + "_paint", color, rough=0.22, coat=0.8)); vg = peak.vertex_groups.new(name="head"); vg.add(list(range(len(me2.vertices))), 1.0, 'REPLACE')
    peak.parent = arm; m = peak.modifiers.new("Armature", 'ARMATURE'); m.object = arm; out.append(peak)
    return out, (c, w, d, h, zc, rx, ry, rz)

def goggles(arm, info, color=(0.05, 0.05, 0.05), lens=(0.9, 0.55, 0.05), name="goggles"):
    c, w, d, h, zc, rx, ry, rz = info; out = []
    ez = c.z + 0.10 * h; ey = c.y - ry * 0.98
    bm = bmesh.new()
    # frame: rounded box slab across the eyes
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * w * 0.96, v.co.y * 0.035, v.co.z * h * 0.19))
    for v in bm.verts: v.co += Vector((c.x, ey, ez))
    me = bpy.data.meshes.new(name + "_frame"); bm.to_mesh(me); bm.free(); fr = bpy.data.objects.new(name + "_frame", me); bpy.context.scene.collection.objects.link(fr)
    fr.data.materials.append(mat(name + "_rubber", color, rough=0.7))
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * w * 0.84, v.co.y * 0.008, v.co.z * h * 0.145))
    for v in bm.verts: v.co += Vector((c.x, ey - 0.020, ez))
    me2 = bpy.data.meshes.new(name + "_lens"); bm.to_mesh(me2); bm.free(); ln = bpy.data.objects.new(name + "_lens", me2); bpy.context.scene.collection.objects.link(ln)
    ln.data.materials.append(mat(name + "_glass", lens, rough=0.05, metal=0.2))
    # strap around the helmet
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=36, radius1=rx * 1.07, radius2=rx * 1.07, depth=h * 0.15)
    for v in bm.verts: v.co = Vector((v.co.x, v.co.y * (ry / rx) * 1.02, v.co.z))
    for v in bm.verts: v.co += Vector((c.x, c.y + 0.012, ez))
    me3 = bpy.data.meshes.new(name + "_strap"); bm.to_mesh(me3); bm.free(); st = bpy.data.objects.new(name + "_strap", me3); bpy.context.scene.collection.objects.link(st)
    st.data.materials.append(mat(name + "_rubber", color, rough=0.7))
    for o in (fr, ln, st):
        vg = o.vertex_groups.new(name="head"); vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE'); o.parent = arm; m = o.modifiers.new("Armature", 'ARMATURE'); m.object = arm; out.append(o)
    return out

def race_gear(arm, body, jacket=(0.06, 0.06, 0.07), accent=(0.78, 0.10, 0.08), helmet_color=(0.9, 0.9, 0.88)):
    """full rider kit: returns list of objects"""
    bones = [b.name for b in arm.data.bones]
    pel = arm.data.bones["pelvis"].head_local.z
    hand = {s: arm.data.bones[f"hand_{s}"].head_local.copy() for s in ("l", "r")}
    foot = {s: arm.data.bones[f"foot_{s}"].head_local.copy() for s in ("l", "r")}
    out = []
    jm = _leather("jacket_leather", jacket, 0.42); am = mat("jacket_accent", accent, rough=0.5)
    out.append(derive(body, arm, "jacket", {"spine_01", "spine_02", "spine_03", "clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r", "lowerarm_l", "lowerarm_r", "pelvis"}, 0.026, jm, accent=am, accent_groups=("clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r"), solid=0.006, clip_below=pel - 0.10, smooth_iter=1))
    tm = _leather("trousers_leather", (0.07, 0.07, 0.08), 0.5)
    out.append(derive(body, arm, "trousers", {"pelvis", "thigh_l", "thigh_r", "calf_l", "calf_r", "spine_01"}, 0.020, tm, solid=0.005, clip_above=pel + 0.06))
    gm = _leather("gloves", (0.08, 0.08, 0.09), 0.6)
    near = None
    for s in ("l", "r"):
        gs = {f"hand_{s}"} | {f"{f}_{i:02d}_{s}" for f in ("index", "middle", "pinky", "ring", "thumb") for i in (1, 2, 3)} | {f"lowerarm_{s}"}
        out.append(derive(body, arm, f"gloves_{s}", gs, 0.007, gm, near=(hand[s], 0.115), solid=0.003, smooth_iter=2))
    bm_ = _leather("boots", (0.05, 0.05, 0.05), 0.5)
    for s in ("l", "r"):
        out.append(derive(body, arm, f"boots_{s}", {f"foot_{s}", f"ball_{s}", f"calf_{s}"}, 0.026, bm_, solid=0.006, clip_above=0.31, smooth_iter=5))
    nb = arm.data.bones["neck_01"]; nc = nb.head_local; bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=28, radius1=0.062, radius2=0.056, depth=0.05)
    for v in bm.verts: v.co += Vector((nc.x, nc.y + 0.008, nc.z + 0.005))
    me = bpy.data.meshes.new("collar"); bm.to_mesh(me); bm.free(); col = bpy.data.objects.new("collar", me); bpy.context.scene.collection.objects.link(col)
    for p in me.polygons: p.use_smooth = True
    col.data.materials.append(am); vg = col.vertex_groups.new(name="neck_01"); vg.add(list(range(len(me.vertices))), 1.0, 'REPLACE'); col.parent = arm
    m = col.modifiers.new("Armature", 'ARMATURE'); m.object = arm; s_ = col.modifiers.new("Solidify", 'SOLIDIFY'); s_.thickness = 0.012; s_.offset = 1.0; out.append(col)
    hel, info = helmet(arm, body, helmet_color); out += hel; out += goggles(arm, info)
    return out
