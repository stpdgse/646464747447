"""German A7V Sturmpanzerwagen: box hull, 57 mm Maxim-Nordenfelt in front, 6 MGs, driver cupola, animated Holt-style tracks.
Run: /opt/venvs/wwi/bin/python -I build_a7v.py [--preview]    Output: export/A7V_MkA.fbx
Axes +Y front, +X right, Z up. Reuses helpers from the Mark IV script."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'Britain', 'Tanks', 'MarkIV'))
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
import wwi_lib as L  # noqa: E402
import build_mark_iv as B  # noqa: E402
from build_mark_iv import V, Loop, rounded_path, densify, rivets  # noqa: E402

OUT = os.path.join(HERE, 'export'); TEXD = os.path.join(OUT, 'textures'); RAD = math.radians
B.OUT, B.TEXD = OUT, TEXD
HW = 1.05
TX0, TX1 = 1.07, 1.55
PITCH, PT = 0.22, 0.025
CORNERS = [(3.05, 0.0), (-2.95, 0.0), (-3.40, 0.55), (-2.95, 1.15), (2.85, 1.15), (3.55, 0.50)]



def mats():
    def m(key, rgb, **kw):
        rough = kw.pop('rough', 0.9); met = kw.pop('metal', 0.0)
        return L.make_material('M_' + key, L.make_texture('t_' + key, rgb, TEXD, **kw), roughness=rough, metallic=met)
    return {'hull': m('a7v_hull', (110, 104, 84), pattern='metal', grime=0.85, mud=0.8, streak=0.7, seed=91, wear=0.5, panel_lines=3),
            'track': m('a7v_track', (86, 72, 60), pattern='metal', grime=0.9, mud=0.9, seed=92, wear=0.6),
            'steel': m('a7v_steel', (78, 78, 74), pattern='metal', grime=0.7, mud=0.2, seed=93, wear=0.5, rough=0.5, metal=0.6),
            'slit': m('a7v_slit', (28, 28, 26), pattern=None, grime=0.3, mud=0.0, seed=94)}


def build(preview=False):
    T = B.Tank('A7V'); M = mats(); T.M = M; T.col = L.collection('A7V')
    T.bone('Hull', (0, 0, 0.9), parent=None, length=0.5)
    path = Loop(densify(rounded_path(CORNERS, r=0.40)))
    n = int(round(path.len / PITCH)); pitch = path.len / n
    print(f'path {path.len:.2f} plates {n} pitch {pitch:.3f}')
    mb, bn = T.part('Hull', 'Hull')
    mb.box((0, 0, 0.80), (2 * HW, 6.3, 0.60), M['hull'])                                                      # lower hull
    # upper body: wide box with sloping front (gun) and rear, half width 1.45
    mb.polygon_prism([(-3.60, 1.15), (-3.60, 2.35), (-3.0, 2.55), (-0.2, 2.55), (1.2, 2.55), (2.2, 2.30), (3.00, 1.55), (3.30, 1.15)], -1.45, 1.45, M['hull'], plane='YZ')
    mb.polygon_prism([(-0.6, 2.55), (-0.6, 3.05), (0.3, 3.05), (0.9, 2.55)], -0.60, 0.60, M['hull'], plane='YZ')    # raised roof / engine hood
    mb.polygon_prism([(0.9, 2.55), (0.9, 3.30), (2.0, 3.30), (2.2, 2.55)], -0.55, 0.55, M['hull'], plane='YZ')      # driver/commander cupola, top z = 3.30
    for sx in (-0.30, 0.0, 0.30): mb.box((sx, 2.0, 3.12), (0.18, 0.03, 0.05), M['slit'])
    for sg in (-1, 1):
        for z in (1.30, 1.65, 2.00, 2.35):
            rivets(mb, M['steel'], (sg * 1.452, -3.2, z), (sg * 1.452, 2.0, z), 28, (sg, 0, 0))
        for yy in (-2.4, -1.2, 0.0, 1.2):
            mb.box((sg * 1.455, yy, 1.75), (0.03, 0.40, 0.08), M['slit'])                                       # MG ports (decor)
    for z in (1.3, 1.6, 1.9, 2.2): rivets(mb, M['steel'], (-1.4, -3.62, z), (1.4, -3.62, z), 26, (0, -1, 0))
    for sg in (-1, 1):
        mb.cylinder((sg * 0.9, 3.35, 1.0), (sg * 0.9, 3.65, 1.0), 0.07, 0.07, M['steel'], segs=8)
        mb.cylinder((sg * 0.5, -3.3, 2.5), (sg * 0.5, -2.2, 2.5), 0.08, 0.08, M['steel'], segs=10)              # exhausts
    T.commit(mb, bn)
    spr = V(-2.95, 0.55)
    for sg, side in ((-1, 'L'), (1, 'R')):
        mb, bn = T.part(f'Frame_{side}', 'Hull')
        xs0, xs1 = sorted((sg * TX0, sg * TX1)); N = len(path.p)
        for i in range(0, N, 6):
            q0, _, _ = path.frame(path.s[i], -0.16); q1, _, _ = path.frame(path.s[(i + 6) % N], -0.16)
            d = q1 - q0
            if d.length < 1e-4: continue
            c = (q0 + q1) / 2
            mb.box(((xs0 + xs1) / 2, c.x, c.y), (TX1 - TX0 - 0.03, d.length + 0.01, 0.24), M['hull'], rot=(math.atan2(d.y, d.x), 0, 0))
        for yy in [-2.5 + 0.55 * k for k in range(10)]:                                                         # 9 pairs of bogie wheels
            ox = sg * (TX1 - 0.03)
            mb.cylinder((ox, yy, 0.17), (ox + sg * 0.03, yy, 0.17), 0.15, 0.15, M['steel'], segs=12)
        T.commit(mb, bn)
        T.bone(f'Sprocket_{side}', (sg * (TX1 - 0.06), spr.x, spr.y), parent='Hull')
        mb, bn = T.part(f'Sprocket_{side}', f'Sprocket_{side}'); ox = sg * (TX1 - 0.06)
        mb.cylinder((ox, spr.x, spr.y), (ox + sg * 0.05, spr.x, spr.y), 0.36, 0.36, M['steel'], segs=18)
        for k in range(10):
            a = k * math.pi / 5
            mb.box((ox + sg * 0.045, spr.x + 0.31 * math.cos(a), spr.y + 0.31 * math.sin(a)), (0.03, 0.08, 0.08), M['hull'], rot=(a, 0, 0))
        T.commit(mb, bn)
    rest = {}
    for sg, side in ((-1, 'L'), (1, 'R')):
        mb, _ = T.part(f'Tracks_{side}', 'Hull'); xc = sg * (TX0 + TX1) / 2
        for k in range(n):
            q, ang, _ = path.frame(k * pitch, -PT); rest[(side, k)] = (q, ang)
            T.bone(f'Plate_{side}{k:02d}', (xc, q.x, q.y), parent='Hull', length=0.05)
            v0 = len(mb.bm.verts)
            mb.box((0, 0, 0), (0.47, pitch - 0.005, 0.05), M['track']); mb.box((0, 0, 0.036), (0.45, 0.03, 0.03), M['track'])
            mb.bm.verts.ensure_lookup_table(); rm = Euler((ang, 0, 0)).to_matrix(); xf = Vector((xc, q.x, q.y))
            for v in mb.bm.verts[v0:]: v.co = rm @ v.co + xf
        T.parts.append((mb.build(T.col), ('PLATES', side)))
    # 57 mm front gun (Gun bone: pitch + recoil), shield
    T.bone('Gun', (0, 3.05, 1.55), parent='Hull'); mb, bn = T.part('Gun', 'Gun')
    mb.box((0, 3.05, 1.55), (0.50, 0.20, 0.45), M['steel'])
    mb.cylinder((0, 3.10, 1.55), (0, 4.25, 1.55), 0.045, 0.038, M['steel'], segs=14, flat=False)
    mb.cylinder((0, 4.22, 1.55), (0, 4.30, 1.55), 0.06, 0.06, M['steel'], segs=12, flat=False)
    mb.box((0, 2.75, 1.55), (0.20, 0.50, 0.22), M['steel']); T.commit(mb, bn)
    mgs = {'MG_L1': ((-1.46, -1.9, 1.75), (-1, 0, 0)), 'MG_L2': ((-1.46, 0.3, 1.75), (-1, 0, 0)), 'MG_R1': ((1.46, -1.9, 1.75), (1, 0, 0)),
           'MG_R2': ((1.46, 0.3, 1.75), (1, 0, 0)), 'MG_B': ((0.0, -3.62, 1.75), (0, -1, 0)), 'MG_F': ((0.7, 2.9, 1.9), (0, 1, 0))}
    for nm, (p, d) in mgs.items():
        T.bone(nm, p, parent='Hull'); mb, bn = T.part(nm, nm); p = V(p); d = V(d)
        mb.cylinder(p - d * 0.02, p + d * 0.06, 0.08, 0.08, M['steel'], segs=12, flat=False)
        mb.cylinder(p + d * 0.06, p + d * 0.75, 0.035, 0.035, M['steel'], segs=10, flat=False)
        mb.cylinder(p + d * 0.75, p + d * 0.9, 0.012, 0.012, M['steel'], segs=8, flat=False)
        T.commit(mb, bn)
    T.bone('Hatch_Roof', (0, -0.8, 3.05), parent='Hull'); mb, bn = T.part('Hatch_Roof', 'Hatch_Roof')
    mb.box((0, -0.45, 3.07), (0.70, 0.70, 0.04), M['hull']); mb.box((0, -0.45, 3.10), (0.2, 0.2, 0.02), M['steel']); T.commit(mb, bn)
    T.bone('Door_Rear', (-0.5, -3.62, 1.2), parent='Hull'); mb, bn = T.part('Door_Rear', 'Door_Rear')
    mb.box((0, -3.64, 1.8), (0.75, 0.04, 1.15), M['hull']); mb.box((0.28, -3.67, 1.8), (0.08, 0.03, 0.05), M['steel']); T.commit(mb, bn)
    T.bone('Hatch_Cupola', (0, 1.2, 3.30), parent='Hull'); mb, bn = T.part('Hatch_Cupola', 'Hatch_Cupola')
    mb.box((0, 1.5, 3.32), (0.55, 0.60, 0.04), M['hull']); T.commit(mb, bn)

    ad = bpy.data.armatures.new('A7V_Rig'); arm = bpy.data.objects.new('A7V_Rig', ad)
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
    cols = [L.collision_box('COL_Hull', (0, 0, 1.8), (2.9, 7.2, 2.4), parent=arm, col=T.col)]
    for sg, s in ((-1, 'L'), (1, 'R')): cols.append(L.collision_box(f'COL_Track_{s}', (sg * 1.31, 0, 0.6), (0.5, 7.1, 1.2), parent=arm, col=T.col))
    att = [L.empty(a, p, parent=arm, col=T.col) for a, p in (('ATT_Muzzle', (0, 4.30, 1.55)), ('ATT_Exhaust_L', (-0.5, -3.3, 2.5)), ('ATT_Exhaust_R', (0.5, -3.3, 2.5)),
           ('ATT_Engine_Smoke', (0, -0.5, 3.0)), ('ATT_Driver', (-0.3, 1.8, 2.9)), ('ATT_Commander', (0.3, 1.8, 2.9)), ('ATT_Camera_Chase', (0, -11, 5)),
           ('ATT_Dust_L', (-1.31, -3.4, 0.1)), ('ATT_Dust_R', (1.31, -3.4, 0.1)), ('ATT_Shell_Eject', (0, 2.7, 1.55)), ('ATT_Hit_Fire_Fuel', (0, -2.5, 1.8)))]
    bpy.context.view_layer.update()
    L.bake_vertex_ao(objs, samples=10, max_dist=0.45, strength=0.8)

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
                kb(f'Sprocket_{s}', f, rot=(-(t / 0.36), 0, 0))
    track_clip('Track_Drive', ('L', 'R')); track_clip('Track_L', ('L',)); track_clip('Track_R', ('R',))
    for nm, seq in (('Hatches_Open', ((0, 0.0), (20, 1.0), (30, 1.0))), ('Hatches_Close', ((0, 1.0), (20, 0.0), (30, 0.0)))):
        new_action(nm, 30)
        for f, k in seq:
            kb('Hatch_Roof', f, rot=(RAD(-100) * k, 0, 0)); kb('Hatch_Cupola', f, rot=(RAD(-100) * k, 0, 0)); kb('Door_Rear', f, rot=(0, 0, RAD(-105) * k))
    new_action('Gun_Elevate', 60)
    for f, a in ((0, 0), (30, 10), (60, 0)): kb('Gun', f, rot=(RAD(a), 0, 0))
    new_action('Gun_Recoil', 20)
    for f, k in ((0, 0.0), (2, 1.0), (10, 0.3), (20, 0.0)):
        kb('Gun', f, loc=(0, -0.25 * k, 0))
        for g, (p, d) in mgs.items(): kb(g, f, loc=tuple(-0.03 * k * c for c in d))
    new_action('Engine_Idle', 12)
    for f, a in ((0, 0.0), (3, 0.25), (6, 0.0), (9, -0.25), (12, 0.0)):
        kb('Hull', f, loc=(0, 0, 0.004 * (f % 6 == 3)), rot=(RAD(0.48 * a), RAD(0.40 * a), 0))
    arm.animation_data.action = None; reset()
    print('TRIANGLES', L.triangle_count(objs), 'BONES', len(arm.pose.bones))
    L.export_fbx(os.path.join(OUT, 'A7V.fbx'), [arm] + objs + att + cols, with_anim=True)
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print('BOUNDS', tuple(round(v, 2) for v in (mx - mn)))
    if preview:
        for c in cols: c.hide_render = True
        os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
        L.render_preview(os.path.join(OUT, 'previews', 'a7v.png'), objs, size=(900, 520), views=(('q34', (0.9, 0.8, 0.35)), ('side', (1.0, 0.0, 0.1))), dist_mult=2.7)


if __name__ == '__main__':
    os.makedirs(TEXD, exist_ok=True); build('--preview' in sys.argv)
