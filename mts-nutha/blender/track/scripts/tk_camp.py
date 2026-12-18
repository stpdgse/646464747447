"""Paddock / camp kit: caravan, van, dome tent, camp furniture, kettle grill, food stand. Metres, +Z up, front faces -Y, vehicles point +X."""
import _path, bpy, bmesh, math, random
from mathutils import Vector
from lib import *
import tk_mats, tk_props, tk_build

def _root(name, col):
    r = bpy.data.objects.new(name, None); collection(col).objects.link(r); return r
def _k(root, o): o.parent = root; return o

def _wheel(name, r, w, loc, root, col, rot=(math.pi / 2, 0, 0)):
    rub = tk_mats.rubber("CampTyre", 0.2); rim = mat("CampRim", (0.62, 0.62, 0.64), metal=0.7, rough=0.4)
    t = lathe(name + "_tyre", [(r * 0.6, -w / 2), (r * 0.88, -w * 0.5), (r * 0.99, -w * 0.3), (r, 0), (r * 0.99, w * 0.3), (r * 0.88, w * 0.5), (r * 0.6, w / 2)], seg=36, mat_=rub, col=col, close_axis=False)
    h = cyl(name + "_rim", r * 0.62, w * 1.04, seg=20, mat_=rim, col=col)
    for o in (t, h): o.rotation_euler = rot; o.location = loc; o.parent = root
    return [t, h]

