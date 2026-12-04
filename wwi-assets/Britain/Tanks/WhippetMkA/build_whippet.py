"""British Medium Mark A Whippet: low rhomboid tracks, fixed rear fighting compartment, 4 Hotchkiss MGs, animated tracks/hatches/doors.
Run: /opt/venvs/wwi/bin/python -I build_whippet.py [--preview]    Output: export/Whippet_MkA.fbx
Axes +Y front, +X right, Z up. Reuses helpers from the Mark IV script."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
sys.path.insert(0, os.path.join(HERE, '..', 'MarkIV'))
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
import wwi_lib as L  # noqa: E402
import build_mark_iv as B  # noqa: E402
from build_mark_iv import V, Loop, rounded_path, densify, rivets  # noqa: E402

OUT = os.path.join(HERE, 'export'); TEXD = os.path.join(OUT, 'textures'); RAD = math.radians
B.OUT, B.TEXD = OUT, TEXD
HW = 0.92                         # hull half width
TX0, TX1 = 0.94, 1.31             # track band; outer width 2.62 (cited)
PITCH, PT = 0.17, 0.02
CORNERS = [(2.55, 0.0), (-2.45, 0.0), (-3.05, 0.55), (-2.60, 1.20), (2.35, 1.20), (3.05, 0.45)]


def mats():
    def m(key, rgb, **kw):
        rough = kw.pop('rough', 0.9); met = kw.pop('metal', 0.0)
        return L.make_material('M_' + key, L.make_texture('t_' + key, rgb, TEXD, **kw), roughness=rough, metallic=met)
    return {'hull': m('wh_hull', (100, 102, 84), pattern='metal', grime=0.85, mud=0.8, streak=0.7, seed=71, wear=0.5, panel_lines=4),
            'track': m('wh_track', (86, 72, 60), pattern='metal', grime=0.9, mud=0.9, seed=72, wear=0.6),
            'steel': m('wh_steel', (78, 78, 74), pattern='metal', grime=0.7, mud=0.2, seed=73, wear=0.5, rough=0.5, metal=0.6),
            'slit': m('wh_slit', (28, 28, 26), pattern=None, grime=0.3, mud=0.0, seed=74),
            'wood': m('wh_wood', (112, 84, 58), pattern='wood', grime=0.8, mud=0.5, seed=75)}


def build(preview=False):
    T = B.Tank('Whippet'); M = mats(); T.M = M; T.col = L.collection('Whippet')
    T.bone('Hull', (0, 0, 0.8), parent=None, length=0.5)
    path = Loop(densify(rounded_path(CORNERS, r=0.35)))
    n = int(round(path.len / PITCH)); pitch = path.len / n
    print(f'path {path.len:.2f} plates {n} pitch {pitch:.3f}')

    mb, bn = T.part('Hull', 'Hull')
    mb.box((0, 0, 0.62), (2 * HW, 5.5, 0.55), M['hull'])                                          # lower hull between tracks
    mb.polygon_prism([(0.20, 0.90), (0.20, 1.62), (2.55, 1.62), (2.95, 1.25), (2.95, 0.90)], -HW, HW, M['hull'], plane='YZ')  # engine bay (front)
    mb.polygon_prism([(-2.85, 0.90), (-2.85, 2.05), (-2.55, 2.45), (-1.70, 2.74), (0.15, 2.74), (0.35, 2.45), (0.35, 0.90)], -0.85, 0.85, M['hull'], plane='YZ')  # fighting compartment
    mb.polygon_prism([(-2.85, 0.90), (-2.85, 1.20), (-0.0, 1.20), (-0.0, 0.90)], -HW, HW, M['hull'], plane='YZ')
    for sg in (-1, 1):
        for z in (1.10, 1.40, 1.70, 2.00, 2.30):
            rivets(mb, M['steel'], (sg * 0.852, -2.5, z), (sg * 0.852, 0.2, z), 22, (sg, 0, 0))
        for yy in (0.8, 1.6, 2.4):
            mb.box((sg * 0.45, yy, 1.63), (0.40, 0.30, 0.03), M['steel'])                            # engine louvres
    for x0 in (-0.5, 0.0, 0.5):
        mb.box((x0, 2.97, 1.18), (0.20, 0.03, 0.05), M['slit'])
    for sx in (-0.3, 0.3):
        mb.box((sx, 2.90, 1.45), (0.08, 0.06, 0.08), M['steel'])                                    # radiator caps
    for sg in (-1, 1):
        mb.cylinder((sg * 0.6, 3.00, 0.95), (sg * 0.6, 3.15, 0.95), 0.04, 0.04, M['steel'], segs=8)  # tow eyes
    mb.cylinder((0.60, -2.6, 2.20), (0.60, -2.0, 2.20), 0.07, 0.07, M['steel'], segs=10)             # silencer
    T.commit(mb, bn)

    spr = V(-2.50, 0.30)
    for sg, side in ((-1, 'L'), (1, 'R')):
        mb, bn = T.part(f'Frame_{side}', 'Hull')
        xs0, xs1 = sorted((sg * TX0, sg * TX1)); N = len(path.p)
        for i in range(0, N, 6):
            q0, _, _ = path.frame(path.s[i], -0.14); q1, _, _ = path.frame(path.s[(i + 6) % N], -0.14)
            d = q1 - q0
            if d.length < 1e-4: continue
            c = (q0 + q1) / 2
            mb.box(((xs0 + xs1) / 2, c.x, c.y), (TX1 - TX0 - 0.03, d.length + 0.01, 0.22), M['hull'], rot=(math.atan2(d.y, d.x), 0, 0))
        for yy in (-1.6, -0.6, 0.4, 1.4, 2.0):
            ox = sg * (TX1 + 0.01)
            mb.cylinder((ox, yy, 0.14), (ox + sg * 0.03, yy, 0.14), 0.11, 0.11, M['steel'], segs=12)
        T.commit(mb, bn)
        T.bone(f'Sprocket_{side}', (sg * (TX1 + 0.03), spr.x, spr.y), parent='Hull')
        mb, bn = T.part(f'Sprocket_{side}', f'Sprocket_{side}')
        ox = sg * (TX1 + 0.03)
        mb.cylinder((ox, spr.x, spr.y), (ox + sg * 0.05, spr.x, spr.y), 0.28, 0.28, M['steel'], segs=16)
        for k in range(8):
            a = k * math.pi / 4
            mb.box((ox + sg * 0.06, spr.x + 0.24 * math.cos(a), spr.y + 0.24 * math.sin(a)), (0.03, 0.08, 0.08), M['hull'], rot=(a, 0, 0))
        T.commit(mb, bn)

    rest = {}
    for sg, side in ((-1, 'L'), (1, 'R')):
        mb, _ = T.part(f'Tracks_{side}', 'Hull'); xc = sg * (TX0 + TX1) / 2
        for k in range(n):
            q, ang, _ = path.frame(k * pitch, -PT); rest[(side, k)] = (q, ang)
            T.bone(f'Plate_{side}{k:02d}', (xc, q.x, q.y), parent='Hull', length=0.05)
            v0 = len(mb.bm.verts)
            mb.box((0, 0, 0), (0.37, pitch - 0.004, 0.04), M['track'])
            mb.box((0, 0, 0.028), (0.35, 0.026, 0.024), M['track'])
            mb.bm.verts.ensure_lookup_table(); rm = Euler((ang, 0, 0)).to_matrix(); xf = Vector((xc, q.x, q.y))
            for v in mb.bm.verts[v0:]: v.co = rm @ v.co + xf
        T.parts.append((mb.build(T.col), ('PLATES', side)))

    # four Hotchkiss MGs (front, left, right, rear), hatch, rear door
    mgs = {'MG_F': ((0.30, 0.38, 2.20), (0, 1, 0)), 'MG_B': ((-0.30, -2.84, 2.05), (0, -1, 0)),
           'MG_L': ((-0.86, -1.30, 2.20), (-1, 0, 0)), 'MG_R': ((0.86, -1.30, 2.20), (1, 0, 0))}
    for nm, (p, d) in mgs.items():
        T.bone(nm, p, parent='Hull'); mb, bn = T.part(nm, nm); p = V(p); d = V(d)
        mb.cylinder(p - d * 0.02, p + d * 0.06, 0.07, 0.07, M['steel'], segs=12, flat=False)
        mb.cylinder(p + d * 0.06, p + d * 0.70, 0.032, 0.032, M['steel'], segs=10, flat=False)
        mb.cylinder(p + d * 0.70, p + d * 0.85, 0.011, 0.011, M['steel'], segs=8, flat=False)
        mb.box(p - d * 0.20, (0.05 if abs(d.y) < .5 else .22, 0.22 if abs(d.y) < .5 else .05, 0.10), M['steel'])
        T.commit(mb, bn)
    T.bone('Hatch', (0, -1.0, 2.74), parent='Hull'); mb, bn = T.part('Hatch', 'Hatch')
    mb.box((0, -0.55, 2.76), (0.60, 0.60, 0.04), M['hull']); mb.box((0, -0.55, 2.79), (0.18, 0.18, 0.02), M['steel']); T.commit(mb, bn)
    T.bone('Door_Rear', (-0.30, -2.86, 0.95), parent='Hull'); mb, bn = T.part('Door_Rear', 'Door_Rear')
    mb.box((0.0, -2.88, 1.55), (0.60, 0.04, 1.20), M['hull']); mb.box((0.22, -2.91, 1.55), (0.08, 0.03, 0.05), M['steel']); T.commit(mb, bn)
    T.bone('Beam', (0, -1.5, 2.80), parent='Hull'); mb, bn = T.part('Unditching_Beam', 'Beam')
    mb.box((0, -1.2, 2.82), (0.20, 1.6, 0.16), M['wood']); T.commit(mb, bn)

    ad = bpy.data.armatures.new('Whippet_Rig'); arm = bpy.data.objects.new('Whippet_Rig', ad)
    T.col.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for nm in T.order:
        _, h, t = T.hierarchy[nm]; b = ad.edit_bones.new(nm); b.head, b.tail, b.roll = h, t, 0.0; eb[nm] = b
    for nm in T.order:
        if T.hierarchy[nm][0]: eb[nm].parent = eb[T.hierarchy[nm][0]]
    bpy.ops.object.mode_set(mode='OBJECT')
    objs = []
    for ob, bone in T.parts:
        if isinstance(bone, tuple):
            heads = {k: T.hierarchy[k][1] for k in T.order if k.startswith(f'Plate_{bone[1]}')}; g = {}
            for v in ob.data.vertices: g.setdefault(min(heads, key=lambda k: (heads[k] - v.co).length_squared), []).append(v.index)
            for k, idx in g.items(): ob.vertex_groups.new(name=k).add(idx, 1.0, 'REPLACE')
        else:
            ob.vertex_groups.new(name=bone).add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
        mod = ob.modifiers.new('Armature', 'ARMATURE'); mod.object = arm; ob.parent = arm; objs.append(ob)
    cols = [L.collision_box('COL_Hull', (0, 0, 1.4), (1.9, 5.8, 2.7), parent=arm, col=T.col)]
    for sg, s in ((-1, 'L'), (1, 'R')): cols.append(L.collision_box(f'COL_Track_{s}', (sg * 1.125, 0, 0.6), (0.4, 6.1, 1.2), parent=arm, col=T.col))
    att = [L.empty(a, p, parent=arm, col=T.col) for a, p in (('ATT_Muzzle_F', (0.30, 1.23, 2.20)), ('ATT_Muzzle_B', (-0.30, -3.69, 2.05)),
           ('ATT_Muzzle_L', (-1.71, -1.30, 2.20)), ('ATT_Muzzle_R', (1.71, -1.30, 2.20)), ('ATT_Exhaust', (0.6, -2.6, 2.20)),
           ('ATT_Engine_Smoke', (0, 1.5, 1.65)), ('ATT_Driver', (-0.3, -0.2, 2.2)), ('ATT_Commander', (0.3, -0.2, 2.2)),
           ('ATT_Camera_Chase', (0, -9, 4)), ('ATT_Dust_L', (-1.125, -3.0, 0.1)), ('ATT_Dust_R', (1.125, -3.0, 0.1)))]
    bpy.context.view_layer.update()
    L.bake_vertex_ao(objs, samples=10, max_dist=0.5, strength=0.8)

    arm.animation_data_create()
    for pb in arm.pose.bones: pb.rotation_mode = 'XYZ'
    def reset():
        for pb in arm.pose.bones: pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0)
    def new_action(nm, end):
        a = bpy.data.actions.new(nm); arm.animation_data.action = a; a.frame_start, a.frame_end = 0, end; reset()
    def kb(nm, f, loc=None, rot=None):
        pb = arm.pose.bones[nm]
        if loc is not None: pb.location = loc; pb.keyframe_insert('location', frame=f)
        if rot is not None: pb.rotation_euler = rot; pb.keyframe_insert('rotation_euler', frame=f)
    def track_clip(nm, sides, nfr=12):
        new_action(nm, nfr)
        for f in range(nfr + 1):
            t = pitch * f / nfr
            for s in sides:
                for k in range(n):
                    q0, a0 = rest[(s, k)]; q, ang, _ = path.frame(k * pitch + t, -PT)
                    d = (ang - a0 + math.pi) % (2 * math.pi) - math.pi
                    kb(f'Plate_{s}{k:02d}', f, loc=(0, q.x - q0.x, q.y - q0.y), rot=(d, 0, 0))
                kb(f'Sprocket_{s}', f, rot=(-(t / 0.28), 0, 0))
    track_clip('Track_Drive', ('L', 'R')); track_clip('Track_L', ('L',)); track_clip('Track_R', ('R',))
    for nm, seq in (('Hatches_Open', ((0, 0.0), (20, 1.0), (30, 1.0))), ('Hatches_Close', ((0, 1.0), (20, 0.0), (30, 0.0)))):
        new_action(nm, 30)
        for f, k in seq:
            kb('Hatch', f, rot=(RAD(-100) * k, 0, 0)); kb('Door_Rear', f, rot=(0, 0, RAD(-105) * k))
    new_action('Gun_Recoil', 20)
    for f, k in ((0, 0.0), (2, 1.0), (10, 0.3), (20, 0.0)):
        for g, (p, d) in mgs.items(): kb(g, f, loc=tuple(-0.03 * k * c for c in d))
    new_action('Engine_Idle', 12)
    for f, a in ((0, 0.0), (3, 0.25), (6, 0.0), (9, -0.25), (12, 0.0)):
        kb('Hull', f, loc=(0, 0, 0.004 * (f % 6 == 3)), rot=(RAD(0.48 * a), RAD(0.40 * a), 0))
    arm.animation_data.action = None; reset()
    print('TRIANGLES', L.triangle_count(objs), 'BONES', len(arm.pose.bones))
    L.export_fbx(os.path.join(OUT, 'Whippet_MkA.fbx'), [arm] + objs + att + cols, with_anim=True)
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print('BOUNDS', tuple(round(v, 2) for v in (mx - mn)))
    if preview:
        for c in cols: c.hide_render = True
        os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
        L.render_preview(os.path.join(OUT, 'previews', 'whippet.png'), objs, size=(900, 520), views=(('q34', (0.9, 0.8, 0.35)), ('side', (1.0, 0.0, 0.1))), dist_mult=2.7)


if __name__ == '__main__':
    os.makedirs(TEXD, exist_ok=True); build('--preview' in sys.argv)
