"""WWI airfield kit. Run: /opt/venvs/wwi/bin/python -I build_airfield.py [--preview]"""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
import wwi_lib as L  # noqa: E402

OUT = os.path.join(HERE, 'export')
TEXD = os.path.join(OUT, 'textures')
RAD = math.radians


def mats():
    def m(key, rgb, **kw):
        rough = kw.pop('rough', 0.9)
        met = kw.pop('metal', 0.0)
        return L.make_material('M_' + key, L.make_texture('t_' + key, rgb, TEXD, **kw), roughness=rough, metallic=met)
    return {
        'canvas': m('hcanvas', (150, 140, 112), pattern='canvas', grime=0.85, mud=0.5, streak=0.8, seed=81),
        'timber': m('htimber', (112, 90, 64), pattern='wood', grime=0.8, mud=0.4, seed=82),
        'iron': m('hiron', (88, 84, 78), pattern='metal', grime=0.8, mud=0.3, seed=83, metal=0.5, rough=0.6),
        'drum': m('drum', (96, 100, 84), pattern='metal', grime=0.9, mud=0.5, seed=84, metal=0.4, rough=0.7),
        'tin': m('tin', (130, 120, 92), pattern='metal', grime=0.9, mud=0.4, seed=85, metal=0.4, rough=0.7),
        'orange': m('sockO', (186, 112, 64), pattern='canvas', grime=0.6, seed=86),
        'white': m('sockW', (200, 196, 180), pattern='canvas', grime=0.6, seed=87),
        'rope': m('rope', (120, 100, 70), pattern='canvas', grime=0.8, seed=88),
        'alu': m('alu', (140, 142, 138), pattern='metal', grime=0.7, seed=89, metal=0.6, rough=0.5),
    }


def beam(mb, mat, p0, p1, w=0.12, h=0.20):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    c = (p0 + p1) / 2
    # orient box along d: build with rotation about X (pitch in YZ) and Z (yaw)
    yaw = math.atan2(d.y, d.x) if abs(d.x) + abs(d.y) > 1e-6 else 0.0
    # for beams lying in the XZ plane (arch frames) rotate about Y
    ang = math.atan2(d.z, d.x)
    mb.box(c, (d.length, w, h), mat, rot=(0, -ang, 0))


def finish(name, objs, cols, atts, preview, col, anim=None, dist=2.6, size=(800, 500), views=(('q34', (0.9, -0.8, 0.6)),), target=None, ao=2.0):
    L.bake_vertex_ao(objs, samples=10, max_dist=ao, strength=0.85)
    colliders = [L.collision_box(n, c, s, col=col) for n, c, s in cols]
    ats = [L.empty(n, p, col=col) for n, p in atts]
    meshes = list(objs)
    extra = anim() if anim else []
    L.export_fbx(os.path.join(OUT, name + '.fbx'), extra + meshes + colliders + ats, with_anim=bool(anim))
    print(f'{name}: TRIANGLES {L.triangle_count(meshes)} colliders {len(colliders)} sockets {len(ats)}')
    if preview:
        for c in colliders:
            c.hide_render = True
        os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
        L.render_preview(os.path.join(OUT, 'previews', name + '.png'), meshes, size=size, views=views, dist_mult=dist, target=target)


def skin_rigid(ob, arm, bone):
    vg = ob.vertex_groups.new(name=bone)
    vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
    mod = ob.modifiers.new('Armature', 'ARMATURE')
    mod.object = arm
    ob.parent = arm


def make_arm(name, col, bones):
    """bones: [(name, head, parent)] +Y aligned zero roll."""
    ad = bpy.data.armatures.new(name)
    arm = bpy.data.objects.new(name, ad)
    col.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for n, head, par, ln in bones:
        b = ad.edit_bones.new(n)
        b.head, b.tail, b.roll = Vector(head), Vector(head) + Vector((0, ln, 0)), 0.0
        eb[n] = b
    for n, head, par, ln in bones:
        if par:
            eb[n].parent = eb[par]
    bpy.ops.object.mode_set(mode='OBJECT')
    return arm


