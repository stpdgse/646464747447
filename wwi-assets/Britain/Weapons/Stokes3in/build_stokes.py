"""Stokes 3-inch trench mortar. Axes: +Y muzzle direction at 0 elevation reference; model is posed at ~70 deg elevation by the Tube bone default.
Run: python -I build_stokes.py [--preview]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
import wwi_lib as L  # noqa: E402
OUT = os.path.join(HERE, 'export'); TEXD = os.path.join(OUT, 'textures'); RAD = math.radians
TUBE_LEN, BORE = 1.30, 0.0813          # 51 in (single source), 3.2 in bore (81 mm)


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


def main(preview=False):
    L.reset_scene(); os.makedirs(TEXD, exist_ok=True)
    col = L.collection('Stokes')
    mk = lambda n, rgb, r=0.8, met=0.0, **k: L.make_material('M_' + n, L.make_texture('t_' + n, rgb, TEXD, **k), roughness=r, metallic=met)
    M = {'steel': mk('sk_steel', (70, 72, 68), r=0.5, met=0.5, pattern='metal', grime=0.8, wear=0.6, seed=181),
         'dark': mk('sk_dark', (44, 44, 42), pattern='metal', grime=0.9, seed=182),
         'brass': mk('sk_brass', (150, 120, 60), r=0.5, met=0.5, pattern='metal', grime=0.6, wear=0.4, seed=183),
         'shell': mk('sk_shell', (74, 76, 62), pattern='metal', grime=0.8, seed=184),
         'wood': mk('sk_wood', (110, 82, 52), pattern='wood', grime=0.8, seed=185)}
    parts = {}
    def part(name, bone, fn):
        mb = L.MeshBuilder(name); fn(mb); parts[name] = (mb.build(col), bone)
    # Frame: base plate at the origin on the ground (z=0). Tube pivots on a ball socket 0.05 above the plate; the tube points along +Y rotated about X by the Tube bone.
    ELEV = 70.0
    def plate(mb):
        mb.box((0, 0, 0.02), (0.56, 0.56, 0.04), M['steel'])
        for k in range(4):
            a = RAD(45 + 90 * k)
            mb.box((0.22 * math.cos(a), 0.22 * math.sin(a), -0.01), (0.05, 0.05, 0.05), M['dark'], rot=(0, 0, a))   # ground spikes
        mb.cylinder(V(0, 0, 0.04), V(0, 0, 0.10), 0.10, 0.07, M['steel'], 14)                                          # socket housing
        for sx in (-1, 1):
            mb.box((sx * 0.27, 0, 0.06), (0.04, 0.45, 0.04), M['steel'])                                               # edge ribs
    part('Base_Plate', 'Base', plate)
    def tube(mb):                                                                                                      # built along +Y from the ball joint at the origin
        mb.cylinder(V(0, -0.05, 0), V(0, 0.0, 0), 0.075, 0.075, M['steel'], 12)                                        # ball
        mb.cylinder(V(0, 0.0, 0), V(0, TUBE_LEN, 0), 0.055, 0.050, M['steel'], 14)                                     # tube (outer radius 0.055; bore 81 mm)
        mb.cylinder(V(0, TUBE_LEN - 0.03, 0), V(0, TUBE_LEN, 0), 0.058, 0.058, M['dark'], 14)                          # muzzle ring
        mb.cylinder(V(0, TUBE_LEN * 0.5, 0), V(0, TUBE_LEN * 0.5 + 0.03, 0), 0.062, 0.062, M['dark'], 14)               # clamp band
        mb.cylinder(V(0, 0.28, 0), V(0, 0.30, 0), 0.062, 0.062, M['dark'], 14)
        mb.box((0, 0.05, 0), (0.04, 0.05, 0.04), M['brass'])                                                           # firing pin boss
    part('Tube', 'Tube', tube)
    def bipod(mb):                                                                                                      # static legs on the base, sized for the 70 deg default elevation
        d = V(0, math.cos(RAD(ELEV)), math.sin(RAD(ELEV)))
        P = V(0, 0, 0.08) + d * (TUBE_LEN * 0.5)                                                                        # clamp point on the tube
        for sx in (-1, 1):
            foot = V(sx * 0.34, P.y + 0.42, 0.0)
            mb.cylinder(P + V(sx * 0.05, 0, 0), foot + V(0, 0, 0.03), 0.016, 0.014, M['steel'], 6)                       # bipod leg
            mb.box((foot.x, foot.y, 0.015), (0.09, 0.07, 0.03), M['dark'])                                              # foot pad
        mb.box((P.x, P.y, P.z), (0.20, 0.06, 0.06), M['steel'], rot=(RAD(ELEV - 90), 0, 0))                              # clamp cross-bar
        mb.cylinder(P - d * 0.05, V(0, P.y + 0.05, P.z - 0.35), 0.012, 0.012, M['brass'], 6)                              # elevating screw
    part('Bipod', 'Base', bipod)
    def shell(mb):                                                                                                      # 3 in Stokes bomb with fins, nose up the tube; length ~0.34 m
        mb.cylinder(V(0, 0.0, 0), V(0, 0.22, 0), 0.0395, 0.0395, M['shell'], 12)
        mb.cylinder(V(0, 0.22, 0), V(0, 0.30, 0), 0.0395, 0.012, M['shell'], 12)
        mb.cylinder(V(0, 0.30, 0), V(0, 0.34, 0), 0.012, 0.012, M['brass'], 8)
        mb.cylinder(V(0, -0.05, 0), V(0, 0.0, 0), 0.020, 0.0395, M['dark'], 8)
        for k in range(4):
            a = RAD(90 * k + 45)
            mb.box((0.028 * math.cos(a), -0.08, 0.028 * math.sin(a)), (0.012, 0.09, 0.05), M['shell'], rot=(0, a, 0))
    part('Shell', 'Shell', shell)

    ad = bpy.data.armatures.new('Stokes_Rig'); arm = bpy.data.objects.new('Stokes_Rig', ad)
    col.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    def bone(n, h, t, p=None):
        b = ad.edit_bones.new(n); b.head = h; b.tail = t
        if p: b.parent = ad.edit_bones[p]
    bone('Base', (0, 0, 0), (0, 0.2, 0))
    dd = V(0, math.cos(RAD(ELEV)), math.sin(RAD(ELEV)))
    bone('Tube', (0, 0, 0.08), tuple(V(0, 0, 0.08) + dd * 0.3), 'Base')                 # bind pose = elevated; extra elevation is a rotation about X
    bone('Shell', (0, 0, 0.08), tuple(V(0, 0, 0.08) + dd * 0.1), 'Tube')
    bpy.ops.object.mode_set(mode='OBJECT')
    meshes = []
    for name, (o, bn) in parts.items():
        o.vertex_groups.new(name=bn).add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = arm; o.parent = arm; meshes.append(o)
    # Move tube-relative meshes up to the ball joint height at build time: translate vertices by the pivot (0,0,0.08)
    from mathutils import Matrix
    for n in ('Tube', 'Shell'):
        o = parts[n][0]
        mtx = Matrix.Translation((0, 0, 0.08)) @ Matrix.Rotation(RAD(ELEV), 4, 'X')
        for v in o.data.vertices: v.co = mtx @ v.co
    att = [L.empty(n, p, parent=arm, col=col) for n, p in (('ATT_Muzzle', (0, 0, 0.08)), ('ATT_Loader_Hand', (0.12, 0.2, 0.3)), ('ATT_Shell_Drop', (0, 0, 0.5)), ('ATT_Carry_Tube', (0, 0.6, 0.15)), ('ATT_Carry_Plate', (0, 0, 0.05)))]
    colb = L.collision_box('COL_Mortar', (0, 0.4, 0.3), (0.7, 0.9, 0.8), parent=arm, col=col)
    bpy.context.view_layer.update()
    L.bake_vertex_ao(meshes, samples=16, max_dist=0.15, strength=0.8)

    arm.animation_data_create()
    def new_action(name, end):
        a = bpy.data.actions.new(name); arm.animation_data.action = a; a.frame_start, a.frame_end = 0, end
        for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    def keyb(n, f, rot=(0, 0, 0), loc=(0, 0, 0)):
        pb = arm.pose.bones[n]; pb.rotation_quaternion = Euler((RAD(rot[0]), RAD(rot[1]), RAD(rot[2]))).to_quaternion(); pb.location = loc
        pb.keyframe_insert('rotation_quaternion', frame=f); pb.keyframe_insert('location', frame=f)
    def rest(f):
        for pb in arm.pose.bones: keyb(pb.name, f)
    # Tube bone default elevation: rotate about X by -ELEV (positive X rotation raises +Y toward +Z? +Y rotating about +X by +angle moves toward +Z)
    new_action('Pose_Default', 2); rest(0)
    for f in (0, 2): keyb('Tube', f, rot=(0, 0, 0))
    new_action('Elevate_Range', 40); rest(0)
    for f, a in ((0, -25), (20, 8), (40, -25)): keyb('Tube', f, rot=(a, 0, 0))
    new_action('Traverse', 40); rest(0)
    for f, a in ((0, 0), (20, 6), (40, 0)): keyb('Base', f, rot=(0, 0, a))
    new_action('Load_And_Fire', 40); rest(0)                          # shell is dropped down the muzzle, ignites on the firing pin, tube recoils into the plate
    for f in (0, 40): keyb('Tube', f, rot=(0, 0, 0))
    keyb('Shell', 0, loc=(0, 0.55, 0.0)); keyb('Shell', 8, loc=(0, 0.55, 0.0)); keyb('Shell', 16, loc=(0, 0.0, 0.0)); keyb('Shell', 17, loc=(0, 6.0, 0.0)); keyb('Shell', 40, loc=(0, 6.0, 0.0))
    keyb('Tube', 17, loc=(0, 0, 0)); keyb('Tube', 18, loc=(0, -0.04, 0)); keyb('Tube', 26, loc=(0, 0, 0))
    arm.animation_data.action = None
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    L.export_fbx(os.path.join(OUT, 'Stokes_3in.fbx'), [arm] + meshes + att + [colb], with_anim=True)
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print('TRIANGLES', L.triangle_count(meshes), 'BOUNDS', tuple(round(v, 3) for v in (mx - mn)))
    if preview:
        colb.hide_render = True
        L.render_preview(os.path.join(OUT, 'previews', 'stokes.png'), meshes, size=(800, 700), views=(('q34', (0.9, -0.8, 0.5)),), dist_mult=2.4)


if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
    main('--preview' in sys.argv)
