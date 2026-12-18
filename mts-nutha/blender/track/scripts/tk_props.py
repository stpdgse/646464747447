"""Fest kit props: fence + bunting, hay bales, flags, ZIEL gate + street lamp, marshal post. Metres, +Z up."""
import _path, bpy, bmesh, math, random
from mathutils import Vector
from lib import *
import tk_mats

PASTEL = {"red": (0.80, 0.16, 0.14), "yellow": (0.92, 0.75, 0.15), "green": (0.25, 0.58, 0.25),
          "blue": (0.18, 0.38, 0.72), "white": (0.88, 0.87, 0.82), "orange": (0.90, 0.45, 0.12)}

def pmat(c):
    return tk_mats.cloth("Cloth_" + c, PASTEL[c])

def _sag(a, b, sag, n=14):
    a = Vector(a); b = Vector(b); pts = []
    for i in range(n + 1):
        t = i / n; p = a.lerp(b, t); p.z -= sag * 4 * t * (1 - t); pts.append(p)
    return pts

def bunting(name, a, b, sag=0.18, pitch=0.30, size=(0.20, 0.26), rng=None, col="Fence", colors=("red", "yellow", "green", "blue", "white", "orange")):
    """string with triangular pennants hanging from a sagging line"""
    rng = rng or random.Random(5)
    line = _sag(a, b, sag, 24)
    cord = tube(name + "_cord", line, 0.0035, seg=5, n=1, mat_=mat("Cord", (0.55, 0.5, 0.4), rough=0.8), col=col, spline=False)
    L = (Vector(b) - Vector(a)).length; k = max(int(L / pitch), 2)
    along = (Vector(b) - Vector(a)).normalized()
    bms = {c: bmesh.new() for c in colors}; out = [cord]
    for i in range(k):
        t = (i + 0.5) / k; p = Vector(a).lerp(Vector(b), t); p.z -= sag * 4 * t * (1 - t)
        c = colors[i % len(colors)]; bm = bms[c]; w = size[0] / 2; h = size[1] * rng.uniform(0.92, 1.05); tw = rng.uniform(-0.12, 0.12)
        v1 = bm.verts.new(p - along * w + Vector((0, 0, -0.004))); v2 = bm.verts.new(p + along * w + Vector((0, 0, -0.004)))
        tip = p + Vector((math.sin(tw) * 0.04, math.cos(tw) * 0.01, -h))
        v3 = bm.verts.new(tip)
        bm.faces.new((v1, v2, v3))
    for c, bm in bms.items():
        if len(bm.faces): out.append(finish(bm, f"{name}_{c}", pmat(c), False, col))
        else: bm.free()
    return out

def fence(name, length=6.0, height=1.25, rng=None, post_gap=2.0, bunt=True, col="Fence", wires=(0.35, 0.70, 1.05)):
    """wooden post + wire fence along +X from x=0; posts every post_gap"""
    rng = rng or random.Random(11); out = []
    wd = tk_mats.wood("FencePost", (0.30, 0.22, 0.14)); st = tk_mats.steel("FenceWire", 0.5)
    n = max(int(round(length / post_gap)), 1); xs = [length * i / n for i in range(n + 1)]
    for i, x in enumerate(xs):
        h = height + rng.uniform(-0.04, 0.05); r = rng.uniform(0.045, 0.06)
        p = cyl(f"{name}_post{i}", r, h + 0.5, (x, 0, h / 2 - 0.25), rot=(rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03), 0), seg=10, mat_=wd, r2=r * 0.92, col=col)
        out.append(p)
        out.append(cyl(f"{name}_cap{i}", r * 1.02, 0.012, (x, 0, h + 0.25 + 0.005 - 0.0), seg=10, mat_=wd, col=col)) if False else None
    out = [o for o in out if o]
    for wi, z in enumerate(wires):
        for i in range(n):
            a = (xs[i] + 0.05, 0.0, z); b = (xs[i + 1] - 0.05, 0.0, z)
            out.append(tube(f"{name}_wire{wi}_{i}", _sag(a, b, 0.045, 10), 0.0028, seg=5, n=1, mat_=st, col=col, spline=False))
        # staples/insulators at posts
        for i, x in enumerate(xs):
            out.append(cyl(f"{name}_ins{wi}_{i}", 0.008, 0.02, (x, -0.05, z), rot=(math.pi / 2, 0, 0), seg=6, mat_=mat("Insul", (0.8, 0.8, 0.75), rough=0.4), col=col))
    if bunt:
        for i in range(n):
            out += bunting(f"{name}_bunt{i}", (xs[i] + 0.01, -0.045, height - 0.03), (xs[i + 1] - 0.01, -0.045, height - 0.03), sag=0.16, rng=rng, col=col,
                           colors=rng.choice((("red", "yellow", "green", "blue", "white"), ("yellow", "white", "blue", "red"), ("orange", "white", "green", "yellow", "blue"))))
    return out

