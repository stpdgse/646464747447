"""Fest buildings: control trailer, pavilion tents (registration / inspection), Rennstall (hall with stage + bar). Metres, +Z up, front faces -Y."""
import _path, bpy, bmesh, math, random
from mathutils import Vector
from lib import *
import tk_mats, tk_props

def _root(name, col):
    r = bpy.data.objects.new(name, None); collection(col).objects.link(r); return r

def _kid(root, o): o.parent = root; return o

def _text(name, body, loc, size, color, root, col, rot=(math.pi / 2, 0, 0), extrude=0.004, align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.resolution_u = 2; cu.bevel_resolution = 0; cu.body = body; cu.size = size; cu.extrude = extrude; cu.align_x = align; cu.align_y = 'CENTER'
    t = bpy.data.objects.new(name, cu); collection(col).objects.link(t); t.location = loc; t.rotation_euler = rot
    cu.materials.append(mat("Txt_" + name, color, rough=0.5))
    for o in bpy.context.selected_objects: o.select_set(False)
    bpy.context.view_layer.objects.active = t; t.select_set(True); bpy.ops.object.convert(target='MESH')
    t.parent = root; return t

def _wheel(name, r, w, root, col):
    rub = tk_mats.rubber("TrailerTyre", 0.2); rim = mat("TrailerRim", (0.6, 0.6, 0.62), metal=0.7, rough=0.4)
    t = lathe(name + "_tyre", [(r * 0.58, -w / 2), (r * 0.9, -w / 2 * 0.95), (r * 0.99, -w * 0.28), (r, 0), (r * 0.99, w * 0.28), (r * 0.9, w / 2 * 0.95), (r * 0.58, w / 2)], seg=40, mat_=rub, col=col, close_axis=False)
    t.rotation_euler = (math.pi / 2, 0, 0)
    h = cyl(name + "_hub", r * 0.6, w * 1.04, seg=24, mat_=rim, col=col); h.rotation_euler = (math.pi / 2, 0, 0)
    return [_kid(root, t), _kid(root, h)]

def control_trailer(name="trailer", loc=(0, 0, 0), L=6.0, W=2.4, H=2.3, col="Buildings", text="Mühlen·Ring·Nutha"):
    root = _root(name, col); out = [root]
    white = tk_mats.painted("TrailerWhite", (0.86, 0.87, 0.85), 0.45); dark = mat("TrailerGlass", (0.03, 0.05, 0.07), rough=0.08, metal=0.3)
    floor_z = 0.62
    body = box(name + "_body", (L, W, H), (0, 0, floor_z + H / 2), bevel=0.05, seg=3, mat_=white, col=col); out.append(_kid(root, body))
    chas = box(name + "_chassis", (L + 1.6, 0.4, 0.2), (-0.3, 0, floor_z - 0.08), mat_=tk_mats.steel("Chassis", 0.2), col=col); out.append(_kid(root, chas))
    # drawbar + hitch
    for s in (-1, 1):
        out.append(_kid(root, tube(f"{name}_draw{s}", [(L / 2, s * 0.35, floor_z - 0.09), (L / 2 + 0.9, s * 0.04, floor_z - 0.09)], 0.03, seg=8, n=1, mat_=tk_mats.steel("Chassis", 0.2), col=col, spline=False)))
    out.append(_kid(root, cyl(name + "_hitch", 0.05, 0.12, (L / 2 + 0.95, 0, floor_z - 0.09), seg=12, mat_=tk_mats.steel("Chassis", 0.2), col=col)))
    # axle + wheels
    for s in (-1, 1): out += _wheel(f"{name}_w{s}", 0.33, 0.2, root, col); 
    ws = [o for o in out if o.name.startswith(name + "_w")]
    i = 0
    for s in (-1, 1):
        for o in ws[i:i + 2]: o.location = (-0.5, s * (W / 2 + 0.02), 0.33)
        i += 2
    # fenders
    for s in (-1, 1):
        out.append(_kid(root, box(f"{name}_fender{s}", (0.95, 0.30, 0.05), (-0.5, s * (W / 2 + 0.02), 0.72), bevel=0.02, seg=2, mat_=white, col=col)))
    # support jacks
    for sx in (-L / 2 + 0.4, L / 2 - 0.4):
        for s in (-1, 1):
            out.append(_kid(root, cyl(f"{name}_jack", 0.03, 0.55, (sx, s * (W / 2 - 0.05), 0.34), seg=8, mat_=tk_mats.steel("Jack", 0.3), col=col)))
            out.append(_kid(root, box(f"{name}_jfoot", (0.16, 0.16, 0.015), (sx, s * (W / 2 - 0.05), 0.075), mat_=tk_mats.steel("Jack", 0.3), col=col)))
    # windows: front (-Y) side wide sliding window + two small; door at right end
    fy = -W / 2 - 0.004
    for k, (cx, w) in enumerate(((-1.3, 1.5), (0.45, 1.1))):
        out.append(_kid(root, box(f"{name}_win{k}", (w, 0.012, 0.8), (cx, fy, floor_z + 1.35), mat_=dark, col=col, bevel=0.005, seg=1)))
        out.append(_kid(root, box(f"{name}_wfr{k}", (w + 0.1, 0.02, 0.9), (cx, fy + 0.005, floor_z + 1.35), mat_=mat("WinFrame", (0.75, 0.75, 0.75), metal=0.5, rough=0.4), col=col, bevel=0.01, seg=1)))
        out[-1].location.y += 0.002; out[-2].location.y -= 0.003
    # serving shutter (flap) above window, held open
    flap = box(name + "_flap", (1.6, 0.04, 0.75), (-1.3, fy - 0.45, floor_z + 1.95), rot=(0.9, 0, 0), mat_=white, col=col, bevel=0.01, seg=1); out.append(_kid(root, flap))
    for sx in (-2.0, -0.6): out.append(_kid(root, tube(f"{name}_stay", [(sx, fy, floor_z + 1.55), (sx, fy - 0.55, floor_z + 2.15)], 0.007, seg=5, n=1, mat_=tk_mats.steel("Jack", 0.1), col=col, spline=False)))
    # door
    door = box(name + "_door", (0.85, 0.05, 1.85), (L / 2 - 0.65, fy - 0.01, floor_z + 0.95 + 0.05), mat_=tk_mats.painted("DoorWhite", (0.8, 0.81, 0.79), 0.5), col=col, bevel=0.01, seg=1); out.append(_kid(root, door))
    out.append(_kid(root, box(name + "_doorwin", (0.4, 0.012, 0.5), (L / 2 - 0.65, fy - 0.04, floor_z + 1.45), mat_=dark, col=col)))
    out.append(_kid(root, box(name + "_handle", (0.02, 0.04, 0.14), (L / 2 - 0.35, fy - 0.05, floor_z + 0.95), mat_=mat("Alu", (0.8, 0.8, 0.82), metal=0.9, rough=0.3), col=col)))
    out.append(_kid(root, box(name + "_step0", (1.0, 0.45, 0.04), (L / 2 - 0.65, fy - 0.22, floor_z - 0.12), mat_=tk_mats.wood("StepWood", (0.35, 0.25, 0.15)), col=col, bevel=0.003, seg=1)))
    for k, sx in enumerate((-0.48, 0.48)):
        out.append(_kid(root, box(f"{name}_stringer{k}", (0.03, 0.45, 0.2), (L / 2 - 0.65 + sx, fy - 0.22, floor_z - 0.03), mat_=tk_mats.wood("StepWood", (0.35, 0.25, 0.15)), col=col)))
    # roof: slightly domed top rail, AC unit, speaker horns on stands
    out.append(_kid(root, box(name + "_roofcap", (L + 0.06, W + 0.06, 0.06), (0, 0, floor_z + H + 0.03), bevel=0.02, seg=2, mat_=tk_mats.painted("RoofGrey", (0.6, 0.6, 0.6)), col=col)))
    out.append(_kid(root, box(name + "_ac", (0.8, 0.55, 0.3), (L / 2 - 1.4, 0.3, floor_z + H + 0.21), bevel=0.02, seg=2, mat_=tk_mats.painted("ACgrey", (0.75, 0.76, 0.75)), col=col)))
    for s in (-1, 1):
        sp = cyl(f"{name}_horn{s}", 0.17, 0.4, (-L / 2 + 0.7 + (0 if s < 0 else 0.7), 0.0, floor_z + H + 0.35), rot=(0, math.pi / 2, 0), seg=20, mat_=mat("Horn", (0.15, 0.15, 0.17), metal=0.5, rough=0.5), r2=0.05, col=col)
        sp.rotation_euler = (math.pi / 2, 0, 0)
        out.append(_kid(root, sp))
        out.append(_kid(root, box(f"{name}_hornstand{s}", (0.08, 0.08, 0.3), (-L / 2 + 0.7 + (0 if s < 0 else 0.7), 0.0, floor_z + H + 0.18), mat_=tk_mats.steel("HornStand", 0.1), col=col)))
    # lettering, blue, along the long wall
    out.append(_text(name + "_logo", text, (-0.6, fy - 0.004, floor_z + 0.5), 0.34, (0.07, 0.17, 0.42), root, col))
    out.append(_text(name + "_logo2", "RENNLEITUNG", (-1.2, fy - 0.004, floor_z + 0.18), 0.14, (0.3, 0.3, 0.3), root, col, extrude=0.002))
    root.location = loc
    return out

def pavilion(name="tent", loc=(0, 0, 0), W=3.0, D=3.0, H=2.2, color=(0.9, 0.9, 0.88), stripe=(0.15, 0.30, 0.65), walls=("back", "left"), col="Buildings", rng=None):
    """4-post pop-up pavilion with pyramid roof, valance, optional side walls"""
    rng = rng or random.Random(2); root = _root(name, col); out = [root]
    fab = tk_mats.cloth(name + "_fab", color, 0.8); fab2 = tk_mats.cloth(name + "_stripe", stripe, 0.8); frame = tk_mats.steel("TentFrame", 0.15)
    for i, (x, y) in enumerate(((-W / 2, -D / 2), (W / 2, -D / 2), (-W / 2, D / 2), (W / 2, D / 2))):
        out.append(_kid(root, cyl(f"{name}_leg{i}", 0.022, H, (x, y, H / 2), seg=8, mat_=frame, col=col)))
        out.append(_kid(root, box(f"{name}_foot{i}", (0.14, 0.14, 0.01), (x, y, 0.005), mat_=frame, col=col)))
    for i, (x, y) in enumerate(((-W / 2, -D / 2), (W / 2, -D / 2), (-W / 2, D / 2), (W / 2, D / 2))):
        out.append(_kid(root, box(f"{name}_bracket{i}", (0.3, 0.3, 0.1), (x * 1.05, y * 1.05, H - 0.02), mat_=frame, col=col)))
    # roof pyramid (4 triangles + valance)
    peak = (0, 0, H + 0.55); bm = bmesh.new()
    rim = [(-W / 2 - 0.12, -D / 2 - 0.12, H), (W / 2 + 0.12, -D / 2 - 0.12, H), (W / 2 + 0.12, D / 2 + 0.12, H), (-W / 2 - 0.12, D / 2 + 0.12, H)]
    vs = [bm.verts.new(p) for p in rim]; pk = bm.verts.new(peak)
    for i in range(4):
        bm.faces.new((vs[i], vs[(i + 1) % 4], pk))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # sag: subdivide for slight belly
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=4, use_grid_fill=True)
    for v in bm.verts:
        if v.co.z > H + 0.02 and v.co.z < H + 0.55 - 0.02: v.co.z -= 0.04 * math.sin((v.co.z - H) / 0.55 * math.pi)
    roof = finish(bm, name + "_roof", fab, True, col); out.append(_kid(root, roof))
    # blue stripe bands on roof edge + valance
    for i, (a, b) in enumerate(zip(rim, rim[1:] + rim[:1])):
        mid = Vector(a).lerp(Vector(b), 0.5); length = (Vector(b) - Vector(a)).length; ang = math.atan2(b[1] - a[1], b[0] - a[0])
        v = box(f"{name}_val{i}", (length, 0.01, 0.22), (mid.x, mid.y, H - 0.11), rot=(0, 0, ang), mat_=fab2, col=col, smooth=False); out.append(_kid(root, v))
    # side walls
    def wall(side):
        if side == "back": return (W, 0.01, H - 0.3), (0, D / 2 + 0.005, (H - 0.3) / 2 + 0.0)
        if side == "left": return (0.01, D, H - 0.3), (-W / 2 - 0.005, 0, (H - 0.3) / 2)
        if side == "right": return (0.01, D, H - 0.3), (W / 2 + 0.005, 0, (H - 0.3) / 2)
        if side == "front": return (W, 0.01, H - 0.3), (0, -D / 2 - 0.005, (H - 0.3) / 2)
    for s in walls:
        sz, p = wall(s); out.append(_kid(root, box(f"{name}_wall_{s}", sz, p, mat_=fab, col=col, smooth=False)))
    root.location = loc
    return out

