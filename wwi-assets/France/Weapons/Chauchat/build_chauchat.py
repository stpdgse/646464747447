"""Chauchat CSRG M1915 machine rifle (France). +Y = muzzle, Z up. Overall length 1.143 m (cited).
Run: python -I build_chauchat.py [--preview]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
import wwi_lib as L  # noqa: E402
OUT = os.path.join(HERE, 'export'); TEXD = os.path.join(OUT, 'textures'); RAD = math.radians
Y0, Y1 = -0.5435, 0.600           # butt plate .. muzzle  (1.143 m)


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


def main(preview=False):
    L.reset_scene(); os.makedirs(TEXD, exist_ok=True)
    col = L.collection('Chauchat')
    mk_m = lambda n, rgb, r=0.6, m=0.4, **k: L.make_material('M_' + n, L.make_texture('t_' + n, rgb, TEXD, **k), roughness=r, metallic=m)
    M = {'steel': mk_m('ch_steel', (72, 74, 72), pattern='metal', grime=0.7, wear=0.6, seed=301),
         'dark': mk_m('ch_dark', (40, 40, 38), pattern='metal', grime=0.8, wear=0.4, seed=302),
         'wood': mk_m('ch_wood', (118, 84, 54), r=0.8, m=0.0, pattern='wood', grime=0.7, seed=303)}
    parts = {}

    def mk(name, bone, fn):
        mb = L.MeshBuilder(name); fn(mb); parts[name] = (mb.build(col), bone)

    def body(mb):
        mb.box((0, -0.05, 0.0), (0.060, 0.50, 0.085), M['steel'])                                     # receiver
        mb.box((0, -0.26, 0.0), (0.050, 0.10, 0.060), M['dark'])                                       # receiver rear cap
        mb.box((0, -0.04, 0.050), (0.040, 0.30, 0.015), M['dark'])                                     # dust-cover/slot
        mb.box((0, -0.10, 0.062), (0.014, 0.030, 0.030), M['steel'])                                   # rear sight
        mb.box((0, 0.52, 0.060), (0.010, 0.014, 0.035), M['steel'])                                    # foresight
        # lower: trigger group + pistol grip
        mb.box((0, -0.12, -0.065), (0.040, 0.120, 0.050), M['steel'])
        mb.cylinder(V(0, -0.14, -0.080), V(0, -0.165, -0.200), 0.018, 0.016, M['wood'], 8)             # pistol grip
        mb.box((0, -0.075, -0.100), (0.012, 0.070, 0.006), M['steel'])                                 # trigger guard
        mb.cylinder(V(0, 0.18, -0.045), V(0, 0.18, -0.165), 0.014, 0.012, M['wood'], 8)                # forward vertical grip
        mb.box((0, 0.18, -0.040), (0.040, 0.060, 0.020), M['steel'])
    mk('Chauchat_Body', 'Gun', body)

    def stock(mb):
        mb.box((0, -0.385, -0.010), (0.045, 0.30, 0.070), M['wood'], taper=(0.8, 1.0))
        mb.box((0, -0.522, -0.040), (0.040, 0.026, 0.110), M['wood'])
        mb.box((0, -0.5395, -0.040), (0.042, 0.008, 0.120), M['steel'])                               # butt plate (rear face y = -0.543 -> -0.5575)
    mk('Chauchat_Stock', 'Gun', stock)

    def barrel(mb):                                                                                    # long-recoil: jacket + barrel slide
        mb.cylinder(V(0, 0.20, 0.000), V(0, 0.52, 0.000), 0.036, 0.034, M['dark'], 14)                 # perforated recoil jacket
        for k in range(6):
            mb.box((0, 0.26 + 0.04 * k, 0.034), (0.020, 0.012, 0.006), M['steel'])
        mb.cylinder(V(0, 0.52, 0.000), V(0, Y1, 0.000), 0.018, 0.016, M['steel'], 10)                  # barrel + flash hider
        mb.cylinder(V(0, 0.575, 0.000), V(0, Y1, 0.000), 0.022, 0.022, M['dark'], 10)
    mk('Chauchat_Barrel', 'Barrel', barrel)

    def mag(mb):                                                                                       # half-moon magazine on the underside
        R = 0.085; cx, cz = 0.04, -0.030
        for k in range(14):
            a0 = math.pi * (0.10 + 0.8 * k / 14) ; 
            x = cx + 0.0
            mb.box((0, cx + R * math.cos(a0 + math.pi / 2 * 0), cz - R * math.sin(a0)), (0.026, 0.030, 0.026), M['dark'], rot=(a0 - math.pi / 2, 0, 0))
        mb.box((0, cx, cz - 0.012), (0.026, 0.08, 0.030), M["dark"])
    mk('Chauchat_Magazine', 'Mag', mag)

    def bip(sx):
        def fn(mb):
            a = V(0.030 * sx, 0.330, -0.010); b = V(0.200 * sx, 0.400, -0.250)
            mb.cylinder(a, b, 0.008, 0.007, M['steel'], 6)
            mb.box(b + V(0, 0, -0.005), (0.030, 0.040, 0.010), M['steel'])
        return fn
    mk('Chauchat_Bipod_L', 'Bipod_L', bip(-1)); mk('Chauchat_Bipod_R', 'Bipod_R', bip(1))

    def charging(mb):
        mb.box((0.040, 0.10, 0.020), (0.010, 0.18, 0.012), M['steel'])
        mb.cylinder(V(0.040, 0.03, 0.020), V(0.080, 0.03, 0.020), 0.008, 0.008, M['steel'], 6)
        mb.box((0.085, 0.03, 0.020), (0.016, 0.024, 0.024), M['wood'])
    mk('Chauchat_Charging', 'Charging', charging)

    ad = bpy.data.armatures.new('Chauchat_Rig'); arm = bpy.data.objects.new('Chauchat_Rig', ad)
    col.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    def bone(n, h, t, p=None):
        b = ad.edit_bones.new(n); b.head = h; b.tail = t
        if p: b.parent = ad.edit_bones[p]
    bone('Gun', (0, 0, 0), (0, 0.2, 0))
    bone('Barrel', (0, 0.20, 0), (0, 0.30, 0), 'Gun')
    bone('Mag', (0, 0.04, -0.03), (0, 0.14, -0.03), 'Gun')
    bone('Charging', (0.040, 0.10, 0.020), (0.040, 0.20, 0.020), 'Gun')
    bone('Bipod_L', (-0.030, 0.330, -0.010), (-0.030, 0.430, -0.010), 'Gun')
    bone('Bipod_R', (0.030, 0.330, -0.010), (0.030, 0.430, -0.010), 'Gun')
    bpy.ops.object.mode_set(mode='OBJECT')
    meshes = []
    for n, (o, bn) in parts.items():
        o.vertex_groups.new(name=bn).add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        o.modifiers.new('Armature', 'ARMATURE').object = arm; o.parent = arm; meshes.append(o)
    att = [L.empty(n, p, parent=arm, col=col) for n, p in (('ATT_Muzzle', (0, Y1, 0)), ('ATT_Grip_R', (0, -0.16, -0.14)), ('ATT_Grip_L', (0, 0.18, -0.12)),
           ('ATT_Butt', (0, -0.543, -0.04)), ('ATT_Eject', (0.035, -0.02, 0.0)), ('ATT_Carry', (0, 0.1, 0.1)))]
    colb = L.collision_box('COL_Chauchat', (0, 0.03, -0.04), (0.20, 1.15, 0.26), parent=arm, col=col)
    bpy.context.view_layer.update()
    L.bake_vertex_ao(meshes, samples=16, max_dist=0.08, strength=0.8)
    arm.animation_data_create()
    def new_action(name, end):
        a = bpy.data.actions.new(name); arm.animation_data.action = a; a.frame_start, a.frame_end = 0, end
        for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    def k(name, f, rot=(0, 0, 0), loc=(0, 0, 0)):
        pb = arm.pose.bones[name]; pb.rotation_quaternion = Euler(tuple(RAD(r) for r in rot)).to_quaternion(); pb.location = loc
        pb.keyframe_insert('rotation_quaternion', frame=f); pb.keyframe_insert('location', frame=f)
    def rest(f):
        for pb in arm.pose.bones: k(pb.name, f)
    new_action('Fire_Cycle', 8); rest(0)                                                               # long recoil of barrel+jacket (stroke ~0.05, estimate)
    for f, y in ((0, 0), (3, -0.05), (8, 0)): k('Barrel', f, loc=(0, y, 0))
    new_action('Charging_Pull', 24); rest(0)
    for f, y in ((6, 0), (12, -0.07), (16, -0.07), (22, 0), (24, 0)): k('Charging', f, loc=(0, y, 0))
    new_action('Mag_Change', 40); rest(0)
    for f, z in ((0, 0), (12, -0.16), (24, -0.16), (40, 0)): k('Mag', f, loc=(0, 0, z))
    new_action('Bipod_Fold', 20); rest(0)
    for f, a in ((0, 0), (20, 100)): k('Bipod_L', f, rot=(a, 0, 0)); k('Bipod_R', f, rot=(a, 0, 0))
    arm.animation_data.action = None
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    L.export_fbx(os.path.join(OUT, 'Chauchat.fbx'), [arm] + meshes + att + [colb], with_anim=True)
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print('TRIANGLES', L.triangle_count(meshes), 'BOUNDS', tuple(round(v, 3) for v in (mx - mn)))
    if preview:
        colb.hide_render = True
        L.render_preview(os.path.join(OUT, 'previews', 'chauchat.png'), meshes, size=(900, 500), views=(('side', (1.0, 0.0, 0.1)), ('q34', (0.8, 0.7, 0.4))), dist_mult=2.2)


if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
    main('--preview' in sys.argv)
