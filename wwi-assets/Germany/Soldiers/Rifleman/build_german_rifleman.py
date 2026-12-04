"""German Imperial Army rifleman, 1916-18 (Germany/Soldiers/Rifleman) - procedural Blender build for Unity.

Run:  /opt/venvs/wwi/bin/python -I build_german_rifleman.py [--preview]
Outputs in ./export:  German_Rifleman.fbx, textures/, previews/

Skeleton: Unity-Humanoid compatible (Hips, Spine, Chest, Neck, Head, Left/Right Shoulder, UpperArm, LowerArm, Hand,
UpperLeg, LowerLeg, Foot, Toes), authored in a T-pose, 1.75 m tall, facing +Y, right hand on +X.
Modular parts (separate skinned meshes, all weighted to the same skeleton):
    Body, Head_01..Head_03, Headgear_Stahlhelm_M16, Headgear_Feldmuetze, Gear_* (belt, pouches, bread bag, canteen,
    entrenching tool, bayonet, gas-mask canister, pack with blanket roll + mess tin, Y-straps)
Clips (30 fps): Idle, Walk, Run, Crouch_Idle, Crawl, Rifle_Aim_Idle, Rifle_Fire, Rifle_Reload_Bolt, Bayonet_Thrust,
Throw_Grenade, Hit_Reaction, Death_Forward, Death_Backward, Climb_Out_Of_Trench.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector, Matrix, Quaternion, Euler  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
import wwi_lib as L  # noqa: E402
sys.path.insert(0, os.path.join(HERE, '..', '..', 'Weapons', 'Gewehr98'))
import gewehr98  # noqa: E402

OUT = os.path.join(HERE, 'export')
TEXD = os.path.join(OUT, 'textures')
PREV = os.path.join(OUT, 'previews')


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])



# ------------------------------------------------------------------ textures
def face_atlas(path):
    """256x256 atlas, 2x2 cells of 128px: three faces (cells 0-2) + cell 3 hair/neutral. Drawn at 64px, upscaled."""
    S = 64
    cells = []
    rng = np.random.default_rng(3)
    skins = [(172, 136, 108), (160, 124, 100), (180, 146, 118)]
    for i in range(4):
        im = Image.new('RGB', (S, S), skins[i % 3])
        d = ImageDraw.Draw(im)
        sk = skins[i % 3]
        dark = tuple(int(c * 0.62) for c in sk)
        # shaded cheeks
        d.rectangle((0, 0, 7, S), fill=tuple(int(c * 0.82) for c in sk))
        d.rectangle((S - 8, 0, S, S), fill=tuple(int(c * 0.82) for c in sk))
        # eyes + brows
        for ex in (20, 44):
            d.rectangle((ex - 5, 25, ex + 4, 28), fill=(214, 206, 190))
            d.rectangle((ex - 2, 25, ex + 1, 28), fill=(40, 34, 28))
            d.rectangle((ex - 6, 21, ex + 5, 23), fill=(58, 44, 30) if i != 2 else (110, 90, 60))
        # nose + mouth
        d.rectangle((30, 30, 33, 40), fill=tuple(int(c * 0.88) for c in sk))
        d.rectangle((26, 47, 37, 48), fill=(112, 64, 56))
        if i == 0:      # Kaiser moustache
            d.polygon([(22, 42), (31, 44), (42, 42), (46, 45), (32, 47), (18, 45)], fill=(62, 46, 30))
        elif i == 1:    # stubble + chin
            for _ in range(260):
                x, y = rng.integers(10, 54), rng.integers(38, 60)
                d.point((int(x), int(y)), fill=dark)
        else:           # clean shaven, pale scar
            d.line((44, 30, 50, 44), fill=(214, 168, 150), width=1)
        # forehead grime
        for _ in range(60):
            x, y = rng.integers(6, 58), rng.integers(0, 60)
            d.point((int(x), int(y)), fill=tuple(int(c * 0.7) for c in sk))
        cells.append(im.resize((128, 128), Image.NEAREST))
    atlas = Image.new('RGB', (256, 256))
    for i, c in enumerate(cells):
        atlas.paste(c, ((i % 2) * 128, (i // 2) * 128))
    atlas.save(path)


def make_materials():
    M = {}
    spec = {
        'feldgrau': ('t_feldgrau', (150, 156, 134), dict(pattern='canvas', grime=0.8, mud=0.5, streak=0.5, seed=41, wear=0.4), 0.95, 0.0),
        'leather': ('t_leather', (112, 80, 54), dict(pattern='canvas', grime=0.8, mud=0.3, seed=42, wear=0.5), 0.7, 0.0),
        'boots': ('t_boots', (82, 62, 46), dict(pattern='canvas', grime=0.8, mud=0.8, seed=43, wear=0.5), 0.7, 0.0),
        'canvas': ('t_canvas', (150, 142, 116), dict(pattern='canvas', grime=0.8, mud=0.4, seed=44), 0.95, 0.0),
        'steel': ('t_steelhelm', (128, 132, 120), dict(pattern='metal', grime=0.7, mud=0.35, seed=45, wear=0.5), 0.55, 0.5),
        'metal': ('t_metal', (110, 108, 100), dict(pattern='metal', grime=0.7, seed=46, wear=0.4), 0.5, 0.6),
        'brass': ('t_brass', (146, 120, 72), dict(pattern='metal', grime=0.6, seed=47), 0.5, 0.7),
        'wood': ('t_wood', (118, 84, 54), dict(pattern='wood', grime=0.6, seed=48), 0.8, 0.0),
        'felt': ('t_felt', (124, 126, 112), dict(pattern='canvas', grime=0.8, mud=0.35, seed=49), 0.95, 0.0),
        'skin': ('t_skin', (168, 132, 104), dict(pattern=None, grime=0.5, mud=0.0, seed=50), 0.85, 0.0),
        'calf': ('t_calf', (116, 98, 78), dict(pattern='canvas', grime=0.8, mud=0.4, streak=0.6, seed=51), 0.9, 0.0),
    }
    for key, (tn, rgb, kw, rough, metal) in spec.items():
        M[key] = L.make_material('M_' + key, L.make_texture(tn, rgb, TEXD, **kw), roughness=rough, metallic=metal)
    fp = os.path.join(TEXD, 't_faces.png')
    face_atlas(fp)
    M['face'] = L.make_material('M_face', fp, roughness=0.85)
    return M


# ------------------------------------------------------------------ skeleton (T-pose, metres)
BONES = [
    # name, head, tail, parent
    ('Hips', (0, 0, 0.96), (0, 0, 1.04), None),
    ('Spine', (0, 0, 1.04), (0, 0, 1.22), 'Hips'),
    ('Chest', (0, 0, 1.22), (0, 0, 1.50), 'Spine'),
    ('Neck', (0, 0, 1.50), (0, 0, 1.58), 'Chest'),
    ('Head', (0, 0, 1.58), (0, 0, 1.78), 'Neck'),
]
for s, sg in (('Left', -1), ('Right', 1)):
    BONES += [
        (f'{s}Shoulder', (sg * 0.05, 0, 1.46), (sg * 0.17, 0, 1.47), 'Chest'),
        (f'{s}UpperArm', (sg * 0.17, 0, 1.47), (sg * 0.45, 0, 1.47), f'{s}Shoulder'),
        (f'{s}LowerArm', (sg * 0.45, 0, 1.47), (sg * 0.71, 0, 1.47), f'{s}UpperArm'),
        (f'{s}Hand', (sg * 0.71, 0, 1.47), (sg * 0.82, 0, 1.47), f'{s}LowerArm'),
        (f'{s}UpperLeg', (sg * 0.09, 0, 0.93), (sg * 0.09, 0, 0.50), 'Hips'),
        (f'{s}LowerLeg', (sg * 0.09, 0, 0.50), (sg * 0.09, 0, 0.10), f'{s}UpperLeg'),
        (f'{s}Foot', (sg * 0.09, 0, 0.10), (sg * 0.09, 0.14, 0.04), f'{s}LowerLeg'),
        (f'{s}Toes', (sg * 0.09, 0.14, 0.04), (sg * 0.09, 0.24, 0.03), f'{s}Foot'),
    ]
RIFLE_O = (0.30, -0.30, 1.00)   # rest origin of the rifle's local frame (carried at the right hip, muzzle forward)
BONES += [
    ('Rifle', RIFLE_O, (RIFLE_O[0], RIFLE_O[1] + 0.20, RIFLE_O[2]), 'Chest'),
    ('Rifle_Bolt', (RIFLE_O[0], RIFLE_O[1] - 0.07, RIFLE_O[2] + 0.022), (RIFLE_O[0], RIFLE_O[1] + 0.03, RIFLE_O[2] + 0.022), 'Rifle'),
]
PARENT = {b[0]: b[3] for b in BONES}
ORDER = [b[0] for b in BONES]


def make_rig():
    data = bpy.data.armatures.new('Rifleman_Rig')
    arm = bpy.data.objects.new('Rifleman_Rig', data)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for name, head, tail, parent in BONES:
        b = data.edit_bones.new(name)
        b.head, b.tail = V(head), V(tail)
        if parent:
            b.parent = eb[parent]
            if (b.head - eb[parent].tail).length < 1e-4:
                b.use_connect = False
        eb[name] = b
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.view_layer.update()
    return arm


# ------------------------------------------------------------------ geometry helpers
def ring(center, axis, ra, rb, segs=8, up=V(0, 1, 0), rot=0.0):
    """Elliptical ring around `axis`: ra along the projected `up` direction (front/back), rb perpendicular."""
    a = V(axis).normalized()
    u = (V(up) - a * a.dot(V(up)))
    if u.length < 1e-5:
        u = V(1, 0, 0)
    u.normalize()
    v = a.cross(u)
    pts = []
    for k in range(segs):
        t = 2 * math.pi * k / segs + rot
        pts.append(V(center) + u * (ra * math.cos(t)) + v * (rb * math.sin(t)))
    return pts


def loft(mb, mat, stations, segs=8, up=V(0, 1, 0), flat=False, caps=True, uvscale=1.0):
    """stations: [(center, ra, rb)] along a path; axis from neighbour differences."""
    rings = []
    n = len(stations)
    for i, (c, ra, rb) in enumerate(stations):
        c = V(c)
        a = (V(stations[min(i + 1, n - 1)][0]) - V(stations[max(i - 1, 0)][0]))
        rings.append(ring(c, a, ra, rb, segs, up))
    mb.tube_ring_frame(rings, mat, flat=flat, close_ends=caps, uvscale=uvscale)


def box(mb, mat, c, s, rot=(0, 0, 0)):
    mb.box(c, s, mat, rot=tuple(math.radians(r) for r in rot))


def cyl(mb, mat, p0, p1, r0, r1=None, segs=8):
    mb.cylinder(p0, p1, r0, r0 if r1 is None else r1, mat, segs=segs, flat=False)


# ------------------------------------------------------------------ body
def build_body(M, col):
    """One skinned mesh. Each piece is rigidly weighted to one bone (authentic PS1 look) and the joints overlap."""
    pieces = []   # (builder, bone)

    def piece(name, bone):
        mb = L.MeshBuilder(name)
        pieces.append((mb, bone))
        return mb

    # pelvis + tunic skirt
    mb = piece('p_hips', 'Hips')
    loft(mb, M['feldgrau'], [(V(0, 0, 0.80), 0.140, 0.175), (V(0, 0, 0.90), 0.150, 0.178), (V(0, 0, 1.00), 0.138, 0.168),
                              (V(0, 0, 1.05), 0.128, 0.160)], segs=26, caps=True)
    # trousers at the pelvis (breeches seat)
    loft(mb, M['feldgrau'], [(V(0, 0, 0.78), 0.120, 0.165), (V(0, 0, 0.93), 0.140, 0.175)], segs=26)
    # torso
    mb = piece('p_spine', 'Spine')
    loft(mb, M['feldgrau'], [(V(0, 0, 1.04), 0.128, 0.160), (V(0, 0, 1.13), 0.122, 0.158), (V(0, 0, 1.22), 0.128, 0.170)], segs=26, caps=False)
    mb = piece('p_chest', 'Chest')
    loft(mb, M['feldgrau'], [(V(0, 0, 1.22), 0.128, 0.170), (V(0, 0, 1.36), 0.140, 0.190), (V(0, 0, 1.46), 0.128, 0.200),
                              (V(0, 0, 1.51), 0.080, 0.100)], segs=26, caps=False)
    # stand-up collar with Litzen patches + neck
    mb = piece('p_neck', 'Neck')
    loft(mb, M['feldgrau'], [(V(0, 0, 1.49), 0.064, 0.068), (V(0, 0, 1.54), 0.060, 0.062)], segs=20)
    loft(mb, M['skin'], [(V(0, 0, 1.53), 0.046, 0.046), (V(0, 0, 1.60), 0.044, 0.044)], segs=20)
    for sg in (-1, 1):
        box(mb, M['brass'], (sg * 0.045, 0.058, 1.52), (0.035, 0.008, 0.012))
    # shoulders (round joint caps so the arm can swing)
    for s, sg in (('Left', -1), ('Right', 1)):
        mb = piece(f'p_{s}Shoulder', f'{s}Shoulder')
        loft(mb, M['feldgrau'], [(V(sg * 0.10, 0, 1.47), 0.060, 0.062), (V(sg * 0.17, 0, 1.47), 0.062, 0.064)], segs=20)
        mb = piece(f'p_{s}UpperArm', f'{s}UpperArm')
        loft(mb, M['feldgrau'], [(V(sg * 0.17, 0, 1.47), 0.064, 0.066), (V(sg * 0.30, 0, 1.47), 0.052, 0.054),
                                  (V(sg * 0.45, 0, 1.47), 0.046, 0.048)], segs=20)
        mb = piece(f'p_{s}LowerArm', f'{s}LowerArm')
        loft(mb, M['feldgrau'], [(V(sg * 0.43, 0, 1.47), 0.050, 0.050), (V(sg * 0.56, 0, 1.47), 0.044, 0.045),
                                  (V(sg * 0.69, 0, 1.47), 0.039, 0.040)], segs=20)
        # Swedish cuff with button
        loft(mb, M['feldgrau'], [(V(sg * 0.665, 0, 1.47), 0.044, 0.045), (V(sg * 0.705, 0, 1.47), 0.045, 0.046)], segs=20)
        mb = piece(f'p_{s}Hand', f'{s}Hand')
        box(mb, M['skin'], (sg * 0.77, 0.005, 1.465), (0.095, 0.034, 0.080))
        box(mb, M['skin'], (sg * 0.76, 0.05, 1.455), (0.060, 0.022, 0.026), rot=(0, 0, -sg * 25))   # thumb
        for k in range(4):
            box(mb, M['skin'], (sg * 0.835, -0.013 + k * 0.0125 - 0.0, 1.47 - 0.004), (0.050, 0.011, 0.012))
        # legs: breeches -> boots
        mb = piece(f'p_{s}UpperLeg', f'{s}UpperLeg')
        x = sg * 0.09
        loft(mb, M['feldgrau'], [(V(x, 0, 0.93), 0.100, 0.100), (V(x, 0, 0.72), 0.090, 0.088), (V(x, 0, 0.50), 0.070, 0.072)], segs=20)
        mb = piece(f'p_{s}LowerLeg', f'{s}LowerLeg')
        loft(mb, M['feldgrau'], [(V(x, 0, 0.52), 0.068, 0.070), (V(x, 0, 0.40), 0.062, 0.062)], segs=8, caps=False)
        loft(mb, M['boots'], [(V(x, 0, 0.40), 0.066, 0.066), (V(x, 0, 0.22), 0.064, 0.064), (V(x, 0, 0.09), 0.066, 0.066)], segs=20)
        mb = piece(f'p_{s}Foot', f'{s}Foot')
        box(mb, M['boots'], (x, 0.065, 0.045), (0.095, 0.225, 0.075))                              # boot upper/foot
        box(mb, M['boots'], (x, 0.19, 0.030), (0.088, 0.075, 0.055))                               # toe cap
        box(mb, M['leather'], (x, 0.075, 0.010), (0.098, 0.255, 0.022))                            # sole
        box(mb, M['leather'], (x, -0.02, 0.028), (0.090, 0.05, 0.030))                             # heel block
        for k in range(3):   # hobnails
            box(mb, M['metal'], (x + (k - 1) * 0.028, 0.17, 0.0), (0.012, 0.012, 0.010))
    # ---- extra detail (all rigid on their bones)
    mb = piece('d_chest', 'Chest')
    for k in range(6):                                   # tunic button row (concealed placket w/ pebbled buttons)
        cyl(mb, M['metal'], V(0, 0.178 - 0.012 * (k > 2), 1.44 - 0.055 * k), V(0, 0.186 - 0.012 * (k > 2), 1.44 - 0.055 * k), 0.011, 0.011, 8)
    for sg in (-1, 1):
        box(mb, M['feldgrau'], (sg * 0.075, 0.176, 1.28), (0.085, 0.030, 0.095))            # breast pocket flap (skirt pocket)
        box(mb, M['leather'], (sg * 0.075, 0.192, 1.325), (0.075, 0.006, 0.018))
        cyl(mb, M['metal'], V(sg * 0.075, 0.196, 1.31), V(sg * 0.075, 0.203, 1.31), 0.008, 0.008, 8)
        box(mb, M['feldgrau'], (sg * 0.100, 0.0, 1.505), (0.075, 0.150, 0.014), rot=(0, 0, sg * -10))   # shoulder strap (Schulterklappe)
        cyl(mb, M['brass'], V(sg * 0.095, 0.045, 1.514), V(sg * 0.095, 0.045, 1.524), 0.009, 0.009, 8)  # strap button
    for k in range(4):
        box(mb, M['feldgrau'], (0.0, -0.186, 1.30 + 0.05 * k), (0.12, 0.008, 0.010))        # back seam / yoke stitching
    mb = piece('d_hips', 'Hips')
    for sg in (-1, 1):
        box(mb, M['feldgrau'], (sg * 0.125, 0.150, 0.86), (0.085, 0.028, 0.100))            # skirt pocket
        box(mb, M['feldgrau'], (sg * 0.125, 0.168, 0.905), (0.088, 0.010, 0.026))           # pocket flap
        cyl(mb, M['metal'], V(sg * 0.125, 0.172, 0.89), V(sg * 0.125, 0.180, 0.89), 0.008, 0.008, 8)
    for k in range(3):
        cyl(mb, M['metal'], V(0, 0.170 - 0.004 * k, 1.00 - 0.05 * k), V(0, 0.178 - 0.004 * k, 1.00 - 0.05 * k), 0.010, 0.010, 8)
    for s, sg in (('Left', -1), ('Right', 1)):
        mb = piece(f'd_{s}Arm', f'{s}LowerArm')
        for k in range(2):                                 # cuff buttons
            cyl(mb, M['metal'], V(sg * (0.685 + k * 0.012), 0.044, 1.47), V(sg * (0.685 + k * 0.012), 0.052, 1.47), 0.007, 0.007, 6)
        mb = piece(f'd_{s}Hand', f'{s}Hand')
        for k in range(4):                                 # finger knuckle segments (second phalanx)
            box(mb, M['skin'], (sg * 0.872, -0.013 + k * 0.0125, 1.466 - 0.012), (0.028, 0.010, 0.010), rot=(0, 0, sg * -28))
        box(mb, M['skin'], (sg * 0.79, 0.08, 1.45), (0.034, 0.018, 0.018), rot=(0, 0, -sg * 35))   # thumb tip
        x = sg * 0.09
        mb = piece(f'd_{s}LowerLeg', f'{s}LowerLeg')
        for k in range(7):                                 # boot shaft lacing + puttee-style top rings
            z = 0.12 + 0.045 * k
            cyl(mb, M['metal'], V(x - 0.014, 0.060, z), V(x - 0.014, 0.068, z), 0.006, 0.006, 6)
            cyl(mb, M['metal'], V(x + 0.014, 0.060, z), V(x + 0.014, 0.068, z), 0.006, 0.006, 6)
            box(mb, M['leather'], (x, 0.066, z), (0.034, 0.004, 0.004))
        loft(mb, M['boots'], [(V(x, 0, 0.405), 0.072, 0.072), (V(x, 0, 0.385), 0.070, 0.070)], segs=26)     # boot top fold
        mb = piece(f'd_{s}Foot', f'{s}Foot')
        for k in range(3):
            for j in range(5):
                if j % 2 == 0:
                    box(mb, M['metal'], (x + (j - 2) * 0.020, 0.10 + 0.055 * k, 0.0), (0.011, 0.011, 0.010))   # more hobnails
        box(mb, M['boots'], (x, 0.12, 0.085), (0.06, 0.070, 0.012))                                       # tongue / lace plate
    return pieces


def build_head(M, col, idx):
    """Head variant (modular). Front-projected UVs into the face atlas cell `idx` so the painted face lines up."""
    mb = L.MeshBuilder(f'Head_{idx + 1:02d}')
    sizes = [(0.092, 0.100), (0.098, 0.104), (0.090, 0.098)]
    rb, ra = sizes[idx]
    stations = [(V(0, 0.0, 1.575), 0.040, 0.050), (V(0, 0.0, 1.605), 0.088, 0.078), (V(0, 0.0, 1.650), ra, rb),
                (V(0, 0.0, 1.700), ra * 0.98, rb * 0.97), (V(0, -0.004, 1.745), ra * 0.72, rb * 0.72), (V(0, -0.006, 1.765), ra * 0.30, rb * 0.30)]
    loft(mb, M['face'], stations, segs=22, caps=True)
    # nose, ears, jaw
    box(mb, M['face'], (0, ra + 0.004, 1.645), (0.026, 0.034, 0.046), rot=(-12, 0, 0))
    for sg in (-1, 1):
        box(mb, M['face'], (sg * (rb + 0.004), -0.01, 1.655), (0.014, 0.034, 0.052))
    box(mb, M['face'], (0, ra * 0.80, 1.605), (0.070, 0.050, 0.040))
    ob = mb.build(col)
    # front projection UV (x -> u, z -> v) into atlas cell
    me = ob.data
    cx, cy = idx % 2, 1 - idx // 2
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            u = 0.5 + co.x / (2 * 0.125)          # head width ~0.25 m -> full cell
            v = (co.z - 1.54) / 0.26
            me.uv_layers[0].data[li].uv = ((cx + max(0.0, min(1.0, u))) / 2, (cy + max(0.0, min(1.0, v))) / 2)
    return ob


def build_stahlhelm(M, col):
    """Stahlhelm M1916: domed shell, flared rim, extended neck guard, front visor, two side lugs, chinstrap."""
    mb = L.MeshBuilder('Headgear_Stahlhelm_M16')
    z0 = 1.690
    st = [(V(0, 0.0, z0 - 0.025), 0.150, 0.132), (V(0, 0.0, z0 + 0.010), 0.138, 0.121), (V(0, 0.0, z0 + 0.060), 0.128, 0.112),
          (V(0, 0.0, z0 + 0.100), 0.108, 0.095), (V(0, 0.0, z0 + 0.128), 0.060, 0.052), (V(0, 0.0, z0 + 0.136), 0.020, 0.018)]
    loft(mb, M['steel'], st, segs=18, caps=True)
    # neck guard (extends down at the back) and front visor
    mb.box((0, -0.115, z0 - 0.020), (0.215, 0.060, 0.055), M['steel'], rot=(math.radians(18), 0, 0))
    mb.box((0, 0.140, z0 + 0.000), (0.200, 0.055, 0.020), M['steel'], rot=(math.radians(-14), 0, 0))
    for sg in (-1, 1):
        cyl(mb, M['metal'], V(sg * 0.118, 0.0, z0 + 0.040), V(sg * 0.138, 0.0, z0 + 0.040), 0.014, 0.014, 6)      # ventilation lugs
        mb.box((sg * 0.12, 0.02, z0 - 0.07), (0.012, 0.012, 0.09), M['leather'])                                 # chinstrap
    mb.box((0, 0.0, z0 - 0.095), (0.15, 0.012, 0.012), M['leather'])
    for k in range(8):   # rim rivets + stahlhelm ventilation bosses + front plate
        t = 2 * math.pi * k / 8
        cyl(mb, M['metal'], V(0.130 * math.cos(t), 0.115 * math.sin(t), z0 + 0.02), V(0.136 * math.cos(t), 0.121 * math.sin(t), z0 + 0.02), 0.006, 0.006, 6)
    cyl(mb, M['brass'], V(0, 0.108, z0 + 0.075), V(0, 0.118, z0 + 0.075), 0.012, 0.012, 8)
    return mb.build(col)


def build_feldmuetze(M, col):
    mb = L.MeshBuilder('Headgear_Feldmuetze')
    z0 = 1.700
    st = [(V(0, 0.0, z0), 0.112, 0.100), (V(0, 0.0, z0 + 0.040), 0.108, 0.098), (V(0, 0.0, z0 + 0.075), 0.100, 0.092),
          (V(0, 0.010, z0 + 0.080), 0.080, 0.075)]
    loft(mb, M['feldgrau'], st, segs=10, caps=True)
    mb.box((0, 0.105, z0 + 0.004), (0.150, 0.045, 0.012), M['leather'], rot=(math.radians(-8), 0, 0))     # visor
    mb.box((0, 0.098, z0 + 0.035), (0.020, 0.008, 0.020), M['brass'])                                    # cockade
    mb.box((0, 0.094, z0 + 0.052), (0.115, 0.006, 0.015), M['feldgrau'])                                 # band piping
    return mb.build(col)


# ------------------------------------------------------------------ gear (each its own skinned object)
def gear_piece(name, bone, builder_fn, M, col):
    mb = L.MeshBuilder(name)
    builder_fn(mb, M)
    return mb.build(col), bone


def build_gear(M, col):
    out = []

    def belt(mb, M):
        loft(mb, M['leather'], [(V(0, 0, 1.050), 0.158, 0.186), (V(0, 0, 1.100), 0.158, 0.186)], segs=22, caps=False)
        box(mb, M['brass'], (0, 0.162, 1.075), (0.060, 0.012, 0.046))        # buckle
    out.append(gear_piece('Gear_Belt', 'Hips', belt, M, col))

    def pouches(mb, M):
        for sg in (-1, 1):
            for k in range(2):
                x = sg * (0.080 + k * 0.085)
                box(mb, M['leather'], (x, 0.178, 1.080), (0.076, 0.050, 0.100))
                box(mb, M['leather'], (x, 0.205, 1.100), (0.078, 0.008, 0.060))
                box(mb, M['brass'], (x, 0.211, 1.085), (0.014, 0.006, 0.014))
    out.append(gear_piece('Gear_AmmoPouches', 'Hips', pouches, M, col))

    def bread(mb, M):
        box(mb, M['canvas'], (0.195, -0.095, 0.930), (0.060, 0.230, 0.230), rot=(8, 0, 0))
        box(mb, M['leather'], (0.195, -0.092, 0.995), (0.064, 0.236, 0.040))
        box(mb, M['brass'], (0.228, -0.100, 0.985), (0.010, 0.016, 0.020))
    out.append(gear_piece('Gear_BreadBag', 'Hips', bread, M, col))

    def canteen(mb, M):
        cyl(mb, M['felt'], V(-0.18, -0.125, 0.80), V(-0.14, -0.125, 0.99), 0.052, 0.050, 16)
        cyl(mb, M['metal'], V(-0.14, -0.125, 0.99), V(-0.14, -0.125, 1.03), 0.033, 0.033, 8)
        cyl(mb, M['metal'], V(-0.215, -0.125, 0.77), V(-0.18, -0.125, 0.86), 0.055, 0.050, 16)   # aluminium cup
        box(mb, M['leather'], (-0.16, -0.125, 0.94), (0.012, 0.060, 0.040))
    out.append(gear_piece('Gear_Canteen', 'Hips', canteen, M, col))

    def spade(mb, M):
        box(mb, M['leather'], (-0.200, 0.020, 0.845), (0.020, 0.145, 0.230), rot=(0, 0, 6))       # spade case
        box(mb, M['metal'], (-0.200, 0.020, 0.745), (0.018, 0.130, 0.100))
        cyl(mb, M['wood'], V(-0.190, 0.02, 0.90), V(-0.170, 0.02, 1.00), 0.018, 0.016, 6)
    out.append(gear_piece('Gear_EntrenchingTool', 'Hips', spade, M, col))

    def bayonet(mb, M):
        box(mb, M['leather'], (-0.170, 0.115, 0.860), (0.040, 0.026, 0.150), rot=(0, 0, 4))     # frog + scabbard
        box(mb, M['metal'], (-0.172, 0.125, 0.740), (0.032, 0.022, 0.270))
        box(mb, M['wood'], (-0.168, 0.115, 0.965), (0.036, 0.030, 0.070))                      # grip
    out.append(gear_piece('Gear_Bayonet', 'Hips', bayonet, M, col))

    def mask(mb, M):
        cyl(mb, M['metal'], V(0.0, -0.160, 0.78), V(0.0, -0.160, 1.04), 0.062, 0.062, 16)
        cyl(mb, M['metal'], V(0.0, -0.160, 1.04), V(0.0, -0.160, 1.06), 0.055, 0.050, 16)
        box(mb, M['leather'], (0.0, -0.140, 1.00), (0.100, 0.012, 0.028))
    out.append(gear_piece('Gear_GasMaskCanister', 'Hips', mask, M, col))

    def straps(mb, M):
        for sg in (-1, 1):
            for dy, sy in ((0.140, 1), (-0.140, -1)):
                p0 = V(sg * 0.15, dy, 1.455)
                p1 = V(sg * 0.10, dy * 1.1, 1.095)
                a = (p1 - p0)
                n = V(0, 1, 0)
                side = a.cross(n).normalized() * 0.022
                mb.quad(p0 - side, p0 + side, p1 + side, p1 - side, M['leather'], double_sided=True)
    out.append(gear_piece('Gear_YStraps', 'Chest', straps, M, col))

    def pack(mb, M):
        box(mb, M['calf'], (0.0, -0.200, 1.300), (0.300, 0.100, 0.290))                         # Tornister, calf-hair
        box(mb, M['leather'], (0.0, -0.254, 1.300), (0.310, 0.010, 0.300))
        for sx in (-0.09, 0.09):
            box(mb, M['leather'], (sx, -0.258, 1.300), (0.020, 0.012, 0.300))
        # rolled greatcoat / blanket arch over the top and sides
        cyl(mb, M['felt'], V(-0.19, -0.205, 1.46), V(0.19, -0.205, 1.46), 0.052, 0.052, 16)
        for sg in (-1, 1):
            cyl(mb, M['felt'], V(sg * 0.19, -0.205, 1.46), V(sg * 0.20, -0.205, 1.20), 0.050, 0.050, 16)
        # mess tin on top
        box(mb, M['metal'], (0.0, -0.215, 1.545), (0.200, 0.130, 0.085))
        box(mb, M['leather'], (0.0, -0.215, 1.545), (0.205, 0.020, 0.090))
    out.append(gear_piece('Gear_Pack', 'Chest', pack, M, col))
    def grenades(mb, M):
        """Two M1915 Stielhandgranaten tucked behind the belt (handle 0.365 m, can head 0.075 m)."""
        for sg in (-1, 1):
            x = sg * 0.045
            cyl(mb, M['wood'], V(x, 0.150, 0.80), V(x, 0.150, 1.10), 0.015, 0.014, 14)                    # handle
            cyl(mb, M['metal'], V(x, 0.150, 1.10), V(x, 0.150, 1.22), 0.038, 0.038, 18)                   # can head
            cyl(mb, M['metal'], V(x, 0.150, 1.22), V(x, 0.150, 1.235), 0.030, 0.026, 14)                  # top cap
            cyl(mb, M['metal'], V(x, 0.150, 0.80), V(x, 0.150, 0.79), 0.018, 0.018, 16)                   # pull-cap
            box(mb, M['leather'], (x, 0.150, 1.075), (0.040, 0.046, 0.012))                               # belt hook
    out.append(gear_piece('Gear_StickGrenades', 'Hips', grenades, M, col))

    def straps_extra(mb, M):
        for dy in (-0.130, 0.130):                                                                         # bread-bag strap over shoulder
            p0 = V(0.195, -0.095, 0.99)
        a = V(0.195, -0.095, 1.00); b = V(-0.10, 0.0, 1.49)
        d = (b - a); side = d.cross(V(0, 1, 0)).normalized() * 0.016
        mb.quad(a - side, a + side, b + side, b - side, M['leather'], double_sided=True)
        a = V(-0.14, -0.125, 1.03); b = V(0.10, 0.0, 1.49)                                                  # canteen strap
        d = (b - a); side = d.cross(V(0, 1, 0)).normalized() * 0.012
        mb.quad(a - side, a + side, b + side, b - side, M['leather'], double_sided=True)
        for k in range(3):
            cyl(mb, M['metal'], V(0.0, -0.152, 0.84 + 0.07 * k), V(0.0, -0.172, 0.84 + 0.07 * k), 0.008, 0.008, 8)   # canister ribs
        for sg in (-1, 1):
            for k in range(2):
                for j in range(5):                                                                          # rifle clips visible in pouches
                    cyl(mb, M['brass'], V(sg * (0.065 + 0.085 * k) + (j - 2) * 0.010, 0.186, 1.128), V(sg * (0.065 + 0.085 * k) + (j - 2) * 0.010, 0.186, 1.150), 0.0035, 0.0035, 6)
    out.append(gear_piece('Gear_Straps2', 'Chest', straps_extra, M, col))
    return out


# ------------------------------------------------------------------ skinning
def skin_object(ob, arm, weights):
    """weights: {bone: {vertex_index: w}} or a single bone name for rigid 1.0 weights."""
    if isinstance(weights, str):
        weights = {weights: {i: 1.0 for i in range(len(ob.data.vertices))}}
    for bone, vw in weights.items():
        vg = ob.vertex_groups.new(name=bone)
        for i, w in vw.items():
            vg.add([i], w, 'REPLACE')
    mod = ob.modifiers.new('Armature', 'ARMATURE')
    mod.object = arm
    ob.parent = arm


def build_all_geometry(M, col, arm):
    parts = {}
    # body: build each piece, assign its bone via vertex groups, then join
    pieces = build_body(M, col)
    objs = []
    for mb, bone in pieces:
        ob = mb.build(col)
        skin_object(ob, arm, bone)
        objs.append(ob)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.parent = None
        o.modifiers.clear()
    # re-add vertex groups survive join; modifiers re-added after join
    bpy.context.view_layer.objects.active = objs[0]
    for o in objs:
        o.select_set(True)
    bpy.ops.object.join()
    body = bpy.context.view_layer.objects.active
    body.name = 'Body'
    body.data.name = 'Body'
    mod = body.modifiers.new('Armature', 'ARMATURE')
    mod.object = arm
    body.parent = arm
    parts['Body'] = body
    for i in range(3):
        h = build_head(M, col, i)
        skin_object(h, arm, 'Head')
        parts[h.name] = h
    for fn in (build_stahlhelm, build_feldmuetze):
        o = fn(M, col)
        skin_object(o, arm, 'Head')
        parts[o.name] = o
    for o, bone in build_gear(M, col):
        skin_object(o, arm, bone)
        parts[o.name] = o
    # the Gewehr 98 (shared geometry module): shift from its local grip frame to the rest carry position
    GM = {'wood': M['wood'], 'steel': M['metal'], 'leather': M['leather']}
    for name, o in gewehr98.build_all(GM, col).items():
        for v in o.data.vertices:
            v.co += Vector(RIFLE_O)
        skin_object(o, arm, 'Rifle_Bolt' if name == 'Gew98_Bolt' else 'Rifle')
        parts[name] = o
    return parts


# ------------------------------------------------------------------ pose / animation engine
RAD = math.radians


class Poser:
    """FK posing on top of the T-pose rest skeleton with a built-in rifle + two-handed IK.

    spec = {bone: ('d', dir)  -> aim the bone's own axis along a world direction (absolute, shortest arc)
            bone: ('r', (rx,ry,rz) deg) -> extra rotation in world axes applied on top of the parent's pose}
    Bones missing from spec inherit their parent's pose.  Sign convention: +rx swings the head *backwards*
    (lean forward = negative rx), +rz yaws to the left.

    rifle = {'loc': (x,y,z), 'pitch','yaw','roll': deg, 'bolt_raise': deg, 'bolt_pull': m, 'R': 'grip'|'bolt'|'mag'|None,
             'L': 'grip'|None}  - placement is in the Chest bone's REST frame (so it follows every torso movement);
    the hands are solved with analytic 2-bone IK onto the rifle's grip points."""
    POLE = {'Right': V(0.55, -0.25, -0.8), 'Left': V(-0.35, -0.1, -0.9)}

    def __init__(self, arm):
        self.arm = arm
        self.R, self.rd, self.rest_head, self.rest_m = {}, {}, {}, {}
        for b in arm.data.bones:
            self.R[b.name] = b.matrix_local.to_quaternion()
            self.rd[b.name] = (b.tail_local - b.head_local).normalized()
            self.rest_head[b.name] = b.head_local.copy()
            self.rest_m[b.name] = b.matrix_local.copy()
        for pb in arm.pose.bones:
            pb.rotation_mode = 'QUATERNION'
        self.lu = (self.rest_head['RightLowerArm'] - self.rest_head['RightUpperArm']).length
        self.ll = (self.rest_head['RightHand'] - self.rest_head['RightLowerArm']).length

    # -- helpers
    def _two_bone(self, S, T, pole):
        d = T - S
        dist = max(1e-4, d.length)
        L_ = min(dist, self.lu + self.ll - 1e-3)
        dn = d.normalized()
        a = (self.lu ** 2 + L_ ** 2 - self.ll ** 2) / (2 * self.lu * L_)
        a = max(-1.0, min(1.0, a))
        perp = V(pole) - dn * V(pole).dot(dn)
        perp = perp.normalized() if perp.length > 1e-5 else V(0, 0, -1)
        E = S + dn * (self.lu * a) + perp * (self.lu * math.sqrt(max(0.0, 1 - a * a)))
        Tc = S + dn * L_
        return E, Tc

    def apply(self, spec, frame, hips_loc=(0, 0, 0), rifle=None, ground=False):
        """ground=True: lift the hips so no foot/toe bone sinks below its standing height (keeps feet on the floor)."""
        if ground:
            pos = self._apply(spec, frame, hips_loc, rifle, dry=True)
            sink = min(pos[n].z - self.rest_head[n].z for n in ('LeftFoot', 'RightFoot', 'LeftToes', 'RightToes') if n in pos)
            hips_loc = (hips_loc[0], hips_loc[1], hips_loc[2] + max(0.0, -sink))
        self._apply(spec, frame, hips_loc, rifle)

    def _apply(self, spec, frame, hips_loc=(0, 0, 0), rifle=None, dry=False):
        A, pos = {}, {}
        rw = None   # (Tw, Rw) rifle world transform
        for name in ORDER:
            parent = PARENT[name]
            Ap = A.get(parent, Quaternion()) if parent else Quaternion()
            if parent:
                pos[name] = pos[parent] + Ap @ (self.rest_head[name] - self.rest_head[parent])
            else:
                pos[name] = self.rest_head[name] + V(hips_loc)
            if name == 'Chest' and rifle is not None and name in A:
                pass
            # rifle world transform once the chest is known
            if name in ('RightShoulder', 'LeftShoulder') and rifle is not None and rw is None:
                Ac = A['Chest']
                Mr = Euler((RAD(rifle.get('pitch', 0)), RAD(rifle.get('roll', 0)), RAD(rifle.get('yaw', 0))), 'XYZ').to_quaternion()
                Tc = V(rifle['loc'])
                Tw = pos['Chest'] + Ac @ (Tc - self.rest_head['Chest'])
                rw = (Tw, Ac @ Mr)
            ik_target = None
            if rifle is not None and name in ('RightUpperArm', 'LeftUpperArm'):
                side = 'Right' if name.startswith('Right') else 'Left'
                kind = rifle.get('R' if side == 'Right' else 'L')
                if kind:
                    Tw, Rw = rw
                    if kind == 'grip':
                        lp = gewehr98.GRIP_R if side == 'Right' else gewehr98.GRIP_L
                    elif kind == 'bolt':
                        ang = RAD(-rifle.get('bolt_raise', 0.0))
                        dx, dz = 0.074, -0.042
                        lp = V(dx * math.cos(ang) + dz * math.sin(ang) + 0.0, -0.082 - rifle.get('bolt_pull', 0.0),
                               0.022 - dx * math.sin(ang) + dz * math.cos(ang) * 1.0)
                    elif kind == 'mag':
                        lp = V(0.0, 0.02, 0.07)
                    ik_target = Tw + Rw @ lp
            if ik_target is not None:
                S = pos[name]
                E, Tc = self._two_bone(S, ik_target, self.POLE[side])
                Ab = self.rd[name].rotation_difference((E - S).normalized())
                A[name] = Ab
                lower = name.replace('Upper', 'Lower')
                A[lower] = self.rd[lower].rotation_difference((Tc - E).normalized())
                A[lower.replace('LowerArm', 'Hand')] = A[lower]
                pos[lower] = E
                pos[lower.replace('LowerArm', 'Hand')] = Tc
                continue
            if name in A:          # already solved by IK (LowerArm / Hand)
                continue
            if name in spec:
                kind, val = spec[name]
                if kind == 'd':
                    Ab = self.rd[name].rotation_difference(V(val).normalized())
                else:
                    Ab = Euler(tuple(RAD(a) for a in val), 'XYZ').to_quaternion() @ Ap
            else:
                Ab = Ap
            A[name] = Ab
        if dry:
            return pos
        # --- write keys (body bones)
        for name in ORDER:
            if name in ('Rifle', 'Rifle_Bolt'):
                continue
            parent = PARENT[name]
            Ap = A.get(parent, Quaternion()) if parent else Quaternion()
            Lq = Ap.inverted() @ A[name]
            Rq = self.R[name]
            basis = Rq.inverted() @ Lq @ Rq
            pb = self.arm.pose.bones[name]
            pb.rotation_quaternion = basis
            pb.keyframe_insert('rotation_quaternion', frame=frame)
        pb = self.arm.pose.bones['Hips']
        pb.location = self.R['Hips'].inverted() @ V(hips_loc)
        pb.keyframe_insert('location', frame=frame)
        # --- rifle + bolt
        pr = self.arm.pose.bones['Rifle']
        pbolt = self.arm.pose.bones['Rifle_Bolt']
        if rifle is not None:
            Tw, Rw = rw
            chest_final = Matrix.Translation(pos['Chest']) @ (A['Chest'] @ self.R['Chest']).to_matrix().to_4x4()
            ref = chest_final @ self.rest_m['Chest'].inverted() @ self.rest_m['Rifle']
            desired = Matrix.Translation(Tw) @ Rw.to_matrix().to_4x4()
            basis = ref.inverted() @ desired
            pr.location = basis.to_translation()
            pr.rotation_quaternion = basis.to_quaternion()
            pbolt.location = (0, -rifle.get('bolt_pull', 0.0), 0)
            pbolt.rotation_quaternion = Euler((0, RAD(-rifle.get('bolt_raise', 0.0)), 0), 'XYZ').to_quaternion()
        else:
            pr.location = (0, 0, 0)
            pr.rotation_quaternion = (1, 0, 0, 0)
            pbolt.location = (0, 0, 0)
            pbolt.rotation_quaternion = (1, 0, 0, 0)
        for pbn in (pr, pbolt):
            pbn.keyframe_insert('location', frame=frame)
            pbn.keyframe_insert('rotation_quaternion', frame=frame)


def D(x, y, z):
    return V(x, y, z).normalized()


def mirror_dir(v):
    return V(-v.x, v.y, v.z)


def arms(r_upper, r_lower, l_upper=None, l_lower=None):
    l_upper = l_upper if l_upper is not None else mirror_dir(V(r_upper))
    l_lower = l_lower if l_lower is not None else mirror_dir(V(r_lower))
    return {'RightUpperArm': ('d', r_upper), 'RightLowerArm': ('d', r_lower),
            'LeftUpperArm': ('d', l_upper), 'LeftLowerArm': ('d', l_lower)}


def legs(r_up, r_low, l_up, l_low):
    return {'RightUpperLeg': ('d', r_up), 'RightLowerLeg': ('d', r_low),
            'LeftUpperLeg': ('d', l_up), 'LeftLowerLeg': ('d', l_low)}


def leg_dir(swing_deg, knee_deg=0.0, splay=0.0):
    """Upper leg swung forward by swing_deg; lower leg additionally bent backward by knee_deg. Returns (up, low)."""
    s = RAD(swing_deg)
    up = D(splay, math.sin(s), -math.cos(s))
    k = RAD(swing_deg - knee_deg)
    low = D(splay, math.sin(k), -math.cos(k))
    return up, low


def lean(deg):
    """Forward lean in degrees -> X rotation (negative = head forward)."""
    return -deg


NEUTRAL_ARMS = arms(D(0.12, 0.0, -1), D(0.06, 0.40, -1))


def rifle_butt(B, yaw=0.0, pitch=0.0, **kw):
    """Rifle placed so its butt plate sits at point B (chest rest frame), pointing along yaw/pitch."""
    d = Euler((RAD(pitch), 0, RAD(yaw)), 'XYZ').to_matrix() @ V(0, 1, 0)
    up = Euler((RAD(pitch), 0, RAD(yaw)), 'XYZ').to_matrix() @ V(0, 0, 1)
    loc = V(B) + d * 0.375 + up * 0.020
    out = {'loc': loc, 'yaw': yaw, 'pitch': pitch}
    out.update(kw)
    return out


SLUNG = {'loc': V(0.20, -0.29, 1.20), 'pitch': 80, 'yaw': -5, 'roll': 0, 'R': None, 'L': None}
AIM_YAW = 36   # chest yaw to the right in aiming stance, the rifle compensates in chest frame


def new_action(arm, name, end):
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm.animation_data_create()
    arm.animation_data.action = act
    act.use_frame_range = True
    act.frame_start, act.frame_end = 0, end
    return act


def merge(*dicts):
    out = {}
    for d in dicts:
        out.update(d)
    return out


def make_animations(arm):
    P = Poser(arm)
    sin, cos = math.sin, math.cos
    SLUNG_ = dict(SLUNG)

    def idle_spec(breath=0.0, sway=0.0):
        up, low = leg_dir(0)
        return merge(NEUTRAL_ARMS, legs(up, low, up, low),
                     {'Spine': ('r', (breath * 1.0, 0, sway)), 'Chest': ('r', (breath * 1.5, 0, 0)), 'Head': ('r', (-breath * 1.0, 0, -sway * 0.5))})

    # Idle (breathing, 60 frame loop)
    new_action(arm, 'Idle', 60)
    for f in range(0, 61, 10):
        t = 2 * math.pi * f / 60
        P.apply(idle_spec(sin(t), 1.2 * sin(t * 0.5 + 1)), f, rifle=SLUNG_)

    def locomotion(name, n, stride, knee, bob, lean_deg, arm_swing, step=2):
        new_action(arm, name, n)
        for f in range(0, n + 1, step):
            t = 2 * math.pi * f / n
            swR, swL = stride * sin(t), -stride * sin(t)
            kR = knee * max(0.0, cos(t))
            kL = knee * max(0.0, -cos(t))
            upR, lowR = leg_dir(swR, kR + 4)
            upL, lowL = leg_dir(swL, kL + 4)
            a = arm_swing * sin(t)
            ar = D(0.10, math.sin(RAD(-a)) * 0.9, -1)
            al = D(-0.10, math.sin(RAD(a)) * 0.9, -1)
            ar2 = D(0.06, 0.45 + 0.30 * max(0, -sin(t)), -0.85)
            al2 = D(-0.06, 0.45 + 0.30 * max(0, sin(t)), -0.85)
            spec = merge(legs(upR, lowR, upL, lowL),
                         {'RightUpperArm': ('d', ar), 'RightLowerArm': ('d', ar2), 'LeftUpperArm': ('d', al), 'LeftLowerArm': ('d', al2),
                          'Spine': ('r', (lean(lean_deg), 0, 3.0 * sin(t))), 'Chest': ('r', (lean(lean_deg * 0.5), 0, -3.0 * sin(t))),
                          'Head': ('r', (lean_deg * 0.9, 0, 0))})
            P.apply(spec, f, hips_loc=(0, 0, -bob * abs(cos(t)) + bob * 0.5), ground=True, rifle=SLUNG_)
    locomotion('Walk', 30, 24, 40, 0.035, 3, 26)
    locomotion('Run', 20, 42, 80, 0.06, 12, 48)

    # Crouch idle
    new_action(arm, 'Crouch_Idle', 60)
    for f in range(0, 61, 15):
        t = 2 * math.pi * f / 60
        up, low = leg_dir(75, 125)
        upL, lowL = leg_dir(60, 110)
        spec = merge(legs(up, low, upL, lowL), arms(D(0.15, 0.35, -1), D(-0.2, 0.9, -0.2), D(-0.05, 0.45, -1), D(0.5, 0.85, -0.1)),
                     {'Spine': ('r', (lean(22 + sin(t)), 0, 0)), 'Chest': ('r', (lean(14), 0, 0)), 'Head': ('r', (28, 0, 0))})
        P.apply(spec, f, hips_loc=(0, -0.10, -0.46), ground=True, rifle=SLUNG_)

    # Crawl (prone, elbows alternating)
    new_action(arm, 'Crawl', 40)
    for f in range(0, 41, 5):
        t = 2 * math.pi * f / 40
        spec = {'RightUpperArm': ('d', D(0.55, 0.45 + 0.45 * sin(t), -0.7)), 'RightLowerArm': ('d', D(0.15, 0.8, -0.5)),
                'LeftUpperArm': ('d', D(-0.55, 0.45 - 0.45 * sin(t), -0.7)), 'LeftLowerArm': ('d', D(-0.15, 0.8, -0.5)),
                'RightUpperLeg': ('d', D(0.12, -0.8 - 0.3 * sin(t), -0.25)), 'RightLowerLeg': ('d', D(0.15, -0.95 - 0.1 * sin(t), 0.2)),
                'LeftUpperLeg': ('d', D(-0.12, -0.8 + 0.3 * sin(t), -0.25)), 'LeftLowerLeg': ('d', D(-0.15, -0.95 + 0.1 * sin(t), 0.2)),
                'Hips': ('r', (-84, 0, 4 * sin(t))), 'Spine': ('r', (12, 0, -3 * sin(t))), 'Head': ('r', (34, 0, 0))}
        P.apply(spec, f, hips_loc=(0, 0.0, -0.63), rifle=SLUNG_)

    # Rifle: aim / fire / reload / bayonet
    stance = legs(*leg_dir(14, 0), *leg_dir(-10, 8))
    torso_aim = {'Spine': ('r', (lean(3), 0, -AIM_YAW * 0.55)), 'Chest': ('r', (0, 0, -AIM_YAW * 0.45)), 'Head': ('r', (0, 0, 20))}
    B_AIM = V(0.15, 0.04, 1.47)
    aim_rifle = rifle_butt(B_AIM, yaw=AIM_YAW, pitch=2, R='grip', L='grip')
    new_action(arm, 'Rifle_Aim_Idle', 60)
    for f in range(0, 61, 15):
        t = 2 * math.pi * f / 60
        r = dict(aim_rifle)
        r['loc'] = aim_rifle['loc'] + V(0, 0, 0.004 * sin(t))
        P.apply(merge(stance, torso_aim), f, rifle=r)
    new_action(arm, 'Rifle_Fire', 20)
    for f, kick in ((0, 0), (2, 1.0), (4, 0.5), (8, 0.15), (20, 0)):
        r = rifle_butt(B_AIM + V(-0.01, -0.045 * kick, 0.004 * kick), yaw=AIM_YAW, pitch=2 + 5 * kick, R='grip', L='grip')
        spec = merge(stance, {'Spine': ('r', (lean(3) + 3 * kick, 0, -AIM_YAW * 0.55)), 'Chest': ('r', (3 * kick, 0, -AIM_YAW * 0.45)),
                              'Head': ('r', (2 * kick, 0, 20))})
        P.apply(spec, f, hips_loc=(0, -0.025 * kick, 0), ground=True, rifle=r)
    new_action(arm, 'Rifle_Reload_Bolt', 72)
    port = rifle_butt(V(0.10, 0.12, 1.20), yaw=28, pitch=38)
    seq = [  # frame, rifle placement, bolt raise, bolt pull, R target, head pitch
        (0, aim_rifle, 0, 0.0, 'grip', 0),
        (8, port, 0, 0.0, 'grip', -12),
        (14, port, 0, 0.0, 'bolt', -18),
        (20, port, 90, 0.0, 'bolt', -18),                 # lift the bolt handle
        (28, port, 90, 0.095, 'bolt', -18),               # pull it back
        (36, port, 90, 0.095, 'mag', -20),                # right hand loads the stripper clip
        (44, port, 90, 0.095, 'bolt', -18),
        (50, port, 90, 0.0, 'bolt', -18),                 # push forward
        (56, port, 0, 0.0, 'bolt', -16),                  # turn down
        (64, port, 0, 0.0, 'grip', -8),
        (72, aim_rifle, 0, 0.0, 'grip', 0)]
    for f, rif, raise_, pull, rt, hp in seq:
        r = dict(rif)
        r.update({'R': rt, 'L': 'grip', 'bolt_raise': raise_, 'bolt_pull': pull})
        spec = merge(stance, {'Spine': ('r', (lean(6), 0, -AIM_YAW * 0.45)), 'Chest': ('r', (0, 0, -AIM_YAW * 0.35)), 'Head': ('r', (hp, 0, 14))})
        P.apply(spec, f, rifle=r)
    # Bayonet thrust (long guard -> lunge -> recover)
    new_action(arm, 'Bayonet_Thrust', 36)
    guard = rifle_butt(V(0.18, -0.02, 1.18), yaw=22, pitch=22, R='grip', L='grip')
    thrust = rifle_butt(V(0.22, 0.30, 1.30), yaw=22, pitch=10, R='grip', L='grip')
    st1 = legs(*leg_dir(30, 22), *leg_dir(-24, 10))
    for f, rif, lunge in ((0, guard, 0.0), (8, rifle_butt(V(0.18, -0.10, 1.18), yaw=22, pitch=24, R='grip', L='grip'), 0.0), (14, thrust, 1.0),
                           (20, thrust, 1.0), (30, guard, 0.0), (36, guard, 0.0)):
        spec = merge(st1, {'Spine': ('r', (lean(6 + 8 * lunge), 0, -14 - 4 * lunge)), 'Chest': ('r', (0, 0, -10)), 'Head': ('r', (6, 0, 12))})
        P.apply(spec, f, hips_loc=(0, 0.20 * lunge, -0.09 * lunge), ground=True, rifle=rif)
    # Throw grenade (overarm, right hand), rifle slung
    new_action(arm, 'Throw_Grenade', 40)
    seq = [(0, D(0.2, 0.1, -1), D(0.1, 0.5, -0.9), 0, 0), (10, D(0.95, -0.35, 0.3), D(0.5, -0.95, 0.9), -14, 24),
           (16, D(0.9, -0.55, 0.45), D(0.3, -0.95, 0.85), -18, 32), (22, D(0.4, 0.9, 0.6), D(0.0, 1.0, 0.9), 12, -34),
           (30, D(0.3, 0.7, -0.5), D(0.1, 0.8, -0.4), 4, -10), (40, D(0.12, 0.0, -1), D(0.06, 0.4, -1), 0, 0)]
    for f, ru, rl, spx, yaw in seq:
        spec = merge(legs(*leg_dir(14 if f > 8 else 0, 0), *leg_dir(-12 if f > 8 else 0, 6)),
                     {'RightUpperArm': ('d', ru), 'RightLowerArm': ('d', rl),
                      'LeftUpperArm': ('d', D(-0.5, 0.45, -0.2) if f in (10, 16) else D(-0.12, 0, -1)),
                      'LeftLowerArm': ('d', D(-0.3, 0.8, 0.0) if f in (10, 16) else D(-0.06, 0.4, -1)),
                      'Spine': ('r', (spx * 0.5, 0, yaw * 0.6)), 'Chest': ('r', (spx * 0.5, 0, yaw * 0.4)), 'Head': ('r', (4, 0, 0))})
        P.apply(spec, f, rifle=SLUNG_)
    # Hit reaction (staggered back from a chest hit)
    new_action(arm, 'Hit_Reaction', 24)
    for f, k in ((0, 0), (3, 1.0), (8, 0.55), (14, 0.2), (24, 0)):
        spec = merge(idle_spec(), {'Spine': ('r', (14 * k, 0, 8 * k)), 'Chest': ('r', (10 * k, 0, 6 * k)), 'Head': ('r', (14 * k, 0, -10 * k)),
                                   'RightUpperArm': ('d', D(0.7 * k + 0.12, 0.3 * k, -1 + 0.4 * k)), 'LeftUpperArm': ('d', D(-0.7 * k - 0.12, 0.3 * k, -1 + 0.4 * k))})
        P.apply(spec, f, hips_loc=(0, -0.05 * k, -0.04 * k), ground=True, rifle=SLUNG_)
    # Deaths (hips pitch by +-88 deg, limbs go limp)
    def blend(a_, b_, k):
        return (V(a_) * (1 - k) + V(b_) * k).normalized()
    # Deaths: hips pitch to prone/supine; limbs blend from standing directions to splayed ground directions
    for clip, sgn in (('Death_Forward', -1), ('Death_Backward', 1)):
        new_action(arm, clip, 60)
        for f, k in ((0, 0.0), (10, 0.35), (22, 0.8), (36, 1.0), (60, 1.0)):
            up0, low0 = leg_dir(35 * (1 - k), 40 * (1 - k))
            fy = -sgn            # prone: legs trail backwards (-Y); supine: legs extend forwards (+Y)
            yy = 0.9 * fy * -1 if sgn > 0 else -0.9
            upR = blend(up0, D(0.18, yy, -0.12), k); lowR = blend(low0, D(0.22, yy, 0.05), k)
            upL = blend(up0, D(-0.28, yy, -0.12), k); lowL = blend(low0, D(-0.15, yy * 0.9, 0.05), k)
            ay = 0.35 if sgn < 0 else -0.35
            armR = blend(D(0.3, 0, -1), D(0.8, ay, -0.2), k); lowArmR = blend(D(0.1, 0.4, -1), D(0.9, ay * 1.5, -0.1), k)
            armL = blend(D(-0.3, 0, -1), D(-0.7, -ay, -0.2), k); lowArmL = blend(D(-0.1, 0.4, -1), D(-0.5, -ay * 1.5, -0.2), k)
            spec = merge(legs(upR, lowR, upL, lowL), arms(armR, lowArmR, armL, lowArmL),
                         {'Hips': ('r', (sgn * 88 * k, 0, 0)), 'Spine': ('r', (6 * k * -sgn, 0, 8 * k)), 'Head': ('r', (28 * k * -sgn, 0, 18 * k))})
            P.apply(spec, f, hips_loc=(0, 0.20 * k * -sgn, -0.67 * k * k), rifle=SLUNG_)
    # Climb out of the trench ("over the top")
    new_action(arm, 'Climb_Out_Of_Trench', 60)
    for f, h, kneeR, kneeL, armr, arml in (
            (0, 0.0, 10, 10, D(0.2, 0.3, -1), D(-0.2, 0.3, -1)),
            (10, 0.0, 70, 10, D(0.3, 0.7, 0.4), D(-0.3, 0.7, 0.4)),
            (22, 0.45, 100, 30, D(0.2, 0.9, 0.5), D(-0.2, 0.9, 0.5)),
            (36, 0.85, 120, 70, D(0.25, 0.9, -0.2), D(-0.25, 0.9, -0.2)),
            (48, 1.05, 60, 120, D(0.3, 0.6, -0.8), D(-0.3, 0.6, -0.8)),
            (60, 1.20, 10, 10, D(0.15, 0.1, -1), D(-0.15, 0.1, -1))):
        upR, lowR = leg_dir(kneeR * 0.8, kneeR * 0.5)
        upL, lowL = leg_dir(kneeL * 0.8, kneeL * 0.5)
        spec = merge(legs(upR, lowR, upL, lowL), arms(armr, D(0.1, 0.7, -0.4), arml, D(-0.1, 0.7, -0.4)),
                     {'Spine': ('r', (lean(28) if 5 < f < 50 else lean(4), 0, 0)), 'Head': ('r', (22 if 5 < f < 50 else 0, 0, 0))})
        P.apply(spec, f, hips_loc=(0, 0.10 + 0.45 * (f / 60), h), rifle=SLUNG_)


# ------------------------------------------------------------------ sockets / attachments
def add_sockets(arm, col):
    pts = {
        'ATT_Rifle_Hand_R': (0.80, 0.00, 1.46, 'RightHand'),
        'ATT_Rifle_Hand_L': (-0.80, 0.00, 1.46, 'LeftHand'),
        'ATT_Grenade_Hand_R': (0.80, 0.02, 1.46, 'RightHand'),
        'ATT_Rifle_Sling': (0.17, -0.10, 1.38, 'Chest'),
        'ATT_Muzzle_Flash_Offset': (0.0, 0.0, 0.0, 'Hips'),
        'ATT_Eye_Camera': (0.0, 0.10, 1.66, 'Head'),
        'ATT_Head_Top': (0.0, 0.0, 1.80, 'Head'),
        'ATT_Foot_Dust_L': (-0.09, 0.0, 0.0, 'LeftFoot'),
        'ATT_Foot_Dust_R': (0.09, 0.0, 0.0, 'RightFoot'),
        'ATT_Chest_Hit': (0.0, 0.14, 1.36, 'Chest'),
        'ATT_Back_Hit': (0.0, -0.14, 1.36, 'Chest'),
    }
    out = []
    for nm, (x, y, z, bone) in pts.items():
        e = L.empty(nm, (x, y, z), size=0.06, col=col)
        e.parent = arm
        e.parent_type = 'BONE'
        e.parent_bone = bone
        pb = arm.pose.bones[bone]
        e.matrix_parent_inverse = (arm.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.length, 0))).inverted()
        out.append(e)
    return out


