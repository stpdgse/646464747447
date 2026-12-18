"""Surroundings: trees, the mill, instancing helper. Metres, +Z up."""
import _path, bpy, bmesh, math, random
from mathutils import Vector, noise
from lib import *
import tk_mats, tk_build

def leaf_mat(name, c): 
    return tk_mats.cloth(name, c, 0.85)

def tree(name="tree", loc=(0, 0, 0), h=9.0, rng=None, col="World", kind="oak"):
    rng = rng or random.Random(1); r = bpy.data.objects.new(name, None); collection(col).objects.link(r); out = [r]
    bark = tk_mats.wood("Bark", (0.22, 0.16, 0.11)); lm = leaf_mat("Leaves%s" % kind, (0.12, 0.28, 0.07) if kind == "oak" else (0.2, 0.34, 0.08))
    tr = cyl(name + "_trunk", 0.28 * h / 9, h * 0.45, (0, 0, h * 0.225), seg=10, mat_=bark, col=col, r2=0.16 * h / 9); tr.parent = r; out.append(tr)
    for i in range(4):
        a = rng.uniform(0, 6.28); d = rng.uniform(0.6, 1.6) * h / 9
        z = h * (0.62 + 0.12 * i) * (0.9 if i else 1.0)
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=h * 0.26 * rng.uniform(0.85, 1.2))
        sd = rng.random() * 50
        for v in bm.verts: v.co += v.co.normalized() * noise.noise(v.co * 0.35 + Vector((sd, sd, sd))) * h * 0.06
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        c = finish(bm, f"{name}_crown{i}", lm, True, col, (math.cos(a) * d, math.sin(a) * d, z)); c.parent = r; out.append(c)
    r.location = loc; return out