def caravan(name="caravan", loc=(0, 0, 0), color=(0.88, 0.86, 0.78), stripe=(0.75, 0.35, 0.1), L=4.6, W=2.1, H=2.0, col="Camp", awning=True):
    root = _root(name, col); out = [root]; z0 = 0.5
    body = tk_mats.painted(name + "_body", color, 0.45); st = tk_mats.painted(name + "_stripe", stripe, 0.5); glass = mat("CarGlass", (0.04, 0.06, 0.08), rough=0.08, metal=0.3)
    steel = tk_mats.steel("CaravanSteel", 0.2); frm = mat("WinFrameC", (0.8, 0.8, 0.78), metal=0.3, rough=0.5)
    # profile: rounded front & rear via loft of cross sections
    stations = [(-L / 2 + 0.02, z0 + H * 0.88, z0 + 0.25, W * 0.40), (-L / 2 + 0.3, z0 + H, z0 + 0.12, W * 0.5), (L / 2 - 0.5, z0 + H, z0 + 0.12, W * 0.5), (L / 2 - 0.1, z0 + H * 0.92, z0 + 0.2, W * 0.46), (L / 2 + 0.0, z0 + H * 0.8, z0 + 0.3, W * 0.38)]
    try:
        b = loft(name + "_bodyshell", stations, mat_=body, col=col, n=28, expo=6.0, cap=0.6, subsurf=1)
    except Exception as e:
        print("loft fail", e); b = box(name + "_bodyshell", (L, W, H), (0, 0, z0 + H / 2), bevel=0.15, seg=4, mat_=body, col=col)
    out.append(_k(root, b))
    # side stripe + under trim
    for s in (-1, 1):
        out.append(_k(root, box(f"{name}_stripe{s}", (L - 0.5, 0.012, 0.16), (0, s * (W / 2 - 0.02), z0 + 0.78), mat_=st, col=col, smooth=False)))
        out.append(_k(root, box(f"{name}_skirt{s}", (L - 0.3, 0.02, 0.2), (0, s * (W / 2 - 0.02), z0 + 0.1), mat_=tk_mats.painted("CaravanSkirt", (0.55, 0.55, 0.55)), col=col, smooth=False)))
    # windows on -Y (door side +? keep door on -Y near front) and back side
    for k, cx in enumerate((-1.2, 0.2)):
        out.append(_k(root, box(f"{name}_win{k}", (0.95, 0.03, 0.55), (cx, -W / 2 - 0.0, z0 + 1.25), mat_=frm, bevel=0.015, seg=1, col=col)))
        out.append(_k(root, box(f"{name}_gl{k}", (0.85, 0.02, 0.45), (cx, -W / 2 - 0.02, z0 + 1.25), mat_=glass, col=col)))
        out.append(_k(root, box(f"{name}_win2{k}", (0.95, 0.03, 0.55), (cx, W / 2 + 0.0, z0 + 1.25), mat_=frm, bevel=0.015, seg=1, col=col)))
        out.append(_k(root, box(f"{name}_gl2{k}", (0.85, 0.02, 0.45), (cx, W / 2 + 0.02, z0 + 1.25), mat_=glass, col=col)))
    # door
    out.append(_k(root, box(name + "_door", (0.68, 0.04, 1.5), (1.55, -W / 2 - 0.0, z0 + 0.95), mat_=tk_mats.painted(name + "_door", color, 0.45), bevel=0.01, seg=1, col=col)))
    out.append(_k(root, box(name + "_doorgl", (0.38, 0.02, 0.5), (1.55, -W / 2 - 0.03, z0 + 1.3), mat_=glass, col=col)))
    out.append(_k(root, box(name + "_handle", (0.1, 0.03, 0.03), (1.3, -W / 2 - 0.04, z0 + 0.95), mat_=mat("Alu", (0.8, 0.8, 0.82), metal=0.9, rough=0.3), col=col)))
    out.append(_k(root, box(name + "_step", (0.55, 0.3, 0.06), (1.55, -W / 2 - 0.13, z0 - 0.03), mat_=steel, col=col)))
    # roof vent, TV aerial, tail lights
    out.append(_k(root, box(name + "_vent", (0.5, 0.5, 0.09), (0.3, 0, z0 + H + 0.03), bevel=0.02, seg=2, mat_=mat("VentWhite", (0.9, 0.9, 0.88), rough=0.4), col=col)))
    for s in (-1, 1):
        out.append(_k(root, box(f"{name}_tail{s}", (0.12, 0.16, 0.12), (-L / 2 + 0.05, s * (W / 2 - 0.25), z0 + 0.6), mat_=mat("CarTail", (0.7, 0.02, 0.02), rough=0.2, emit=(0.5, 0.0, 0.0)), col=col)))
    # chassis, drawbar, jockey wheel, axle, wheels, mudguards
    out.append(_k(root, box(name + "_chassis", (L - 0.3, W, 0.08), (0, 0, z0 - 0.01), mat_=steel, col=col)))
    for s in (-1, 1):
        out.append(_k(root, tube(f"{name}_draw{s}", [(L / 2 - 0.3, s * 0.35, z0 - 0.04), (L / 2 + 1.15, s * 0.04, z0 - 0.04)], 0.028, seg=8, n=1, mat_=steel, col=col, spline=False)))
    out.append(_k(root, cyl(name + "_hitch", 0.06, 0.11, (L / 2 + 1.2, 0, z0 - 0.03), seg=14, mat_=steel, col=col)))
    out.append(_k(root, cyl(name + "_jockey", 0.025, 0.5, (L / 2 + 0.7, 0, z0 - 0.3), seg=8, mat_=steel, col=col)))
    out += _wheel(name + "_jw", 0.12, 0.06, (L / 2 + 0.7, 0, 0.12), root, col)
    ax = -0.2
    for s in (-1, 1):
        out += _wheel(f"{name}_w{s}", 0.3, 0.19, (ax, s * (W / 2 + 0.0), 0.3), root, col)
        out.append(_k(root, box(f"{name}_fend{s}", (0.8, 0.26, 0.04), (ax, s * (W / 2 + 0.03), 0.64), bevel=0.015, seg=2, mat_=body, col=col)))
    for s in (-1, 1): out.append(_k(root, box(f"{name}_hanger{s}", (0.1, 0.08, 0.3), (ax, s * 0.5, z0 - 0.15), mat_=steel, col=col)))
    out.append(_k(root, tube(name + "_axle", [(ax, -W / 2, 0.3), (ax, W / 2, 0.3)], 0.025, seg=8, n=1, mat_=steel, col=col, spline=False)))
    for sx in (-L / 2 + 0.2, L / 2 - 0.5):
        for s in (-1, 1): out.append(_k(root, cyl(f"{name}_leg", 0.02, 0.35, (sx, s * 0.45, z0 - 0.2), seg=6, mat_=steel, col=col)))
    if awning:   # side awning rolled out on poles, -Y side
        aw = box(name + "_awning", (3.2, 2.45, 0.02), (-0.3, -W / 2 - 1.1, z0 + 1.85), rot=(-0.07, 0, 0), mat_=tk_mats.cloth(name + "_aw", (0.85, 0.82, 0.7)), col=col, smooth=False); out.append(_k(root, aw))
        for sx in (-1.7, 1.1): out.append(_k(root, cyl(f"{name}_awpole", 0.015, 2.3, (sx, -W / 2 - 2.3, 1.15), seg=8, mat_=steel, col=col)))
        out.append(_k(root, box(name + "_awstripe", (3.2, 0.01, 0.1), (-0.3, -W / 2 - 2.3, z0 + 1.77), mat_=st, col=col, smooth=False)))
    root.location = loc
    return out

