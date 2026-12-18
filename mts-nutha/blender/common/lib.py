"""Shared helpers for the SR2 hero model. Units: metres. Bike faces +X, left side = +Y, up = +Z."""
import bpy, bmesh, math
from mathutils import Vector, Matrix, Euler

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0

_MATS = {}
def mat(name, color=(0.5, 0.5, 0.5), metal=0.0, rough=0.5, coat=0.0, emit=None, alpha=None, spec=0.5):
    if name in _MATS and _MATS[name].name in bpy.data.materials:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    for k in ("Coat Weight", "Clearcoat"):
        if k in b.inputs:
            b.inputs[k].default_value = coat; break
    if emit:
        for k in ("Emission Color", "Emission"):
            if k in b.inputs:
                b.inputs[k].default_value = (*emit, 1); break
        if "Emission Strength" in b.inputs: b.inputs["Emission Strength"].default_value = 2.0
    if alpha is not None:
        b.inputs["Alpha"].default_value = alpha
    _MATS[name] = m
    return m

def collection(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c

def finish(bm, name, material=None, smooth=True, col=None, loc=(0, 0, 0), rot=(0, 0, 0), auto_smooth_deg=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    (collection(col) if col else bpy.context.scene.collection).objects.link(ob)
    ob.location = loc; ob.rotation_euler = rot
    if material: ob.data.materials.append(material)
    return ob

# ---------- curves / sweeps ----------
def catmull(pts, n=8, closed=False):
    P = [Vector(p) for p in pts]
    if len(P) < 3: 
        return [P[0].lerp(P[-1], i / n) for i in range(n + 1)]
    ext = ([P[-1]] + P + [P[0], P[1]]) if closed else ([P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]])
    out = []
    segs = len(P) if closed else len(P) - 1
    for i in range(segs):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    if not closed: out.append(P[-1])
    return out

def _frames(path):
    T = []
    for i, p in enumerate(path):
        a = path[max(i - 1, 0)]; b = path[min(i + 1, len(path) - 1)]
        t = (b - a); t.normalize(); T.append(t)
    ref = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))
    N0 = T[0].cross(ref).normalized()
    Ns = [N0]
    for i in range(1, len(path)):
        n = Ns[-1] - T[i] * Ns[-1].dot(T[i])
        if n.length < 1e-6: n = T[i].orthogonal()
        Ns.append(n.normalized())
    return T, Ns

def sweep(bm, path, radius, seg=12, ratio=1.0, cap=True, closed=False):
    """Sweep an elliptical section along path. radius: float | list | callable(t)."""
    T, Ns = _frames(path)
    rings = []
    L = len(path)
    for i, p in enumerate(path):
        t = i / max(L - 1, 1)
        r = radius(t) if callable(radius) else (radius[i] if isinstance(radius, (list, tuple)) else radius)
        n = Ns[i]; b = T[i].cross(n)
        ring = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            rt = ratio(t) if callable(ratio) else ratio
            ring.append(bm.verts.new(p + n * (math.cos(a) * r) + b * (math.sin(a) * r * rt)))
        rings.append(ring)
    for i in range(L - 1):
        for k in range(seg):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]))
    if closed:
        for k in range(seg):
            bm.faces.new((rings[-1][k], rings[-1][(k + 1) % seg], rings[0][(k + 1) % seg], rings[0][k]))
    elif cap:
        bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    return rings

def tube(name, pts, r, seg=12, n=8, ratio=1.0, mat_=None, col=None, cap=True, closed=False, smooth=True, spline=True):
    bm = bmesh.new()
    path = catmull(pts, n, closed) if spline else [Vector(p) for p in pts]
    sweep(bm, path, r, seg, ratio, cap and not closed, closed)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(bm, name, mat_, smooth, col)

def lathe(name, profile, seg=48, mat_=None, col=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True, close_axis=True, angle=2 * math.pi):
    """profile: [(radius, z)] spun about local Z."""
    bm = bmesh.new()
    verts = [bm.verts.new((r, 0, z)) for r, z in profile]
    edges = [bm.edges.new((verts[i], verts[i + 1])) for i in range(len(verts) - 1)]
    bmesh.ops.spin(bm, geom=verts + edges, cent=(0, 0, 0), axis=(0, 0, 1), angle=angle, steps=seg, use_merge=(angle >= 2 * math.pi - 1e-6))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(bm, name, mat_, smooth, col, loc, rot)

def box(name, size, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0, seg=3, mat_=None, col=None, smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=seg, affect='EDGES')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(bm, name, mat_, smooth, col, loc, rot)

def cyl(name, r, h, loc=(0, 0, 0), rot=(0, 0, 0), seg=32, mat_=None, col=None, r2=None, smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=(r if r2 is None else r2), depth=h)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(bm, name, mat_, smooth, col, loc, rot)

