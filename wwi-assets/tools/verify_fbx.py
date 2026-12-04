"""Re-import an exported FBX into a clean Blender and report what a Unity import would see.
Usage: verify_fbx.py <file.fbx>
Reports: object / bone hierarchy, triangle count, bounds, every animation clip (take) with frame range and which
bones it animates, and the world-space movement of selected parts per clip (proof the animation really drives meshes).
"""
import sys
import bpy
import numpy as np
from mathutils import Vector

path = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=path, use_anim=True, automatic_bone_orientation=False, ignore_leaf_bones=True)
sc = bpy.context.scene

arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
empties = [o for o in bpy.data.objects if o.type == 'EMPTY']
print(f'ARMATURES {len(arms)}  MESHES {len(meshes)}  EMPTIES {len(empties)}')
tris = 0
for m in meshes:
    m.data.calc_loop_triangles()
    tris += len(m.data.loop_triangles)
print('TOTAL TRIANGLES (incl. colliders):', tris)

for a in arms:
    print('ARMATURE', a.name, 'bones:', [b.name for b in a.data.bones])
    print(' root bones:', [b.name for b in a.data.bones if b.parent is None])

print('MESH PARENTING:')
for m in sorted(meshes, key=lambda o: o.name):
    print(f'  {m.name:24s} parent={m.parent.name if m.parent else None} type={m.parent_type} bone={m.parent_bone!r} '
          f'mats={[s.material.name for s in m.material_slots if s.material]}')
print('EMPTY PARENTING:', [(e.name, e.parent_bone) for e in empties][:20])

print('ACTIONS:')
for act in sorted(bpy.data.actions, key=lambda a: a.name):
    rng = act.frame_range
    bones = set()
    # Blender 5 layered actions: walk the channelbags
    try:
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    for fc in cb.fcurves:
                        if 'pose.bones["' in fc.data_path:
                            bones.add(fc.data_path.split('"')[1])
    except Exception as e:  # legacy
        for fc in getattr(act, 'fcurves', []):
            if 'pose.bones["' in fc.data_path:
                bones.add(fc.data_path.split('"')[1])
    print(f'  {act.name:22s} frames {rng[0]:.0f}-{rng[1]:.0f}  bones={sorted(bones)}')


def centre(ob):
    """Mean world position of up to 12 evenly spaced vertices (moves for any rotation, symmetric parts included)."""
    bpy.context.view_layer.update()
    vs = ob.data.vertices
    step = max(1, len(vs) // 12)
    pts = [ob.matrix_world @ vs[i].co for i in range(0, len(vs), step)]
    return sum(pts, Vector()) / len(pts)


# prove that animating moves the meshes
if arms:
    arm = arms[0]
    watch = ['Throttle_Lever', 'Wheel_R', 'Aileron_L', 'Aileron_R', 'Elevator_L', 'Elevator_R', 'Rudder', 'Control_Stick', 'Wheel_L', 'Propeller',
             'Tail_Skid', 'Fuselage', 'Aileron_UL', 'Aileron_LL', 'Aileron_UR', 'Aileron_LR',
             'MG08_Receiver', 'MG08_CockingLever', 'MG08_Cradle', 'MG08_Leg_L', 'MG08_TraverseHead']
    watch = [w for w in watch if w in bpy.data.objects]
    base = {}
    arm.animation_data_create()
    def pose_at(actname, frame):
        arm.animation_data.action = bpy.data.actions[actname]
        # FBX import in Blender 5 may need the slot assigned
        try:
            slots = bpy.data.actions[actname].slots
            if slots:
                arm.animation_data.action_slot = slots[0]
        except Exception:
            pass
        sc.frame_set(frame)
        bpy.context.view_layer.update()
    print('MOVEMENT PROOF (world-space centre shift in metres, neutral -> mid clip):')
    for clip in ('Control_Roll_Left', 'Control_Pitch_Up', 'Control_Yaw_Left', 'Throttle_Sweep', 'Gear_Compress',
                 'Prop_Spin', 'Wheels_Roll', 'Cocking', 'Legs_Fold', 'Elevate_Up', 'Traverse_Left', 'Fire_Cycle'):
        full = next((n for n in bpy.data.actions.keys() if n.endswith('|' + clip) or n == clip), None)
        if full is None:
            continue
        a = bpy.data.actions[full]
        clip_full = full
        pose_at(clip_full, int(a.frame_range[0]))
        c0 = {w: centre(bpy.data.objects[w]) for w in watch}
        mid = int((a.frame_range[0] + a.frame_range[1]) / 2) if clip not in ('Pose_Parked',) else int(a.frame_range[1])
        if clip == 'Prop_Spin':
            mid = 2
        if clip == 'Gear_Compress':
            mid = 8
        if clip == 'Wheels_Roll':
            mid = 3
        pose_at(clip_full, mid)
        moved = {w: (centre(bpy.data.objects[w]) - c0[w]).length for w in watch}
        print('  ', clip, {k: round(v, 3) for k, v in moved.items() if v > 1e-4})

mn = Vector((1e9,) * 3)
mx = Vector((-1e9,) * 3)
if arms:
    flight = next((a_ for n_, a_ in bpy.data.actions.items() if n_.endswith('Pose_Flight')), None)
    if flight:
        arms[0].animation_data.action = flight
        arms[0].animation_data.action_slot = flight.slots[0]
    sc.frame_set(1)
    bpy.context.view_layer.update()
for m in meshes:
    if m.name.startswith('COL_'):
        continue
    for c in m.bound_box:
        w = m.matrix_world @ Vector(c)
        mn = Vector(map(min, mn, w))
        mx = Vector(map(max, mx, w))
flight = next((a_ for n_, a_ in bpy.data.actions.items() if n_.endswith('Pose_Flight')), None)
parked = next((a_ for n_, a_ in bpy.data.actions.items() if n_.endswith('Pose_Parked')), None)
if arms and flight and parked:
    def at(act):
        arms[0].animation_data.action = act
        arms[0].animation_data.action_slot = act.slots[0]
        sc.frame_set(1)
        bpy.context.view_layer.update()
    at(flight)
    f_skid = centre(bpy.data.objects['Tail_Skid']); f_wheel = centre(bpy.data.objects['Wheel_L']); f_prop = centre(bpy.data.objects['Propeller'])
    at(parked)
    p_skid = centre(bpy.data.objects['Tail_Skid']); p_wheel = centre(bpy.data.objects['Wheel_L'])
    print('PARKED vs FLIGHT: tail skid z %.3f -> %.3f (ground z=0), wheel centre z %.3f -> %.3f' % (f_skid.z, p_skid.z, f_wheel.z, p_wheel.z))
print('REIMPORT BOUNDS (Blender axes after FBX import) size', tuple(round(v, 3) for v in (mx - mn)))