def van(name="van", loc=(0, 0, 0), color=(0.78, 0.74, 0.62), col="Camp", L=4.7, W=1.85, H=2.0):
    """T4/T5 style panel van with high roof, pointing +X"""
    root = _root(name, col); out = [root]
    pb = tk_mats.painted(name + "_paint", color, 0.35); glass = mat("CarGlass", (0.04, 0.06, 0.08), rough=0.08, metal=0.3); blk = mat("CarBlack", (0.03, 0.03, 0.03), rough=0.6)
    chr_ = mat("CarChrome", (0.7, 0.7, 0.72), metal=0.9, rough=0.25)
    z0 = 0.32
    stations = [(-L / 2 + 0.02, z0 + 1.82, z0 + 0.25, W * 0.47), (-L / 2 + 0.25, z0 + 1.9, z0 + 0.2, W * 0.5), (L / 2 - 1.05, z0 + 1.9, z0 + 0.2, W * 0.5), (L / 2 - 0.5, z0 + 1.22, z0 + 0.2, W * 0.5), (L / 2 - 0.08, z0 + 1.08, z0 + 0.24, W * 0.46)]
    try: b = loft(name + "_body", stations, mat_=pb, col=col, n=28, expo=4.0, cap=0.6, subsurf=1)
    except Exception as e: print("van loft", e); b = box(name + "_body", (L, W, H), (0, 0, z0 + H / 2), bevel=0.12, seg=3, mat_=pb, col=col)
    out.append(_k(root, b))
    # windscreen + side windows (cab)
    out.append(_k(root, box(name + "_ws", (0.03, W * 0.80, 0.62), (L / 2 - 0.80, 0, z0 + 1.47), rot=(0, -0.72, 0), mat_=glass, col=col)))
    for s in (-1, 1):
        out.append(_k(root, box(f"{name}_cabwin{s}", (0.8, 0.02, 0.5), (L / 2 - 1.75, s * (W / 2 - 0.005), z0 + 1.5), mat_=glass, bevel=0.01, seg=1, col=col)))
        out.append(_k(root, box(f"{name}_slide{s}", (0.012, 0.0, 0.0), (0, 0, 0), mat_=blk, col=col)).__class__ and _k(root, box(f"{name}_sline{s}", (1.1, 0.01, 0.02), (-0.5, s * (W / 2 + 0.003), z0 + 0.95), mat_=blk, col=col, smooth=False)))
        out.append(_k(root, box(f"{name}_marm{s}", (0.04, 0.2, 0.04), (L / 2 - 1.1, s * (W / 2 + 0.0), z0 + 1.24), mat_=blk, col=col)))
        out.append(_k(root, box(f"{name}_mirror{s}", (0.1, 0.2, 0.2), (L / 2 - 1.1, s * (W / 2 + 0.15), z0 + 1.2), mat_=blk, bevel=0.02, seg=1, col=col)))
    # front: bumper, grille, headlights, plate, bonnet vent
    out.append(_k(root, box(name + "_fbump", (0.18, W * 0.96, 0.2), (L / 2 - 0.04, 0, z0 + 0.24), bevel=0.04, seg=2, mat_=blk, col=col)))
    out.append(_k(root, box(name + "_rbump", (0.18, W * 0.96, 0.2), (-L / 2 + 0.04, 0, z0 + 0.26), bevel=0.04, seg=2, mat_=blk, col=col)))
    out.append(_k(root, box(name + "_grille", (0.03, 0.8, 0.16), (L / 2 + 0.02, 0, z0 + 0.52), mat_=blk, col=col)))
    for s in (-1, 1):
        out.append(_k(root, box(f"{name}_hl{s}", (0.04, 0.3, 0.14), (L / 2 - 0.06, s * 0.6, z0 + 0.62), bevel=0.02, seg=2, mat_=mat("Headlamp", (0.95, 0.95, 0.85), rough=0.05, emit=(0.7, 0.7, 0.6)), col=col)))
        out.append(_k(root, box(f"{name}_tl{s}", (0.04, 0.12, 0.3), (-L / 2 + 0.03, s * (W / 2 - 0.12), z0 + 0.75), mat_=mat("CarTail", (0.7, 0.02, 0.02), rough=0.2, emit=(0.5, 0, 0)), col=col)))
    out.append(_k(root, box(name + "_plate", (0.01, 0.52, 0.11), (L / 2 + 0.056, 0, z0 + 0.26), mat_=mat("PlateWhite", (0.9, 0.9, 0.85), rough=0.5), col=col)))
    # wheels
    for sx in (L / 2 - 0.95, -L / 2 + 1.0):
        for s in (-1, 1):
            out += _wheel(f"{name}_w{s}{sx:.0f}", 0.33, 0.22, (sx, s * (W / 2 - 0.06), 0.33), root, col)
            out.append(_k(root, box(f"{name}_arch{s}{sx:.1f}", (0.85, 0.12, 0.06), (sx, s * (W / 2 - 0.02), 0.72), mat_=blk, col=col, smooth=False)))
    # roof rack with a box
    for fx in (-1.35, 0.35):
        for fy_ in (-0.6, 0.6): out.append(_k(root, box(f"{name}_rackfoot", (0.05, 0.05, 0.22), (fx, fy_, z0 + 1.82), mat_=blk, col=col)))
    out.append(_k(root, box(name + "_rack", (2.0, 1.4, 0.04), (-0.5, 0, z0 + 1.92), mat_=blk, col=col)))
    out.append(_k(root, box(name + "_rackbox", (1.2, 0.8, 0.3), (-0.6, 0, z0 + 2.07), bevel=0.04, seg=2, mat_=tk_mats.painted("RoofBox", (0.1, 0.1, 0.1), 0.4), col=col)))
    root.location = loc
    return out

