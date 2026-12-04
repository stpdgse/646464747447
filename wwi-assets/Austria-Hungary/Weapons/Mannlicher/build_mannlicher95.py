"""Standalone Mannlicher M1895 (Austria-Hungary, 1895-1918): stock, barrel/receiver, animated bolt, sling. Run: python -I build_mannlicher95.py [--preview]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
sys.path.insert(0, HERE); 
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
import wwi_lib as L  # noqa: E402
import mannlicher95  # noqa: E402

OUT = os.path.join(HERE, 'export')
TEXD = os.path.join(OUT, 'textures')


def main(preview=False):
    L.reset_scene()
    os.makedirs(TEXD, exist_ok=True)
    col = L.collection('Mannlicher')
    M = {
        'wood': L.make_material('M_wood', L.make_texture('t_wood', (126, 90, 58), TEXD, pattern='wood', grime=0.6, seed=48), roughness=0.8),
        'steel': L.make_material('M_steel', L.make_texture('t_gunmetal', (96, 98, 96), TEXD, pattern='metal', grime=0.6, wear=0.5, seed=52), roughness=0.5, metallic=0.6),
        'leather': L.make_material('M_leather', L.make_texture('t_leather', (112, 80, 54), TEXD, pattern='canvas', grime=0.8, wear=0.5, seed=42), roughness=0.7),
    }
    parts = mannlicher95.build_all(M, col)
    # armature: Rifle (root) + Rifle_Bolt
    arm_data = bpy.data.armatures.new('Mannlicher_Rig')
    arm = bpy.data.objects.new('Mannlicher_Rig', arm_data)
    col.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    r = arm_data.edit_bones.new('Rifle'); r.head = (0, 0, 0); r.tail = (0, 0.2, 0)
    b = arm_data.edit_bones.new('Rifle_Bolt'); b.head = (0, -0.07, 0.022); b.tail = (0, 0.03, 0.022); b.parent = r
    bpy.ops.object.mode_set(mode='OBJECT')
    for name, o in parts.items():
        bone = 'Rifle_Bolt' if name == 'Mannlicher_Bolt' else 'Rifle'
        vg = o.vertex_groups.new(name=bone)
        vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = arm
        o.parent = arm
    # sockets
    att = []
    for n, p in (('ATT_Muzzle', mannlicher95.MUZZLE), ('ATT_Grip_R', mannlicher95.GRIP_R), ('ATT_Grip_L', mannlicher95.GRIP_L), ('ATT_Butt', mannlicher95.BUTT),
                 ('ATT_Sling_Front', Vector((0.03, 0.66, -0.025))), ('ATT_Eject', Vector((0.03, -0.02, 0.04)))):
        e = L.empty(n, p, parent=arm, col=col)
        att.append(e)
    colb = L.collision_box('COL_Rifle', (0, 0.336, -0.01), (0.07, 1.282, 0.24), parent=arm, col=col)
    meshes = list(parts.values())
    bpy.context.view_layer.update()
    L.bake_vertex_ao(meshes, samples=16, max_dist=0.08, strength=0.8)
    # clips
    RAD = math.radians
    bpy.context.view_layer.objects.active = arm
    arm.animation_data_create()

    def new_action(name, end):
        a = bpy.data.actions.new(name)
        arm.animation_data.action = a
        a.frame_start, a.frame_end = 0, end
        for pb in arm.pose.bones:
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
        return a

    def key(frame, raise_=0.0, pull=0.0, recoil=0.0):
        bolt, rif = arm.pose.bones['Rifle_Bolt'], arm.pose.bones['Rifle']
        bolt.rotation_quaternion = Euler((0, RAD(-raise_), 0)).to_quaternion()
        bolt.location = (0, -pull, 0)
        rif.location = (0, -recoil, 0)
        for pb in (bolt, rif):
            pb.keyframe_insert('rotation_quaternion', frame=frame)
            pb.keyframe_insert('location', frame=frame)
    new_action('Bolt_Cycle', 48)
    for f, rs, pl in ((0, 0, 0), (8, 90, 0), (22, 90, 0.095), (28, 90, 0.095), (38, 90, 0), (44, 0, 0), (48, 0, 0)):
        key(f, rs, pl)
    new_action('Fire_Recoil', 12)
    for f, rc in ((0, 0), (1, 0.030), (3, 0.012), (6, 0.003), (12, 0)):
        key(f, 0, 0, rc)
    arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    L.export_fbx(os.path.join(OUT, 'Mannlicher.fbx'), [arm] + meshes + att + [colb], with_anim=True)
    print('TRIANGLES', L.triangle_count(meshes))
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print('BOUNDS', tuple(round(v, 3) for v in (mx - mn)))
    if preview:
        colb.hide_render = True
        L.render_preview(os.path.join(OUT, 'previews', 'mannlicher95.png'), meshes, size=(900, 500),
                         views=(('side', (1.0, 0.0, 0.1)), ('q34', (0.8, 0.7, 0.4))), dist_mult=2.2)


if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
    main('--preview' in sys.argv)
