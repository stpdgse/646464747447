"""Wheeled WWI road vehicles (Ford Model T touring/ambulance-style, Liberty Class B truck). +Y front, +X right, Z up, wheels touch z=0.
Rig: Root > Body > Steering_Wheel; Root > Wheel_FL/FR (Steer_* pivot) / Wheel_RL/RR; Door_L/Door_R (cars) / Tailgate (truck). Rigid vertex-group skinning."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
import wwi_lib as L  # noqa: E402
RAD = math.radians


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


def build(P, out_dir, preview=False):
    L.reset_scene()
    tex = os.path.join(out_dir, 'textures'); os.makedirs(tex, exist_ok=True)
    col = L.collection(P['fbx'])
    def mk(n, rgb, r=0.8, met=0.0, **k):
        return L.make_material('M_' + n, L.make_texture('t_' + n, rgb, tex, **k), roughness=r, metallic=met)
    M = {'paint': mk(P['fbx'] + '_paint', P['paint'], pattern='metal', grime=0.85, mud=0.5, wear=0.6, seed=P['seed']),
         'black': mk('veh_black', (34, 34, 32), pattern='metal', grime=0.8, wear=0.5, seed=P['seed'] + 1),
         'steel': mk('veh_steel', (92, 92, 88), r=0.5, met=0.5, pattern='metal', grime=0.6, wear=0.5, seed=P['seed'] + 2),
         'wood': mk('veh_wood', (116, 86, 54), pattern='wood', grime=0.7, seed=P['seed'] + 3),
         'rubber': mk('veh_tyre', (28, 28, 26), pattern='metal', grime=0.9, mud=0.7, seed=P['seed'] + 4),
         'leather': mk('veh_leather', (70, 52, 36), pattern='canvas', grime=0.7, seed=P['seed'] + 5),
         'brass': mk('veh_brass', (150, 120, 60), r=0.5, met=0.5, pattern='metal', grime=0.5, wear=0.4, seed=P['seed'] + 6),
         'canvas': mk('veh_canvas', P.get('canvas', (112, 106, 80)), pattern='canvas', grime=0.8, seed=P['seed'] + 7)}
    parts = {}
    def part(name, bone, fn):
        mb = L.MeshBuilder(name); fn(mb); parts[name] = (mb.build(col), bone)

    WB, TR, WR, TW = P['wheelbase'], P['track'], P['wheel_r'], P['tyre_w']
    ZA = WR                                  # axle height
    fy, ry = WB / 2, -WB / 2                 # axle Y (origin midway between axles)
    FR = P.get('rear_wheel_r', WR)

    def wheel_mesh(mb, wr, side, spokes, wood=True):
        c = side * TR / 2
        hub_w = TW * 0.9
        mb.cylinder(V(c - hub_w / 2, 0, 0), V(c + hub_w / 2, 0, 0), wr * 0.13, wr * 0.13, M['steel'], 10)
        # tyre as a ring of segments
        n = 20
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            am = (a0 + a1) / 2
            r_t = wr - TW * 0.45
            seg = 2 * r_t * math.sin(math.pi / n) * 1.06
            mb.box((c, r_t * math.sin(am), r_t * math.cos(am)), (TW, seg, TW * 0.9), M['rubber'], rot=(-am, 0, 0))
        r_f = wr - TW * 0.95
        for k in range(14):                                                 # felloe ring
            a = 2 * math.pi * k / 14
            seg = 2 * r_f * math.sin(math.pi / 14) * 1.08
            mb.box((c, r_f * math.sin(a + math.pi / 14), r_f * math.cos(a + math.pi / 14)), (TW * 0.7, seg, 0.03), M['wood'], rot=(-(a + math.pi / 14), 0, 0))
        for k in range(spokes):
            a = 2 * math.pi * (k + 0.5) / spokes
            L0, L1 = wr * 0.12, r_f
            mb.cylinder(V(c, L0 * math.sin(a), L0 * math.cos(a)), V(c, L1 * math.sin(a), L1 * math.cos(a)), 0.020, 0.016, M['wood'], 6)
    # ---- wheels
    for nm, side, y, wr, bone in (('Wheel_FL', -1, fy, WR, 'Wheel_FL'), ('Wheel_FR', 1, fy, WR, 'Wheel_FR'),
                                  ('Wheel_RL', -1, ry, FR, 'Wheel_RL'), ('Wheel_RR', 1, ry, FR, 'Wheel_RR')):
        def f(mb, side=side, y=y, wr=wr):
            wheel_mesh(mb, wr, side, P['spokes'])
            if P.get('dual_rear') and y < 0:
                mb2 = mb  # outboard twin tyre for the truck's solid rear tyres
                c = side * (TR / 2 + TW * 1.02)
                for k in range(20):
                    a0, a1 = 2 * math.pi * k / 20, 2 * math.pi * (k + 1) / 20; am = (a0 + a1) / 2
                    r_t = wr - TW * 0.45
                    mb2.box((c, r_t * math.sin(am), r_t * math.cos(am)), (TW, 2 * r_t * math.sin(math.pi / 20) * 1.06, TW * 0.9), M['rubber'], rot=(-am, 0, 0))
        mb = L.MeshBuilder(nm); f(mb)
        o = mb.build(col); o.location = (0, y, ZA if wr == WR else FR); o.data.transform(__import__('mathutils').Matrix.Identity(4))
        # mesh was built about axle-centre (origin) with z up: shift into place by moving vertices
        for v in o.data.vertices:
            v.co.y += y; v.co.z += (wr)
        o.location = (0, 0, 0)
        parts[nm] = (o, bone)

    # ---- chassis (frame rails, axles, springs, engine bay components, mudguards)
    def chassis(mb):
        fw = P['frame_w']
        for s in (-1, 1):
            mb.box((s * fw / 2, (P['overhang_f'] - P['overhang_r']) / 2, ZA + P['frame_h']), (0.07, WB + P['overhang_f'] + P['overhang_r'], 0.12), M['black'])
        mb.cylinder(V(-TR / 2, fy, ZA), V(TR / 2, fy, ZA), 0.035, 0.035, M['steel'], 8)
        mb.cylinder(V(-TR / 2, ry, FR), V(TR / 2, ry, FR), 0.045, 0.045, M['steel'], 8)
        mb.box((0, ry, FR), (0.24, 0.24, 0.20), M['steel'])                      # diff housing
        for s in (-1, 1):
            for y in (fy, ry):
                mb.box((s * fw / 2, y, ZA + P['frame_h'] - 0.10), (0.05, 0.8 if y < 0 else 0.7, 0.03), M['black'])   # leaf springs
        mb.box((0, ry + 0.30, ZA + 0.12), (0.18, 0.60, 0.16), M['black'])        # gearbox
        mb.cylinder(V(0, ry + 0.30, ZA + 0.10), V(0, ry + 0.02, ZA + 0.06), 0.025, 0.025, M['steel'], 6)  # propshaft
        mb.box((0, P['y_front'] - 0.05, ZA + 0.05), (fw + 0.1, 0.07, 0.07), M['steel'])    # front bumper bar/crossmember
        for s in (-1, 1):                                                        # mudguards
            for y, w in ((fy, 0.60), (ry, 0.60)):
                for k in range(5):
                    a = RAD(-20 + k * 28)
                    mb.box((s * (TR / 2 + 0.03), y + (WR + 0.05) * math.sin(a) * 1.0, ZA + (WR + 0.06) * math.cos(a)), (TW + 0.07, 0.14, 0.012), M['black'], rot=(-a, 0, 0))
    part('Chassis', 'Body', chassis)

    P['body_fn'](P, parts, part, M, col, V, L)   # vehicle-specific body, bonnet, seats, cargo, doors etc.

    # ---- armature
    ad = bpy.data.armatures.new(P['fbx'] + '_Rig'); arm = bpy.data.objects.new(P['fbx'] + '_Rig', ad)
    col.objects.link(arm); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    def bone(n, h, t, p=None):
        b = ad.edit_bones.new(n); b.head = h; b.tail = t
        if p: b.parent = ad.edit_bones[p]
    bone('Root', (0, 0, 0), (0, 0.3, 0))
    bone('Body', (0, 0, ZA), (0, 0.3, ZA), 'Root')
    for n, x, y, wr in (('FL', -1, fy, WR), ('FR', 1, fy, WR), ('RL', -1, ry, FR), ('RR', 1, ry, FR)):
        if n[0] == 'F':
            bone('Steer_' + n, (x * TR / 2, y, wr), (x * TR / 2, y + 0.15, wr), 'Body')
            bone('Wheel_' + n, (x * TR / 2, y, wr), (x * TR / 2, y + 0.15, wr), 'Steer_' + n)
        else:
            bone('Wheel_' + n, (x * TR / 2, y, wr), (x * TR / 2, y + 0.15, wr), 'Body')
    for eb in P['extra_bones']:
        n, h, t = eb[:3]
        bone(n, h, t, eb[3] if len(eb) > 3 else 'Body')
    bpy.ops.object.mode_set(mode='OBJECT')
    # steering bones own the front wheel meshes through the Wheel bone; steering is pivot only
    meshes = []
    for name, (o, bn) in parts.items():
        o.vertex_groups.new(name=bn).add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = arm; o.parent = arm; meshes.append(o)
    att = [L.empty(n, p, parent=arm, col=col) for n, p in P['attachments']]
    colb = L.collision_box('COL_Vehicle', (0, 0, P['height'] / 2), (P['width'] * 0.95, P['length'] * 0.95, P['height']), parent=arm, col=col)
    bpy.context.view_layer.update()
    L.bake_vertex_ao(meshes, samples=10, max_dist=0.5, strength=0.8)

    arm.animation_data_create()
    def new_action(name, end):
        a = bpy.data.actions.new(name); arm.animation_data.action = a; a.frame_start, a.frame_end = 0, end
        for pb in arm.pose.bones:
            pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    def keyb(name, frame, rot=(0, 0, 0), loc=(0, 0, 0)):
        pb = arm.pose.bones[name]
        pb.rotation_quaternion = Euler((RAD(rot[0]), RAD(rot[1]), RAD(rot[2]))).to_quaternion(); pb.location = loc
        pb.keyframe_insert('rotation_quaternion', frame=frame); pb.keyframe_insert('location', frame=frame)
    def all_rest(f):
        for pb in arm.pose.bones: keyb(pb.name, f)
    new_action('Wheels_Roll', 16); all_rest(0)
    for n in ('Wheel_FL', 'Wheel_FR', 'Wheel_RL', 'Wheel_RR'):
        for f in range(0, 17, 4): keyb(n, f, rot=(f * 22.5, 0, 0))
    for nm, sgn in (('Steer_Left', 1), ('Steer_Right', -1)):
        new_action(nm, 20); all_rest(0)
        for f, a in ((0, 0), (10, 25 * sgn), (20, 0)):
            keyb('Steer_FL', f, rot=(0, 0, a)); keyb('Steer_FR', f, rot=(0, 0, a))
            if 'Steering_Wheel' in arm.pose.bones: keyb('Steering_Wheel', f, rot=(0, -a * 8, 0))
    new_action('Suspension_Bounce', 24); all_rest(0)
    for f, z in ((0, 0), (6, -0.03), (12, 0.0), (18, 0.015), (24, 0)): keyb('Body', f, loc=(0, 0, z))
    P['extra_anim'](arm, new_action, keyb, all_rest)
    arm.animation_data.action = None
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    L.export_fbx(os.path.join(out_dir, P['fbx'] + '.fbx'), [arm] + meshes + att + [colb], with_anim=True)
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print('TRIANGLES', L.triangle_count(meshes), 'BOUNDS x/y/z', tuple(round(v, 3) for v in (mx - mn)), 'zmin', round(mn.z, 3))
    if preview:
        colb.hide_render = True
        L.render_preview(os.path.join(out_dir, 'previews', P['fbx'].lower() + '.png'), meshes, size=(900, 520),
                         views=(('front3q', (-1, 1, 0.4)), ('rear3q', (1, -1, 0.4)), ('side', (1, 0, 0.1))), dist_mult=2.3)