def _lumpy(bm, rng, amp, seed=0):
    from mathutils import noise
    for v in bm.verts:
        d = noise.noise(v.co * 7.0 + Vector((seed, seed, seed))) * amp
        n = v.co.normalized(); v.co += n * d

def square_bale(name, rng=None, size=(0.90, 0.46, 0.36), loc=(0, 0, 0), rot=(0, 0, 0), col="Bales"):
    rng = rng or random.Random(3)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=7, use_grid_fill=True)
    for v in bm.verts:   # rounded blocky shape + lumps
        s = Vector((v.co.x / (size[0] / 2), v.co.y / (size[1] / 2), v.co.z / (size[2] / 2)))
        k = 0.12
        sh = Vector((max(abs(s.x) - (1 - k), 0), max(abs(s.y) - (1 - k), 0), max(abs(s.z) - (1 - k), 0)))
        if sh.length > 0: pass
    _lumpy(bm, rng, 0.012, rng.random() * 9)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    b = finish(bm, name, tk_mats.straw(), True, col, loc, rot)
    out = [b]
    tw = mat("Twine", (0.10, 0.20, 0.45), rough=0.6) if rng.random() < 0.5 else mat("TwineO", (0.85, 0.40, 0.10), rough=0.6)
    sx, sy, sz = size; t = 0.007
    for k, dx in enumerate((-sx * 0.27, sx * 0.27)):
        for nm, dim, pos in (("t", (0.014, sy + 2 * t, t), (dx, 0, sz / 2 + t * 0.4)), ("b", (0.014, sy + 2 * t, t), (dx, 0, -sz / 2 - t * 0.4)),
                             ("l", (0.014, t, sz + 2 * t), (dx, -sy / 2 - t * 0.4, 0)), ("r", (0.014, t, sz + 2 * t), (dx, sy / 2 + t * 0.4, 0))):
            o = box(f"{name}_tw{k}{nm}", dim, pos, mat_=tw, col=col, smooth=False); o.parent = b; out.append(o)
    return out

def round_bale(name, rng=None, r=0.62, w=1.20, loc=(0, 0, 0), rot=(0, 0, 0), col="Bales"):
    rng = rng or random.Random(4)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=r, radius2=r, depth=w)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=5, use_grid_fill=True)
    for v in bm.verts:   # soften rim, bulge
        rr = math.hypot(v.co.x, v.co.y); z = abs(v.co.z) / (w / 2)
        if rr > r * 0.7 and z > 0.9: v.co.x *= 0.96; v.co.y *= 0.96
    _lumpy(bm, rng, 0.015, rng.random() * 9)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = finish(bm, name, tk_mats.straw(), True, col, (0, 0, 0), (0, 0, 0))
    out = [ob]
    net = mat("BaleNet", (0.09, 0.09, 0.09), rough=0.6)
    for i in range(6):
        z = (-0.5 + (i + 0.5) / 6) * w * 0.92
        out.append(lathe(f"{name}_net{i}", [(r * 1.004, z - 0.006), (r * 1.012, z - 0.003), (r * 1.012, z + 0.003), (r * 1.004, z + 0.006)], seg=48, mat_=net, col=col, close_axis=False))
    for o in out: o.parent = None
    for o in out: o.location = (0, 0, 0)
    # lathe makes Z-axis rings already; lay bale on its side/flat
    root = bpy.data.objects.new(name + "_root", None); (collection(col)).objects.link(root)
    for o in out: o.parent = root
    root.location = loc; root.rotation_euler = rot
    return [root] + out

