"""Browning Automatic Rifle M1918 (USA). +Y = muzzle, Z up. Overall length 1.194 m (one source; another 1.214 m).
Run: python -I build_bar.py [--preview]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
import wwi_lib as L  # noqa: E402
OUT = os.path.join(HERE, 'export'); TEXD = os.path.join(OUT, 'textures'); RAD = math.radians
Y0, Y1 = -0.600, 0.594           # butt plate .. muzzle  (1.143 m)


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


def main(preview=False):
    L.reset_scene(); os.makedirs(TEXD, exist_ok=True)
    col = L.collection('BAR')
    mk_m = lambda n, rgb, r=0.6, m=0.4, **k: L.make_material('M_' + n, L.make_texture('t_' + n, rgb, TEXD, **k), roughness=r, metallic=m)
    M = {'steel': mk_m('bar_steel', (66, 68, 66), pattern='metal', grime=0.7, wear=0.6, seed=301),
         'dark': mk_m('bar_dark', (40, 40, 38), pattern='metal', grime=0.8, wear=0.4, seed=302),
         'wood': mk_m('bar_wood', (118, 84, 54), r=0.8, m=0.0, pattern='wood', grime=0.7, seed=303)}
    parts = {}

    def mk(name, bone, fn):
        mb = L.MeshBuilder(name); fn(mb); parts[name] = (mb.build(col), bone)

    def body(mb):
        mb.box((0, -0.12, 0.0), (0.050, 0.46, 0.075), M['steel'])                                       # receiver
        mb.box((0, -0.12, 0.052), (0.034, 0.36, 0.014), M['dark'])                                     # top cover rib
        mb.cylinder(V(0, 0.11, 0.0), V(0, Y1 - 0.06, 0.0), 0.0135, 0.0125, M['steel'], 12)             # 610 mm barrel (muzzle y = 0.594 incl. hider)
        mb.cylinder(V(0, 0.18, 0.0), V(0, 0.45, 0.0), 0.019, 0.019, M['dark'], 12)                     # barrel collar/fluted section
        mb.cylinder(V(0, Y1 - 0.06, 0.0), V(0, Y1, 0.0), 0.020, 0.020, M['dark'], 10)                  # flash hider
        for k in range(4): mb.box((0, Y1 - 0.05 + 0.012 * k, 0.020), (0.008, 0.004, 0.012), M['steel'])
        mb.cylinder(V(0, 0.15, -0.034), V(0, 0.46, -0.034), 0.011, 0.011, M['steel'], 8)               # gas tube beneath the barrel
        mb.box((0, 0.46, 0.030), (0.012, 0.016, 0.040), M['steel'])                                    # foresight
        mb.box((0, -0.08, 0.050), (0.030, 0.050, 0.030), M['steel'])                                   # rear sight leaf
        mb.box((0, -0.36, 0.0), (0.056, 0.036, 0.080), M['dark'])                                      # receiver back
        mb.box((0, -0.10, -0.060), (0.034, 0.12, 0.040), M['steel'])                                   # trigger group + magazine well
        mb.box((0, -0.14, -0.100), (0.010, 0.07, 0.005), M['steel'])                                   # trigger guard
        mb.box((0.026, -0.18, 0.012), (0.004, 0.06, 0.012), M['dark'])                                 # selector lever (right)
    mk('BAR_Body', 'Gun', body)
    def stock(mb):
        mb.box((0, -0.44, -0.035), (0.045, 0.14, 0.080), M['wood'], taper=(0.9, 1.0))
        mb.box((0, -0.531, -0.060), (0.045, 0.14, 0.110), M['wood'], taper=(0.9, 1.0))
        mb.box((0, -0.5935, -0.070), (0.050, 0.014, 0.130), M['steel'])                                # butt plate (rear face y = -0.600)
        mb.cylinder(V(0, -0.22, -0.065), V(0, -0.26, -0.185), 0.020, 0.018, M['wood'], 8)               # pistol grip
        mb.box((0, 0.20, -0.050), (0.052, 0.24, 0.056), M['wood'], taper=(0.9, 1.0))                   # fore-end wood
    mk('BAR_Stock', 'Gun', stock)
    def mag(mb):                                                                                       # 20-round double-column box magazine
        mb.box((0, -0.085, -0.140), (0.032, 0.090, 0.165), M['dark'], taper=(0.9, 1.0))
        mb.box((0, -0.085, -0.228), (0.034, 0.094, 0.012), M['steel'])
        mb.box((0, -0.085, -0.150), (0.034, 0.080, 0.004), M['steel'])
    mk('BAR_Magazine', 'Mag', mag)
    def bolt(mb):
        mb.box((0.030, -0.12, 0.012), (0.012, 0.18, 0.018), M['steel'])
        mb.cylinder(V(0.030, -0.20, 0.012), V(0.060, -0.20, 0.012), 0.007, 0.007, M['steel'], 6)
        mb.box((0.064, -0.20, 0.012), (0.014, 0.020, 0.020), M['steel'])
    mk('BAR_Bolt', 'Bolt', bolt)
    def sling(mb):
        for y, z in ((0.40, -0.08), (-0.50, -0.130)): mb.box((0.0, y, z), (0.012, 0.016, 0.026), M['steel'])
    mk('BAR_Sling_Swivels', 'Gun', sling)

    ad = bpy.data.armatures.new('BAR_Rig'); arm = bpy.data.objects.new('BAR_Rig', ad)
    col.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    def bone(n, h, t, p=None):
        b = ad.edit_bones.new(n); b.head = h; b.tail = t
        if p: b.parent = ad.edit_bones[p]
    bone('Gun', (0, 0, 0), (0, 0.2, 0))
    bone('Bolt', (0.030, -0.20, 0.012), (0.030, -0.10, 0.012), 'Gun')
    bone('Mag', (0, -0.085, -0.14), (0, 0.015, -0.14), 'Gun')
    bpy.ops.object.mode_set(mode='OBJECT')
    meshes = []
    for n, (o, bn) in parts.items():
        o.vertex_groups.new(name=bn).add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        o.modifiers.new('Armature', 'ARMATURE').object = arm; o.parent = arm; meshes.append(o)
    att = [L.empty(n, p, parent=arm, col=col) for n, p in (('ATT_Muzzle', (0, Y1, 0)), ('ATT_Grip_R', (0, -0.25, -0.15)), ('ATT_Grip_L', (0, 0.20, -0.07)), ('ATT_Butt', (0, -0.60, -0.07)), ('ATT_Eject', (0.035, -0.12, 0.02)), ('ATT_Carry', (0, 0.0, 0.08)))]
    colb = L.collision_box('COL_BAR', (-0.02, -0.01, -0.04), (0.24, 0.84, 0.22), parent=arm, col=col)
    bpy.context.view_layer.update()
    L.bake_vertex_ao(meshes, samples=16, max_dist=0.06, strength=0.8)
    arm.animation_data_create()
    def new_action(name, end):
        a = bpy.data.actions.new(name); arm.animation_data.action = a; a.frame_start, a.frame_end = 0, end
        for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    def k(name, f, rot=(0, 0, 0), loc=(0, 0, 0)):
        pb = arm.pose.bones[name]; pb.rotation_quaternion = Euler(tuple(RAD(r) for r in rot)).to_quaternion(); pb.location = loc
        pb.keyframe_insert('rotation_quaternion', frame=f); pb.keyframe_insert('location', frame=f)
    def rest(f):
        for pb in arm.pose.bones: k(pb.name, f)
    new_action('Fire_Cycle', 4); rest(0)                                                               # open-bolt blowback: bolt travels ~0.08 m (estimate)
    for f, y in ((0, 0), (2, -0.07), (4, 0)): k('Bolt', f, loc=(0, y, 0))
    new_action('Charging_Pull', 24); rest(0)
    for f, y in ((4, 0), (12, -0.07), (16, -0.07), (22, 0), (24, 0)): k('Bolt', f, loc=(0, y, 0))
    new_action('Mag_Change', 40); rest(0)
    for f, z in ((0, 0), (12, -0.16), (24, -0.16), (40, 0)): k('Mag', f, loc=(0, 0, z))
    arm.animation_data.action = None
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    L.export_fbx(os.path.join(OUT, 'BAR.fbx'), [arm] + meshes + att + [colb], with_anim=True)
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print('TRIANGLES', L.triangle_count(meshes), 'BOUNDS', tuple(round(v, 3) for v in (mx - mn)))
    if preview:
        colb.hide_render = True
        L.render_preview(os.path.join(OUT, 'previews', 'bar.png'), meshes, size=(900, 500), views=(('side', (1.0, 0.0, 0.1)), ('q34', (0.8, 0.7, 0.4))), dist_mult=2.2)


if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
    main('--preview' in sys.argv)