def dome_tent(name="dome", loc=(0, 0, 0), color=(0.2, 0.45, 0.75), r=1.1, rot=0.0, col="Camp"):
    root = _root(name, col); out = [root]
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1.0)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=True)
    for v in bm.verts: v.co.x *= r * 1.15; v.co.y *= r * 0.95; v.co.z *= r * 0.72
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    fly = finish(bm, name + "_fly", tk_mats.cloth(name + "_fabric", color, 0.7), True, col); out.append(_k(root, fly))
    # door panel + vestibule
    out.append(_k(root, box(name + "_door", (0.6, 0.02, 0.95), (0.0, -r * 0.93, 0.5), rot=(0.12, 0, 0), mat_=tk_mats.cloth(name + "_door", (color[0] * 0.5, color[1] * 0.5, color[2] * 0.5)), col=col, smooth=False)))
    # pole stubs and pegs + guy lines
    for i in range(6):
        a = i / 6 * 2 * math.pi + 0.4; px, py = math.cos(a) * r * 1.5, math.sin(a) * r * 1.3
        out.append(_k(root, tube(f"{name}_guy{i}", [(math.cos(a) * r * 1.0, math.sin(a) * r * 0.82, 0.18), (px, py, 0.01)], 0.003, seg=4, n=1, mat_=mat("GuyLine", (0.9, 0.5, 0.1), rough=0.7), col=col, spline=False)))
        out.append(_k(root, cyl(f"{name}_peg{i}", 0.008, 0.12, (px, py, 0.03), rot=(0.4, 0, 0), seg=5, mat_=tk_mats.steel("Peg", 0.1), col=col)))
    root.location = loc; root.rotation_euler = (0, 0, rot)
    return out

def camp_chair(name, loc, rot=0.0, color=(0.15, 0.2, 0.5), col="Camp"):
    return tk_build.folding_chair(name, loc, rot, None, col, color)

