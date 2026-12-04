"""MG 08 Maxim on Schlittenlafette 08. Run: python -I build_mg08.py [--preview]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
import wwi_lib as L  # noqa: E402

OUT = os.path.join(HERE, 'export')
TEXD = os.path.join(OUT, 'textures')
RAD = math.radians
BORE = 0.42


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


def main(preview=False):
    L.reset_scene()
    os.makedirs(TEXD, exist_ok=True)
    col = L.collection('MG08')
    M = {
        'steel': L.make_material('M_steel', L.make_texture('t_gunmetal', (84, 86, 84), TEXD, pattern='metal', grime=0.6, wear=0.5, seed=61), roughness=0.5, metallic=0.6),
        'green': L.make_material('M_green', L.make_texture('t_sledgreen', (72, 78, 60), TEXD, pattern='metal', grime=0.8, wear=0.6, seed=62), roughness=0.8),
        'brass': L.make_material('M_brass', L.make_texture('t_brass', (150, 120, 60), TEXD, pattern='metal', grime=0.5, wear=0.4, seed=63), roughness=0.5, metallic=0.5),
        'canvas': L.make_material('M_canvas', L.make_texture('t_belt', (130, 120, 92), TEXD, pattern='canvas', grime=0.7, seed=64), roughness=0.9),
        'wood': L.make_material('M_wood', L.make_texture('t_wood', (110, 80, 52), TEXD, pattern='wood', grime=0.6, seed=65), roughness=0.8),
    }
    parts = {}   # name -> (object, bone)

    def mk(name, bone, fn):
        mb = L.MeshBuilder(name)
        fn(mb)
        parts[name] = (mb.build(col), bone)

    z0 = BORE
    # ---- recoil group (receiver, barrel, jacket, feed, grips) : bone Gun, origin at trunnion (0,0,0), bore on Y
    def receiver(mb):
        mb.box((0, -0.330, 0.0), (0.100, 0.450, 0.140), M['steel'])
        mb.box((0, -0.330, 0.085), (0.080, 0.440, 0.030), M['steel'])            # top cover
        mb.box((0, -0.560, 0.0), (0.110, 0.010, 0.150), M['steel'])               # back plate
        mb.box((0.058, -0.330, -0.010), (0.016, 0.400, 0.090), M['steel'])        # lock side plate R
        mb.box((-0.092, -0.350, 0.010), (0.080, 0.150, 0.130), M['steel'])        # feed block L
        mb.box((-0.092, -0.350, 0.080), (0.060, 0.120, 0.025), M['steel'])        # feed cover
        mb.box((0, -0.150, 0.060), (0.024, 0.024, 0.050), M['steel'])             # rear sight base
        mb.box((0, -0.150, 0.092), (0.040, 0.018, 0.012), M['steel'])             # leaf
        mb.cylinder(V(0, -0.54, 0.0), V(0, -0.50, 0.0), 0.012, 0.012, M['brass'], 8)  # buffer cap
    mk('MG08_Receiver', 'Gun', receiver)

    def jacket(mb):
        mb.cylinder(V(0, -0.110, 0), V(0, 0.420, 0), 0.047, 0.047, M['steel'], 12)   # water jacket
        mb.cylinder(V(0, 0.420, 0), V(0, 0.440, 0), 0.047, 0.040, M['steel'], 12)    # front gland
        mb.cylinder(V(0, 0.440, 0), V(0, 0.560, 0), 0.016, 0.016, M['steel'], 8)     # barrel stub
        mb.cylinder(V(0, 0.500, 0), V(0, 0.620, 0), 0.032, 0.020, M['steel'], 10)    # muzzle booster cone
        mb.box((0, 0.505, 0.040), (0.008, 0.012, 0.028), M['steel'])                 # fore-sight
        mb.cylinder(V(0, 0.340, 0.047), V(0, 0.340, 0.066), 0.020, 0.018, M['brass'], 8)  # filler cap
        mb.cylinder(V(0, -0.050, -0.047), V(0, -0.050, -0.062), 0.010, 0.010, M['brass'], 6)  # drain
        for yy in (-0.08, 0.38):
            mb.box((0, yy, 0.0), (0.100, 0.014, 0.100), M['steel'])
    mk('MG08_Jacket', 'Gun', jacket)

    def grips(mb):
        for sx in (-1, 1):
            mb.cylinder(V(0.045 * sx, -0.590, -0.010), V(0.045 * sx, -0.600, 0.110), 0.011, 0.011, M['wood'], 8)
            mb.box((0.045 * sx, -0.600, 0.118), (0.040, 0.020, 0.012), M['steel'])
        mb.box((0, -0.585, 0.020), (0.090, 0.012, 0.016), M['steel'])               # thumb-trigger bar
        mb.box((0, -0.580, -0.030), (0.100, 0.040, 0.020), M['steel'])
    mk('MG08_SpadeGrips', 'Gun', grips)

    def hose(mb):
        pts = [V(0, 0.34, 0.066), V(0, 0.34, 0.15), V(0.10, 0.30, 0.12), V(0.22, 0.24, -0.10), V(0.30, 0.20, -0.30), V(0.33, 0.18, -0.36)]
        for a, b in zip(pts, pts[1:]):
            mb.cylinder(a, b, 0.010, 0.010, M['canvas'], 6)
    mk('MG08_SteamHose', 'Gun', hose)

    def belt(mb):
        # fabric belt: continuous chain of links from the feed block, hanging down into an ammunition box on the ground
        ze = 0.22 - z0
        pts = [V(-0.135, -0.350, 0.0), V(-0.185, -0.350, -0.03), V(-0.225, -0.350, ze * 0.35 - 0.03), V(-0.245, -0.350, ze * 0.7 - 0.01), V(-0.250, -0.350, ze)]
        for p0, p1 in zip(pts, pts[1:]):
            mb.box((p0 + p1) / 2, (0.040, 0.050, (p1 - p0).length), M['canvas'],
                   rot=(0, math.atan2(p1.x - p0.x, p1.z - p0.z) * -1, 0))
            mb.box((p0 + p1) / 2 + V(0.0, 0, 0), (0.014, 0.044, (p1 - p0).length * 0.6), M['brass'],
                   rot=(0, math.atan2(p1.x - p0.x, p1.z - p0.z) * -1, 0))
        mb.box((-0.250, -0.350, 0.11 - z0), (0.160, 0.110, 0.22), M['green'])         # ammunition box standing on the ground
    mk('MG08_Belt', 'Gun', belt)

    # ---- cocking lever (right) : bone Cocking, pivot (0.075,-0.30,0.03)
    def lever(mb):
        mb.cylinder(V(0.075, -0.30, 0.03), V(0.100, -0.30, 0.03), 0.010, 0.010, M['steel'], 6)
        mb.cylinder(V(0.100, -0.30, 0.03), V(0.100, -0.34, 0.12), 0.008, 0.008, M['steel'], 6)
        mb.cylinder(V(0.100, -0.34, 0.12), V(0.100, -0.34, 0.15), 0.014, 0.014, M['wood'], 8)
    mk('MG08_CockingLever', 'Cocking', lever)

    # ---- cradle: trunnion yoke, elevating screw, bone Cradle (pivot = trunnion height)
    def cradle(mb):
        for sx in (-1, 1):
            mb.box((0.075 * sx, 0.0, -0.040), (0.016, 0.110, 0.150), M['green'])     # yoke cheeks
        mb.box((0, 0.0, -0.110), (0.150, 0.110, 0.020), M['green'])
        mb.cylinder(V(0, -0.30, -0.06), V(0, -0.05, -0.10), 0.014, 0.014, M['steel'], 8)  # elevating screw
        mb.cylinder(V(0.028, -0.32, -0.06), V(-0.028, -0.32, -0.06), 0.040, 0.040, M['steel'], 12)  # hand-wheel
    mk('MG08_Cradle', 'Cradle', cradle)

    # ---- traverse head
    def traverse(mb):
        mb.cylinder(V(0, 0, -0.130), V(0, 0, -0.100), 0.085, 0.085, M['green'], 12)
        mb.box((0, -0.12, -0.115), (0.040, 0.220, 0.020), M['green'])
        mb.box((0.085, 0.0, -0.125), (0.040, 0.010, 0.030), M['steel'])
    mk('MG08_TraverseHead', 'Traverse', traverse)

    # ---- sled base (bone Mount)
    def sled(mb):
        for sx in (-1, 1):
            mb.box((0.150 * sx, -0.05, 0.015), (0.040, 0.860, 0.030), M['green'])    # runners
            mb.box((0.150 * sx, 0.390, 0.030), (0.040, 0.100, 0.020), M['green'], rot=(RAD(-25), 0, 0))
        mb.box((0, -0.05, 0.034), (0.340, 0.050, 0.014), M['green'])
        mb.box((0, 0.30, 0.034), (0.340, 0.050, 0.014), M['green'])
        mb.box((0, -0.42, 0.034), (0.340, 0.050, 0.014), M['green'])
        # pillar: central column from base to traverse head
        mb.cylinder(V(0, 0, 0.034), V(0, 0, z0 - 0.130), 0.045, 0.040, M['green'], 10)
        mb.box((0, -0.18, 0.120), (0.040, 0.360, 0.040), M['green'], rot=(RAD(-12), 0, 0))  # rear brace
        mb.box((0, -0.40, 0.034), (0.050, 0.060, 0.080), M['steel'])                  # seat / trail plate
    mk('MG08_Sled', 'Mount', sled)

    def leg(sx):
        def fn(mb):
            a = V(0.045 * sx, 0.10, 0.300); b = V(0.320 * sx, 0.60, 0.020)
            mb.cylinder(a, b, 0.016, 0.014, M['green'], 8)
            mb.box(b + V(0, 0, -0.010), (0.060, 0.080, 0.016), M['steel'])            # foot
            mb.cylinder(a + V(-0.02 * sx, 0, 0), a + V(0.03 * sx, 0, 0), 0.020, 0.020, M['steel'], 8)  # hinge
        return fn
    mk('MG08_Leg_L', 'Leg_L', leg(-1))
    mk('MG08_Leg_R', 'Leg_R', leg(1))

    def can(mb):
        mb.cylinder(V(0.33, 0.18, 0.020), V(0.33, 0.18, 0.300), 0.095, 0.095, M['steel'], 12)
        mb.cylinder(V(0.33, 0.18, 0.300), V(0.33, 0.18, 0.325), 0.050, 0.040, M['brass'], 10)
    mk('MG08_WaterCan', 'Mount', can)

    # ---- shift gun-group parts up to bore height (they're authored at trunnion origin)
    zshift = {'Gun': z0, 'Cocking': z0, 'Cradle': z0, 'Traverse': z0}
    for name, (o, bone) in parts.items():
        if bone in zshift:
            for v in o.data.vertices:
                v.co.z += z0
    # ---- armature
    ad = bpy.data.armatures.new('MG08_Rig')
    arm = bpy.data.objects.new('MG08_Rig', ad)
    col.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')

    def bone(n, head, tail, parent=None):
        b = ad.edit_bones.new(n); b.head = head; b.tail = tail
        if parent: b.parent = ad.edit_bones[parent]
        return b
    bone('Mount', (0, 0, 0), (0, 0.2, 0))
    bone('Traverse', (0, 0, z0 - 0.1), (0, 0.15, z0 - 0.1), 'Mount')
    bone('Cradle', (0, 0, z0), (0, 0.15, z0), 'Traverse')
    bone('Gun', (0, -0.10, z0), (0, 0.25, z0), 'Cradle')
    bone('Cocking', (0.075, -0.30, z0 + 0.03), (0.075, -0.20, z0 + 0.03), 'Cradle')
    bone('Leg_L', (-0.045, 0.10, 0.30), (-0.045, 0.30, 0.20), 'Mount')
    bone('Leg_R', (0.045, 0.10, 0.30), (0.045, 0.30, 0.20), 'Mount')
    bpy.ops.object.mode_set(mode='OBJECT')
    meshes = []
    for name, (o, bn) in parts.items():
        vg = o.vertex_groups.new(name=bn)
        vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = arm
        o.parent = arm
        meshes.append(o)
    att = []
    for n, p in (('ATT_Muzzle', (0, 0.62, z0)), ('ATT_Eject', (0.06, -0.30, z0 + 0.02)), ('ATT_Belt_In', (-0.15, -0.35, z0)),
                 ('ATT_Grip_Handles', (0, -0.60, z0 + 0.05)), ('ATT_Carry_Front', (0, 0.62, 0.03)), ('ATT_Carry_Rear', (0, -0.42, 0.06))):
        att.append(L.empty(n, p, parent=arm, col=col))
    colb = L.collision_box('COL_MG08', (0.05, 0.0, 0.25), (0.75, 1.30, 0.50), parent=arm, col=col)
    bpy.context.view_layer.update()
    L.bake_vertex_ao(meshes, samples=16, max_dist=0.15, strength=0.8)

    # ---- animation
    bpy.context.view_layer.objects.active = arm
    arm.animation_data_create()

    def new_action(name, end):
        a = bpy.data.actions.new(name)
        arm.animation_data.action = a
        a.frame_start, a.frame_end = 0, end
        for pb in arm.pose.bones:
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)

    def keyb(name, frame, rot=(0, 0, 0), loc=(0, 0, 0)):
        pb = arm.pose.bones[name]
        pb.rotation_quaternion = Euler((RAD(rot[0]), RAD(rot[1]), RAD(rot[2]))).to_quaternion()
        pb.location = loc
        pb.keyframe_insert('rotation_quaternion', frame=frame)
        pb.keyframe_insert('location', frame=frame)

    def all_rest(frame):
        for pb in arm.pose.bones:
            keyb(pb.name, frame)

    new_action('Fire_Cycle', 3)       # ~600 rpm
    all_rest(0)
    keyb('Gun', 1, loc=(0, -0.020, 0)); keyb('Cocking', 1, loc=(0, -0.020, 0)); keyb('Gun', 3); keyb('Cocking', 3)
    new_action('Cocking', 30)
    all_rest(0)
    for f, a in ((6, 0), (14, 75), (20, 75), (28, 0), (30, 0)):
        keyb('Cocking', f, rot=(-a, 0, 0))
    for f, y in ((8, 0), (14, -0.03), (20, -0.03), (26, 0), (30, 0)):
        keyb('Gun', f, loc=(0, y, 0))
    new_action('Legs_Fold', 24)
    all_rest(0)
    for f, a in ((0, 0), (24, 160)):
        keyb('Leg_L', f, rot=(a, 0, 0)); keyb('Leg_R', f, rot=(a, 0, 0))
    new_action('Elevate_Up', 30); all_rest(0)
    for f, a in ((0, 0), (15, -12), (30, 0)): keyb('Cradle', f, rot=(a, 0, 0))
    new_action('Elevate_Down', 30); all_rest(0)
    for f, a in ((0, 0), (15, 8), (30, 0)): keyb('Cradle', f, rot=(a, 0, 0))
    new_action('Traverse_Left', 40); all_rest(0)
    for f, a in ((0, 0), (20, 15), (40, 0)): keyb('Traverse', f, rot=(0, 0, a))
    new_action('Traverse_Right', 40); all_rest(0)
    for f, a in ((0, 0), (20, -15), (40, 0)): keyb('Traverse', f, rot=(0, 0, a))
    arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    L.export_fbx(os.path.join(OUT, 'MG08.fbx'), [arm] + meshes + att + [colb], with_anim=True)
    print('TRIANGLES', L.triangle_count(meshes))
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print('BOUNDS', tuple(round(v, 3) for v in (mx - mn)), 'ymin/ymax', round(mn.y, 3), round(mx.y, 3))
    if preview:
        colb.hide_render = True
        L.render_preview(os.path.join(OUT, 'previews', 'mg08.png'), meshes, size=(900, 500),
                         views=(('side', (1.0, 0.0, 0.1)), ('q34', (0.8, 0.7, 0.4))), dist_mult=2.2)


if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
    main('--preview' in sys.argv)
