"""Re-import a character FBX; per clip report lowest/highest point of the skinned body mesh (floor penetration check)
and the evaluated bounding height at rest. Usage: pose_check.py <file.fbx> [mesh_name]"""
import sys
import bpy
from mathutils import Vector
path = sys.argv[-2] if len(sys.argv) > 2 and sys.argv[-1].endswith(('Body', 'Gew98_Stock')) else sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=path, use_anim=True, automatic_bone_orientation=False, ignore_leaf_bones=True)
sc = bpy.context.scene
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
meshes = [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith('COL_')]
dg = bpy.context.evaluated_depsgraph_get()
arm.animation_data_create()
def extent():
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    lo, hi = 1e9, -1e9
    for m in meshes:
        if m.name.startswith(('Head_02', 'Head_03', 'Headgear_Feld')):
            continue
        e = m.evaluated_get(dg)
        me = e.to_mesh()
        for v in me.vertices:
            z = (e.matrix_world @ v.co).z
            lo, hi = min(lo, z), max(hi, z)
        e.to_mesh_clear()
    return lo, hi
for act in sorted(bpy.data.actions, key=lambda a: a.name):
    arm.animation_data.action = act
    try: arm.animation_data.action_slot = act.slots[0]
    except Exception: pass
    r = act.frame_range
    worst, top = 1e9, -1e9
    for f in range(int(r[0]), int(r[1]) + 1, 4):
        sc.frame_set(f)
        lo, hi = extent()
        worst, top = min(worst, lo), max(top, hi)
    print(f'{act.name:32s} lowest z {worst:+.3f}  highest z {top:.3f}')
