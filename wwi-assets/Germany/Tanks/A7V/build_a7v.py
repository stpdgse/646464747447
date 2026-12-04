"""A7V: hull, 57 mm gun, six MG ports, 3x2 sprung bogies of 10 road wheels, animated Holt-type tracks. Run: python -I build_a7v.py [--preview]
Axes: +Y front, +X right, Z up, 1 unit = 1 m. Bones +Y aligned zero roll (pose axes == world axes)."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'Britain', 'Tanks', 'MarkIV'))
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
import wwi_lib as L  # noqa: E402
import build_mark_iv as MK  # noqa: E402

OUT = os.path.join(HERE, 'export'); TEXD = os.path.join(OUT, 'textures'); RAD = math.radians
V = MK.V
CORNERS = [(2.70, 0.0), (-2.70, 0.0), (-3.25, 0.55), (-2.70, 1.15), (2.70, 1.15), (3.30, 0.55)]
TX0, TX1 = 0.95, 1.45
HW = 1.52
PITCH = 0.20; PT = 0.025
SPR = V(-2.70, 0.55); IDL = V(2.70, 0.55)


def mats():
    def m(key, rgb, **kw):
        rough = kw.pop('rough', 0.9); met = kw.pop('metal', 0.0)
        return L.make_material('M_' + key, L.make_texture('t_' + key, rgb, TEXD, **kw), roughness=rough, metallic=met)
    return {'hull': m('a7vgrey', (92, 94, 86), pattern='metal', grime=0.85, mud=0.85, streak=0.7, seed=101, wear=0.5, panel_lines=4),
            'track': m('a7vtrack', (84, 72, 62), pattern='metal', grime=0.9, mud=0.9, seed=102, wear=0.6),
            'steel': m('a7vsteel', (74, 74, 70), pattern='metal', grime=0.7, mud=0.2, seed=103, wear=0.5, rough=0.5, metal=0.6),
            'slit': m('a7vslit', (26, 26, 24), pattern=None, grime=0.3, seed=104),
            'cross': m('a7vcross', (210, 206, 190), pattern=None, grime=0.4, seed=105)}


def build(preview=False):
    T = MK.Tank('A7V'); T.col = L.collection('A7V'); T.M = M = mats()
    T.bone('Hull', (0, 0, 1.2), parent=None, length=0.5)
    path = MK.Loop(MK.densify(MK.rounded_path(CORNERS, r=0.45)))
    n = int(round(path.len / PITCH)); pitch = path.len / n
    print(f'path {path.len:.2f} m, {n} plates/side, pitch {pitch:.3f}')
    # ---- hull (side profile through full width) + superstructure
    mb, bn = T.part('Hull', 'Hull')
    mb.polygon_prism([(-3.40, 0.55), (-3.40, 1.60), (-2.50, 2.35), (2.00, 2.35), (3.65, 1.75), (3.65, 0.55)], -HW, HW, M['hull'], plane='YZ')
    mb.polygon_prism([(-1.40, 2.35), (-1.40, 2.65), (1.20, 2.65), (1.55, 2.35)], -1.00, 1.00, M['hull'], plane='YZ')                 # raised roof / fighting-compartment
    mb.polygon_prism([(-0.55, 2.65), (-0.55, 3.25), (0.65, 3.25), (0.90, 2.65)], -0.55, 0.55, M['hull'], plane='YZ')                  # cupola drum
    for sx in (-0.35, 0.0, 0.35):
        mb.box((sx, 0.92, 3.05), (0.16, 0.03, 0.05), M['slit'])                                                                     # cupola vision slits
    for sg in (-1, 1):
        mb.box((sg * 0.58, 0.05, 3.05), (0.03, 0.2, 0.05), M['slit'])
        for z in (0.95, 1.30, 1.65, 2.00):
            MK.rivets(mb, M['steel'], (sg * (HW + 0.003), -3.2, z), (sg * (HW + 0.003), 3.4, z), 40, (sg, 0, 0), size=0.04)
        for yy in (-1.8, -0.2, 1.4):                                                                                                # MG ports on the sides
            mb.box((sg * (HW + 0.01), yy, 1.80), (0.04, 0.26, 0.26), M['steel'])
            mb.box((sg * (HW + 0.025), yy, 1.80), (0.02, 0.10, 0.10), M['slit'])
        mb.box((sg * (HW + 0.01), 2.75, 1.60), (0.02, 0.5, 0.35), M['cross'])                                                         # white-edged Balkenkreuz panel hint
    for sx in (-0.7, 0.7):                                                                                                         # rear MG ports
        mb.box((sx, -3.42, 1.70), (0.26, 0.06, 0.26), M['steel']); mb.box((sx, -3.44, 1.70), (0.10, 0.03, 0.10), M['slit'])
    for yy in (-2.9, -2.3, -1.7):
        mb.box((0, yy, 2.36), (1.8, 0.14, 0.03), M['steel'])                                                                       # engine deck stiffeners
    mb.cylinder((0.8, -2.9, 2.40), (0.8, -3.3, 2.40), 0.07, 0.07, M['steel'], segs=8)                                              # exhaust
    mb.box((0, 3.66, 1.00), (2.40, 0.06, 0.60), M['hull'])                                                                          # lower nose plate
    for sg in (-1, 1):
        mb.cylinder((sg * 0.9, 3.70, 0.85), (sg * 0.9, 3.90, 0.85), 0.06, 0.06, M['steel'], segs=8)                                 # tow eyes
    T.commit(mb, bn)
    # frames + bogies + sprockets/idlers
    for sg, side in ((-1, 'L'), (1, 'R')):
        mb, bn = T.part(f'Frame_{side}', 'Hull')
        xc = sg * (TX0 + TX1) / 2
        mb.box((sg * (TX0 - 0.015), 0.0, 0.62), (0.03, 5.8, 0.80), M['hull'])
        for g in (-1.75, 0.0, 1.75):                                                           # 3 bogies x 5 axles x 2 wheels
            mb.box((xc, g, 0.45), (0.46, 1.38, 0.06), M['steel'])                               # bogie frame
            for k in range(5):
                yy = g + (k - 2) * 0.30
                for dx in (-0.13, 0.13):
                    mb.cylinder((xc + dx - 0.04, yy, 0.19), (xc + dx + 0.04, yy, 0.19), 0.16, 0.16, M['steel'], segs=12)
            mb.cylinder((xc, g, 0.62), (xc, g, 0.80), 0.03, 0.03, M['steel'], segs=8)             # spring column
        T.commit(mb, bn)
        for nm, c, r in (('Sprocket', SPR, 0.36), ('Idler', IDL, 0.36)):
            T.bone(f'{nm}_{side}', (xc, c.x, c.y), parent='Hull')
            mb, bn = T.part(f'{nm}_{side}', f'{nm}_{side}')
            mb.cylinder((xc - 0.22, c.x, c.y), (xc + 0.22, c.x, c.y), r, r, M['steel'], segs=18)
            for k in range(8):
                a = k * math.tau / 8
                mb.box((xc, c.x + 0.27 * math.cos(a), c.y + 0.27 * math.sin(a)), (0.50, 0.06, 0.06), M['hull'], rot=(a, 0, 0))
            T.commit(mb, bn)
    plate_rest = {}
    for sg, side in ((-1, 'L'), (1, 'R')):
        mb, _ = T.part(f'Tracks_{side}', 'Hull')
        xc = sg * (TX0 + TX1) / 2
        for k in range(n):
            q, ang, nrm = path.frame(k * pitch, -PT)
            plate_rest[(side, k)] = (q, ang)
            T.bone(f'Plate_{side}{k:02d}', (xc, q.x, q.y), parent='Hull', length=0.05)
            v0 = len(mb.bm.verts)
            mb.box((0, 0, 0), (0.50, pitch - 0.004, 0.035), M['track'])
            mb.box((0, 0, 0.026), (0.46, 0.030, 0.024), M['track'])
            mb.bm.verts.ensure_lookup_table()
            rot = Euler((ang, 0, 0)).to_matrix(); xf = Vector((xc, q.x, q.y))
            for v in mb.bm.verts[v0:]:
                v.co = rot @ v.co + xf
        T.parts.append((mb.build(T.col), ('PLATES', side)))
    # ---- 57 mm gun at the front
    gz = 1.50
    T.bone('Gun', (0, 3.55, gz), parent='Hull')
    mb, bn = T.part('Gun', 'Gun')
    mb.box((0, 3.62, gz), (0.50, 0.14, 0.50), M['steel'])
    mb.cylinder((0, 3.55, gz), (0, 4.40, gz), 0.045, 0.036, M['steel'], segs=12, flat=False)     # barrel (~1.4 m beyond the plate, estimated)
    mb.cylinder((0, 4.36, gz), (0, 4.42, gz), 0.050, 0.050, M['steel'], segs=10, flat=False)
    mb.box((0, 3.25, gz), (0.20, 0.50, 0.24), M['steel'])
    T.commit(mb, bn)
    # cupola hatches + rear door
    for sg, side in ((-1, 'L'), (1, 'R')):
        T.bone(f'Cupola_{side}', (sg * 0.45, 0.05, 3.27), parent='Hull')
        mb, bn = T.part(f'Cupola_{side}', f'Cupola_{side}')
        mb.box((sg * 0.22, 0.05, 3.28), (0.44, 0.60, 0.04), M['hull'])
        mb.box((sg * 0.22, 0.05, 3.30), (0.12, 0.12, 0.02), M['steel'])
        T.commit(mb, bn)
    T.bone('Door_Rear', (-0.40, -3.43, 0.80), parent='Hull')
    mb, bn = T.part('Door_Rear', 'Door_Rear')
    mb.box((0.0, -3.44, 1.40), (0.80, 0.04, 1.20), M['hull'])
    mb.box((0.30, -3.47, 1.40), (0.08, 0.03, 0.06), M['steel'])
    T.commit(mb, bn)
    # ---- assemble
    ad = bpy.data.armatures.new('A7V_Rig'); arm = bpy.data.objects.new('A7V_Rig', ad)
    T.col.objects.link(arm); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT'); eb = {}
    for nm in T.order:
        par, head, tail = T.hierarchy[nm]; b = ad.edit_bones.new(nm); b.head, b.tail, b.roll = head, tail, 0.0; eb[nm] = b
    for nm in T.order:
        if T.hierarchy[nm][0]: eb[nm].parent = eb[T.hierarchy[nm][0]]
    bpy.ops.object.mode_set(mode='OBJECT')
    objs = []
    for ob, bone in T.parts:
        if isinstance(bone, tuple):
            side = bone[1]
            heads = {nm: T.hierarchy[nm][1] for nm in T.order if nm.startswith(f'Plate_{side}')}
            groups = {}
            for v in ob.data.vertices:
                best = min(heads, key=lambda nm: (heads[nm] - v.co).length_squared)
                groups.setdefault(best, []).append(v.index)
            for nm, idx in groups.items():
                ob.vertex_groups.new(name=nm).add(idx, 1.0, 'REPLACE')
        else:
            ob.vertex_groups.new(name=bone).add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
        ob.modifiers.new('Armature', 'ARMATURE').object = arm; ob.parent = arm; objs.append(ob)
    cols = [L.collision_box('COL_Hull', (0, 0.1, 1.6), (3.04, 7.0, 2.2), parent=arm, col=T.col)]
    for sg, side in ((-1, 'L'), (1, 'R')):
        cols.append(L.collision_box(f'COL_Track_{side}', (sg * 1.2, 0, 0.6), (0.5, 6.4, 1.2), parent=arm, col=T.col))
    att = [L.empty(nm, p, parent=arm, col=T.col) for nm, p in (
        ('ATT_Muzzle_Gun', (0, 4.42, gz)), ('ATT_Muzzle_MG_L', (-1.56, 0.0, 1.8)), ('ATT_Muzzle_MG_R', (1.56, 0.0, 1.8)),
        ('ATT_Muzzle_MG_Rear', (0, -3.44, 1.7)), ('ATT_Exhaust', (0.8, -3.3, 2.4)), ('ATT_Engine_Smoke', (0, -2.2, 2.5)),
        ('ATT_Commander', (0, 0.05, 3.25)), ('ATT_Camera_Chase', (0, -9.0, 4.5)), ('ATT_Dust_L', (-1.2, -3.0, 0.1)),
        ('ATT_Dust_R', (1.2, -3.0, 0.1)), ('ATT_Hit_Fire_Fuel', (0, -1.0, 1.0)), ('ATT_Shell_Eject', (0.4, 3.3, gz)))]
    bpy.context.view_layer.update()
    L.bake_vertex_ao(objs, samples=10, max_dist=0.6, strength=0.8)
    arm.animation_data_create()
    for pb in arm.pose.bones: pb.rotation_mode = 'XYZ'

    def reset():
        for pb in arm.pose.bones: pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0)

    def new_action(name, end):
        a = bpy.data.actions.new(name); arm.animation_data.action = a; a.frame_start, a.frame_end = 0, end; reset()

    def kb(nm, f, loc=None, rot=None):
        pb = arm.pose.bones[nm]
        if loc is not None: pb.location = loc; pb.keyframe_insert('location', frame=f)
        if rot is not None: pb.rotation_euler = rot; pb.keyframe_insert('rotation_euler', frame=f)

    def track_clip(name, sides, nfr=12):
        new_action(name, nfr)
        for f in range(nfr + 1):
            t = pitch * f / nfr
            for side in sides:
                for k in range(n):
                    q0, a0 = plate_rest[(side, k)]
                    q, ang, _ = path.frame(k * pitch + t, -PT)
                    d = (ang - a0 + math.pi) % math.tau - math.pi
                    kb(f'Plate_{side}{k:02d}', f, loc=(0, q.x - q0.x, q.y - q0.y), rot=(d, 0, 0))
                kb(f'Sprocket_{side}', f, rot=(-(t / 0.36), 0, 0)); kb(f'Idler_{side}', f, rot=(-(t / 0.36), 0, 0))
    track_clip('Track_Drive', ('L', 'R')); track_clip('Track_L', ('L',)); track_clip('Track_R', ('R',))
    for nm, seq in (('Hatches_Open', ((0, 0.0), (20, 1.0), (30, 1.0))), ('Hatches_Close', ((0, 1.0), (20, 0.0), (30, 0.0)))):
        new_action(nm, 30)
        for f, k in seq:
            kb('Cupola_L', f, rot=(0, RAD(-100) * k, 0)); kb('Cupola_R', f, rot=(0, RAD(100) * k, 0)); kb('Door_Rear', f, rot=(0, 0, RAD(-105) * k))
    new_action('Gun_Recoil', 18)
    for f, k in ((0, 0.0), (2, 1.0), (9, 0.3), (18, 0.0)): kb('Gun', f, loc=(0, -0.25 * k, 0))
    new_action('Engine_Idle', 12)
    for f, a in ((0, 0.0), (3, 0.25), (6, 0.0), (9, -0.25), (12, 0.0)):
        kb('Hull', f, loc=(0, 0, 0.004 * (1 if f % 6 == 3 else 0)), rot=(RAD(0.2 * a), RAD(0.2 * a), 0))
    arm.animation_data.action = None; reset()
    print(f'parts {len(objs)} bones {len(arm.pose.bones)} TRIANGLES {L.triangle_count(objs)}')
    L.export_fbx(os.path.join(OUT, 'A7V.fbx'), [arm] + objs + att + cols, with_anim=True)
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print(f'BOUNDS x {mx.x - mn.x:.3f} y {mx.y - mn.y:.3f} z {mx.z - mn.z:.3f} zmin {mn.z:.3f}')
    if preview:
        for c in cols: c.hide_render = True
        os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
        L.render_preview(os.path.join(OUT, 'previews', 'a7v.png'), objs, size=(900, 520),
                         views=(('q34', (0.9, 0.8, 0.35)), ('side', (1.0, 0.0, 0.1)), ('top', (0.0, 0.1, 1.0))), dist_mult=2.7)


if __name__ == '__main__':
    os.makedirs(TEXD, exist_ok=True)
    build('--preview' in sys.argv)