def reset_pose(arm):
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)


# ------------------------------------------------------------------ main
def main(preview=False):
    L.reset_scene()
    os.makedirs(OUT, exist_ok=True)
    col = L.collection('German_Rifleman')
    M = make_materials()
    arm = make_rig()
    parts = build_all_geometry(M, col, arm)
    att = add_sockets(arm, col)
    meshes = list(parts.values())
    # ambient occlusion over the visible default outfit (body + head 1 + helmet + gear); variants reuse the same bake
    default_vis = [o for n, o in parts.items() if n not in ('Head_02', 'Head_03', 'Headgear_Feldmuetze')]
    bpy.context.view_layer.update()
    L.bake_vertex_ao(default_vis, samples=16, max_dist=0.25, strength=0.8)
    for n in ('Head_02', 'Head_03', 'Headgear_Feldmuetze'):   # variants get a simple uniform AO so they match
        o = parts[n]
        ca = o.data.color_attributes.new('AO', 'BYTE_COLOR', 'CORNER')
        for d in ca.data:
            d.color = (0.82, 0.82, 0.82, 1.0)
    make_animations(arm)
    reset_pose(arm)
    tris = L.triangle_count(meshes)
    print(f'MESHES: {len(meshes)}  TRIANGLES (all variants): {tris}  ATTACH: {len(att)}')
    default_tris = L.triangle_count(default_vis)
    print(f'DEFAULT OUTFIT TRIANGLES: {default_tris}')
    if '--floor' in sys.argv:
        dg = bpy.context.evaluated_depsgraph_get()
        arm.animation_data_create()
        for clip in ('Crawl', 'Death_Forward', 'Walk'):
            act = bpy.data.actions[clip]
            arm.animation_data.action = act
            try:
                arm.animation_data.action_slot = act.slots[0]
            except Exception:
                pass
            bpy.context.scene.frame_set(10)
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            lo = 1e9
            for o in default_vis:
                e = o.evaluated_get(dg)
                me = e.to_mesh()
                lo = min([lo] + [(e.matrix_world @ v.co).z for v in me.vertices])
                e.to_mesh_clear()
            hb = arm.pose.bones['Head'].head
            if clip == 'Crawl':
                for layer in act.layers:
                    for st in layer.strips:
                        for cb in st.channelbags:
                            for fc in cb.fcurves:
                                if 'Hips"].rotation_quaternion' in fc.data_path:
                                    print('SCENEKEY', fc.array_index, [round(fc.evaluate(f), 3) for f in (0, 10, 20)])
            print('FLOOR', clip, round(lo, 3), 'head', tuple(round(c, 2) for c in hb))
        arm.animation_data.action = None
        reset_pose(arm)
    L.export_fbx(os.path.join(OUT, 'German_Rifleman.fbx'), [arm] + meshes + att, with_anim=True)
    bpy.context.view_layer.update()
    mn = Vector((1e9,) * 3)
    mx = Vector((-1e9,) * 3)
    for o in default_vis:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))
    print('BOUNDS size', tuple(round(v, 3) for v in (mx - mn)), 'min', tuple(round(v, 3) for v in mn), 'max', tuple(round(v, 3) for v in mx))
    if preview:
        os.makedirs(PREV, exist_ok=True)
        for n in ('Head_02', 'Head_03', 'Headgear_Feldmuetze'):
            parts[n].hide_render = True
        views = (('front', (0.0, 1.0, 0.1)), ('side', (1.0, 0.0, 0.1)), ('back', (0.0, -1.0, 0.15)), ('q34', (0.7, 0.8, 0.25)))
        arm.animation_data_create(); arm.animation_data.action = None; reset_pose(arm); bpy.context.view_layer.update()
        L.render_preview(os.path.join(PREV, 'rifleman_tpose.png'), default_vis, size=(700, 900), views=views, dist_mult=2.6)
        # pose snapshots: set the action frame, render 3/4 view
        arm.animation_data_create()
        for clip, frame in (('Walk', 8), ('Run', 5), ('Rifle_Aim_Idle', 0), ('Bayonet_Thrust', 14), ('Throw_Grenade', 16),
                            ('Death_Forward', 36), ('Crawl', 10), ('Climb_Out_Of_Trench', 36), ('Crouch_Idle', 0), ('Rifle_Reload_Bolt', 22)):
            arm.animation_data.action = bpy.data.actions[clip]
            try:
                arm.animation_data.action_slot = bpy.data.actions[clip].slots[0]
            except Exception:
                pass
            bpy.context.scene.frame_set(frame)
            bpy.context.view_layer.update()
            L.render_preview(os.path.join(PREV, f'pose_{clip}.png'), default_vis, size=(560, 640),
                             views=(('q34', (0.8, 0.9, 0.25)),), target=Vector((0, 0, 0.9)), dist_mult=2.9)
        # modular variants contact render
        for n in ('Head_02', 'Head_03', 'Headgear_Feldmuetze'):
            parts[n].hide_render = False
        arm.animation_data.action = None
        reset_pose(arm)
        bpy.context.scene.frame_set(1)


if __name__ == '__main__':
    main(preview='--preview' in sys.argv)
