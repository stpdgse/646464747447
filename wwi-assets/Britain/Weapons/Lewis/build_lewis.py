"""Lewis gun. Run: python -I build_lewis.py [--preview]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
import wwi_lib as L  # noqa: E402

OUT = os.path.join(HERE, 'export'); TEXD = os.path.join(OUT, 'textures'); RAD = math.radians
PAN = (0.0, 0.10, 0.115)


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


def main(preview=False):
    L.reset_scene(); os.makedirs(TEXD, exist_ok=True)
    col = L.collection('Lewis')
    M = {
        'steel': L.make_material('M_steel', L.make_texture('t_gunmetal', (80, 82, 80), TEXD, pattern='metal', grime=0.6, wear=0.5, seed=71), roughness=0.5, metallic=0.6),
        'alu': L.make_material('M_alu', L.make_texture('t_alu', (140, 142, 138), TEXD, pattern='metal', grime=0.7, wear=0.6, seed=72), roughness=0.55, metallic=0.5),
        'wood': L.make_material('M_wood', L.make_texture('t_wood', (118, 84, 54), TEXD, pattern='wood', grime=0.6, seed=73), roughness=0.8),
    }
    parts = {}

    def mk(name, bone, fn):
        mb = L.MeshBuilder(name); fn(mb); parts[name] = (mb.build(col), bone)

    def body(mb):
        mb.box((0, 0.125, 0.030), (0.075, 0.350, 0.090), M['steel'])                 # receiver
        mb.cylinder(V(0, -0.020, 0.030), V(0, 0.883, 0.030), 0.040, 0.040, M['alu'], 12)  # cooling shroud (to y=0.883)
        mb.cylinder(V(0, 0.883, 0.030), V(0, 0.890, 0.030), 0.030, 0.030, M['steel'], 10)
        mb.cylinder(V(0, 0.740, 0.030), V(0, 0.890, 0.030), 0.044, 0.030, M['alu'], 12)  # flared muzzle shroud
        mb.box((0, 0.120, 0.080), (0.024, 0.060, 0.025), M['steel'])                 # pan mount
        mb.box((0, 0.790, 0.085), (0.010, 0.012, 0.035), M['steel'])                 # foresight
        mb.box((0, 0.020, 0.085), (0.018, 0.030, 0.030), M['steel'])                 # rear sight
        mb.cylinder(V(0, -0.030, -0.014), V(0, -0.035, -0.110), 0.016, 0.014, M['wood'], 8)  # pistol grip
        mb.box((0, -0.030, -0.040), (0.016, 0.070, 0.006), M['steel'])               # trigger guard
        mb.box((0, -0.030, -0.025), (0.060, 0.040, 0.020), M['steel'])
    mk('Lewis_Body', 'Gun', body)

    def stock(mb):
        mb.box((0, -0.220, 0.000), (0.050, 0.360, 0.080), M['wood'], taper=None)
        mb.box((0, -0.405, -0.005), (0.054, 0.012, 0.130), M['steel'])               # butt plate
        mb.box((0, -0.225, 0.043), (0.030, 0.360, 0.010), M['wood'])
    mk('Lewis_Stock', 'Gun', stock)

    def pan(mb):
        mb.cylinder(V(PAN[0], PAN[1], PAN[2] - 0.0275), V(PAN[0], PAN[1], PAN[2] + 0.0275), 0.165, 0.165, M['steel'], 20)
        mb.cylinder(V(PAN[0], PAN[1], PAN[2] + 0.0275), V(PAN[0], PAN[1], PAN[2] + 0.040), 0.045, 0.040, M['steel'], 10)  # centre boss
        for k in range(8):
            a = k * math.tau / 8
            mb.box((PAN[0] + 0.10 * math.cos(a), PAN[1] + 0.10 * math.sin(a), PAN[2] + 0.030), (0.012, 0.050, 0.004), M['steel'], rot=(0, 0, a))  # ribs
    mk('Lewis_Pan', 'Pan', pan)

    def charging(mb):
        mb.box((0.052, 0.10, 0.032), (0.012, 0.240, 0.012), M['steel'])
        mb.cylinder(V(0.052, 0.020, 0.032), V(0.095, 0.020, 0.032), 0.010, 0.010, M['steel'], 8)
        mb.box((0.100, 0.020, 0.032), (0.018, 0.030, 0.030), M['wood'])
    mk('Lewis_Charging', 'Charging', charging)

    def bip(sx):
        def fn(mb):
            a = V(0.030 * sx, 0.560, 0.010); b = V(0.230 * sx, 0.660, -0.260)
            mb.cylinder(a, b, 0.009, 0.007, M['steel'], 6)
            mb.box(b + V(0, 0, -0.005), (0.030, 0.040, 0.010), M['steel'])
            mb.box(V(0.030 * sx, 0.560, 0.005), (0.030, 0.040, 0.030), M['steel'])
        return fn
    mk('Lewis_Bipod_L', 'Bipod_L', bip(-1)); mk('Lewis_Bipod_R', 'Bipod_R', bip(1))

    ad = bpy.data.armatures.new('Lewis_Rig'); arm = bpy.data.objects.new('Lewis_Rig', ad)
    col.objects.link(arm); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')

    def bone(n, h, t, p=None):
        b = ad.edit_bones.new(n); b.head = h; b.tail = t
        if p: b.parent = ad.edit_bones[p]
    bone('Gun', (0, 0, 0), (0, 0.2, 0))
    bone('Pan', PAN, (PAN[0], PAN[1] + 0.1, PAN[2]), 'Gun')
    bone('Charging', (0.052, 0.10, 0.032), (0.052, 0.20, 0.032), 'Gun')
    bone('Bipod_L', (-0.030, 0.560, 0.010), (-0.030, 0.660, 0.010), 'Gun')
    bone('Bipod_R', (0.030, 0.560, 0.010), (0.030, 0.660, 0.010), 'Gun')
    bpy.ops.object.mode_set(mode='OBJECT')
    meshes = []
    for n, (o, bn) in parts.items():
        o.vertex_groups.new(name=bn).add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        o.modifiers.new('Armature', 'ARMATURE').object = arm; o.parent = arm; meshes.append(o)
    att = [L.empty(n, p, parent=arm, col=col) for n, p in (
        ('ATT_Muzzle', (0, 0.89, 0.03)), ('ATT_Grip_R', (0, -0.035, -0.07)), ('ATT_Grip_L', (0, 0.40, -0.02)),
        ('ATT_Butt', (0, -0.40, 0.0)), ('ATT_Eject', (0.04, 0.10, 0.04)), ('ATT_Carry', (0, 0.25, 0.28)))]
    colb = L.collision_box('COL_Lewis', (0, 0.24, 0.0), (0.34, 1.30, 0.40), parent=arm, col=col)
    bpy.context.view_layer.update()
    L.bake_vertex_ao(meshes, samples=16, max_dist=0.10, strength=0.8)

    bpy.context.view_layer.objects.active = arm; arm.animation_data_create()

    def new_action(name, end):
        a = bpy.data.actions.new(name); arm.animation_data.action = a; a.frame_start, a.frame_end = 0, end
        for pb in arm.pose.bones:
            pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)

    def k(name, f, rot=(0, 0, 0), loc=(0, 0, 0)):
        pb = arm.pose.bones[name]
        pb.rotation_quaternion = Euler(tuple(RAD(r) for r in rot)).to_quaternion(); pb.location = loc
        pb.keyframe_insert('rotation_quaternion', frame=f); pb.keyframe_insert('location', frame=f)

    def rest(f):
        for pb in arm.pose.bones: k(pb.name, f)
    new_action('Fire_Cycle', 6); rest(0)
    k('Gun', 1, loc=(0, -0.012, 0)); k('Gun', 3, loc=(0, -0.004, 0)); k('Gun', 6)
    k('Pan', 2, rot=(0, 0, -7.6)); k('Pan', 6, rot=(0, 0, -15.3))   # 47 rounds -> ~7.7 deg/round of a 360/47 step
    k('Charging', 1, loc=(0, -0.03, 0)); k('Charging', 6)
    new_action('Charging_Pull', 24); rest(0)
    for f, y in ((6, 0), (12, -0.085), (16, -0.085), (22, 0), (24, 0)): k('Charging', f, loc=(0, y, 0))
    new_action('Pan_Change', 40); rest(0)
    for f, z, rz in ((0, 0, 0), (12, 0.16, 20), (24, 0.16, 20), (40, 0, 0)): k('Pan', f, rot=(0, 0, rz), loc=(0, 0, z))
    new_action('Bipod_Fold', 20); rest(0)
    for f, a in ((0, 0), (20, 100)):
        k('Bipod_L', f, rot=(a, 0, 0)); k('Bipod_R', f, rot=(a, 0, 0))
    arm.animation_data.action = None
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    L.export_fbx(os.path.join(OUT, 'Lewis.fbx'), [arm] + meshes + att + [colb], with_anim=True)
    print('TRIANGLES', L.triangle_count(meshes))
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print('BOUNDS', tuple(round(v, 3) for v in (mx - mn)))
    if preview:
        colb.hide_render = True
        L.render_preview(os.path.join(OUT, 'previews', 'lewis.png'), meshes, size=(900, 500),
                         views=(('side', (1.0, 0.0, 0.1)), ('q34', (0.8, 0.7, 0.4))), dist_mult=2.2)


if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
    main('--preview' in sys.argv)