def mill(name="mill", loc=(0, 0, 0), col="World"):
    """red-brick mill: 3-storey tower block with hipped roof, rear annex, windows, loading door and a hoist beam"""
    r = bpy.data.objects.new(name, None); collection(col).objects.link(r); out = [r]
    brick = tk_mats.brick(); roof = tk_mats.roof_tile("MillRoof", (0.14, 0.06, 0.045)); glass = mat("HallGlass", (0.05, 0.07, 0.09), rough=0.08, metal=0.3); trim = tk_mats.painted("WhiteTrim", (0.85, 0.84, 0.8), 0.6)
    wd = tk_mats.wood("MillWood", (0.3, 0.2, 0.12))
    def add(o): o.parent = r; out.append(o); return o
    W, D, H = 11.0, 9.0, 11.5
    add(box(name + "_body", (W, D, H), (0, 0, H / 2), mat_=brick, col=col, smooth=False))
    add(box(name + "_plinth", (W + 0.1, D + 0.1, 0.6), (0, 0, 0.3), mat_=mat("MillPlinth", (0.33, 0.32, 0.3), rough=0.9), col=col, smooth=False))
    # hipped roof
    bm = bmesh.new(); rr = [(-W / 2 - 0.5, -D / 2 - 0.5, H), (W / 2 + 0.5, -D / 2 - 0.5, H), (W / 2 + 0.5, D / 2 + 0.5, H), (-W / 2 - 0.5, D / 2 + 0.5, H)]
    vs = [bm.verts.new(p) for p in rr]; r1 = bm.verts.new((-1.5, 0, H + 4.2)); r2 = bm.verts.new((1.5, 0, H + 4.2))
    bm.faces.new((vs[0], vs[1], r2, r1)); bm.faces.new((vs[2], vs[3], r1, r2)); bm.faces.new((vs[1], vs[2], r2)); bm.faces.new((vs[3], vs[0], r1))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); add(finish(bm, name + "_roof", roof, False, col))
    # windows on 3 floors, front (-Y) and sides
    for fl, z in enumerate((2.6, 5.9, 9.0)):
        for i, x in enumerate((-3.6, -1.2, 1.2, 3.6)):
            add(box(f"{name}_w{fl}{i}", (1.0, 0.06, 1.4), (x, -D / 2 - 0.02, z), mat_=trim, bevel=0.01, seg=1, col=col)); add(box(f"{name}_g{fl}{i}", (0.84, 0.03, 1.24), (x, -D / 2 - 0.05, z), mat_=glass, col=col))
        for s in (-1, 1):
            for y in (-1.6, 1.6):
                add(box(f"{name}_sw{fl}{s}{y}", (0.06, 1.0, 1.4), (s * (W / 2 + 0.02), y, z), mat_=trim, col=col, bevel=0.01, seg=1)); add(box(f"{name}_sg{fl}{s}{y}", (0.03, 0.84, 1.24), (s * (W / 2 + 0.05), y, z), mat_=glass, col=col))
    add(box(name + "_door", (1.6, 0.08, 2.4), (0, -D / 2 - 0.03, 1.5), mat_=wd, col=col))
    add(box(name + "_hoist_door", (1.2, 0.08, 1.6), (0, -D / 2 - 0.03, 11.0 - 0.2 - 0.0), mat_=wd, col=col)) if False else None
    add(box(name + "_hoist", (0.2, 1.6, 0.2), (0, -D / 2 - 0.8, H - 0.4), mat_=wd, col=col))
    # annex with gable roof
    AW, AD, AH = 14.0, 7.0, 5.0; ax = -W / 2 - AW / 2 + 0.4; ay = 1.0
    add(box(name + "_annex", (AW, AD, AH), (ax, ay, AH / 2), mat_=brick, col=col, smooth=False))
    ang = math.atan2(2.0, AD / 2); sl = math.hypot(AD / 2, 2.0) + 0.5
    for s in (-1, 1): add(box(f"{name}_aroof{s}", (AW + 0.8, sl, 0.12), (ax, ay + s * (AD / 4 + 0.1), AH + 1.0 - 0.1), rot=(-s * ang, 0, 0), mat_=roof, col=col, bevel=0.01, seg=1))
    for i in range(4):
        x = ax - 5 + i * 3.4; add(box(f"{name}_aw{i}", (1.0, 0.06, 1.3), (x, ay - AD / 2 - 0.02, 2.5), mat_=trim, col=col)); add(box(f"{name}_ag{i}", (0.84, 0.03, 1.14), (x, ay - AD / 2 - 0.05, 2.5), mat_=glass, col=col))
    # chimney
    add(box(name + "_chimney", (1.0, 1.0, 7.0), (W / 2 - 2.0, D / 2 - 2.0, H + 3.5), mat_=brick, col=col, smooth=False))
    r.location = loc; return out

class Placer:
    """build each asset once as a hidden template, then clone cheap instances (shared mesh data)"""
    def __init__(self, world):
        self.world = world; self.tpl = {}; self.layout = []
    def template(self, key, builder):
        objs = builder(); root = objs[0] if objs[0].type == 'EMPTY' else None
        if root is None:
            root = bpy.data.objects.new(key + "_root", None); collection("Templates").objects.link(root)
            for o in objs:
                if o.parent is None: o.parent = root
        self._hide(root); self.tpl[key] = root; return root
    def _hide(self, o):
        o.hide_render = True; o.hide_viewport = True
        for c in o.children: self._hide(c)
    def _clone(self, src, parent):
        n = src.copy(); collection("Placed").objects.link(n); n.parent = parent; n.matrix_parent_inverse = src.matrix_parent_inverse.copy()
        n.hide_render = False; n.hide_viewport = False
        for c in src.children: self._clone(c, n)
        return n
    def place(self, key, pos, rot=0.0, scale=1.0, record=True):
        n = self._clone(self.tpl[key], self.world); n.location = (pos[0], pos[1], pos[2] if len(pos) > 2 else 0.0); n.rotation_euler = (0, 0, rot)
        if scale != 1.0: n.scale = (scale,) * 3
        if record: self.layout.append({"asset": key, "x": round(pos[0], 3), "y": round(pos[1], 3), "z": round(pos[2] if len(pos) > 2 else 0.0, 3), "yaw_deg": round(math.degrees(rot), 2), "scale": scale})
        return n