def folding_table(name, loc, w=1.8, d=0.7, h=0.74, root=None, col="Buildings", cloth=None):
    out = []; top = box(name + "_top", (w, d, 0.035), (loc[0], loc[1], h), mat_=cloth or tk_mats.painted("TableTop", (0.8, 0.78, 0.7)), bevel=0.004, seg=1, col=col); out.append(top)
    for sx in (-1, 1):
        for sy in (-1, 1):
            out.append(cyl(f"{name}_leg", 0.018, h, (loc[0] + sx * (w / 2 - 0.08), loc[1] + sy * (d / 2 - 0.06), h / 2 - 0.0), seg=8, mat_=tk_mats.steel("TableLeg", 0.15), col=col))
    if root:
        for o in out: o.parent = root
    return out

def folding_chair(name, loc, rot=0.0, root=None, col="Buildings", color=(0.15, 0.2, 0.55)):
    cl = tk_mats.cloth("Chair_" + str(color), color, 0.7); st = tk_mats.steel("TableLeg", 0.15); out = []
    r = bpy.data.objects.new(name, None); collection(col).objects.link(r)
    parts = [box(name + "_seat", (0.42, 0.42, 0.035), (0, 0, 0.45), mat_=cl, bevel=0.01, seg=1, col=col), box(name + "_back", (0.42, 0.03, 0.4), (0, 0.2, 0.66), mat_=cl, bevel=0.01, seg=1, col=col)]
    for sx in (-1, 1):
        for sy in (-1, 1): parts.append(cyl(name + "_leg", 0.012, 0.45, (sx * 0.19, sy * 0.19, 0.225), seg=6, mat_=st, col=col))
    for p in parts: p.parent = r
    r.location = loc; r.rotation_euler = (0, 0, rot)
    if root: r.parent = root
    return [r] + parts