def flag(name, kind="chequer", loc=(0, 0, 0), rot=(0, 0, 0), size=(0.80, 0.60), stick=1.15, wave=0.06, col="Flags", rng=None):
    """flag on a wooden stick, cloth with a wave"""
    rng = rng or random.Random(6)
    cols = {"yellow": (0.95, 0.80, 0.05), "red": (0.80, 0.07, 0.06), "green": (0.10, 0.55, 0.20), "blue": (0.10, 0.28, 0.75), "white": (0.93, 0.93, 0.9), "black": (0.02, 0.02, 0.02)}
    m = tk_mats.checker("FlagChecker", 8.0) if kind == "chequer" else tk_mats.cloth("Flag_" + kind, cols[kind], 0.7)
    nu, nv = 24, 14
    bm = bmesh.new(); uvl = None
    vs = [[None] * (nv + 1) for _ in range(nu + 1)]
    ph = rng.uniform(0, 6)
    for i in range(nu + 1):
        for j in range(nv + 1):
            u, v = i / nu, j / nv
            x = u * size[0]; z = (v - 0.5) * size[1]
            y = math.sin(u * 7.0 + ph) * wave * u + math.sin(v * 3 + u * 4) * wave * 0.25 * u
            x -= abs(y) * 0.25
            vs[i][j] = bm.verts.new((x, y, z))
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    uvl = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for l in f.loops:
            i = round(l.vert.co.x / size[0] * nu) if False else None
    # uv by grid index
    idx = {vs[i][j]: (i, j) for i in range(nu + 1) for j in range(nv + 1)}
    for f in bm.faces:
        for l in f.loops:
            i, j = idx[l.vert]; l[uvl].uv = (i / nu * (size[0] / size[1]), j / nv)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    cl = finish(bm, name + "_cloth", m, True, col)
    cl.location = (0.0, 0, stick - size[1] / 2 - 0.06)
    pole = cyl(name + "_stick", 0.011, stick, (0, 0, stick / 2), seg=8, mat_=tk_mats.wood("FlagStick", (0.55, 0.42, 0.25)), col=col)
    knob = sphere(name + "_knob", 0.014, (0, 0, stick + 0.005), seg=10, mat_=tk_mats.wood("FlagStick", (0.55, 0.42, 0.25)), col=col)
    root = bpy.data.objects.new(name, None); collection(col).objects.link(root)
    for o in (cl, pole, knob): o.parent = root
    root.location = loc; root.rotation_euler = rot
    return [root, cl, pole, knob]

def flag_stand(name, loc=(0, 0, 0), flags=("yellow", "red", "green", "blue", "white", "black"), col="Flags", rng=None):
    """marshal flag bucket rack with a set of flags sticking out"""
    rng = rng or random.Random(8)
    root = bpy.data.objects.new(name, None); collection(col).objects.link(root); out = [root]
    steel = tk_mats.steel("RackSteel", 0.35)
    bucket = cyl(name + "_pot", 0.14, 0.34, (0, 0, 0.17), seg=20, mat_=mat("BucketRed", (0.65, 0.10, 0.08), rough=0.5), r2=0.115, col=col)
    bucket.parent = root; out.append(bucket)
    for i, k in enumerate(flags):
        a = (i / len(flags) - 0.5) * 1.1
        f = flag(f"{name}_f{i}", k, (0.0, 0, 0.30), (0.5 * math.sin(a) * 0.5 + 0.0, 0.0, 0) , size=(0.45, 0.33), stick=0.85, wave=0.03, col=col, rng=rng)
        f[0].parent = root; f[0].rotation_euler = (0.18 * math.cos(i * 1.7), 0.25 * math.sin(i * 2.1) , a * 0.8); out += f
    root.location = loc
    return out

def street_lamp(name, loc=(0, 0, 0), h=6.0, arm=1.2, col="Gate"):
    root = bpy.data.objects.new(name, None); collection(col).objects.link(root)
    conc = tk_mats.steel("LampPole", 0.08)
    pole = cyl(name + "_pole", 0.075, h, (0, 0, h / 2), seg=14, mat_=conc, r2=0.045, col=col)
    base = cyl(name + "_base", 0.11, 0.5, (0, 0, 0.25), seg=14, mat_=conc, r2=0.09, col=col)
    armo = tube(name + "_arm", [(0, 0, h - 0.4), (0.05, 0, h + 0.05), (arm * 0.5, 0, h + 0.28), (arm, 0, h + 0.2)], 0.03, seg=8, n=6, mat_=conc, col=col)
    head = box(name + "_head", (0.55, 0.22, 0.10), (arm + 0.15, 0, h + 0.16), bevel=0.025, seg=2, mat_=mat("LampHead", (0.35, 0.37, 0.38), metal=0.4, rough=0.45), col=col)
    lens = box(name + "_lens", (0.45, 0.16, 0.02), (arm + 0.15, 0, h + 0.105), mat_=mat("LampGlow", (1.0, 0.9, 0.65), emit=(1.0, 0.85, 0.55)), col=col)
    for o in (pole, base, armo, head, lens): o.parent = root
    root.location = loc
    return [root, pole, base, armo, head, lens]

