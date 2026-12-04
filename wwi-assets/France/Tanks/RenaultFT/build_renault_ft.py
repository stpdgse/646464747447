"""French Renault FT light tank: rotating turret, 37 mm Puteaux, tail skid, animated tracks/hatches.
Run: /opt/venvs/wwi/bin/python -I build_renault_ft.py [--preview]    Output: export/Renault FT_MkA.fbx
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
HW = 0.56
TX0, TX1 = 0.58, 0.87
PITCH, PT = 0.15, 0.018
CORNERS = [(1.35, 0.0), (-1.30, 0.0), (-1.75, 0.60), (-1.40, 1.05), (1.20, 1.05), (1.90, 0.40)]



def mats():
    def m(key, rgb, **kw):
        rough = kw.pop('rough', 0.9); met = kw.pop('metal', 0.0)
        return L.make_material('M_' + key, L.make_texture('t_' + key, rgb, TEXD, **kw), roughness=rough, metallic=met)
    return {'hull': m('ft_hull', (96, 100, 84), pattern='metal', grime=0.85, mud=0.8, streak=0.7, seed=81, wear=0.5, panel_lines=3),
            'track': m('ft_track', (86, 72, 60), pattern='metal', grime=0.9, mud=0.9, seed=82, wear=0.6),
            'steel': m('ft_steel', (78, 78, 74), pattern='metal', grime=0.7, mud=0.2, seed=83, wear=0.5, rough=0.5, metal=0.6),
            'slit': m('ft_slit', (28, 28, 26), pattern=None, grime=0.3, mud=0.0, seed=84)}


def build(preview=False):
    T = B.Tank('FT'); M = mats(); T.M = M; T.col = L.collection('RenaultFT')
    T.bone('Hull', (0, 0, 0.6), parent=None, length=0.5)
    path = Loop(densify(rounded_path(CORNERS, r=0.30)))
    n = int(round(path.len / PITCH)); pitch = path.len / n
    print(f'path {path.len:.2f} plates {n} pitch {pitch:.3f}')

    mb, bn = T.part('Hull', 'Hull')
    mb.box((0, 0.05, 0.62), (2 * HW, 3.40, 0.50), M['hull'])
    mb.polygon_prism([(-1.55, 0.85), (-1.55, 1.30), (-0.95, 1.38), (0.85, 1.38), (1.10, 1.28), (1.75, 0.95), (1.75, 0.85)], -HW, HW, M['hull'], plane='YZ')
    mb.polygon_prism([(-1.55, 0.90), (-1.55, 1.30), (-1.0, 1.36), (-1.0, 0.90)], -0.62, 0.62, M['hull'], plane='YZ')   # rear engine deck cover
    for sg in (-1, 1):
        for z in (0.75, 1.05, 1.28):
            rivets(mb, M['steel'], (sg * (HW + 0.002), -1.4, z), (sg * (HW + 0.002), 1.4, z), 18, (sg, 0, 0))
        for yy in (-1.3, -1.15, -1.0):
            mb.box((sg * 0.3, yy, 1.385), (0.30, 0.04, 0.02), M['steel'])
    mb.box((0, 1.77, 1.10), (0.50, 0.03, 0.06), M['slit'])
    for sg in (-1, 1):
        mb.cylinder((sg * 0.40, 1.78, 0.75), (sg * 0.40, 1.92, 0.75), 0.04, 0.04, M['steel'], segs=8)    # tow eyes
    mb.cylinder((0.40, -1.75, 1.15), (0.40, -1.20, 1.15), 0.06, 0.06, M['steel'], segs=10)              # exhaust pipe
    T.commit(mb, bn)

    spr = V(-1.75, 0.55)
    for sg, side in ((-1, 'L'), (1, 'R')):
        mb, bn = T.part(f'Frame_{side}', 'Hull')
        xs0, xs1 = sorted((sg * TX0, sg * TX1)); N = len(path.p)
        for i in range(0, N, 6):
            q0, _, _ = path.frame(path.s[i], -0.12); q1, _, _ = path.frame(path.s[(i + 6) % N], -0.12)
            d = q1 - q0
            if d.length < 1e-4: continue
            c = (q0 + q1) / 2
            mb.box(((xs0 + xs1) / 2, c.x, c.y), (TX1 - TX0 - 0.03, d.length + 0.01, 0.18), M['hull'], rot=(math.atan2(d.y, d.x), 0, 0))
        for yy in (-0.9, -0.3, 0.3, 0.9):
            ox = sg * (TX1 - 0.03)
            mb.cylinder((ox, yy, 0.12), (ox + sg * 0.03, yy, 0.12), 0.10, 0.10, M['steel'], segs=12)
        ox = sg * (TX1 - 0.05)
        mb.cylinder((ox, 1.55, 0.55), (ox + sg * 0.03, 1.55, 0.55), 0.38, 0.38, M['steel'], segs=20)       # big front idler wheel
        T.commit(mb, bn)
        T.bone(f'Sprocket_{side}', (sg * (TX1 - 0.04), spr.x, spr.y), parent='Hull')
        mb, bn = T.part(f'Sprocket_{side}', f'Sprocket_{side}')
        ox = sg * (TX1 - 0.04)
        mb.cylinder((ox, spr.x, spr.y), (ox + sg * 0.05, spr.x, spr.y), 0.24, 0.24, M['steel'], segs=16)
        for k in range(8):
            a = k * math.pi / 4
            mb.box((ox + sg * 0.045, spr.x + 0.21 * math.cos(a), spr.y + 0.21 * math.sin(a)), (0.03, 0.07, 0.07), M['hull'], rot=(a, 0, 0))
        T.commit(mb, bn)

    rest = {}
    for sg, side in ((-1, 'L'), (1, 'R')):
        mb, _ = T.part(f'Tracks_{side}', 'Hull'); xc = sg * (TX0 + TX1) / 2
        for k in range(n):
            q, ang, _ = path.frame(k * pitch, -PT); rest[(side, k)] = (q, ang)
            T.bone(f'Plate_{side}{k:02d}', (xc, q.x, q.y), parent='Hull', length=0.05)
            v0 = len(mb.bm.verts)
            mb.box((0, 0, 0), (0.28, pitch - 0.004, 0.035), M['track'])
            mb.box((0, 0, 0.024), (0.26, 0.022, 0.020), M['track'])
            mb.bm.verts.ensure_lookup_table(); rm = Euler((ang, 0, 0)).to_matrix(); xf = Vector((xc, q.x, q.y))
            for v in mb.bm.verts[v0:]: v.co = rm @ v.co + xf
        T.parts.append((mb.build(T.col), ('PLATES', side)))

    # rotating turret (octagonal riveted type), cupola, 37 mm gun
    TY, TZ0 = -0.15, 1.38
    T.bone('Turret', (0, TY, TZ0), parent='Hull')
    mb, bn = T.part('Turret', 'Turret')
    mb.cylinder((0, TY, TZ0), (0, TY, 1.80), 0.54, 0.46, M['hull'], segs=8)
    mb.cylinder((0, TY, 1.80), (0, TY, 1.88), 0.46, 0.38, M['hull'], segs=8)
    mb.cylinder((0, TY, 1.88), (0, TY, 2.02), 0.30, 0.28, M['hull'], segs=12)                      # cupola drum
    for k in range(6):
        a = k * math.pi / 3 + 0.3
        mb.box((0.29 * math.cos(a), TY + 0.29 * math.sin(a), 1.95), (0.07, 0.03, 0.025), M['slit'], rot=(0, 0, a + math.pi / 2))
    for z in (1.50, 1.70):
        for k in range(8):
            a = k * math.pi / 4 + math.pi / 8
            rr = 0.54 - (z - TZ0) * 0.20
            mb.box((rr * math.cos(a), TY + rr * math.sin(a), z), (0.035, 0.035, 0.035), M['steel'])
    T.commit(mb, bn)
    T.bone('Cupola_Hatch', (0, TY - 0.16, 2.14), parent='Turret')
    mb, bn = T.part('Cupola_Hatch', 'Cupola_Hatch')
    mb.cylinder((0, TY, 2.02), (0, TY, 2.07), 0.28, 0.26, M['hull'], segs=12)
    mb.cylinder((0, TY, 2.07), (0, TY, 2.14), 0.12, 0.10, M['hull'], segs=10)
    mb.box((0, TY - 0.14, 2.15), (0.10, 0.04, 0.025), M['steel'])
    T.commit(mb, bn)
    T.bone('Gun', (0, TY + 0.40, 1.60), parent='Turret')
    mb, bn = T.part('Gun', 'Gun')
    mb.box((0, TY + 0.46, 1.60), (0.22, 0.14, 0.22), M['steel'])                                   # mantlet
    mb.cylinder((0, TY + 0.50, 1.60), (0, TY + 1.30, 1.60), 0.032, 0.027, M['steel'], segs=12, flat=False)   # 37 mm barrel
    mb.cylinder((0, TY + 1.28, 1.60), (0, TY + 1.34, 1.60), 0.04, 0.04, M['steel'], segs=10, flat=False)
    mb.box((0, TY + 0.25, 1.60), (0.12, 0.30, 0.14), M['steel'])                                   # breech
    T.commit(mb, bn)
    T.bone('Door_L', (-0.30, 1.76, 1.0), parent='Hull'); T.bone('Door_R', (0.30, 1.76, 1.0), parent='Hull')
    for sg, nm in ((-1, 'Door_L'), (1, 'Door_R')):
        mb, bn = T.part(nm, nm)
        mb.box((sg * 0.32, 1.72, 1.12), (0.52, 0.04, 0.30), M['hull']); mb.box((sg * 0.12, 1.75, 1.12), (0.05, 0.03, 0.05), M['steel'])
        T.commit(mb, bn)
    T.bone('Tail', (0, -1.70, 0.62), parent='Hull')
    mb, bn = T.part('Tail', 'Tail')
    for sg in (-1, 1):
        mb.box((sg * 0.34, -2.35, 0.62), (0.06, 1.40, 0.08), M['steel'], rot=(RAD(8), 0, 0))
        mb.box((sg * 0.34, -3.00, 0.55), (0.06, 0.10, 0.06), M['steel'])
    mb.box((0, -3.00, 0.50), (0.80, 0.12, 0.06), M['steel'])
    for yy in (-2.2, -2.6):
        mb.box((0, yy, 0.60), (0.68, 0.05, 0.05), M['steel'])
    T.commit(mb, bn)

    ad = bpy.data.armatures.new('RenaultFT_Rig'); arm = bpy.data.objects.new('RenaultFT_Rig', ad)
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
    cols = [L.collision_box('COL_Hull', (0, 0, 0.85), (1.2, 3.6, 1.1), parent=arm, col=T.col), L.collision_box('COL_Turret', (0, TY, 1.75), (1.0, 1.0, 0.8), parent=arm, col=T.col)]
    for sg, s in ((-1, 'L'), (1, 'R')): cols.append(L.collision_box(f'COL_Track_{s}', (sg * 0.725, 0, 0.5), (0.3, 3.9, 1.0), parent=arm, col=T.col))
    att = [L.empty(a, p, parent=arm, col=T.col) for a, p in (('ATT_Muzzle', (0, 1.19, 1.60)), ('ATT_Exhaust', (0.4, -1.75, 1.15)),
           ('ATT_Engine_Smoke', (0, -1.2, 1.4)), ('ATT_Driver', (0, 1.0, 1.2)), ('ATT_Commander', (0, TY, 1.95)), ('ATT_Camera_Chase', (0, -8, 3.5)),
           ('ATT_Dust_L', (-0.725, -2.0, 0.1)), ('ATT_Dust_R', (0.725, -2.0, 0.1)), ('ATT_Shell_Eject', (0.2, TY, 1.6)))]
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
                kb(f'Sprocket_{s}', f, rot=(-(t / 0.24), 0, 0))
    track_clip('Track_Drive', ('L', 'R')); track_clip('Track_L', ('L',)); track_clip('Track_R', ('R',))
    for nm, seq in (('Hatches_Open', ((0, 0.0), (20, 1.0), (30, 1.0))), ('Hatches_Close', ((0, 1.0), (20, 0.0), (30, 0.0)))):
        new_action(nm, 30)
        for f, k in seq:
            kb('Cupola_Hatch', f, rot=(RAD(-110) * k, 0, 0))
            kb('Door_L', f, rot=(0, 0, RAD(-100) * k)); kb('Door_R', f, rot=(0, 0, RAD(100) * k))
    new_action('Turret_Traverse', 90)
    for f, y in ((0, 0), (30, 90), (60, -90), (90, 0)): kb('Turret', f, rot=(0, 0, RAD(y)))
    new_action('Gun_Elevate', 60)
    for f, a in ((0, 0), (30, 20), (60, 0)): kb('Gun', f, rot=(RAD(a), 0, 0))
    new_action('Gun_Recoil', 20)
    for f, k in ((0, 0.0), (2, 1.0), (10, 0.3), (20, 0.0)): kb('Gun', f, loc=(0, -0.12 * k, 0))
    new_action('Engine_Idle', 12)
    for f, a in ((0, 0.0), (3, 0.25), (6, 0.0), (9, -0.25), (12, 0.0)):
        kb('Hull', f, loc=(0, 0, 0.004 * (f % 6 == 3)), rot=(RAD(0.48 * a), RAD(0.40 * a), 0))
    arm.animation_data.action = None; reset()
    print('TRIANGLES', L.triangle_count(objs), 'BONES', len(arm.pose.bones))
    L.export_fbx(os.path.join(OUT, 'Renault_FT.fbx'), [arm] + objs + att + cols, with_anim=True)
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print('BOUNDS', tuple(round(v, 2) for v in (mx - mn)))
    if preview:
        for c in cols: c.hide_render = True
        os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
        L.render_preview(os.path.join(OUT, 'previews', 'renault_ft.png'), objs, size=(900, 520), views=(('q34', (0.9, 0.8, 0.35)), ('side', (1.0, 0.0, 0.1))), dist_mult=2.7)


if __name__ == '__main__':
    os.makedirs(TEXD, exist_ok=True); build('--preview' in sys.argv)
