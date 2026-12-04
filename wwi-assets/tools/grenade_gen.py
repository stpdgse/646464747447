"""Hand-grenade generator (Mills No.5 and Stielhandgranate 15). Axes: grenade stands upright on Z, origin at the base, lever/handle toward +Y."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
import wwi_lib as L  # noqa: E402
RAD = math.radians


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


def build(kind, out_dir, fbx_name, preview=False):
    L.reset_scene()
    tex = os.path.join(out_dir, 'textures'); os.makedirs(tex, exist_ok=True)
    col = L.collection(fbx_name)
    mk = lambda n, rgb, **k: L.make_material('M_' + n, L.make_texture('t_' + n, rgb, tex, **k), roughness=k.get('r', 0.7))
    M = {'iron': mk('gren_iron', (58, 58, 54), pattern='metal', grime=0.8, wear=0.6, seed=81),
         'steel': mk('gren_steel', (96, 96, 92), pattern='metal', grime=0.6, wear=0.5, seed=82),
         'brass': mk('gren_brass', (150, 120, 60), pattern='metal', grime=0.5, wear=0.4, seed=83),
         'wood': mk('gren_wood', (120, 90, 58), pattern='wood', grime=0.6, seed=84),
         'tin': mk('gren_tin', (92, 96, 78), pattern='metal', grime=0.8, wear=0.6, seed=85),
         'cord': mk('gren_cord', (170, 160, 130), pattern='canvas', grime=0.5, seed=86)}
    parts = {}

    def part(name, bone, fn):
        mb = L.MeshBuilder(name); fn(mb); parts[name] = (mb.build(col), bone)

    if kind == 'mills':
        # No.5 Mk I: cast-iron body ~95 mm high, 61 mm dia, 24 grooved segments; striker lever on side; base plug; fuze head.
        def body(mb):
            prof = [(0.000, 0.022), (0.006, 0.0285), (0.020, 0.0305), (0.075, 0.0305), (0.088, 0.027), (0.095, 0.020)]
            rings = []
            for z, r in prof:
                rings.append([V(r * math.cos(RAD(a)), r * math.sin(RAD(a)), z) for a in range(0, 360, 30)])
            mb.tube_ring_frame(rings, M['iron'], flat=False)
            for k in range(12):                                     # serrations: raised ribs on the casting
                a = RAD(k * 30 + 15)
                mb.box((0.0305 * math.cos(a), 0.0305 * math.sin(a), 0.048), (0.004, 0.004, 0.050), M['iron'], rot=(0, 0, a))
            mb.cylinder(V(0, 0, 0.0), V(0, 0, 0.004), 0.016, 0.016, M['brass'], 10)     # base plug
            mb.cylinder(V(0, 0, 0.095), V(0, 0, 0.108), 0.015, 0.012, M['steel'], 10)  # fuze head
        part('Mills_Body', 'Root', body)
        def lever(mb):
            mb.box((0.0, 0.034, 0.052), (0.020, 0.005, 0.098), M['steel'])             # spoon lies on the body (+Y)
            mb.box((0.0, 0.029, 0.102), (0.020, 0.020, 0.012), M['steel'])
            mb.cylinder(V(0, 0.022, 0.104), V(0, 0.034, 0.104), 0.0045, 0.0045, M['steel'], 6)  # hinge
        part('Mills_Lever', 'Lever', lever)
        def pin(mb):
            mb.cylinder(V(-0.014, 0.0, 0.103), V(0.014, 0.0, 0.103), 0.0022, 0.0022, M['brass'], 6)
            mb.cylinder(V(0.014, 0.0, 0.103), V(0.014, 0.0, 0.112), 0.0022, 0.0022, M['brass'], 6)
            mb.cylinder(V(0.014, 0.0, 0.112), V(0.026, 0.0, 0.112), 0.0022, 0.0022, M['brass'], 6)   # pull ring
        part('Mills_Pin', 'Pin', pin)
        bones = [('Root', (0, 0, 0), (0, 0, 0.05), None), ('Lever', (0, 0.022, 0.104), (0, 0.034, 0.104), 'Root'), ('Pin', (0.014, 0, 0.103), (0.026, 0, 0.103), 'Root')]
        top = 0.112; radius = 0.0305
    else:
        # Stielhandgranate 15: tin canister head (72 mm dia x ~100 mm), wooden handle to 250 mm total, pull cord from base of handle.
        def head(mb):
            mb.cylinder(V(0, 0, 0.150), V(0, 0, 0.250), 0.036, 0.036, M['tin'], 14, flat=False)
            mb.cylinder(V(0, 0, 0.246), V(0, 0, 0.252), 0.030, 0.030, M['steel'], 14)
            for zz in (0.158, 0.200, 0.242):
                mb.cylinder(V(0, 0, zz), V(0, 0, zz + 0.004), 0.0375, 0.0375, M['iron'], 14)        # rolled seam bands
            mb.cylinder(V(0, 0, 0.140), V(0, 0, 0.150), 0.020, 0.030, M['iron'], 12)                 # head-to-handle collar
        part('Stiel_Head', 'Root', head)
        def handle(mb):
            mb.cylinder(V(0, 0, 0.000), V(0, 0, 0.145), 0.0135, 0.0135, M['wood'], 10, flat=False)
            mb.cylinder(V(0, 0, 0.000), V(0, 0, 0.012), 0.0175, 0.0155, M['brass'], 10)               # base cap
        part('Stiel_Handle', 'Root', handle)
        def cord(mb):
            mb.cylinder(V(0, 0, -0.002), V(0, 0, -0.050), 0.0028, 0.0028, M['cord'], 6)
            mb.cylinder(V(0, 0, -0.050), V(0, 0, -0.056), 0.0075, 0.0075, M['brass'], 8)              # porcelain-style bead
        part('Stiel_Cord', 'Cord', cord)
        bones = [('Root', (0, 0, 0), (0, 0, 0.1), None), ('Cord', (0, 0, 0), (0, 0, -0.05), 'Root')]
        top = 0.252; radius = 0.037

    arm_d = bpy.data.armatures.new(fbx_name + '_Rig'); arm = bpy.data.objects.new(fbx_name + '_Rig', arm_d)
    col.objects.link(arm); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    for n, h, t, p in bones:
        b = arm_d.edit_bones.new(n); b.head = h; b.tail = t
        if p: b.parent = arm_d.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    meshes = []
    for name, (o, bn) in parts.items():
        o.vertex_groups.new(name=bn).add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = arm; o.parent = arm; meshes.append(o)
    att = [L.empty('ATT_Hand_Grip', (0, 0, top * 0.45), parent=arm, col=col), L.empty('ATT_Fuze', (0, 0, top), parent=arm, col=col)]
    colb = L.collision_box('COL_Grenade', (0, 0, top / 2), (radius * 2, radius * 2, top), parent=arm, col=col)
    bpy.context.view_layer.update()
    L.bake_vertex_ao(meshes, samples=16, max_dist=0.05, strength=0.8)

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
    if kind == 'mills':
        new_action('Pin_Pull', 20); all_rest(0)
        for f, x in ((0, 0), (8, 0), (20, 0.06)): keyb('Pin', f, loc=(x, 0, 0))
        new_action('Lever_Release', 30); all_rest(0)                     # spoon swings off the body after the throw
        for f, a in ((0, 0), (6, 0), (14, 100), (30, 100)): keyb('Lever', f, rot=(a, 0, 0))
        new_action('Fuze_Burn', 30); all_rest(0)                          # ~4-5 s fuse, tiny shake used as a cue
        for f, a in ((0, 0), (10, 1.0), (20, -1.0), (30, 0)): keyb('Root', f, rot=(0, a, 0))
    else:
        new_action('Cord_Pull', 20); all_rest(0)
        for f, z in ((0, 0), (8, 0), (20, -0.10)): keyb('Cord', f, loc=(0, 0, z))
        new_action('Fuze_Burn', 30); all_rest(0)
        for f, a in ((0, 0), (10, 1.0), (20, -1.0), (30, 0)): keyb('Root', f, rot=(0, a, 0))
    new_action('Throw_Tumble', 30); all_rest(0)
    for f, a in ((0, 0), (30, 540)): keyb('Root', f, rot=(a, 0, 0))
    arm.animation_data.action = None
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    L.export_fbx(os.path.join(out_dir, fbx_name + '.fbx'), [arm] + meshes + att + [colb], with_anim=True)
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print('TRIANGLES', L.triangle_count(meshes), 'BOUNDS', tuple(round(v, 3) for v in (mx - mn)), 'zmin', round(mn.z, 3))
    if preview:
        colb.hide_render = True
        L.render_preview(os.path.join(out_dir, 'previews', fbx_name.lower() + '.png'), meshes, size=(700, 700),
                         views=(('q34', (0.8, -0.9, 0.35)),), dist_mult=2.6)