def text_board(name, text, loc=(0, 0, 0), size=(1.6, 0.55), col="Gate"):
    """black painted board with hand-lettered white text on the +Y... faces -Y (toward camera at -Y)"""
    root = bpy.data.objects.new(name, None); collection(col).objects.link(root)
    board = box(name + "_board", (size[0], 0.025, size[1]), (0, 0, 0), bevel=0.004, seg=1, mat_=mat("BoardBlack", (0.02, 0.02, 0.02), rough=0.55), col=col)
    cu = bpy.data.curves.new(name + "_txt", 'FONT'); cu.body = text; cu.resolution_u = 2; cu.extrude = 0.004; cu.size = size[1] * 0.62; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    t = bpy.data.objects.new(name + "_text", cu); collection(col).objects.link(t)
    t.rotation_euler = (math.pi / 2, 0, 0); t.location = (0, -0.0135, 0)
    t.data.materials.append(mat("PaintWhite", (0.88, 0.88, 0.84), rough=0.7))
    bpy.context.view_layer.objects.active = t
    for o in bpy.context.selected_objects: o.select_set(False)
    t.select_set(True); bpy.ops.object.convert(target='MESH')
    for o in (board, t): o.parent = root
    root.location = loc
    return [root, board, t]

def ziel_gate(name, width=7.0, loc=(0, 0, 0), rng=None, col="Gate"):
    """finish line: two wooden posts, wire with bunting, black ZIEL board hanging, street lamp at one side"""
    rng = rng or random.Random(14); out = []
    wd = tk_mats.wood("GatePost", (0.28, 0.2, 0.13)); H = 4.2
    root = bpy.data.objects.new(name, None); collection(col).objects.link(root); out.append(root)
    for i, x in enumerate((-width / 2, width / 2)):
        p = cyl(f"{name}_post{i}", 0.09, H + 0.6, (x, 0, H / 2 - 0.3), seg=12, mat_=wd, r2=0.075, col=col); p.parent = root; out.append(p)
        for k in (1, 2):   # guy braces
            br = tube(f"{name}_brace{i}{k}", [(x, 0, H - 0.5), (x + (0.6 if i == 0 else -0.6), 0.9 * (1 if k == 1 else -1), 0.0)], 0.012, seg=5, n=1, mat_=tk_mats.steel("Guy", 0.4), col=col, spline=False); br.parent = root; out.append(br)
    a = (-width / 2, 0, H - 0.25); b = (width / 2, 0, H - 0.25)
    w = tube(name + "_wire", _sag(a, b, 0.22, 30), 0.006, seg=6, n=1, mat_=tk_mats.steel("GateWire", 0.3), col=col, spline=False); w.parent = root; out.append(w)
    for k, (ya, yb) in enumerate(((-0.012, -0.012), (0.012, 0.012))):
        for o in bunting(f"{name}_bunt{k}", (a[0] + 0.1, ya, a[2] - 0.02), (b[0] - 0.1, yb, b[2] - 0.02), sag=0.22, size=(0.28, 0.36), rng=rng, col=col, colors=("red", "yellow", "green", "blue", "white", "orange")):
            o.parent = root; out.append(o)
    # board hangs from the wire on 2 short cords
    bz = H - 0.25 - 0.22 + 0.04 - 0.55
    tb = text_board(name + "_board", "ZIEL", (0.0, -0.05, bz + 0.0), (1.9, 0.62), col)
    tb[0].parent = root
    out += tb
    for dx in (-0.8, 0.8):
        tt = (dx + width / 2) / width; zw = H - 0.25 - 0.22 * 4 * tt * (1 - tt)
        c = tube(f"{name}_hang{dx}", [(dx, -0.05, bz + 0.31), (dx, 0.0, zw)], 0.004, seg=5, n=1, mat_=mat("Cord", (0.55, 0.5, 0.4), rough=0.8), col=col, spline=False); c.parent = root; out.append(c)
    lamp = street_lamp(name + "_lamp", (width / 2 + 1.1, 0, 0), 6.0, -1.2, col)
    lamp[0].rotation_euler = (0, 0, math.pi); 
    for o in lamp: out.append(o)
    lamp[0].parent = root
    root.location = loc
    return out

