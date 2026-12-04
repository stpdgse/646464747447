"""Russian PM M1910 Maxim on the Sokolov wheeled mount with shield. +Y = muzzle, Z up, ground z = 0.
Run: python -I build_maxim_pm1910.py [--preview]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
import wwi_lib as L  # noqa: E402
OUT = os.path.join(HERE, 'export'); TEXD = os.path.join(OUT, 'textures'); RAD = math.radians
GZ = 0.62                         # bore height above ground (estimate)
WR = 0.26                         # wheel radius (estimate)


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


def main(preview=False):
    L.reset_scene(); os.makedirs(TEXD, exist_ok=True); col = L.collection('Maxim_PM1910')
    mk_m = lambda n, rgb, r=0.6, m=0.4, **k: L.make_material('M_' + n, L.make_texture('t_' + n, rgb, TEXD, **k), roughness=r, metallic=m)
    M = {'steel': mk_m('mx_steel', (70, 72, 70), pattern='metal', grime=0.8, wear=0.6, seed=401),
         'dark': mk_m('mx_dark', (40, 40, 38), pattern='metal', grime=0.85, wear=0.4, seed=402),
         'green': mk_m('mx_green', (72, 82, 66), 0.8, 0.2, pattern='metal', grime=0.9, mud=0.5, wear=0.6, seed=403),
         'wood': mk_m('mx_wood', (118, 84, 54), 0.8, 0.0, pattern='wood', grime=0.7, seed=404),
         'brass': mk_m('mx_brass', (146, 120, 66), 0.5, 0.6, pattern='metal', grime=0.6, seed=405),
         'canvas': mk_m('mx_canvas', (120, 112, 84), 0.9, 0.0, pattern='canvas', grime=0.8, seed=406),
         'tyre': mk_m('mx_tyre', (60, 56, 50), 0.9, 0.0, pattern='metal', grime=0.9, mud=0.9, seed=407)}
    parts = {}

    def mk(name, bone, fn):
        mb = L.MeshBuilder(name); fn(mb); parts[name] = (mb.build(col), bone)
    Y0, Y1 = -0.30, 0.767          # gun spans 1.067 m overall (cited): breech y=-0.30 .. muzzle 0.767

    def receiver(mb):
        mb.box((0, -0.18, GZ), (0.17, 0.24, 0.20), M['steel'])                                      # receiver / lock casing
        mb.box((0, -0.30, GZ + 0.01), (0.20, 0.04, 0.12), M['dark'])                                # rear plate with grips
        for sx in (-1, 1): mb.cylinder(V(sx * 0.07, -0.33, GZ + 0.02), V(sx * 0.07, -0.29, GZ + 0.02), 0.015, 0.015, M['wood'], 8)
        mb.box((0, -0.12, GZ + 0.12), (0.05, 0.18, 0.06), M['steel'])                               # feed block / cover
        mb.box((0, -0.05, GZ + 0.15), (0.05, 0.05, 0.05), M['dark'])                                # rear sight base
        mb.box((0, 0.74, GZ + 0.05), (0.014, 0.022, 0.040), M['steel'])                             # foresight
        mb.box((0.10, -0.15, GZ + 0.02), (0.07, 0.08, 0.10), M['steel'])                            # feed side box
    mk('Maxim_Receiver', 'Gun', receiver)

    def jacket(mb):
        mb.cylinder(V(0, -0.05, GZ), V(0, 0.68, GZ), 0.060, 0.058, M['steel'], 18)                  # smooth water jacket (M1910: not fluted)
        mb.cylinder(V(0, 0.68, GZ), V(0, Y1, GZ), 0.034, 0.030, M['dark'], 12)                      # muzzle booster/cone
        mb.cylinder(V(0, 0.05, GZ + 0.060), V(0, 0.05, GZ + 0.090), 0.030, 0.026, M['brass'], 10)   # filler cap
        mb.cylinder(V(0, 0.45, GZ - 0.058), V(0, 0.45, GZ - 0.095), 0.014, 0.014, M['brass'], 8)    # drain
    mk('Maxim_Jacket', 'Gun', jacket)

    def hose(mb):
        mb.cylinder(V(0.060, 0.62, GZ + 0.04), V(0.18, 0.40, GZ - 0.12), 0.012, 0.012, M['canvas'], 6)   # steam hose to a condenser can
        mb.cylinder(V(0.18, 0.40, GZ - 0.12), V(0.30, 0.35, GZ - 0.30), 0.012, 0.012, M['canvas'], 6)
        mb.cylinder(V(0.30, 0.30, GZ - 0.52), V(0.30, 0.30, GZ - 0.28), 0.090, 0.090, M['green'], 12)  # condenser can
    mk('Maxim_Steam_Can', 'Carriage', hose)

    def belt(mb):
        mb.box((0.30, -0.18, GZ - 0.12), (0.30, 0.17, 0.20), M['green'])                              # cartridge belt box (250 rds)
        mb.box((0.15, -0.16, GZ + 0.03), (0.30, 0.05, 0.04), M['brass'])                               # belt run
    mk('Maxim_Belt', 'Carriage', belt)

    def cocking(mb):
        mb.box((0.055, -0.34, GZ + 0.04), (0.02, 0.07, 0.05), M['steel'])
    mk('Maxim_Cocking', 'Cocking', cocking)

    def shield(mb):                                                                                  # slotted steel shield (estimated 0.55 x 0.45 m)
        mb.box((0, 0.10, GZ - 0.03), (0.55, 0.012, 0.45), M['green'], taper=None)
        mb.box((0, 0.108, GZ + 0.04), (0.06, 0.004, 0.04), M['dark'])                                # sight aperture marking
        for sx in (-1, 1): mb.box((sx * 0.27, 0.10, GZ - 0.03), (0.016, 0.03, 0.45), M['steel'])
        mb.box((0, 0.10, GZ + 0.2), (0.57, 0.03, 0.016), M['steel'])
    mk('Maxim_Shield', 'Carriage', shield)

    def carriage(mb):
        mb.box((0, -0.05, GZ - 0.24), (0.18, 0.40, 0.08), M['dark'])                                 # carriage body
        mb.cylinder(V(-0.30, 0, WR), V(0.30, 0, WR), 0.03, 0.03, M['steel'], 8)                      # axle
        mb.cylinder(V(0, -0.05, GZ - 0.24), V(0, -0.05, GZ - 0.05), 0.045, 0.045, M['steel'], 10)    # traversing pivot
        mb.box((0.0, -0.18, GZ - 0.18), (0.30, 0.04, 0.035), M['steel'])
        for sx in (-1, 1):                                                                           # trail handles / legs
            mb.cylinder(V(sx * 0.05, -0.20, GZ - 0.24), V(sx * 0.16, -0.95, 0.05), 0.022, 0.018, M['steel'], 8)
            mb.box((sx * 0.16, -0.95, 0.03), (0.07, 0.12, 0.03), M['steel'])
    mk('Maxim_Carriage', 'Carriage', carriage)

    def wheel(sx):
        def fn(mb):
            c = V(sx * 0.32, 0, WR)
            mb.cylinder(c - V(sx * 0.03, 0, 0), c + V(sx * 0.03, 0, 0), WR, WR, M['tyre'], 20)
            mb.cylinder(c - V(sx * 0.035, 0, 0), c + V(sx * 0.035, 0, 0), 0.20, 0.20, M['steel'], 14)
            for k in range(6):
                a = k * math.pi / 3
                mb.box((c.x + sx * 0.035, 0.15 * math.cos(a), WR + 0.15 * math.sin(a)), (0.02, 0.05, 0.08), M['dark'], rot=(a, 0, 0))
        return fn
    mk('Maxim_Wheel_L', 'Wheel_L', wheel(-1)); mk('Maxim_Wheel_R', 'Wheel_R', wheel(1))

    ad = bpy.data.armatures.new('Maxim_Rig'); arm = bpy.data.objects.new('Maxim_Rig', ad)
    col.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    def bone(n, h, t, p=None):
        b = ad.edit_bones.new(n); b.head = h; b.tail = t
        if p: b.parent = ad.edit_bones[p]
    bone('Carriage', (0, -0.05, 0), (0, 0.15, 0))
    bone('Wheel_L', (-0.32, 0, WR), (-0.28, 0, WR), 'Carriage'); bone('Wheel_R', (0.32, 0, WR), (0.36, 0, WR), 'Carriage')
    bone('Gun', (0, -0.05, GZ), (0, 0.15, GZ), 'Carriage')
    bone('Cocking', (0.055, -0.34, GZ + 0.04), (0.055, -0.27, GZ + 0.04), 'Gun')
    bpy.ops.object.mode_set(mode='OBJECT')
    meshes = []
    for n, (o, bn) in parts.items():
        o.vertex_groups.new(name=bn).add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        o.modifiers.new('Armature', 'ARMATURE').object = arm; o.parent = arm; meshes.append(o)
    att = [L.empty(n, p, parent=arm, col=col) for n, p in (('ATT_Muzzle', (0, Y1, GZ)), ('ATT_Gunner', (0, -1.1, 0.0)), ('ATT_Loader', (0.6, -0.4, 0.0)),
           ('ATT_Eject', (0.06, -0.15, GZ + 0.02)), ('ATT_Tow_L', (-0.16, -0.95, 0.05)), ('ATT_Tow_R', (0.16, -0.95, 0.05)))]
    colb = L.collision_box('COL_Maxim', (0, -0.15, 0.40), (0.95, 1.9, 0.85), parent=arm, col=col)
    bpy.context.view_layer.update()
    L.bake_vertex_ao(meshes, samples=16, max_dist=0.1, strength=0.8)
    arm.animation_data_create()
    def new_action(name, end):
        a = bpy.data.actions.new(name); arm.animation_data.action = a; a.frame_start, a.frame_end = 0, end
        for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    def k(name, f, rot=(0, 0, 0), loc=(0, 0, 0)):
        pb = arm.pose.bones[name]; pb.rotation_quaternion = Euler(tuple(RAD(r) for r in rot)).to_quaternion(); pb.location = loc
        pb.keyframe_insert('rotation_quaternion', frame=f); pb.keyframe_insert('location', frame=f)
    def rest(f):
        for pb in arm.pose.bones: k(pb.name, f)
    new_action('Fire_Cycle', 4); rest(0)                                                             # recoil of the whole gun on its slides is tiny; handle/cocking moves
    for f, y in ((0, 0), (1, -0.012), (4, 0)): k('Gun', f, loc=(0, y, 0))
    new_action('Charging_Pull', 24); rest(0)
    for f, y in ((4, 0), (12, -0.10), (16, -0.10), (22, 0), (24, 0)): k('Cocking', f, loc=(0, y, 0))
    for nm, a in (('Traverse_Left', 10), ('Traverse_Right', -10)):
        new_action(nm, 40); rest(0)
        for f, v in ((0, 0), (20, a), (40, 0)): k('Gun', f, rot=(0, 0, v))
    new_action('Elevate', 40); rest(0)
    for f, v in ((0, 0), (20, 12), (40, 0)): k('Gun', f, rot=(v, 0, 0))
    new_action('Wheels_Roll', 12); rest(0)
    for f in range(0, 13, 3): k('Wheel_L', f, rot=(-90 * f / 3, 0, 0)); k('Wheel_R', f, rot=(-90 * f / 3, 0, 0))   # 90 deg steps (quaternion keys cannot hold a full turn)
    arm.animation_data.action = None
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    L.export_fbx(os.path.join(OUT, 'Maxim_PM1910.fbx'), [arm] + meshes + att + [colb], with_anim=True)
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print('TRIANGLES', L.triangle_count(meshes), 'BOUNDS', tuple(round(v, 3) for v in (mx - mn)))
    if preview:
        colb.hide_render = True
        L.render_preview(os.path.join(OUT, 'previews', 'maxim.png'), meshes, size=(900, 520), views=(('q34', (0.9, 0.8, 0.4)), ('side', (1.0, 0.0, 0.1))), dist_mult=2.2)


if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
    main('--preview' in sys.argv)
