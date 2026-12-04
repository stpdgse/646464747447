"""Parametric WWI pole-trail field gun with shield (used by 77 mm FK 96 n.A. and QF 18-pounder).
Frame: ground z=0, +Y front (muzzle), +X right. Rig (bones +Y aligned, zero roll => pose axes == world axes):
Carriage > Wheel_L, Wheel_R, Upper (traverse about Z) > Cradle (elevation about X at the trunnions) > Barrel (recoil along Y) > Breech (sliding wedge along X)."""
import os, math
import bpy
from mathutils import Vector, Euler
import wwi_lib as L

RAD = math.radians


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


def build(P, out_dir, preview=False):
    texd = os.path.join(out_dir, 'textures'); os.makedirs(texd, exist_ok=True)
    L.reset_scene(); col = L.collection(P['name'])

    def m(key, rgb, **kw):
        rough = kw.pop('rough', 0.9); met = kw.pop('metal', 0.0)
        return L.make_material('M_' + key, L.make_texture('t_' + key, rgb, texd, **kw), roughness=rough, metallic=met)
    M = {'paint': m(P['name'] + '_paint', P['paint'], pattern='metal', grime=0.85, mud=0.8, streak=0.6, seed=P['seed'], wear=0.5, panel_lines=2),
         'steel': m(P['name'] + '_steel', (70, 70, 66), pattern='metal', grime=0.7, mud=0.2, seed=P['seed'] + 1, wear=0.5, rough=0.5, metal=0.6),
         'wood': m(P['name'] + '_wood', (118, 90, 60), pattern='wood', grime=0.8, mud=0.7, seed=P['seed'] + 2),
         'tyre': m(P['name'] + '_tyre', (64, 60, 54), pattern='metal', grime=0.9, mud=0.9, seed=P['seed'] + 3, wear=0.6),
         'brass': m(P['name'] + '_brass', (146, 118, 66), pattern='metal', grime=0.6, seed=P['seed'] + 4, metal=0.6)}
    AZ, TZ, WR = P['axle_z'], P['trunnion_z'], P['wheel_r']
    parts = []
    hier = {}
    order = []

    def bone(n, head, parent, length=0.15):
        hier[n] = (parent, V(head), V(head) + V(0, length, 0)); order.append(n)

    def mk(name, bn):
        return L.MeshBuilder(name), bn

    def done(mb, bn):
        parts.append((mb.build(col), bn))

    bone('Carriage', (0, 0, AZ), None, 0.3)
    for sg, s in ((-1, 'L'), (1, 'R')):
        bone(f'Wheel_{s}', (sg * P['track'] / 2, 0, AZ), 'Carriage')
    bone('Upper', (0, 0, AZ), 'Carriage')
    bone('Cradle', (0, 0, TZ), 'Upper')
    bone('Barrel', (0, P['breech_y'], TZ), 'Cradle')
    bone('Breech', (0, P['breech_y'], TZ), 'Barrel', 0.1)

    # carriage: axle, trail (pole), spade, lunette
    mb, bn = mk('Carriage', 'Carriage')
    mb.cylinder((-P['track'] / 2 + 0.05, 0, AZ), (P['track'] / 2 - 0.05, 0, AZ), 0.035, 0.035, M['steel'], segs=10)
    mb.box((0, -0.05, AZ + 0.02), (0.30, 0.50, 0.12), M['paint'])                          # axle bed
    tl = P['trail']
    if P.get('box_trail'):                                                                   # single box-section trail (e.g. French 75)
        s0, s1 = V(0, -0.15, AZ - 0.02), V(0, -tl, 0.18)
        mid = (s0 + s1) / 2; ln = (s1 - s0).length; ang = math.atan2(s1.z - s0.z, s1.y - s0.y)
        mb.box(tuple(mid), (0.18, ln, 0.16), M['paint'], rot=(ang, 0, 0), taper=(0.7, 1.0))
        mb.box(tuple(mid + V(0, 0.2, 0.09)), (0.12, ln * 0.5, 0.03), M['steel'], rot=(ang, 0, 0))
    else:
        mb.cylinder((0, -0.15, AZ - 0.02), (0, -tl, 0.18), 0.075, 0.050, M['paint'], segs=8)     # pole trail
    mb.box((0, -tl, 0.10), (0.34, 0.12, 0.20), M['steel'], rot=(RAD(-20), 0, 0))              # spade
    mb.cylinder((0, -tl - 0.02, 0.22), (0, -tl - 0.14, 0.26), 0.030, 0.026, M['steel'], segs=8)   # lunette eye
    for sg in (-1, 1):
        mb.box((sg * (P['track'] / 2 - 0.12), 0.05, AZ + 0.08), (0.05, 0.55, 0.06), M['paint'])   # axle seats
    done(mb, bn)
    # wheels
    for sg, s in ((-1, 'L'), (1, 'R')):
        mb, bn = mk(f'Wheel_{s}', f'Wheel_{s}')
        x = sg * P['track'] / 2; ww = 0.075
        rt = WR - 0.010; tl_ = 2 * math.pi * rt / 36 * 1.04
        for k in range(36):                                                                           # iron tyre (ring segments)
            a = k * math.tau / 36
            mb.box(V(x, rt * math.cos(a), AZ + rt * math.sin(a)), (ww, tl_, 0.020), M['tyre'], rot=(a + math.pi / 2, 0, 0))
        nseg = 28; rr = WR - 0.028; seglen = 2 * math.pi * rr / nseg * 1.04
        for k in range(nseg):                                                                         # wooden felloe ring (segments)
            a = k * math.tau / nseg
            mb.box(V(x, rr * math.cos(a), AZ + rr * math.sin(a)), (0.070, seglen, 0.044), M['wood'], rot=(a + math.pi / 2, 0, 0))
        mb.cylinder((x - 0.040, 0, AZ), (x + 0.040, 0, AZ), 0.075, 0.075, M['steel'], segs=12)             # hub
        r_in, r_out = 0.07, WR - 0.045
        for k in range(12):                                                                           # spokes
            a = k * math.tau / 12; rm = (r_in + r_out) / 2
            mb.box(V(x, rm * math.cos(a), AZ + rm * math.sin(a)), (0.040, r_out - r_in, 0.034), M['wood'], rot=(a, 0, 0))
        done(mb, bn)
    # shield (Upper)
    mb, bn = mk('Shield', 'Upper')
    sw, sh = P['shield_w'], P['shield_h']
    mb.box((0, 0.20, TZ + sh / 2 - 0.12), (sw, 0.012, sh), M['paint'])
    mb.box((0, 0.20, TZ + sh - 0.12 + 0.03), (sw * 0.60, 0.012, 0.06), M['paint'])                           # upper fold plate
    for sg in (-1, 1):
        mb.box((sg * (sw / 2 - 0.01), 0.17, TZ + sh / 2 - 0.12), (0.012, 0.07, sh), M['paint'])            # side flanges
        mb.box((sg * (sw / 2 + 0.10), 0.00, TZ - 0.12), (0.34, 0.30, 0.020), M['wood'])                    # crew seats
        mb.box((sg * (sw / 2 + 0.10), -0.15, TZ - 0.20), (0.34, 0.020, 0.16), M['paint'])
    mb.box((0, 0.20, TZ + 0.02), (0.26, 0.016, 0.20), M['steel'])                                           # gun port plate
    done(mb, bn)
    # cradle + elevating gear
    mb, bn = mk('Cradle', 'Cradle')
    for sg in (-1, 1):
        mb.cylinder((sg * 0.20, 0, TZ), (sg * 0.30, 0, TZ), 0.040, 0.040, M['steel'], segs=10)               # trunnions
        mb.box((sg * 0.12, 0.10, TZ - 0.04), (0.045, 0.60, 0.10), M['paint'])                               # cradle slides
    mb.cylinder((0, 0.55, TZ - 0.15), (0, -0.10, TZ - 0.15), 0.085, 0.085, M['paint'], segs=12)             # recoil cylinder under the barrel
    mb.cylinder((0.30, -0.25, TZ - 0.18), (0.40, -0.25, TZ - 0.18), 0.075, 0.075, M['steel'], segs=10)      # elevating handwheel
    mb.box((0.30, -0.25, TZ - 0.30), (0.03, 0.03, 0.26), M['steel'])
    done(mb, bn)
    # barrel
    by, ml, cal = P['breech_y'], P['barrel'], P['calibre']
    mb, bn = mk('Barrel', 'Barrel')
    r0, r1 = cal * 1.9, cal * 1.2
    mb.cylinder((0, by, TZ), (0, by + 0.60 * ml, TZ), r0, r0 * 0.78, M['steel'], segs=16, flat=False)
    mb.cylinder((0, by + 0.60 * ml, TZ), (0, by + ml, TZ), r0 * 0.78, r1, M['steel'], segs=16, flat=False)
    mb.cylinder((0, by + ml - 0.06, TZ), (0, by + ml, TZ), r1 * 1.18, r1 * 1.18, M['steel'], segs=16, flat=False)   # muzzle swell
    mb.box((0, by - 0.05, TZ), (0.20, 0.12, 0.22), M['steel'])                                              # breech ring
    mb.box((0.20, by + 0.35, TZ + 0.10), (0.04, 0.50, 0.06), M['steel'])                                    # sight bracket
    mb.box((0.20, by + 0.60, TZ + 0.17), (0.035, 0.035, 0.12), M['brass'])
    done(mb, bn)
    # sliding breech wedge
    mb, bn = mk('Breech', 'Breech')
    mb.box((0, by - 0.12, TZ), (0.14, 0.10, 0.20), M['steel'])
    mb.box((0.10, by - 0.12, TZ), (0.10, 0.08, 0.06), M['steel'])
    mb.cylinder((0.14, by - 0.12, TZ), (0.22, by - 0.12, TZ), 0.014, 0.014, M['steel'], segs=8)
    done(mb, bn)

    # armature
    ad = bpy.data.armatures.new(P['name'] + '_Rig'); arm = bpy.data.objects.new(P['name'] + '_Rig', ad)
    col.objects.link(arm); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT'); eb = {}
    for n in order:
        par, h, t = hier[n]; b = ad.edit_bones.new(n); b.head, b.tail, b.roll = h, t, 0.0; eb[n] = b
    for n in order:
        if hier[n][0]: eb[n].parent = eb[hier[n][0]]
    bpy.ops.object.mode_set(mode='OBJECT')
    meshes = []
    for ob, bn in parts:
        ob.vertex_groups.new(name=bn).add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
        ob.modifiers.new('Armature', 'ARMATURE').object = arm; ob.parent = arm; meshes.append(ob)
    cols = [L.collision_box('COL_Gun', (0, -0.5, 0.75), (P['track'] + 0.2, 3.2, 1.5), parent=arm, col=col)]
    att = [L.empty(n, p, parent=arm, col=col) for n, p in (
        ('ATT_Muzzle', (0, by + ml, TZ)), ('ATT_Shell_Eject', (0, by - 0.2, TZ)), ('ATT_Crew_Seat_L', (-(P['shield_w'] / 2 + 0.10), 0, TZ - 0.1)),
        ('ATT_Crew_Seat_R', ((P['shield_w'] / 2 + 0.10), 0, TZ - 0.1)), ('ATT_Limber_Hook', (0, -tl - 0.14, 0.26)),
        ('ATT_Dust_L', (-P['track'] / 2, 0, 0.05)), ('ATT_Dust_R', (P['track'] / 2, 0, 0.05)), ('ATT_Gunner', (-0.7, -0.4, 0.0)))]
    bpy.context.view_layer.update()
    L.bake_vertex_ao(meshes, samples=10, max_dist=0.4, strength=0.8)
    # animation
    arm.animation_data_create()
    for pb in arm.pose.bones: pb.rotation_mode = 'XYZ'

    def reset():
        for pb in arm.pose.bones: pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0)

    def new_action(name, end):
        a = bpy.data.actions.new(name); arm.animation_data.action = a; a.frame_start, a.frame_end = 0, end; reset()

    def kb(n, f, loc=None, rot=None):
        pb = arm.pose.bones[n]
        if loc is not None: pb.location = loc; pb.keyframe_insert('location', frame=f)
        if rot is not None: pb.rotation_euler = rot; pb.keyframe_insert('rotation_euler', frame=f)

    def allrest(f):
        for pb in arm.pose.bones: kb(pb.name, f, loc=(0, 0, 0), rot=(0, 0, 0))
    rec = P['recoil']
    new_action('Fire_Recoil', 36); allrest(0)
    for f, k in ((0, 0), (3, 1.0), (14, 1.0), (30, 0.0), (36, 0.0)): kb('Barrel', f, loc=(0, -rec * k, 0), rot=(0, 0, 0))
    for f, k in ((0, 0), (2, 1), (10, 0.0), (36, 0)):                                       # carriage kick (small hop)
        kb('Carriage', f, loc=(0, -0.03 * k, 0.012 * k), rot=(0, 0, 0))
    new_action('Elevate_Up', 40); allrest(0)
    for f, a in ((0, 0), (20, P['elev_max']), (40, 0)): kb('Cradle', f, rot=(RAD(a), 0, 0))
    new_action('Elevate_Down', 40); allrest(0)
    for f, a in ((0, 0), (20, P['elev_min']), (40, 0)): kb('Cradle', f, rot=(RAD(a), 0, 0))
    new_action('Traverse_Left', 40); allrest(0)
    for f, a in ((0, 0), (20, P['traverse']), (40, 0)): kb('Upper', f, rot=(0, 0, RAD(a)))
    new_action('Traverse_Right', 40); allrest(0)
    for f, a in ((0, 0), (20, -P['traverse']), (40, 0)): kb('Upper', f, rot=(0, 0, RAD(-a * -1 * -1)))
    new_action('Breech_Open', 24); allrest(0)
    for f, x in ((0, 0), (12, 0.22), (24, 0.22)): kb('Breech', f, loc=(x, 0, 0), rot=(0, 0, 0))
    new_action('Breech_Close', 24); allrest(0)
    for f, x in ((0, 0.22), (12, 0), (24, 0)): kb('Breech', f, loc=(x, 0, 0), rot=(0, 0, 0))
    new_action('Wheels_Roll', 24); allrest(0)
    for f in (0, 12, 24):
        for s in 'LR': kb(f'Wheel_{s}', f, rot=(-math.tau * (f / 24) * 0.5, 0, 0))
    arm.animation_data.action = None; reset()
    print('PARTS', len(meshes), 'TRIANGLES', L.triangle_count(meshes))
    L.export_fbx(os.path.join(out_dir, P['fbx']), [arm] + meshes + att + cols, with_anim=True)
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print('BOUNDS x', round(mx.x - mn.x, 3), 'y', round(mx.y - mn.y, 3), 'z', round(mx.z - mn.z, 3), 'ymin', round(mn.y, 3), 'ymax', round(mx.y, 3))
    if preview:
        for c in cols: c.hide_render = True
        os.makedirs(os.path.join(out_dir, 'previews'), exist_ok=True)
        L.render_preview(os.path.join(out_dir, 'previews', P['name'].lower() + '.png'), meshes, size=(900, 520),
                         views=(('q34', (0.9, 0.8, 0.35)), ('side', (1.0, 0.0, 0.1)), ('rear', (0.5, -1.0, 0.3))), dist_mult=2.4)