def marshal_post(name, loc=(0, 0, 0), col="Marshal", rng=None):
    rng = rng or random.Random(21); out = []
    root = bpy.data.objects.new(name, None); collection(col).objects.link(root); out.append(root)
    wd = tk_mats.wood("PostWood", (0.45, 0.30, 0.16)); wd2 = tk_mats.wood("PostWoodDark", (0.25, 0.17, 0.10)); metal = tk_mats.steel("PostRoof", 0.5)
    W, D, H = 1.9, 1.3, 2.25
    parts = []
    for i, (x, y) in enumerate(((-W / 2, -D / 2), (W / 2, -D / 2), (-W / 2, D / 2), (W / 2, D / 2))):
        parts.append(box(f"{name}_pole{i}", (0.09, 0.09, H + (0.0 if y > 0 else 0.25)), (x, y, (H + (0.0 if y > 0 else 0.25)) / 2), bevel=0.004, seg=1, mat_=wd2, col=col))
    for z in (0.5, 1.0):   # side rails
        for sgn in (-1, 1):
            parts.append(box(f"{name}_rail", (0.04, D, 0.1), (sgn * W / 2, 0, z), mat_=wd, bevel=0.003, seg=1, col=col))
    # back wall planks
    for k in range(9):
        parts.append(box(f"{name}_plank{k}", (W / 9 - 0.006, 0.02, 1.35), (-W / 2 + (k + 0.5) * W / 9, D / 2 - 0.02, 1.05), mat_=wd, bevel=0.002, seg=1, col=col))
    # roof sloping to the back
    roof = box(name + "_roof", (W + 0.5, D + 0.6, 0.05), (0, 0.0, H + 0.12), rot=(0.09, 0, 0), mat_=metal, bevel=0.004, seg=1, col=col)
    # corrugation ridges
    for k in range(18):
        parts.append(box(f"{name}_ridge{k}", (0.03, D + 0.6, 0.02), (-W / 2 - 0.2 + k * (W + 0.4) / 17, 0.0, H + 0.165), rot=(0.09, 0, 0), mat_=metal, col=col))
    parts.append(roof)
    # bench + chair
    parts.append(box(name + "_bench", (1.2, 0.35, 0.05), (0.15, 0.35, 0.46), mat_=wd, bevel=0.004, seg=1, col=col))
    for sx in (-0.35, 0.65): parts.append(box(f"{name}_bleg", (0.05, 0.3, 0.46), (sx, 0.35, 0.23), mat_=wd2, col=col))
    # extinguisher + radio box
    ext = cyl(name + "_ext", 0.07, 0.45, (-0.75, 0.15, 0.225), seg=16, mat_=mat("ExtRed", (0.75, 0.05, 0.04), rough=0.35), col=col)
    ext_top = cyl(name + "_extcap", 0.03, 0.08, (-0.75, 0.15, 0.49), seg=12, mat_=mat("ExtBlack", (0.03, 0.03, 0.03)), col=col)
    parts += [ext, ext_top]
    # number board on front
    hdr = box(name + "_header", (W + 0.09, 0.07, 0.16), (0, -D / 2, 1.98), mat_=wd, bevel=0.004, seg=1, col=col)
    nb = box(name + "_nb", (0.62, 0.02, 0.40), (0.0, -D / 2 - 0.042, 1.98), mat_=mat("BoardOrange", (0.9, 0.42, 0.05), rough=0.6), bevel=0.003, seg=1, col=col)
    parts += [hdr, nb]
    for o in parts: o.parent = root; out.append(o)
    stand = flag_stand(name + "_rack", (0.8, -0.1 , 0.0), col=col, rng=rng)
    for o in stand: out.append(o)
    stand[0].parent = root; stand[0].location = (0.55, -0.15, 0.0)
    root.location = loc
    return out
