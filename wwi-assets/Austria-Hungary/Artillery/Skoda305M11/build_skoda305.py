"""Skoda 30.5 cm Moerser M.11 siege howitzer on its firing platform. +Y = firing direction, platform on z=0, trunnions at z=TZ.
Run: python -I build_skoda305.py [--preview]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import bpy  # noqa: E402
from mathutils import Vector, Euler, Matrix  # noqa: E402
import wwi_lib as L  # noqa: E402
OUT = os.path.join(HERE, 'export'); TEXD = os.path.join(OUT, 'textures'); RAD = math.radians
BARREL_L, CAL = 3.05, 0.305            # cited barrel length L/10 and calibre
TZ = 1.90                              # trunnion height (estimate)
ELEV0 = 55.0                           # bind-pose elevation (estimate)


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


def main(preview=False):
    L.reset_scene(); os.makedirs(TEXD, exist_ok=True)
    col = L.collection('Skoda305')
    mk = lambda n, rgb, r=0.7, met=0.3, **k: L.make_material('M_' + n, L.make_texture('t_' + n, rgb, TEXD, **k), roughness=r, metallic=met)
    M = {'steel': mk('sk_steel', (68, 70, 66), pattern='metal', grime=0.85, mud=0.3, wear=0.6, seed=221),
         'dark': mk('sk_dark', (42, 42, 40), pattern='metal', grime=0.9, mud=0.3, seed=222),
         'green': mk('sk_green', (78, 84, 70), pattern='metal', grime=0.9, mud=0.4, wear=0.6, seed=223),
         'brass': mk('sk_brass', (150, 120, 60), r=0.5, met=0.5, pattern='metal', grime=0.6, wear=0.4, seed=224),
         'wood': mk('sk_wood', (110, 82, 52), r=0.85, met=0.0, pattern='wood', grime=0.8, mud=0.4, seed=225),
         'earth': mk('sk_earth', (96, 82, 64), r=0.95, met=0.0, grime=0.95, mud=0.9, seed=226)}
    parts = {}
    def part(name, bone, fn):
        mb = L.MeshBuilder(name); fn(mb); parts[name] = (mb.build(col), bone)

    def platform(mb):                                                                    # steel-and-timber firing platform (design size 4.4 x 4.4 m)
        mb.box((0, 0, 0.15), (4.4, 4.4, 0.30), M['wood'])
        for k in range(-2, 3):
            mb.box((k * 0.85, 0, 0.32), (0.18, 4.4, 0.06), M['dark'])                    # rails/sleepers
        mb.cylinder(V(0, 0, 0.30), V(0, 0, 0.42), 1.35, 1.30, M['steel'], 24)             # turntable ring
        for sx in (-1, 1):
            mb.box((sx * 2.3, 0, 0.12), (0.30, 4.8, 0.24), M['earth'])                    # earth banks/trail stops
        for k in range(8):
            a = RAD(45 * k)
            mb.cylinder(V(1.8 * math.cos(a), 1.8 * math.sin(a), 0.30), V(1.8 * math.cos(a), 1.8 * math.sin(a), 0.60), 0.06, 0.05, M['steel'], 6)   # anchor posts
    part('Firing_Platform', 'Root', platform)

    def carriage(mb):                                                                    # rotating upper carriage with two cheeks, gun shield, crew platform
        mb.cylinder(V(0, 0, 0.42), V(0, 0, 0.62), 1.30, 1.28, M['green'], 24)
        for sx in (-1, 1):
            mb.box((sx * 0.85, -0.10, 1.25), (0.22, 2.6, 1.30), M['green'], taper=(0.85, 1.0))    # cheeks (side frames)
            mb.box((sx * 0.85, -0.10, 1.95), (0.30, 0.55, 0.15), M['steel'])                        # trunnion bearing caps
        mb.box((0, -1.00, 0.80), (1.9, 0.40, 0.40), M['green'])                           # rear cross-member
        mb.box((0, 1.0, 0.95), (1.7, 0.30, 0.55), M['green'])                             # front cross-member
        mb.box((0, 1.25, 1.65), (1.9, 0.08, 1.30), M['steel'])                            # gun shield
        for k in range(6):
            mb.cylinder(V(-0.8 + k * 0.32, 1.30, 1.45), V(-0.8 + k * 0.32, 1.33, 1.45), 0.03, 0.03, M['brass'], 6)    # rivets
        mb.box((0, -1.55, 0.78), (1.5, 0.9, 0.06), M['wood'])                              # crew platform
        mb.box((0, -1.95, 0.45), (0.5, 0.06, 0.65), M['wood'])                              # steps
        for sx in (-1, 1):
            mb.cylinder(V(sx * 0.85, -1.2, 0.8), V(sx * 0.85, -1.2, 1.4), 0.03, 0.03, M['steel'], 6)   # rail posts
        mb.box((1.15, -0.2, 0.95), (0.35, 0.50, 0.30), M['dark'])                         # elevating/traversing handwheel housing
        mb.cylinder(V(1.0, -0.2, 0.95), V(1.5, -0.2, 0.95), 0.025, 0.025, M['steel'], 6)
        mb.cylinder(V(1.50, -0.30, 0.80), V(1.50, -0.30, 1.10), 0.18, 0.18, M['steel'], 12)   # handwheel
    part('Carriage', 'Carriage', carriage)

    def cradle(mb):                                                                      # recoil cradle + trunnions (built at trunnion origin, elevated later)
        for sx in (-1, 1):
            mb.cylinder(V(sx * 0.85, 0, 0), V(sx * 0.60, 0, 0), 0.16, 0.16, M['steel'], 10)  # trunnion pins
        mb.box((0, 0.35, 0), (1.15, 2.0, 0.85), M['green'], taper=(0.9, 1.0))            # cradle body
        mb.cylinder(V(-0.35, -0.55, 0.40), V(-0.35, 1.30, 0.40), 0.10, 0.10, M['steel'], 8)   # recoil buffer cylinders
        mb.cylinder(V(0.35, -0.55, 0.40), V(0.35, 1.30, 0.40), 0.10, 0.10, M['steel'], 8)
        mb.box((0, -0.80, -0.55), (0.6, 0.8, 0.5), M['dark'])                              # elevating arc / counterbalance
    part('Cradle', 'Cradle', cradle)

    def barrel(mb):
        mb.cylinder(V(0, -0.95, 0), V(0, -0.20, 0), 0.30, 0.30, M['dark'], 16)            # breech ring
        mb.box((0, -1.05, 0), (0.55, 0.20, 0.55), M['dark'])                               # breech block
        mb.cylinder(V(0, -0.20, 0), V(0, 2.10, 0), 0.25, CAL / 2 + 0.06, M['steel'], 20)   # tube, bore 305 mm
        mb.cylinder(V(0, 2.10, 0), V(0, 2.10 + 0.0, 0) + V(0, 0.001, 0), 0.01, 0.01, M['steel'], 3)
        mb.cylinder(V(0, 2.04, 0), V(0, 2.10, 0), CAL / 2 + 0.09, CAL / 2 + 0.09, M['dark'], 20)  # muzzle reinforcing ring (muzzle y = 2.10, breech y = -1.05 = 3.15 total incl. block)
        mb.cylinder(V(0, 0.60, 0.26), V(0, 0.60, 0.34), 0.05, 0.05, M['brass'], 8)
        mb.box((0, -0.05, 0.40), (0.06, 0.4, 0.06), M['steel'])                            # sight bracket
    part('Barrel', 'Barrel', barrel)

    # bake bind elevation into cradle/barrel geometry about the trunnion axis (X) at z=TZ
    for n in ('Cradle', 'Barrel'):
        o = parts[n][0]
        mtx = Matrix.Translation((0, 0, TZ)) @ Matrix.Rotation(RAD(ELEV0), 4, 'X')
        for v in o.data.vertices: v.co = mtx @ v.co

    ad = bpy.data.armatures.new('Skoda305_Rig'); arm = bpy.data.objects.new('Skoda305_Rig', ad)
    col.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    def bone(n, h, t, p=None):
        b = ad.edit_bones.new(n); b.head = h; b.tail = t
        if p: b.parent = ad.edit_bones[p]
    bone('Root', (0, 0, 0), (0, 0.5, 0))
    bone('Carriage', (0, 0, 0.42), (0, 0.5, 0.42), 'Root')
    dd = V(0, math.cos(RAD(ELEV0)), math.sin(RAD(ELEV0)))
    bone('Cradle', (0, 0, TZ), tuple(V(0, 0, TZ) + dd * 0.5), 'Carriage')
    bone('Barrel', (0, 0, TZ), tuple(V(0, 0, TZ) + dd * 0.5), 'Cradle')
    bpy.ops.object.mode_set(mode='OBJECT')
    meshes = []
    for name, (o, bn) in parts.items():
        o.vertex_groups.new(name=bn).add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = arm; o.parent = arm; meshes.append(o)
    mz = V(0, 0, TZ) + dd * 2.10
    att = [L.empty(n, p, parent=arm, col=col) for n, p in (('ATT_Muzzle', tuple(mz)), ('ATT_Breech', tuple(V(0, 0, TZ) - dd * 1.05)), ('ATT_Crew_Loader', (0, -1.6, 1.0)),
          ('ATT_Crew_Layer', (1.3, -0.3, 1.0)), ('ATT_Shell_Hoist', (0, -2.2, 0.8)), ('ATT_Smoke', tuple(mz)))]
    colb = L.collision_box('COL_Howitzer', (0, 0, 1.4), (4.8, 4.8, 2.8), parent=arm, col=col)
    bpy.context.view_layer.update()
    L.bake_vertex_ao(meshes, samples=10, max_dist=0.6, strength=0.8)
    arm.animation_data_create()
    def new_action(name, end):
        a = bpy.data.actions.new(name); arm.animation_data.action = a; a.frame_start, a.frame_end = 0, end
        for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    def keyb(n, f, rot=(0, 0, 0), loc=(0, 0, 0)):
        pb = arm.pose.bones[n]; pb.rotation_quaternion = Euler((RAD(rot[0]), RAD(rot[1]), RAD(rot[2]))).to_quaternion(); pb.location = loc
        pb.keyframe_insert('rotation_quaternion', frame=f); pb.keyframe_insert('location', frame=f)
    def rest(f):
        for pb in arm.pose.bones: keyb(pb.name, f)
    new_action('Elevate', 60); rest(0)
    for f, a in ((0, 0), (30, 20), (60, 0)): keyb('Cradle', f, rot=(a, 0, 0))
    new_action('Depress', 60); rest(0)
    for f, a in ((0, 0), (30, -12), (60, 0)): keyb('Cradle', f, rot=(a, 0, 0))
    for nm, a in (('Traverse_Left', 20), ('Traverse_Right', -20)):
        new_action(nm, 60); rest(0)
        for f, v in ((0, 0), (30, a), (60, 0)): keyb('Carriage', f, rot=(0, 0, v))
    new_action('Fire_Recoil', 40); rest(0)
    for f, y in ((0, 0), (2, -0.55), (14, -0.55), (40, 0)): keyb('Barrel', f, loc=(0, y, 0))
    arm.animation_data.action = None
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    L.export_fbx(os.path.join(OUT, 'Skoda_305_M11.fbx'), [arm] + meshes + att + [colb], with_anim=True)
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print('TRIANGLES', L.triangle_count(meshes), 'BOUNDS', tuple(round(v, 2) for v in (mx - mn)))
    if preview:
        colb.hide_render = True
        L.render_preview(os.path.join(OUT, 'previews', 'skoda305.png'), meshes, size=(1000, 650), views=(('side', (1, 0.0, 0.1)), ('q34', (0.9, -0.8, 0.5))), dist_mult=2.1)


if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
    main('--preview' in sys.argv)
