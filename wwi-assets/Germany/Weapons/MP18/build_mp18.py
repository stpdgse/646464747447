"""Bergmann MP 18/I submachine gun (Germany). +Y = muzzle, Z up. Overall length 0.832 m (Wikipedia; IMFDB 0.815).
Run: python -I build_mp18.py [--preview]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
import wwi_lib as L  # noqa: E402
OUT = os.path.join(HERE, 'export'); TEXD = os.path.join(OUT, 'textures'); RAD = math.radians
Y0, Y1 = -0.430, 0.402           # butt plate .. muzzle  (1.143 m)


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


def main(preview=False):
    L.reset_scene(); os.makedirs(TEXD, exist_ok=True)
    col = L.collection('MP18')
    mk_m = lambda n, rgb, r=0.6, m=0.4, **k: L.make_material('M_' + n, L.make_texture('t_' + n, rgb, TEXD, **k), roughness=r, metallic=m)
    M = {'steel': mk_m('mp_steel', (66, 68, 66), pattern='metal', grime=0.7, wear=0.6, seed=301),
         'dark': mk_m('mp_dark', (40, 40, 38), pattern='metal', grime=0.8, wear=0.4, seed=302),
         'wood': mk_m('mp_wood', (118, 84, 54), r=0.8, m=0.0, pattern='wood', grime=0.7, seed=303)}
    parts = {}

    def mk(name, bone, fn):
        mb = L.MeshBuilder(name); fn(mb); parts[name] = (mb.build(col), bone)

    def body(mb):
        mb.box((0, -0.10, 0.0), (0.050, 0.34, 0.060), M['steel'])                                       # receiver tube
        mb.cylinder(V(0, 0.07, 0.0), V(0, 0.38, 0.0), 0.034, 0.034, M['dark'], 14)                     # perforated barrel jacket
        for k in range(8):
            for sx in (-1, 1): mb.box((sx * 0.032, 0.11 + 0.032 * k, 0.0), (0.006, 0.014, 0.014), M['steel'])
        mb.cylinder(V(0, 0.38, 0.0), V(0, Y1, 0.0), 0.012, 0.011, M['steel'], 10)                      # muzzle (barrel 200 mm inside jacket)
        mb.box((0, 0.33, 0.045), (0.008, 0.012, 0.030), M['steel'])                                    # foresight
        mb.box((0, -0.05, 0.040), (0.020, 0.040, 0.018), M['steel'])                                   # tangent rear sight
        mb.box((0, -0.265, 0.0), (0.054, 0.030, 0.066), M['dark'])                                     # receiver end cap
        mb.box((-0.040, 0.0, -0.006), (0.040, 0.070, 0.065), M['steel'])                               # left-side magazine housing (Luger drum interface)
        mb.box((0, -0.15, -0.050), (0.030, 0.12, 0.040), M['steel'])                                   # trigger group
        mb.box((0, -0.115, -0.080), (0.010, 0.060, 0.005), M['steel'])
    mk('MP18_Body', 'Gun', body)
    def stock(mb):                                                                                     # one-piece wooden rifle stock with pistol grip
        mb.box((0, -0.30, -0.030), (0.040, 0.10, 0.070), M['wood'])
        mb.box((0, -0.36, -0.045), (0.038, 0.14, 0.060), M['wood'], taper=(0.9, 1.0))
        mb.box((0, -0.415, -0.060), (0.036, 0.030, 0.100), M['wood'])
        mb.box((0, -0.4285, -0.060), (0.038, 0.007, 0.106), M['steel'])                                # butt plate
        mb.box((0, 0.06, -0.040), (0.040, 0.20, 0.045), M['wood'])                                     # forward wood
    mk('MP18_Stock', 'Gun', stock)
    def drum(mb):                                                                                      # 32-round snail drum (Trommelmagazin 08), axis = X, on the left
        cx, cy, cz = -0.095, 0.0, -0.040
        mb.cylinder(V(cx - 0.020, cy, cz), V(cx + 0.020, cy, cz), 0.088, 0.088, M['dark'], 20)
        mb.cylinder(V(cx - 0.024, cy, cz), V(cx - 0.020, cy, cz), 0.030, 0.030, M['steel'], 10)
        mb.cylinder(V(cx + 0.020, cy, cz + 0.07), V(-0.052, cy, cz + 0.07), 0.016, 0.016, M['steel'], 8)  # feed tube into the housing
        for k in range(10):
            a = k * math.tau / 10
            mb.box((cx - 0.021, cy + 0.060 * math.cos(a), cz + 0.060 * math.sin(a)), (0.004, 0.012, 0.026), M['steel'], rot=(a, 0, 0))
    mk('MP18_Drum', 'Mag', drum)
    def bolt(mb):                                                                                      # cocking handle slides in a right-side slot
        mb.box((0.036, -0.05, 0.0), (0.014, 0.20, 0.016), M['steel'])
        mb.cylinder(V(0.036, -0.14, 0.0), V(0.075, -0.14, 0.0), 0.008, 0.008, M['steel'], 6)
        mb.box((0.080, -0.14, 0.0), (0.016, 0.024, 0.024), M['wood'])
    mk('MP18_Bolt', 'Bolt', bolt)
    def sling(mb):
        for y, z in ((0.14, -0.068), (-0.36, -0.080)): mb.box((0.0, y, z), (0.012, 0.016, 0.026), M['steel'])
    mk('MP18_Sling_Swivels', 'Gun', sling)

    ad = bpy.data.armatures.new('MP18_Rig'); arm = bpy.data.objects.new('MP18_Rig', ad)
    col.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    def bone(n, h, t, p=None):
        b = ad.edit_bones.new(n); b.head = h; b.tail = t
        if p: b.parent = ad.edit_bones[p]
    bone('Gun', (0, 0, 0), (0, 0.2, 0))
    bone('Bolt', (0.036, -0.14, 0.0), (0.036, -0.04, 0.0), 'Gun')
    bone('Mag', (-0.095, 0.0, -0.04), (-0.095, 0.1, -0.04), 'Gun')
    bpy.ops.object.mode_set(mode='OBJECT')
    meshes = []
    for n, (o, bn) in parts.items():
        o.vertex_groups.new(name=bn).add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        o.modifiers.new('Armature', 'ARMATURE').object = arm; o.parent = arm; meshes.append(o)
    att = [L.empty(n, p, parent=arm, col=col) for n, p in (('ATT_Muzzle', (0, Y1, 0)), ('ATT_Grip_R', (0, -0.15, -0.09)), ('ATT_Grip_L', (0, 0.10, -0.06)), ('ATT_Butt', (0, -0.43, -0.06)), ('ATT_Eject', (0.035, -0.08, 0.0)), ('ATT_Carry', (0, -0.05, 0.05)))]
    colb = L.collision_box('COL_MP18', (-0.02, -0.01, -0.04), (0.24, 0.84, 0.22), parent=arm, col=col)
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
    for f, y in ((0, 0), (2, -0.08), (4, 0)): k('Bolt', f, loc=(0, y, 0))
    new_action('Charging_Pull', 24); rest(0)
    for f, y in ((4, 0), (12, -0.08), (16, -0.08), (22, 0), (24, 0)): k('Bolt', f, loc=(0, y, 0))
    new_action('Mag_Change', 40); rest(0)
    for f, x in ((0, 0), (12, -0.16), (24, -0.16), (40, 0)): k('Mag', f, loc=(x, 0, 0))
    arm.animation_data.action = None
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    L.export_fbx(os.path.join(OUT, 'MP18.fbx'), [arm] + meshes + att + [colb], with_anim=True)
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print('TRIANGLES', L.triangle_count(meshes), 'BOUNDS', tuple(round(v, 3) for v in (mx - mn)))
    if preview:
        colb.hide_render = True
        L.render_preview(os.path.join(OUT, 'previews', 'mp18.png'), meshes, size=(900, 500), views=(('side', (1.0, 0.0, 0.1)), ('q34', (0.8, 0.7, 0.4))), dist_mult=2.2)


if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
    main('--preview' in sys.argv)