def registration_tent(name="reg", loc=(0, 0, 0), col="Buildings", rng=None):
    rng = rng or random.Random(4); out = pavilion(name, loc, 3.0, 3.0, 2.25, walls=("back", "left", "right"), col=col, rng=rng); root = out[0]
    out += folding_table(name + "_tbl", (0, 0.0, 0), 2.4, 0.75, 0.74, root, col)
    # papers, lists, a cash box, a laptop
    out.append(_kid(root, box(name + "_list", (0.3, 0.42, 0.006), (-0.6, 0.0, 0.762), rot=(0, 0, 0.1), mat_=mat("Paper", (0.9, 0.9, 0.86), rough=0.8), col=col)))
    out.append(_kid(root, box(name + "_list2", (0.3, 0.42, 0.006), (-0.2, 0.06, 0.768), rot=(0, 0, -0.18), mat_=mat("Paper", (0.9, 0.9, 0.86), rough=0.8), col=col)))
    out.append(_kid(root, box(name + "_cash", (0.28, 0.2, 0.1), (0.6, 0.05, 0.805), mat_=mat("CashBox", (0.5, 0.52, 0.55), metal=0.6, rough=0.4), bevel=0.006, seg=1, col=col)))
    out.append(_kid(root, box(name + "_lap", (0.32, 0.22, 0.015), (0.95, 0.0, 0.775), mat_=mat("Laptop", (0.2, 0.2, 0.22), metal=0.6, rough=0.4), col=col)))
    out.append(_kid(root, box(name + "_lapscr", (0.32, 0.01, 0.21), (0.95, 0.11, 0.88), rot=(-0.25, 0, 0), mat_=mat("LaptopScr", (0.02, 0.03, 0.05), rough=0.1), col=col)))
    for k, x in enumerate((-0.7, 0.2, 0.8)):
        for o in folding_chair(f"{name}_ch{k}", (x, 0.95, 0), math.pi, root, col, (0.15, 0.2, 0.55) if k % 2 == 0 else (0.5, 0.15, 0.12)): out.append(o)
    # sign: "ANMELDUNG" board hung on front valance
    out.append(_kid(root, box(name + "_sign", (1.6, 0.02, 0.45), (0, -1.62, 1.95), mat_=mat("SignWhite", (0.92, 0.92, 0.9), rough=0.6), bevel=0.003, seg=1, col=col)))
    out.append(_text(name + "_signtxt", "ANMELDUNG", (0, -1.634, 1.95), 0.26, (0.05, 0.05, 0.05), root, col))
    return out