def cooler(name, loc, rot=0.0, col="Camp", color=(0.15, 0.3, 0.7)):
    r = _root(name, col)
    _k(r, box(name + "_body", (0.6, 0.38, 0.38), (0, 0, 0.19), bevel=0.02, seg=2, mat_=mat("CoolerBody", color, rough=0.45), col=col))
    _k(r, box(name + "_lid", (0.62, 0.4, 0.06), (0, 0, 0.41), bevel=0.02, seg=2, mat_=mat("CoolerLid", (0.9, 0.9, 0.9), rough=0.4), col=col))
    _k(r, tube(name + "_handle", [(-0.2, -0.2, 0.3), (-0.2, -0.26, 0.3), (0.2, -0.26, 0.3), (0.2, -0.2, 0.3)], 0.012, seg=6, n=1, mat_=mat("CoolerHandle", (0.1, 0.1, 0.1)), col=col, spline=False))
    r.location = loc; r.rotation_euler = (0, 0, rot); return [r]

def kettle_grill(name, loc, col="Camp"):
    r = _root(name, col); steel = tk_mats.steel("GrillBlack", 0.15)
    bowl = lathe(name + "_bowl", [(0.0, 0.0), (0.18, 0.02), (0.3, 0.12), (0.34, 0.2), (0.35, 0.22), (0.34, 0.215), (0.3, 0.1), (0.17, 0.0)], seg=32, mat_=mat("GrillBowl", (0.05, 0.05, 0.05), rough=0.35, metal=0.5), col=col, close_axis=False)
    bowl.location.z = 0.62
    lid = lathe(name + "_lid", [(0.35, 0.0), (0.34, 0.08), (0.26, 0.16), (0.12, 0.2), (0.0, 0.21)], seg=32, mat_=mat("GrillBowl", (0.05, 0.05, 0.05), rough=0.35, metal=0.5), col=col)
    lid.location.z = 0.84; lid.location.x = 0.02; lid.rotation_euler = (0, -0.0, 0)
    for o in (bowl, lid): o.parent = r
    for i in range(3):
        a = i * 2 * math.pi / 3 + 0.3
        _k(r, tube(f"{name}_leg{i}", [(math.cos(a) * 0.2, math.sin(a) * 0.2, 0.64), (math.cos(a) * 0.3, math.sin(a) * 0.3, 0.0)], 0.012, seg=6, n=1, mat_=steel, col=col, spline=False))
    _k(r, sphere(name + "_knob", 0.03, (0.02, 0, 1.06), seg=10, mat_=mat("GrillKnob", (0.1, 0.1, 0.1))))
    r.location = loc; return [r, bowl, lid]

def beer_crates(name, loc, n=3, col="Camp", rng=None):
    rng = rng or random.Random(1); r = _root(name, col); out = [r]
    m = mat("CrateRed", (0.55, 0.08, 0.06), rough=0.6); bt = mat("CrateBottle", (0.35, 0.2, 0.05), rough=0.15)
    for i in range(n):
        z = i * 0.33
        out.append(_k(r, box(f"{name}_c{i}", (0.4, 0.3, 0.3), (0, 0, 0.15 + z), bevel=0.012, seg=1, mat_=m, col=col)))
        for a in range(4):
            for b in range(5):
                out.append(_k(r, cyl(f"{name}_bt{i}{a}{b}", 0.028, 0.12, (-0.12 + b * 0.06, -0.09 + a * 0.06, 0.34 + z), seg=8, mat_=bt, col=col)))
    r.location = loc; r.rotation_euler = (0, 0, rng.uniform(-0.2, 0.2)); return out

def fire_bowl(name, loc, col="Camp"):
    r = _root(name, col)
    b = lathe(name + "_b", [(0.0, 0.0), (0.2, 0.0), (0.33, 0.12), (0.36, 0.2), (0.345, 0.2), (0.32, 0.12), (0.18, 0.02)], seg=28, mat_=tk_mats.steel("FireBowl", 0.7), col=col, close_axis=False); b.location.z = 0.4; b.parent = r
    for i in range(3):
        a = i * 2 * math.pi / 3; _k(r, tube(f"{name}_leg{i}", [(math.cos(a) * 0.15, math.sin(a) * 0.15, 0.4), (math.cos(a) * 0.25, math.sin(a) * 0.25, 0.0)], 0.014, seg=6, n=1, mat_=tk_mats.steel("FireBowl", 0.7), col=col, spline=False))
    for i in range(6):
        _k(r, cyl(f"{name}_log{i}", 0.035, 0.35, (math.cos(i) * 0.08, math.sin(i) * 0.08, 0.46 + 0.03 * i % 2), rot=(math.pi / 2, 0, i * 1.05), seg=8, mat_=mat("Charcoal", (0.05, 0.03, 0.02), rough=0.9), col=col))
    r.location = loc; return [r]

