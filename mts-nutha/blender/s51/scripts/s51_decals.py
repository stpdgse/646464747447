"""Logos and relief details placed ON the body surfaces (ray-cast conforming decal meshes, textures from ../textures)."""
import _path, os, math, bmesh, bpy
from mathutils import Vector
from lib import *
from calib_s51 import *
import attach

TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "textures")

def decal_material(name, fname, rough=0.35):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes["Principled BSDF"]; tex = nt.nodes.new("ShaderNodeTexImage")
    path = os.path.normpath(os.path.join(TEX, fname))
    if os.path.exists(path): tex.image = bpy.data.images.load(path); tex.image.alpha_mode = 'STRAIGHT'
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"]); nt.links.new(tex.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = rough
    for k in ("Coat Weight", "Clearcoat"):
        if k in b.inputs: b.inputs[k].default_value = 0.5; break
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    return m

def place_decal(name, target, cx, cz, W, H, side, fname, rot=0.0, nu=36, nv=8, lift=0.0005, col="Decals"):
    """grid decal draped over `target` seen from side (+1 left / -1 right). Returns object or None."""
    bm = bmesh.new(); verts = []
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot)); uvdata = []
    for j in range(nv):
        row = []
        for i in range(nu):
            u = i / (nu - 1) - 0.5; v = j / (nv - 1) - 0.5
            px, pz = u * W, v * H
            dx = px * ca - pz * sa; dz = px * sa + pz * ca
            x = cx + (dx if side < 0 else -dx); z = cz + dz
            loc, nor = attach.hit(target, (x, side * 0.6, z + 0.0002), (0.00002, -side, 0.0))
            if loc is None: bm.free(); return None
            row.append((bm.verts.new(loc + nor * lift), u + 0.5, v + 0.5))
        verts.append(row)
    for j in range(nv - 1):
        for i in range(nu - 1):
            a, b, c, d = verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i]
            f = bm.faces.new((a[0], b[0], c[0], d[0]) if side < 0 else (d[0], c[0], b[0], a[0]))
            f.tag = True; uvdata.append((f, ((a, b, c, d) if side < 0 else (d, c, b, a))))
    uvl = bm.loops.layers.uv.verify()
    for f, quad in uvdata:
        for loop, vv in zip(f.loops, quad): loop[uvl].uv = (vv[1], vv[2])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = finish(bm, name, decal_material("Decal_" + fname.split(".")[0], fname), True, col)
    return ob

def conform_tube(name, target, pts_xz, side, r, mat_, col, lift=0.0006):
    pts = []
    for x, z in pts_xz:
        loc, nor = attach.hit(target, (x, side * 0.6, z), (0.00002, -side, 0.0))
        if loc is not None: pts.append(loc + nor * lift)
    return tube(name, pts, r, 8, 2, mat_=mat_, col=col, spline=False) if len(pts) > 3 else None

def build(col="Decals"):
    out = []
    O = bpy.data.objects
    chrome = mat("Chrome"); body = mat("PaintS51")
    for s in (-1, 1):
        t = place_decal(f"decal_tank_simson_{s}", O["tank"], D(1090, 566).x, D(1090, 566).z, 0.222, 0.0477, s, "tank_simson.png")
        if t: out.append(t)
        cov = O[f"side_cover_{s}"]
        c = D(848, 750)
        d2 = place_decal(f"decal_cover_s51_{s}", cov, c.x, c.z, 0.1195, 0.140, s, "side_s51_12v.png", nu=24, nv=24)
        if d2: out.append(d2)
        # embossed swirl emblem (three spiral arms) on the cover
        sw = D(765, 742)
        for k in range(3):
            pts = []
            for i in range(26):
                r = 0.0035 + 0.040 * (i / 25); th = math.radians(120 * k) + 2.3 * (i / 25) * 1.9
                pts.append((sw.x + (r * math.cos(th)) * (1 if s < 0 else -1) * -1, sw.z + r * math.sin(th)))
            tb = conform_tube(f"swirl_{s}_{k}", cov, pts, s, 0.0017, body, col)
            if tb: out.append(tb)
        # lock cylinder at the cover's top
        lk = D(822, 656)
        loc, nor = attach.hit(cov, (lk.x, s * 0.6, lk.z), (0.00002, -s, 0))
        if loc is not None:
            ob = cyl(f"cover_lock_{s}", 0.0125, 0.006, loc + nor * 0.002, (0, 0, 0), 24, chrome, col); attach.orient_z(ob, nor); out.append(ob)
        # IFA diamond on the seat's rear hump
        ifa = place_decal(f"decal_seat_ifa_{s}", O["seat_top"], D(305, 540).x, D(305, 540).z, 0.050, 0.050, s, "ifa_diamond.png", nu=12, nv=12)
        if ifa: out.append(ifa)
    # cast 'simson' lettering on the right clutch cover
    cc = O["clutch_cover"]; c = D(1058, 960)
    sd = place_decal("decal_cover_simson", cc, c.x, c.z, 0.072, 0.018, -1, "simson_cover.png", nu=12, nv=4)
    if sd: out.append(sd)
    return out