def inspection_tent(name="insp", loc=(0, 0, 0), col="Buildings", rng=None):
    rng = rng or random.Random(5); out = pavilion(name, loc, 4.0, 3.0, 2.25, color=(0.85, 0.85, 0.82), stripe=(0.65, 0.12, 0.10), walls=("back",), col=col, rng=rng); root = out[0]
    # work bench, tool wall, plank ramp, moped stand
    bench = box(name + "_bench", (2.0, 0.6, 0.06), (-1.0, 1.1, 0.88), mat_=tk_mats.wood("BenchWood", (0.4, 0.28, 0.16)), bevel=0.004, seg=1, col=col); out.append(_kid(root, bench))
    for sx in (-1.9, -0.1):
        for sy in (0.85, 1.35): out.append(_kid(root, box(f"{name}_bleg", (0.06, 0.06, 0.88), (sx, sy, 0.44), mat_=tk_mats.wood("BenchWood", (0.4, 0.28, 0.16)), col=col)))
    out.append(_kid(root, box(name + "_toolboard", (1.9, 0.03, 0.7), (-1.0, 1.49, 1.5), mat_=tk_mats.wood("BenchWood", (0.4, 0.28, 0.16)), col=col)))
    for k in range(9):   # hanging tools
        out.append(_kid(root, box(f"{name}_tool{k}", (0.025, 0.02, 0.28 + 0.03 * (k % 3)), (-1.85 + k * 0.2, 1.465, 1.55), mat_=tk_mats.steel("Tools", 0.05), col=col)))
    # ramp + rear stand platform (bike check)
    out.append(_kid(root, box(name + "_ramp", (2.2, 0.7, 0.18), (0.8, -0.3, 0.09), mat_=tk_mats.wood("RampWood", (0.34, 0.24, 0.15)), bevel=0.004, seg=1, col=col)))
    out.append(_kid(root, box(name + "_ramp2", (0.9, 0.7, 0.04), (-0.55, -0.3, 0.1), rot=(0, 0.22, 0), mat_=tk_mats.wood("RampWood", (0.34, 0.24, 0.15)), col=col)))
    # decibel meter on tripod + clipboard
    out.append(_kid(root, cyl(name + "_trip", 0.012, 1.2, (1.7, 0.9, 0.6), seg=6, mat_=tk_mats.steel("Tools", 0.05), col=col)))
    out.append(_kid(root, box(name + "_db", (0.1, 0.06, 0.2), (1.7, 0.9, 1.3), mat_=mat("DbMeter", (0.1, 0.1, 0.12), rough=0.4), bevel=0.01, seg=1, col=col)))
    out.append(_kid(root, box(name + "_dbscr", (0.07, 0.005, 0.05), (1.7, 0.867, 1.35), mat_=mat("DbScreen", (0.2, 0.9, 0.3), emit=(0.2, 0.9, 0.3)), col=col)))
    out.append(_kid(root, box(name + "_sign", (1.8, 0.02, 0.45), (0, -1.62, 1.95), mat_=mat("SignWhite", (0.92, 0.92, 0.9), rough=0.6), bevel=0.003, seg=1, col=col)))
    out.append(_text(name + "_signtxt", "ABNAHME", (0, -1.634, 1.95), 0.26, (0.05, 0.05, 0.05), root, col))
    return out