def sphere(name, r, loc=(0, 0, 0), scale=(1, 1, 1), seg=24, mat_=None, col=None, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(seg // 2, 8), radius=r)
    for v in bm.verts: v.co.x *= scale[0]; v.co.y *= scale[1]; v.co.z *= scale[2]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(bm, name, mat_, True, col, loc, rot)

def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = name
    return o

def modifier_bevel(ob, width=0.001, seg=2, angle=40):
    m = ob.modifiers.new("Bevel", 'BEVEL'); m.width = width; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(angle)
    return m

def subsurf(ob, lv=2):
    m = ob.modifiers.new("Subsurf", 'SUBSURF'); m.levels = lv; m.render_levels = lv
    return m

def apply_all(ob):
    bpy.context.view_layer.objects.active = ob
    for m in list(ob.modifiers):
        try: bpy.ops.object.modifier_apply(modifier=m.name)
        except Exception as e: print("modifier apply failed", m.name, e)

def tris(objs=None):
    deps = bpy.context.evaluated_depsgraph_get()
    n = 0
    for o in (objs or [o for o in bpy.context.scene.objects if o.type == 'MESH']):
        e = o.evaluated_get(deps); me = e.to_mesh()
        n += sum(len(p.vertices) - 2 for p in me.polygons); e.to_mesh_clear()
    return n

# ---------- pressed panels ----------
def _seg_dist(p, a, b):
    ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-12)))
    return (p - (a + ab * t)).length

def chaikin(poly, it=2):
    pts = [tuple(p) for p in poly]
    for _ in range(it):
        n = len(pts); out = []
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            out.append((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]))
            out.append((0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))
        pts = out
    return pts

def panel(name, poly_xz, y=0.0, thick=0.0015, bulge=0.02, falloff=0.03, mat_=None, col=None, res=0.008, flip=False, crease=None):
    """Pressed-steel panel: filled polygon in the XZ plane at lateral y, bulged outward (+/-y sign of `bulge`) away from its rim.
    poly_xz: list of (x,z) in metres. Returns an object (solidified)."""
    pts = [Vector((p[0], 0, p[1])) for p in chaikin(poly_xz, 2)]
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    f = bm.faces.new(vs)
    # subdivide to resolution via repeated edge splits
    for _ in range(6):
        long_e = [e for e in bm.edges if e.calc_length() > res * 1.6]
        if not long_e: break
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
        break
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    # remesh by subdividing triangles until small
    for _ in range(2):
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
    n = len(pts)
    for v in bm.verts:
        d = min(_seg_dist(v.co, pts[i], pts[(i + 1) % n]) for i in range(n))
        s = min(1.0, d / falloff); s = s * s * (3 - 2 * s)
        v.co.y = y + bulge * s
    for _ in range(6):
        new = {}
        for v in bm.verts:
            if v.is_boundary: continue
            nb = [e.other_vert(v) for e in v.link_edges]
            new[v] = sum(n.co.y for n in nb) / len(nb)
        for v, ny in new.items(): v.co.y = v.co.y * 0.4 + ny * 0.6
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = finish(bm, name, mat_, True, col)
    m = ob.modifiers.new("Solid", 'SOLIDIFY'); m.thickness = thick * (1 if bulge >= 0 else -1); m.offset = -1
    sm = ob.modifiers.new("Smooth", 'SUBSURF'); sm.levels = 1; sm.render_levels = 1
    return ob

def extrude(name, poly_xz, y0, y1, bevel=0.003, seg=3, mat_=None, col=None, smooth=True):
    """Prism: polygon (x,z) in the XZ plane extruded along Y from y0 to y1, bevelled."""
    bm = bmesh.new()
    vs = [bm.verts.new((p[0], y0, p[1])) for p in poly_xz]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    vv = [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]
    for v in vv: v.co.y = y1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = finish(bm, name, mat_, smooth, col)
    if bevel > 0:
        modifier_bevel(ob, bevel, seg, 50)
        apply_all(ob)
    return ob

def gear_poly(teeth, r_pitch, depth, steps=4):
    """Flat sprocket outline (list of (x,y)) with simple trapezoidal teeth."""
    pts = []
    for i in range(teeth):
        a0 = 2 * math.pi * i / teeth
        da = 2 * math.pi / teeth
        for (f, r) in ((0.00, r_pitch - depth * 0.6), (0.18, r_pitch - depth * 0.6), (0.30, r_pitch + depth * 0.4), (0.70, r_pitch + depth * 0.4), (0.82, r_pitch - depth * 0.6)):
            pts.append((r * math.cos(a0 + da * f), r * math.sin(a0 + da * f)))
    return pts