# ---------------------------------------------------------------------------------------------- hangar
def hangar(preview):
    L.reset_scene()
    col = L.collection('Bessonneau')
    M = mats()
    HW, HL = 10.0, 12.0            # inside half width / half length of the framed part (20 x 24 m)
    prof = [(-HW, 0.0), (-HW, 4.0), (-7.6, 5.55), (-4.0, 6.95), (0.0, 7.40)]
    prof = prof + [(-x, z) for x, z in reversed(prof[:-1])]              # symmetric arch
    ys = [-HL + i * (2 * HL / 6) for i in range(7)]
    mb = L.MeshBuilder('Bessonneau_Frame')
    for y in ys:
        for a, b in zip(prof[:-1], prof[1:]):
            beam(mb, M['timber'], (a[0], y, a[1]), (b[0], y, b[1]), 0.16, 0.26)
            # doubled arch members (inner) for the real "truss" look
            beam(mb, M['timber'], (a[0] * 0.97, y, a[1] - 0.18), (b[0] * 0.97, y, b[1] - 0.18), 0.10, 0.14)
        mb.box((0, y, 4.0), (2 * HW, 0.12, 0.14), M['timber'])             # tie beam
        mb.box((0, y, 5.7), (0.10, 0.10, 3.4), M['timber'])               # king post
        for sx in (-5.0, 5.0):
            beam(mb, M['timber'], (sx * 0.8, y, 4.0), (0.0, y, 7.2), 0.07, 0.10)
    for sx in (-HW, HW):                                                   # eave wall plates + purlins
        mb.box((sx, 0, 4.0), (0.14, 2 * HL, 0.16), M['timber'])
    for x, z in prof:
        mb.box((x, 0, z + 0.05), (0.10, 2 * HL, 0.10), M['timber'])
    mb.box((0, 0, 7.55), (0.20, 2 * HL + 2.0, 0.18), M['timber'])          # ridge pole
    # eave posts to ground (every frame) with footing blocks
    for y in ys:
        for sx in (-HW, HW):
            mb.box((sx, y, 2.0), (0.18, 0.18, 4.0), M['timber'])
            mb.box((sx, y, 0.06), (0.4, 0.4, 0.12), M['timber'])
    frame = mb.build(col)

    # canvas skin (double-sided strips along profile), plus end gables
    mc = L.MeshBuilder('Bessonneau_Canvas')
    out = [(x * 1.10, z + 0.12) if z > 0.1 else (x * 1.10, 0.0) for x, z in prof]     # canvas stands proud of the frame, skirt at ground
    y0, y1 = -HL - 2.0, HL + 2.0
    for a, b in zip(out[:-1], out[1:]):
        mc.quad(Vector((a[0], y0, a[1])), Vector((a[0], y1, a[1])), Vector((b[0], y1, b[1])), Vector((b[0], y0, b[1])), M['canvas'], double_sided=True)
    # rear gable closed, front gable above the doors closed
    for yy in (y0, ):
        pts = [(x, z) for x, z in out]
        for a, b in zip(out[:-1], out[1:]):
            mc.quad(Vector((a[0], yy, 0)), Vector((a[0], yy, a[1])), Vector((b[0], yy, b[1])), Vector((b[0], yy, 0)), M['canvas'], double_sided=True)
    hi = [(x, z) for x, z in out if z >= 4.0]
    for a, b in zip(hi[:-1], hi[1:]):                                      # front gable above the 4 m door line
        mc.quad(Vector((a[0], y1, 4.0)), Vector((b[0], y1, 4.0)), Vector((b[0], y1, b[1])), Vector((a[0], y1, a[1])), M['canvas'], double_sided=True)
    canvas = mc.build(col)

    # guy ropes + pegs
    mr = L.MeshBuilder('Bessonneau_Ropes')
    for y in ys + [y0, y1]:
        for sg in (-1, 1):
            top = Vector((sg * 11.0 * 1.0, y, 4.1))
            peg = Vector((sg * 15.0, y, 0.0))
            mr.cylinder(top, peg + Vector((0, 0, 0.35)), 0.012, 0.012, M['rope'], segs=4, flat=False)
            mr.cylinder(peg, peg + Vector((0, 0, 0.45)), 0.04, 0.04, M['timber'], segs=5, flat=False)
    ropes = mr.build(col)

    # front doors (animated): hinge at top (z = 4.0), x from outer eave to centre
    arm = make_arm('Bessonneau_Rig', col, [('Root', (0, 0, 0), None, 1.0), ('Door_L', (-11.0, y1, 4.0), 'Root', 0.4), ('Door_R', (0.0, y1, 4.0), 'Root', 0.4)])
    objs = [frame, canvas, ropes]
    for nm, x0, x1 in (('Door_L', -11.0, 0.0), ('Door_R', 0.0, 11.0)):
        md = L.MeshBuilder(f'Bessonneau_{nm}')
        md.quad(Vector((x0, y1 + 0.02, 4.0)), Vector((x1, y1 + 0.02, 4.0)), Vector((x1, y1 + 0.02, 0.0)), Vector((x0, y1 + 0.02, 0.0)), M['canvas'], double_sided=True)
        for k in range(1, 6):
            xx = x0 + (x1 - x0) * k / 6
            md.box((xx, y1 + 0.05, 2.0), (0.06, 0.05, 4.0), M['timber'])
        md.box(((x0 + x1) / 2, y1 + 0.05, 0.1), (abs(x1 - x0), 0.05, 0.10), M['timber'])
        md.box(((x0 + x1) / 2, y1 + 0.05, 3.95), (abs(x1 - x0), 0.06, 0.10), M['timber'])
        o = md.build(col)
        objs.append(o)
    for o in objs:
        nm = o.name
        skin_rigid(o, arm, nm.replace('Bessonneau_', '') if nm in ('Bessonneau_Door_L', 'Bessonneau_Door_R') else 'Root')

    # interior props
    mi = L.MeshBuilder('Hangar_Interior')
    rng = random.Random(5)
    # workbench along the west wall with vice + tool board
    mi.box((-9.2, -6.0, 0.88), (0.80, 4.0, 0.06), M['timber'])
    for yy in (-7.9, -4.1):
        for xx in (-9.5, -8.9):
            mi.box((xx, yy, 0.43), (0.07, 0.07, 0.86), M['timber'])
    mi.box((-9.2, -6.0, 0.30), (0.74, 3.8, 0.04), M['timber'])
    mi.box((-9.55, -6.0, 1.55), (0.04, 3.8, 1.1), M['timber'])               # tool board
    for k in range(10):
        mi.box((-9.50, -7.7 + k * 0.38, 1.55 + rng.uniform(-0.3, 0.3)), (0.03, 0.05 + rng.uniform(0, 0.04), 0.35), M['iron'])
    mi.box((-9.0, -4.6, 0.97), (0.14, 0.18, 0.12), M['iron'])               # vice
    # rotary engine on a wooden stand (nine cylinders around a crankcase), propeller hub
    cx, cy, cz = -5.0, -5.0, 1.0
    for xx in (-0.45, 0.45):
        mi.box((cx + xx, cy, 0.5), (0.10, 0.9, 1.0), M['timber'])
    mi.box((cx, cy, 1.03), (1.0, 0.9, 0.06), M['timber'])
    mi.cylinder((cx, cy - 0.12, cz + 0.52), (cx, cy + 0.12, cz + 0.52), 0.17, 0.17, M['alu'], segs=16, flat=False)
    for k in range(9):
        a = k * 2 * math.pi / 9
        p0 = Vector((cx + 0.15 * math.cos(a), cy, cz + 0.52 + 0.15 * math.sin(a)))
        p1 = Vector((cx + 0.50 * math.cos(a), cy, cz + 0.52 + 0.50 * math.sin(a)))
        mi.cylinder(p0, p1, 0.05, 0.05, M['iron'], segs=10, flat=False)
        for f in range(4):
            q = p0.lerp(p1, 0.35 + f * 0.17)
    mi.cylinder((cx, cy + 0.12, cz + 0.52), (cx, cy + 0.34, cz + 0.52), 0.05, 0.05, M['iron'], segs=8, flat=False)
    # propeller rack: three two-blade propellers leaned on an A-frame
    for k, px in enumerate((3.0, 3.35, 3.7)):
        mi.box((px, 8.0, 1.2), (0.12, 0.06, 2.4), M['timber'], rot=(0, math.radians(2 + k * 2), 0))
        mi.cylinder((px, 7.95, 1.2), (px, 8.10, 1.2), 0.07, 0.07, M['alu'], segs=8, flat=False)
    mi.box((3.35, 8.0, 0.04), (1.2, 0.5, 0.08), M['timber'])
    mi.box((3.35, 8.35, 0.7), (1.2, 0.08, 0.12), M['timber'])
    # trestles + planks, drums, tins, shelf, chocks, stove
    for xx in (2.0, 6.0):
        for yy in (-8.0, -7.0):
            mi.box((xx, yy, 0.4), (0.10, 0.10, 0.8), M['timber'], rot=(math.radians(6 if yy < -7.5 else -6), 0, 0))
    mi.box((4.0, -7.5, 0.82), (4.4, 0.45, 0.06), M['timber'])
    for k in range(6):
        dx, dy = (k % 3) * 0.62, (k // 3) * 0.62
        mi.cylinder((8.0 + dx, 4.0 + dy, 0.0), (8.0 + dx, 4.0 + dy, 0.88), 0.295, 0.295, M['drum'], segs=14, flat=False)
        for rz in (0.15, 0.44, 0.73):
            mi.cylinder((8.0 + dx, 4.0 + dy, rz - 0.02), (8.0 + dx, 4.0 + dy, rz + 0.02), 0.305, 0.305, M['drum'], segs=14, flat=False)
    for sh in range(3):                                                       # shelf unit on the east wall
        mi.box((9.6, -2.0, 0.6 + sh * 0.6), (0.40, 3.0, 0.04), M['timber'])
    for yy in (-3.4, -0.6):
        mi.box((9.6, yy, 0.9), (0.06, 0.06, 1.8), M['timber'])
    for k in range(7):
        mi.box((9.6, -3.0 + k * 0.4, 0.78 + (k % 3) * 0.6), (0.24, 0.30, 0.28), M['tin'])
    interior = mi.build(col)
    skin_rigid(interior, arm, 'Root')
    objs.append(interior)
    cols = [('COL_Hangar_Floor', (0, 0, -0.05), (24, 30, 0.1)), ('COL_Hangar_Wall_W', (-11, 0, 2.0), (0.4, 28, 4.0)),
            ('COL_Hangar_Wall_E', (11, 0, 2.0), (0.4, 28, 4.0)), ('COL_Hangar_Back', (0, -14.0, 2.0), (22, 0.4, 4.0)),
            ('COL_Hangar_Roof', (0, 0, 6.0), (22, 28, 3.4))]
    atts = [('ATT_Door_Front', (0, 14.0, 0)), ('ATT_Park_1', (-5, 0, 0)), ('ATT_Park_2', (5, 0, 0)), ('ATT_Light_1', (0, -6, 6.8)),
            ('ATT_Light_2', (0, 6, 6.8)), ('ATT_Camera_Interior', (0, -12, 3.0))]

    def anim():
        arm.animation_data_create()
        for pb in arm.pose.bones:
            pb.rotation_mode = 'XYZ'

        def clip(name, a_from, a_to):
            act = bpy.data.actions.new(name)
            arm.animation_data.action = act
            act.frame_start, act.frame_end = 0, 45
            for f, k in ((0, 0.0), (45, 1.0)):
                ang = a_from + (a_to - a_from) * k
                for b in ('Door_L', 'Door_R'):
                    pb = arm.pose.bones[b]
                    pb.rotation_euler = (RAD(ang), 0, 0)
                    pb.keyframe_insert('rotation_euler', frame=f)
                arm.pose.bones['Root'].keyframe_insert('rotation_euler', frame=f)
        clip('Doors_Open', 0, 78)
        clip('Doors_Close', 78, 0)
        arm.animation_data.action = None
        for pb in arm.pose.bones:
            pb.rotation_euler = (0, 0, 0)
        return [arm]
    finish('bessonneau_hangar', objs, cols, atts, preview, col, anim=anim, dist=3.6, size=(1000, 600),
           views=(('q34', (0.8, 1.0, 0.45)), ('side', (1.0, 0.0, 0.05)), ('front', (0.0, 1.0, 0.1))), ao=3.0)


# ---------------------------------------------------------------------------------------------- windsock
def windsock(preview):
    L.reset_scene()
    col = L.collection('Windsock')
    M = mats()
    segs = 4
    seg_len = 0.75
    top = Vector((0, 0, 6.0))
    bones = [('Pole', (0, 0, 0), None, 6.0)] + [(f'Sock_{k}', (0, k * seg_len, 6.0), 'Pole' if k == 0 else f'Sock_{k - 1}', seg_len) for k in range(segs)]
    # sock axis along +Y at rest (horizontal, strong wind)
    arm = make_arm('Windsock_Rig', col, [('Pole', (0, 0, 0), None, 0.5)] + [(f'Sock_{k}', (0, k * seg_len, 6.0), 'Pole' if k == 0 else f'Sock_{k - 1}', seg_len) for k in range(segs)])
    mp = L.MeshBuilder('Windsock_Pole')
    mp.cylinder((0, 0, 0), (0, 0, 6.05), 0.05, 0.035, M['timber'], segs=8, flat=False)
    mp.box((0, 0, 0.08), (0.5, 0.5, 0.16), M['timber'])
    for sg in (-1, 1):
        mp.box((sg * 0.4, 0.0, 0.5), (0.06, 0.06, 1.0), M['timber'], rot=(0, math.radians(sg * 25), 0))
    mp.cylinder((0, 0, 6.0), (0, 0.04, 6.0), 0.30, 0.30, M['iron'], segs=14, flat=False)   # mouth ring
    pole = mp.build(col)
    skin_rigid(pole, arm, 'Pole')
    ms = L.MeshBuilder('Windsock_Sock')
    rings_y = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
    radii = [0.30, 0.27, 0.24, 0.21, 0.18, 0.15, 0.12]
    n = 12
    for i in range(len(rings_y) - 1):
        a = [Vector((radii[i] * math.cos(2 * math.pi * k / n), rings_y[i], 6.0 + radii[i] * math.sin(2 * math.pi * k / n))) for k in range(n)]
        b = [Vector((radii[i + 1] * math.cos(2 * math.pi * k / n), rings_y[i + 1], 6.0 + radii[i + 1] * math.sin(2 * math.pi * k / n))) for k in range(n)]
        mat = M['orange'] if i % 2 == 0 else M['white']
        for k in range(n):
            k2 = (k + 1) % n
            mb_q = (a[k], a[k2], b[k2], b[k])
            ms.quad(*mb_q, mat, double_sided=True)
    sock = ms.build(col)
    # weights by y (blend between sock bones)
    for k in range(segs):
        sock.vertex_groups.new(name=f'Sock_{k}')
    for v in sock.data.vertices:
        t = max(0.0, min(segs - 1e-4, v.co.y / seg_len))
        k = int(t)
        f = t - k
        sock.vertex_groups[f'Sock_{k}'].add([v.index], 1.0 - f, 'REPLACE')
        if k + 1 < segs:
            sock.vertex_groups[f'Sock_{k + 1}'].add([v.index], f, 'REPLACE')
        else:
            sock.vertex_groups[f'Sock_{k}'].add([v.index], f, 'ADD')
    mod = sock.modifiers.new('Armature', 'ARMATURE')
    mod.object = arm
    sock.parent = arm

    def anim():
        arm.animation_data_create()
        for pb in arm.pose.bones:
            pb.rotation_mode = 'XYZ'

        def pose(frame, droop, yaw=0.0, wob=0.0):
            for k in range(segs):
                pb = arm.pose.bones[f'Sock_{k}']
                pb.rotation_euler = (RAD(-droop * (1.0 + 0.2 * math.sin(wob + k))), 0, RAD(yaw * (k + 1) / segs))
                pb.keyframe_insert('rotation_euler', frame=frame)
            arm.pose.bones['Pole'].rotation_euler = (0, 0, 0)
            arm.pose.bones['Pole'].keyframe_insert('rotation_euler', frame=frame)

        def new(name, end):
            a = bpy.data.actions.new(name)
            arm.animation_data.action = a
            a.frame_start, a.frame_end = 0, end
        new('Wind_Calm', 30)
        for f in (0, 30):
            pose(f, 24)
        new('Wind_Strong', 30)
        for f in (0, 30):
            pose(f, 0)
        new('Wind_Sway', 60)
        for f in range(0, 61, 6):
            t = 2 * math.pi * f / 60
            pose(f, 9 + 5 * math.sin(t), 14 * math.sin(t * 2), t)
        arm.animation_data.action = None
        for pb in arm.pose.bones:
            pb.rotation_euler = (0, 0, 0)
        return [arm]
    finish('windsock', [pole, sock], [('COL_Pole', (0, 0, 3.0), (0.3, 0.3, 6.0))], [('ATT_Top', (0, 0, 6.0))], preview, col, anim=anim,
           dist=2.2, size=(500, 700), views=(('side', (1.0, 0.0, 0.1)),), target=Vector((0, 1.0, 3.4)), ao=0.6)


# ---------------------------------------------------------------------------------------------- small props
def props(preview):
    L.reset_scene()
    col = L.collection('Drum')
    M = mats()
    mb = L.MeshBuilder('fuel_drum')
    mb.cylinder((0, 0, 0), (0, 0, 0.88), 0.295, 0.295, M['drum'], segs=18, flat=False)
    for z in (0.12, 0.44, 0.76):
        mb.cylinder((0, 0, z - 0.02), (0, 0, z + 0.02), 0.305, 0.305, M['drum'], segs=18, flat=False)
    mb.cylinder((0.12, 0.10, 0.88), (0.12, 0.10, 0.92), 0.03, 0.03, M['iron'], segs=8, flat=False)
    mb.cylinder((-0.10, -0.12, 0.88), (-0.10, -0.12, 0.91), 0.02, 0.02, M['iron'], segs=8, flat=False)
    o = mb.build(col)
    finish('fuel_drum', [o], [('COL_Drum', (0, 0, 0.44), (0.6, 0.6, 0.88))], [('ATT_Pour', (0.12, 0.10, 0.92))], preview, col, dist=2.2, size=(400, 500), ao=0.5)

    L.reset_scene()
    col = L.collection('Can')
    M = mats()
    mb = L.MeshBuilder('petrol_can')
    mb.box((0, 0, 0.18), (0.28, 0.14, 0.36), M['tin'])
    mb.box((0, 0, 0.375), (0.26, 0.12, 0.03), M['tin'])
    mb.cylinder((0.07, 0, 0.39), (0.07, 0, 0.43), 0.025, 0.025, M['iron'], segs=8, flat=False)
    mb.box((-0.05, 0, 0.42), (0.10, 0.03, 0.05), M['iron'])
    for z in (0.10, 0.26):
        mb.box((0, 0.072, z), (0.24, 0.006, 0.01), M['iron'])
    o = mb.build(col)
    finish('petrol_can', [o], [('COL_Can', (0, 0, 0.2), (0.28, 0.14, 0.4))], [('ATT_Carry', (0, 0, 0.43))], preview, col, dist=2.2, size=(400, 500), ao=0.3)

    L.reset_scene()
    col = L.collection('Chock')
    M = mats()
    mb = L.MeshBuilder('wheel_chock')
    mb.polygon_prism([(-0.15, 0.0), (0.15, 0.0), (0.15, 0.04), (0.0, 0.14), (-0.15, 0.16)], -0.10, 0.10, M['timber'], plane='XZ')
    mb.cylinder((0.0, -0.12, 0.10), (0.0, -0.40, 0.10), 0.008, 0.008, M['rope'], segs=4, flat=False)
    o = mb.build(col)
    finish('wheel_chock', [o], [('COL_Chock', (0, 0, 0.08), (0.3, 0.2, 0.16))], [('ATT_Wheel', (0.0, 0.0, 0.05))], preview, col, dist=2.4, size=(400, 400), ao=0.3)


if __name__ == '__main__':
    os.makedirs(TEXD, exist_ok=True)
    pv = '--preview' in sys.argv
    hangar(pv)
    windsock(pv)
    props(pv)