def _gable_wall(name, W, H, Hr, x, t, mat_, col, z0=0.0):
    """brick end wall in YZ plane at x, pentagon"""
    bm = bmesh.new()
    pts = [(-W / 2, z0), (W / 2, z0), (W / 2, H), (0, Hr), (-W / 2, H)]
    a = [bm.verts.new((x - t / 2, y, z)) for y, z in pts]; b = [bm.verts.new((x + t / 2, y, z)) for y, z in pts]
    bm.faces.new(a[::-1]); bm.faces.new(b)
    for i in range(5): bm.faces.new((a[i], a[(i + 1) % 5], b[(i + 1) % 5], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(bm, name, mat_, False, col)

def _bottles(name, n, loc, root, col, rng, along='x', spacing=0.11):
    out = []
    for i in range(n):
        c = rng.choice(((0.1, 0.35, 0.12), (0.4, 0.2, 0.05), (0.7, 0.7, 0.65), (0.08, 0.08, 0.1)))
        bz = 0.26 * rng.uniform(0.85, 1.1)
        p = (loc[0] + (i * spacing if along == 'x' else 0), loc[1] + (i * spacing if along == 'y' else 0), loc[2] + bz / 2)
        o = cyl(f"{name}_b{i}", 0.032, bz, p, seg=10, mat_=mat("Bottle_%d" % int(sum(c) * 100), c, rough=0.15, metal=0.0), col=col, r2=0.026)
        o.parent = root; out.append(o)
        out.append(_kid(root, cyl(f"{name}_n{i}", 0.012, 0.07, (p[0], p[1], loc[2] + bz + 0.025), seg=8, mat_=mat("BottleNeck", c, rough=0.15), col=col)))
    return out

def rennstall(name="rennstall", loc=(0, 0, 0), col="Buildings", rng=None):
    """brick hall 16 x 9 m with stage on the -X end and a bar lean-to on the +X end. Front (-Y) faces the track."""
    rng = rng or random.Random(9); root = _root(name, col); out = [root]
    L, W, H, Hr = 16.0, 9.0, 4.0, 6.4; t = 0.4
    brick = tk_mats.brick(); trim = tk_mats.painted("WhiteTrim", (0.85, 0.84, 0.8), 0.6); glass = mat("HallGlass", (0.05, 0.07, 0.09), rough=0.08, metal=0.3)
    roof = tk_mats.roof_tile(); wd = tk_mats.wood("HallWood", (0.30, 0.20, 0.12)); darkwd = tk_mats.wood("HallWoodDark", (0.18, 0.11, 0.07))
    # long walls with plinth
    out.append(_kid(root, box(name + "_wfront", (L + t, t, H), (0, -W / 2, H / 2), mat_=brick, col=col, smooth=False)))
    out.append(_kid(root, box(name + "_wback", (L + t, t, H), (0, W / 2, H / 2), mat_=brick, col=col, smooth=False)))
    out.append(_kid(root, _gable_wall(name + "_gable_e", W - 0.1, H, Hr, L / 2, t, brick, col)))
    out.append(_kid(root, box(name + "_plinth", (L + 0.1, W + 0.1, 0.3), (0, 0, 0.15), mat_=mat("Plinth", (0.35, 0.34, 0.32), rough=0.9), col=col, smooth=False)))
    # roof: two planes, rise from H at eaves to Hr at ridge (overhang 0.6)
    ang = math.atan2(Hr - H, W / 2); sl = math.hypot(W / 2, Hr - H) + 0.7
    for s in (-1, 1):
        p = box(f"{name}_roof{s}", (L + 1.0, sl, 0.1), (0, s * (W / 4 + 0.15), (H + Hr) / 2 - 0.05), rot=(-s * ang, 0, 0), mat_=roof, col=col, bevel=0.01, seg=1, smooth=False)
        out.append(_kid(root, p))
    out.append(_kid(root, box(name + "_ridge", (L + 1.05, 0.28, 0.08), (0, 0, Hr + 0.1), rot=(0, 0, 0), mat_=mat("RidgeCap", (0.12, 0.12, 0.12), rough=0.5), col=col)))
    out.append(_kid(root, _gable_wall(name + "_gable_w", W - 0.1, H, Hr, -L / 2, t, brick, col, z0=H - 0.02)))
    out.append(_kid(root, box(name + "_stagebeam", (0.45, W + t, 0.35), (-L / 2, 0, H - 0.17), mat_=wd, col=col)))
    for s in (-1, 1):   # gutters
        out.append(_kid(root, tube(f"{name}_gutter{s}", [(-L / 2 - 0.5, s * (W / 2 + 0.46), 3.78), (L / 2 + 0.5, s * (W / 2 + 0.46), 3.78)], 0.045, seg=8, n=1, mat_=mat("Gutter", (0.2, 0.2, 0.2), metal=0.6, rough=0.5), col=col, spline=False)))
    # front windows + double door
    fy = -W / 2 - t / 2 - 0.01
    for i, x in enumerate((-6.2, -3.6, 3.6, 6.2)):
        out.append(_kid(root, box(f"{name}_fwin{i}", (1.5, 0.05, 1.7), (x, fy, 2.2), mat_=trim, col=col, bevel=0.01, seg=1)))
        out.append(_kid(root, box(f"{name}_fglass{i}", (1.32, 0.02, 1.52), (x, fy - 0.03, 2.2), mat_=glass, col=col)))
        for dx in (-0.22, 0.22): out.append(_kid(root, box(f"{name}_fmull{i}", (0.04, 0.03, 1.52), (x + dx, fy - 0.045, 2.2), mat_=trim, col=col)))
        out.append(_kid(root, box(f"{name}_fsill{i}", (1.7, 0.18, 0.06), (x, fy - 0.1, 1.33), mat_=mat("Sill", (0.45, 0.44, 0.42), rough=0.8), col=col)))
    out.append(_kid(root, box(name + "_door", (2.2, 0.08, 2.6), (0, fy, 1.55), mat_=darkwd, col=col, bevel=0.015, seg=1)))
    for dx in (-0.55, 0.55): out.append(_kid(root, box(name + "_doorp", (0.95, 0.03, 2.2), (dx, fy - 0.05, 1.55), mat_=wd, col=col, bevel=0.01, seg=1)))
    out.append(_kid(root, box(name + "_porch", (3.4, 0.9, 0.12), (0, fy - 0.5, 3.25), rot=(0.12, 0, 0), mat_=roof, col=col, bevel=0.01, seg=1)))
    for dx in (-1.6, 1.6): out.append(_kid(root, box(name + "_ppost", (0.14, 0.14, 3.2), (dx, fy - 0.9, 1.6), mat_=wd, col=col)))
    # back windows
    by = W / 2 + t / 2 + 0.01
    for i, x in enumerate((-5.0, -1.7, 1.7, 5.0)):
        out.append(_kid(root, box(f"{name}_bwin{i}", (1.3, 0.05, 1.3), (x, by, 2.3), mat_=trim, col=col, bevel=0.01, seg=1)))
        out.append(_kid(root, box(f"{name}_bglass{i}", (1.14, 0.02, 1.14), (x, by + 0.03, 2.3), mat_=glass, col=col)))
    # gable window + sign
    out.append(_kid(root, box(name + "_gwin", (0.9, 0.05, 1.0), (L / 2 + t / 2 + 0.01, 0, 4.4), rot=(0, 0, math.pi / 2), mat_=glass, col=col)))
    out.append(_text(name + "_title", "RENNSTALL", (0, fy + 0.005, 3.72), 0.34, (0.9, 0.88, 0.8), root, col, extrude=0.02))
    # ---- stage on -X end (open gable) ----
    sx = -L / 2; SW, SD, SH = W - 0.8, 4.5, 1.0
    out.append(_kid(root, box(name + "_stage", (SD, SW, SH), (sx - SD / 2 + 0.2, 0, SH / 2), mat_=darkwd, col=col, bevel=0.01, seg=1)))
    out.append(_kid(root, box(name + "_stagetop", (SD, SW, 0.05), (sx - SD / 2 + 0.2, 0, SH + 0.025), mat_=mat("StageFloor", (0.08, 0.08, 0.09), rough=0.7), col=col)))
    for i in range(5):   # stage steps
        out.append(_kid(root, box(f"{name}_sstep{i}", (0.3, 1.2, 0.2), (sx - SD + 0.2 - 0.15 - i * 0.0, W / 2 - 2.0, 0.1 + 0), mat_=darkwd, col=col))) if False else None
    out.append(_kid(root, box(name + "_sstep", (0.6, 1.2, 0.5), (sx - SD + 0.2 - 0.3, -W / 2 + 1.2, 0.25), mat_=darkwd, col=col)))
    out.append(_kid(root, box(name + "_sstep2", (0.6, 1.2, 0.25), (sx - SD + 0.2 - 0.9, -W / 2 + 1.2, 0.125), mat_=darkwd, col=col)))
    # truss portal frame + banner + speakers + lights
    tr = tk_mats.steel("Truss", 0.05)
    for s in (-1, 1):
        for k in range(2):
            out.append(_kid(root, cyl(f"{name}_tpost{s}{k}", 0.025, 4.4, (sx - SD + 0.5 + k * 0.4, s * (SW / 2 - 0.2), SH + 2.2), seg=8, mat_=tr, col=col)))
    for k in range(2):
        out.append(_kid(root, tube(f"{name}_tbeam{k}", [(sx - SD + 0.5 + k * 0.4, -SW / 2 + 0.2, SH + 4.3), (sx - SD + 0.5 + k * 0.4, SW / 2 - 0.2, SH + 4.3)], 0.025, seg=8, n=1, mat_=tr, col=col, spline=False)))
    for i in range(16):   # zig-zag bracing
        y0 = -SW / 2 + 0.2 + i * (SW - 0.4) / 16; y1 = y0 + (SW - 0.4) / 16
        out.append(_kid(root, tube(f"{name}_tzig{i}", [(sx - SD + 0.5, y0, SH + 4.3), (sx - SD + 0.9, y1, SH + 4.3)], 0.01, seg=5, n=1, mat_=tr, col=col, spline=False)))
    out.append(_kid(root, box(name + "_banner", (0.02, 5.5, 1.0), (sx - SD + 0.5, 0, SH + 3.78), mat_=mat("BannerBlack", (0.03, 0.03, 0.04), rough=0.8), col=col)))
    out.append(_text(name + "_bannertxt", "MTS NUTHA", (sx - SD + 0.5 - 0.02, 0, SH + 3.78), 0.6, (0.95, 0.75, 0.1), root, col, rot=(math.pi / 2, 0, -math.pi / 2), extrude=0.01))
    for s in (-1, 1):
        out.append(_kid(root, box(f"{name}_pa{s}", (0.6, 0.55, 1.1), (sx - SD + 1.0, s * (SW / 2 - 0.8), SH + 0.6), mat_=mat("PAblack", (0.04, 0.04, 0.045), rough=0.7), bevel=0.02, seg=1, col=col)))
        out.append(_kid(root, cyl(f"{name}_woof{s}", 0.2, 0.03, (sx - SD + 1.0 + 0.3, s * (SW / 2 - 0.8), SH + 0.4), rot=(0, math.pi / 2, 0), seg=20, mat_=mat("Cone", (0.1, 0.1, 0.1), rough=0.5), col=col)))
        out.append(_kid(root, box(f"{name}_wedge{s}", (0.55, 0.5, 0.3), (sx - 0.8, s * 1.2, SH + 0.15), rot=(0, -0.35, 0), mat_=mat("PAblack", (0.04, 0.04, 0.045), rough=0.7), col=col)))
        for k in range(3):
            out.append(_kid(root, cyl(f"{name}_par{s}{k}", 0.09, 0.2, (sx - SD + 0.8, s * (0.8 + k * 1.2) , SH + 4.2), rot=(0.5, 0, 0), seg=12, mat_=mat("ParCan", (0.05, 0.05, 0.05), rough=0.4, metal=0.5), col=col)))
    # drum riser + mic stand
    out.append(_kid(root, box(name + "_riser", (1.5, 1.5, 0.18), (sx - SD + 1.2, 0, SH + 0.09 + 0.05), mat_=mat("Riser", (0.12, 0.1, 0.1), rough=0.8), col=col)))
    out.append(_kid(root, cyl(name + "_mic", 0.01, 1.5, (sx - 0.8, 0, SH + 0.75), seg=6, mat_=tr, col=col)))
    out.append(_kid(root, sphere(name + "_micH", 0.03, (sx - 0.8, 0, SH + 1.52), seg=10, mat_=mat("MicHead", (0.2, 0.2, 0.2), metal=0.6, rough=0.4))))
    # ---- bar lean-to on +X end ----
    bx = L / 2 + t / 2; BD, BW = 3.6, 6.0
    out.append(_kid(root, box(name + "_bar_floor", (BD, BW, 0.12), (bx + BD / 2, 0, 0.06), mat_=darkwd, col=col)))
    ba = math.atan2(0.9, BD)
    out.append(_kid(root, box(name + "_bar_roof", (math.hypot(BD, 0.9) + 0.3, BW + 0.4, 0.07), (bx + BD / 2 + 0.05, 0, 2.9), rot=(0, ba, 0), mat_=tk_mats.painted("BarRoof", (0.18, 0.28, 0.2)), col=col, bevel=0.005, seg=1)))
    for i, y in enumerate((-BW / 2 + 0.05, BW / 2 - 0.05)):
        out.append(_kid(root, box(f"{name}_bar_post{i}", (0.12, 0.12, 2.7), (bx + BD - 0.1, y, 1.4), mat_=wd, col=col)))
    out.append(_kid(root, box(name + "_bar_post_m", (0.12, 0.12, 2.5), (bx + BD - 0.1, 0, 1.3), mat_=wd, col=col)))
    cx = bx + BD - 0.9
    counter = box(name + "_counter", (0.75, BW - 0.6, 1.08), (cx, 0, 0.12 + 0.54), mat_=wd, col=col, bevel=0.01, seg=1); out.append(_kid(root, counter))
    out.append(_kid(root, box(name + "_ctop", (0.95, BW - 0.5, 0.05), (cx - 0.05, 0, 1.23), mat_=mat("CounterTop", (0.55, 0.38, 0.22), rough=0.4), col=col, bevel=0.006, seg=1)))
    for k in range(4):   # taps
        out.append(_kid(root, cyl(f"{name}_tap{k}", 0.014, 0.18, (cx + 0.18, -0.9 + k * 0.28, 1.35), seg=8, mat_=mat("Tap", (0.85, 0.85, 0.87), metal=0.9, rough=0.25), col=col)))
        out.append(_kid(root, box(f"{name}_taph{k}", (0.03, 0.03, 0.12), (cx + 0.18, -0.9 + k * 0.28, 1.5), mat_=mat("TapHandle", (0.1, 0.1, 0.1), rough=0.5), col=col)))
    # back shelves with bottles + fridge + keg
    out.append(_kid(root, box(name + "_shelf1", (0.3, 4.2, 0.04), (bx + 0.15, 0, 1.5), mat_=wd, col=col)))
    out.append(_kid(root, box(name + "_shelf2", (0.3, 4.2, 0.04), (bx + 0.15, 0, 2.0), mat_=wd, col=col)))
    out += _bottles(name + "_bt1", 26, (bx + 0.15, -2.0, 1.52), root, col, rng, 'y', 0.16)
    out += _bottles(name + "_bt2", 26, (bx + 0.15, -2.0, 2.02), root, col, rng, 'y', 0.16)
    out.append(_kid(root, box(name + "_fridge", (0.7, 0.7, 1.7), (bx + 0.5, -2.3, 0.97), mat_=tk_mats.painted("Fridge", (0.8, 0.82, 0.8), 0.3), bevel=0.02, seg=2, col=col)))
    for k in range(3):
        out.append(_kid(root, cyl(f"{name}_keg{k}", 0.2, 0.52, (bx + 0.6, 1.2 + k * 0.5, 0.38), seg=18, mat_=tk_mats.steel("Keg", 0.02), col=col)))
    # beer-tent sets in front: table + 2 benches
    for k, y in enumerate((-1.4, 1.4)):
        tb = box(f"{name}_bt{k}", (2.2, 0.5, 0.05), (bx + BD + 1.2, y, 0.76), mat_=wd, bevel=0.005, seg=1, col=col); out.append(_kid(root, tb))
        for s in (-1, 1):
            out.append(_kid(root, box(f"{name}_bench{k}{s}", (2.2, 0.26, 0.04), (bx + BD + 1.2 + s * 0.55 * 0 , y + s * 0.42, 0.47), mat_=wd, bevel=0.004, seg=1, col=col)))
        for s in (-1, 1): out.append(_kid(root, box(f"{name}_brace{k}{s}", (1.9, 0.4, 0.04), (bx + BD + 1.2, y + s * 0.2, 0.3), mat_=wd, col=col)))
        for sx2 in (-0.9, 0.9):
            for s in (-1, 1):
                out.append(_kid(root, box(f"{name}_bl{k}{s}", (0.05, 0.05, 0.45), (bx + BD + 1.2 + sx2, y + s * 0.42, 0.24), mat_=wd, col=col)))
            out.append(_kid(root, box(f"{name}_tl{k}", (0.05, 0.5, 0.74), (bx + BD + 1.2 + sx2, y, 0.38), mat_=wd, col=col)))
    # fairy-light string between bar posts and hall
    lm = mat("FairyLight", (1.0, 0.85, 0.5), emit=(1.0, 0.8, 0.4))
    a = (bx + BD, -BW / 2, 2.8); b = (bx + BD, BW / 2, 2.8)
    out.append(_kid(root, tube(name + "_fairy", tk_props._sag(a, b, 0.3, 20), 0.004, seg=5, n=1, mat_=mat("Cord2", (0.1, 0.1, 0.1)), col=col, spline=False)))
    for i in range(19):
        t_ = (i + 0.5) / 19; p = Vector(a).lerp(Vector(b), t_); p.z -= 0.3 * 4 * t_ * (1 - t_) + 0.05
        out.append(_kid(root, sphere(f"{name}_lb{i}", 0.035, p, seg=8, mat_=lm)))
    root.location = loc
    return out