def patina(name, base, rust=(0.23, 0.10, 0.045), amount=0.45, scale=7.0, rough=0.42, dirt=(0.09, 0.07, 0.05)):
    """Procedural worn paint: paint -> rust -> dirt via layered noise (object-space), roughness varies with wear."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.6; n1.inputs["Detail"].default_value = 10; n1.inputs["Roughness"].default_value = 0.62
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 24; n2.inputs["Detail"].default_value = 6
    mix = nt.nodes.new("ShaderNodeMath"); mix.operation = 'MULTIPLY_ADD'; mix.inputs[1].default_value = 0.35; 
    ramp = nt.nodes.new("ShaderNodeValToRGB"); cc = 0.85 - amount * 0.60; ramp.color_ramp.elements[0].position = cc - 0.05; ramp.color_ramp.elements[1].position = cc + 0.05
    c1 = nt.nodes.new("ShaderNodeMix"); c1.data_type = 'RGBA'; c1.inputs["A"].default_value = (*base, 1); c1.inputs["B"].default_value = (*rust, 1)
    c2 = nt.nodes.new("ShaderNodeMix"); c2.data_type = 'RGBA'; c2.inputs["B"].default_value = (*dirt, 1)
    dm = nt.nodes.new("ShaderNodeMath"); dm.operation = 'MULTIPLY'; dm.inputs[1].default_value = 0.35
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = rough; rr.inputs["To Max"].default_value = 0.88
    L = nt.links.new
    L(tc.outputs["Object"], mp.inputs["Vector"]); L(mp.outputs["Vector"], n1.inputs["Vector"]); L(mp.outputs["Vector"], n2.inputs["Vector"])
    L(n1.outputs["Fac"], ramp.inputs["Fac"])
    L(ramp.outputs["Color"], c1.inputs["Factor"]); L(c1.outputs["Result"], c2.inputs["A"])
    L(n2.outputs["Fac"], dm.inputs[0]); L(dm.outputs["Value"], c2.inputs["Factor"])
    L(c2.outputs["Result"], bsdf.inputs["Base Color"])
    L(ramp.outputs["Color"], rr.inputs["Value"]); L(rr.outputs["Result"], bsdf.inputs["Roughness"])
    bsdf.inputs["Metallic"].default_value = 0.0
    for k in ("Coat Weight", "Clearcoat"):
        if k in bsdf.inputs: bsdf.inputs[k].default_value = 0.0; break
    L(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

def loft(name, stations, mat_=None, col=None, n=36, expo=2.6, bottom_narrow=0.0, cap=0.35, subsurf=1, smooth=True):
    """Superellipse loft. stations: list of (x, z_top, z_bot, half_width). Ends are closed with a tapered cap ring + pole.
    bottom_narrow: fraction by which the lower half is narrower (tank-like shapes)."""
    st = list(stations)
    def ring(x, zt, zb, w, k=1.0):
        zc = (zt + zb) / 2; h = (zt - zb) / 2 * k; w = w * k; pts = []
        for i in range(n):
            a = 2 * math.pi * i / n; c = math.cos(a); s = math.sin(a)
            u = math.copysign(abs(c) ** (2 / expo), c); v = math.copysign(abs(s) ** (2 / expo), s)
            ww = w * (1 - bottom_narrow * max(0.0, -v))
            pts.append((x, ww * u, zc + h * v))
        return pts
    rings = []
    x0, zt0, zb0, w0 = st[0]; x1, zt1, zb1, w1 = st[-1]
    dx0 = (st[1][0] - x0); dx1 = (x1 - st[-2][0])
    rings.append(ring(x0 - dx0 * 0.18, zt0, zb0, w0, cap * 0.55))
    for s_ in st: rings.append(ring(*s_))
    rings.append(ring(x1 + dx1 * 0.18, zt1, zb1, w1, cap * 0.55))
    bm = bmesh.new()
    V = [[bm.verts.new(p) for p in r] for r in rings]
    for i in range(len(V) - 1):
        for k in range(n): bm.faces.new((V[i][k], V[i][(k + 1) % n], V[i + 1][(k + 1) % n], V[i + 1][k]))
    for ringv, flip in ((V[0], True), (V[-1], False)):
        c = Vector((sum(v.co.x for v in ringv) / n, sum(v.co.y for v in ringv) / n, sum(v.co.z for v in ringv) / n))
        cv = bm.verts.new(c + Vector((-0.004 if flip else 0.004, 0, 0)))
        for k in range(n):
            f = (ringv[(k + 1) % n], ringv[k], cv) if flip else (ringv[k], ringv[(k + 1) % n], cv)
            bm.faces.new(f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = finish(bm, name, mat_, smooth, col)
    if subsurf:
        m = ob.modifiers.new("Sub", 'SUBSURF'); m.levels = subsurf; m.render_levels = subsurf
    return ob