def gas_bottle(name, loc, col="Camp", color=(0.4, 0.45, 0.5)):
    r = _root(name, col)
    _k(r, cyl(name + "_b", 0.15, 0.5, (0, 0, 0.25), seg=18, mat_=mat("GasGrey", color, metal=0.5, rough=0.4), col=col, r2=0.15))
    _k(r, sphere(name + "_top", 0.15, (0, 0, 0.5), scale=(1, 1, 0.5), seg=18, mat_=mat("GasGrey", color, metal=0.5, rough=0.4)))
    _k(r, cyl(name + "_valve", 0.03, 0.12, (0, 0, 0.6), seg=8, mat_=mat("Brass", (0.7, 0.55, 0.2), metal=0.9, rough=0.3), col=col))
    r.location = loc; return [r]

def camp_set(name, loc, rot=0.0, col="Camp", rng=None):
    """table with two benches, chairs, cooler"""
    rng = rng or random.Random(3); r = _root(name, col); out = [r]; wd = tk_mats.wood("CampWood", (0.5, 0.35, 0.2))
    _k(r, box(name + "_top", (2.2, 0.7, 0.05), (0, 0, 0.74), mat_=wd, bevel=0.005, seg=1, col=col))
    for sx in (-0.9, 0.9):
        _k(r, box(f"{name}_tl{sx}", (0.05, 0.6, 0.72), (sx, 0, 0.36), mat_=wd, col=col))
        for s in (-1, 1): _k(r, box(f"{name}_bl{sx}{s}", (0.05, 0.25, 0.45), (sx, s * 0.55, 0.23), mat_=wd, col=col))
    for s in (-1, 1): _k(r, box(f"{name}_bench{s}", (2.2, 0.26, 0.04), (0, s * 0.55, 0.46), mat_=wd, bevel=0.004, seg=1, col=col))
    # stuff on the table: crate of bottles and plates
    for i in range(4):
        _k(r, cyl(f"{name}_can{i}", 0.033, 0.12, (-0.7 + i * 0.12, 0.1, 0.82), seg=10, mat_=mat("Can%d" % (i % 2), (0.7, 0.1, 0.1) if i % 2 else (0.1, 0.4, 0.7), metal=0.8, rough=0.3), col=col))
    _k(r, cyl(name + "_plate", 0.13, 0.015, (0.4, -0.1, 0.775), seg=20, mat_=mat("PlateW", (0.9, 0.9, 0.88)), col=col))
    r.location = loc; r.rotation_euler = (0, 0, rot); return out

def food_stand(name="foodstand", loc=(0, 0, 0), col="Camp", text="BRATWURST", rng=None):
    """wooden sales hut with awning flap, grill + sausages, menu board"""
    rng = rng or random.Random(6); r = _root(name, col); out = [r]
    wd = tk_mats.wood("StandWood", (0.42, 0.28, 0.15)); wl = tk_mats.painted("StandPaint", (0.8, 0.12, 0.08), 0.5); steel = tk_mats.steel("StandSteel", 0.1)
    W, D, H = 3.0, 2.0, 2.3
    def add(o): return out.append(_k(r, o))
    add(box(name + "_floor", (W, D, 0.12), (0, 0, 0.06), mat_=wd, col=col))
    for sx in (-W / 2 + 0.05, W / 2 - 0.05):
        add(box(f"{name}_post{sx}", (0.1, 0.1, H), (sx, D / 2 - 0.05, H / 2), mat_=wd, col=col)); add(box(f"{name}_postf{sx}", (0.1, 0.1, H - 0.2), (sx, -D / 2 + 0.05, (H - 0.2) / 2), mat_=wd, col=col))
    add(box(name + "_back", (W, 0.06, H - 0.3), (0, D / 2 - 0.03, (H - 0.3) / 2 + 0.1), mat_=wl, col=col))
    for sx in (-1, 1): add(box(f"{name}_side{sx}", (0.06, D, H - 0.5), (sx * (W / 2 - 0.03), 0, (H - 0.5) / 2 + 0.1), mat_=wl, col=col))
    add(box(name + "_counter", (W - 0.1, 0.5, 1.05), (0, -D / 2 + 0.25, 0.65), mat_=wl, col=col, bevel=0.01, seg=1))
    add(box(name + "_ctop", (W + 0.1, 0.65, 0.05), (0, -D / 2 + 0.15, 1.2), mat_=tk_mats.steel("CounterSteel", 0.02), col=col, bevel=0.005, seg=1))
    # roof + hinged flap awning
    add(box(name + "_roof", (W + 0.4, D + 0.4, 0.07), (0, 0, H + 0.03), rot=(0, 0, 0), mat_=tk_mats.roof_tile("StandRoof", (0.15, 0.15, 0.15)), col=col, bevel=0.01, seg=1))
    add(box(name + "_flap", (W - 0.2, 0.85, 0.04), (0, -D / 2 - 0.41, H + 0.067), rot=(-0.28, 0, 0), mat_=tk_mats.cloth(name + "_flap", (0.9, 0.85, 0.7)), col=col))
    for sx in (-W / 2 + 0.2, W / 2 - 0.2): add(tube(f"{name}_stay{sx}", [(sx, -D / 2 - 0.85, H + 0.19), (sx, -D / 2 - 0.2, 1.22)], 0.014, seg=6, n=1, mat_=steel, col=col, spline=False))
    # sign board across the front under the roof edge
    add(box(name + "_sign", (2.2, 0.04, 0.4), (0, -D / 2 + 0.0, H + 0.34), mat_=mat("SignBlack", (0.03, 0.03, 0.03), rough=0.6), col=col))
    for sx in (-1.0, 1.0): add(box(f"{name}_signpost{sx}", (0.05, 0.05, 0.3), (sx, -D / 2, H + 0.16), mat_=wd, col=col))
    out.append(tk_build._text(name + "_txt", text, (0, -D / 2 - 0.025, H + 0.34), 0.28, (0.95, 0.85, 0.2), r, col, extrude=0.006))
    # grill inside + sausages + buns + mustard
    add(box(name + "_grill", (1.0, 0.45, 0.3), (-0.7, -D / 2 + 0.25, 1.38), mat_=steel, col=col, bevel=0.01, seg=1))
    for i in range(9): add(cyl(f"{name}_sw{i}", 0.017, 0.2, (-0.97 + i * 0.07, -D / 2 + 0.25, 1.545), rot=(math.pi / 2, 0, 0), seg=8, mat_=mat("Sausage", (0.5, 0.24, 0.12), rough=0.45), col=col))
    add(box(name + "_buns", (0.35, 0.25, 0.1), (0.4, -D / 2 + 0.2, 1.28), bevel=0.03, seg=2, mat_=mat("Bun", (0.75, 0.5, 0.2), rough=0.7), col=col))
    for i, c in enumerate(((0.85, 0.7, 0.05), (0.7, 0.1, 0.05))): add(cyl(f"{name}_sauce{i}", 0.035, 0.18, (0.85 + i * 0.12, -D / 2 + 0.2, 1.31), seg=10, mat_=mat("Sauce%d" % i, c, rough=0.4), col=col))
    # menu board with price lines
    add(box(name + "_menu", (0.6, 0.03, 0.8), (1.0, D / 2 - 0.075, 1.65), mat_=mat("MenuBoard", (0.05, 0.1, 0.08), rough=0.9), col=col))
    for i in range(5): add(box(f"{name}_ml{i}", (0.4 if i % 2 else 0.48, 0.005, 0.03), (1.0, D / 2 - 0.095, 1.9 - i * 0.12), mat_=mat("Chalk", (0.9, 0.9, 0.85), rough=0.9), col=col))
    # rear: gas bottle, fridge
    out += gas_bottle(name + "_gas", (1.1, 0.7, 0.115)); out[-1].parent = r
    add(box(name + "_fridge", (0.6, 0.6, 1.2), (-1.0, 0.55, 0.72), bevel=0.02, seg=2, mat_=tk_mats.painted("FridgeW", (0.82, 0.84, 0.82), 0.3), col=col))
    # string lights + bunting along the flap
    for o in tk_props.bunting(name + "_bunt", (-W / 2 + 0.2, -D / 2 - 0.79, H + 0.1), (W / 2 - 0.2, -D / 2 - 0.79, H + 0.1), sag=0.1, rng=rng, col=col): o.parent = r; out.append(o)
    r.location = loc
    return out
