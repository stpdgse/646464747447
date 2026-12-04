"""Renault FT (riveted octagonal turret, 37 mm Puteaux): hull, turret, 2x animated track loops, hatches. Run: python -I build_renault_ft.py [--preview]
Axes: +Y front, +X right, Z up, 1 unit = 1 m. Bones +Y aligned zero roll (pose axes == world axes)."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'Britain', 'Tanks', 'MarkIV'))
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
import wwi_lib as L  # noqa: E402
import build_mark_iv as MK  # noqa: E402  (shared Loop / rounded_path / densify / Tank helpers)

OUT = os.path.join(HERE, 'export'); TEXD = os.path.join(OUT, 'textures'); RAD = math.radians
V = MK.V
CORNERS = [(1.53, 0.0), (-1.55, 0.0), (-2.05, 0.50), (-1.50, 1.10), (1.40, 1.20), (2.06, 0.75)]
TX0, TX1 = 0.53, 0.87     # track band x range: width 0.34, outer width 1.74
HW = 0.52                 # hull half width
PITCH = 0.15
PT = 0.018
SPR = V(-1.60, 0.45); IDL = V(1.55, 0.56)


def mats():
    def m(key, rgb, **kw):
        rough = kw.pop('rough', 0.9); met = kw.pop('metal', 0.0)
        return L.make_material('M_' + key, L.make_texture('t_' + key, rgb, TEXD, **kw), roughness=rough, metallic=met)
    return {
        'hull': m('ftgrey', (96, 100, 92), pattern='metal', grime=0.85, mud=0.8, streak=0.7, seed=81, wear=0.5, panel_lines=3),
        'track': m('fttrack', (84, 72, 62), pattern='metal', grime=0.9, mud=0.9, seed=82, wear=0.6),
        'steel': m('ftsteel', (76, 76, 72), pattern='metal', grime=0.7, mud=0.2, seed=83, wear=0.5, rough=0.5, metal=0.6),
        'wood': m('ftwood', (110, 82, 56), pattern='wood', grime=0.8, mud=0.5, seed=84),
        'slit': m('ftslit', (26, 26, 24), pattern=None, grime=0.3, mud=0.0, seed=85),
    }


def octagon(r, n=8, off=0.0):
    return [(r * math.cos(off + k * math.tau / n), r * math.sin(off + k * math.tau / n)) for k in range(n)]


def build(preview=False):
    T = MK.Tank('FT'); T.col = L.collection('RenaultFT'); T.M = M = mats()
    T.bone('Hull', (0, 0, 0.8), parent=None, length=0.5)
    path = MK.Loop(MK.densify(MK.rounded_path(CORNERS, r=0.32)))
    n = int(round(path.len / PITCH)); pitch = path.len / n
    print(f'path {path.len:.2f} m, {n} plates/side, pitch {pitch:.3f}')

    # ---- hull (single prism through x +-HW) + riveted detail
    mb, bn = T.part('Hull', 'Hull')
    mb.polygon_prism([(-1.95, 0.38), (-1.95, 1.10), (-1.30, 1.18), (-0.55, 1.30), (0.60, 1.30), (1.10, 1.08), (1.85, 0.72), (1.85, 0.38)], -HW, HW, M['hull'], plane='YZ')
    mb.box((0, 1.0, 1.18), (0.80, 0.60, 0.16), M['hull'])                                # driver's raised front cowl
    for sx in (-0.18, 0.18):
        mb.box((sx, 1.31, 1.20), (0.14, 0.03, 0.045), M['slit'])                          # driver vision slits
    for sg in (-1, 1):
        for z in (0.52, 0.80, 1.05):
            MK.rivets(mb, M['steel'], (sg * (HW + 0.002), -1.85, z), (sg * (HW + 0.002), 1.70, z), 30, (sg, 0, 0), size=0.03)
    mb.box((0, -1.97, 0.76), (0.90, 0.04, 0.60), M['steel'])                              # radiator grille
    for z in (0.55, 0.65, 0.75, 0.85, 0.95):
        mb.box((0, -2.00, z), (0.84, 0.02, 0.02), M['slit'])
    mb.box((0.30, -1.20, 1.28), (0.34, 0.50, 0.04), M['steel'])                            # exhaust silencer base
    mb.cylinder((0.30, -1.90, 1.32), (0.30, -0.80, 1.32), 0.07, 0.07, M['steel'], segs=10, flat=False)   # silencer
    for sg in (-1, 1):                                                                     # side tool boxes
        mb.box((sg * 0.40, -0.60, 1.35), (0.18, 0.40, 0.10), M['steel'])
    T.commit(mb, bn)
    # side frames + bogie wheels + front idler support
    for sg, side in ((-1, 'L'), (1, 'R')):
        mb, bn = T.part(f'Frame_{side}', 'Hull')
        xi = sg * (TX0 - 0.012)
        mb.box((xi, 0.05, 0.34), (0.024, 3.30, 0.34), M['hull'])
        for yy in (1.15, 0.55, -0.05, -0.65, -1.15):
            for dx in (-0.075, 0.075):
                ox = sg * (TX0 + 0.17 + dx)
                mb.cylinder((ox - 0.03, yy, 0.16), (ox + 0.03, yy, 0.16), 0.12, 0.12, M['steel'], segs=12)
            mb.box((sg * (TX0 + 0.17), yy, 0.30), (0.20, 0.07, 0.07), M['steel'])
        T.commit(mb, bn)
        # sprocket + idler (animated)
        for nm, c, r in (('Sprocket', SPR, 0.26), ('Idler', IDL, 0.56)):
            ox = sg * (TX0 + 0.17)
            T.bone(f'{nm}_{side}', (ox, c.x, c.y), parent='Hull')
            mb, bn = T.part(f'{nm}_{side}', f'{nm}_{side}')
            for dx in (-0.075, 0.075):
                mb.cylinder((ox + dx - 0.03, c.x, c.y), (ox + dx + 0.03, c.x, c.y), r, r, M['steel'], segs=20)
            mb.cylinder((ox - 0.12, c.x, c.y), (ox + 0.12, c.x, c.y), 0.07, 0.07, M['steel'], segs=10)
            for k in range(8 if nm == 'Idler' else 6):
                a = k * math.tau / (8 if nm == 'Idler' else 6)
                mb.box((ox, c.x + (r * 0.6) * math.cos(a), c.y + (r * 0.6) * math.sin(a)), (0.15, 0.04 if nm == 'Idler' else 0.03, 0.04), M['hull'], rot=(a, 0, 0))
            T.commit(mb, bn)
    # ---- track plates
    plate_rest = {}
    for sg, side in ((-1, 'L'), (1, 'R')):
        mb, _ = T.part(f'Tracks_{side}', 'Hull')
        xc = sg * (TX0 + TX1) / 2
        for k in range(n):
            q, ang, nrm = path.frame(k * pitch, -PT)
            plate_rest[(side, k)] = (q, ang)
            T.bone(f'Plate_{side}{k:02d}', (xc, q.x, q.y), parent='Hull', length=0.05)
            v0 = len(mb.bm.verts)
            mb.box((0, 0, 0), (0.34, pitch - 0.004, 0.030), M['track'])
            mb.box((0, 0, 0.022), (0.32, 0.024, 0.020), M['track'])
            mb.bm.verts.ensure_lookup_table()
            rot = Euler((ang, 0, 0)).to_matrix(); xf = Vector((xc, q.x, q.y))
            for v in mb.bm.verts[v0:]:
                v.co = rot @ v.co + xf
        T.parts.append((mb.build(T.col), ('PLATES', side)))
    # ---- tail skid (trench crossing), fixed to hull
    mb, bn = T.part('Tail', 'Hull')
    for sg in (-1, 1):
        mb.cylinder((sg * 0.30, -1.92, 0.62), (sg * 0.30, -2.82, 0.20), 0.045, 0.045, M['steel'], segs=8)
    mb.box((0, -2.82, 0.20), (0.74, 0.10, 0.08), M['steel'])
    mb.box((0, -2.45, 0.42), (0.60, 0.05, 0.04), M['steel'])
    T.commit(mb, bn)
    # ---- turret (octagonal riveted), cupola, 37 mm gun
    TZ = 1.30
    T.bone('Turret', (0, 0.10, TZ), parent='Hull')
    mb, bn = T.part('Turret', 'Turret')
    mb.polygon_prism(octagon(0.58, 8, math.pi / 8), TZ, TZ + 0.52, M['hull'], plane='XY') if False else None
    pts = [(0.10 + p[1], p[0]) for p in octagon(0.58, 8, math.pi / 8)]   # (y,x)-> use XY prism with swapped coords below
    mb.polygon_prism([(p[0], 0.10 + p[1]) for p in octagon(0.58, 8, math.pi / 8)], TZ, TZ + 0.52, M['hull'], plane='XY')
    mb.polygon_prism([(p[0], 0.10 + p[1]) for p in octagon(0.34, 8, math.pi / 8)], TZ + 0.52, TZ + 0.70, M['hull'], plane='XY')   # cupola drum
    mb.cylinder((0, 0.10, TZ + 0.70), (0, 0.10, TZ + 0.82), 0.34, 0.12, M['hull'], segs=8)                              # dome
    for k in range(8):
        a = k * math.tau / 8 + math.pi / 8
        mb.box((0.62 * math.cos(a), 0.10 + 0.62 * math.sin(a) * 1.0, TZ + 0.30), (0.03, 0.03, 0.03), M['steel'])
        mb.box((0.30 * math.cos(a), 0.10 + 0.30 * math.sin(a), TZ + 0.62), (0.02, 0.02, 0.02), M['steel'])
    for a in (math.pi / 2 * 0 + math.pi / 8 + math.pi / 4 * 2, math.pi / 8 + math.pi / 4 * 4):      # side vision slits
        mb.box((0.58 * math.cos(a) * 1.0, 0.10 + 0.58 * math.sin(a), TZ + 0.34), (0.14, 0.03, 0.045), M['slit'], rot=(0, 0, a))
    T.commit(mb, bn)
    gz = TZ + 0.28
    T.bone('Gun', (0, 0.62, gz), parent='Turret')
    mb, bn = T.part('Gun', 'Gun')
    mb.box((0, 0.66, gz), (0.26, 0.12, 0.26), M['steel'])                                   # mantlet
    mb.cylinder((0, 0.55, gz), (0, 1.08, gz), 0.024, 0.019, M['steel'], segs=10, flat=False)  # 37 mm barrel (muzzle ~ y 1.08)
    mb.cylinder((0, 1.06, gz), (0, 1.10, gz), 0.030, 0.030, M['steel'], segs=8, flat=False)
    T.commit(mb, bn)
    for sg, side in ((-1, 'L'), (1, 'R')):                                                 # cupola flap hatches (hinged at the sides)
        T.bone(f'Cupola_{side}', (sg * 0.32, 0.10, TZ + 0.80), parent='Turret')
        mb, bn = T.part(f'Cupola_{side}', f'Cupola_{side}')
        mb.box((sg * 0.16, 0.10, TZ + 0.80), (0.30, 0.34, 0.025), M['hull'])
        mb.box((sg * 0.16, 0.10, TZ + 0.815), (0.10, 0.10, 0.015), M['steel'])
        T.commit(mb, bn)
        T.bone(f'Driver_Flap_{side}', (sg * 0.40, 1.31, 1.22), parent='Hull')
        mb, bn = T.part(f'Driver_Flap_{side}', f'Driver_Flap_{side}')
        mb.box((sg * 0.20, 1.33, 1.20), (0.38, 0.03, 0.30), M['hull'])
        T.commit(mb, bn)
    T.bone('Engine_Hatch', (0, -1.45, 1.17), parent='Hull')
    mb, bn = T.part('Engine_Hatch', 'Engine_Hatch')
    mb.box((0, -1.45, 1.20), (0.70, 0.60, 0.03), M['hull'])
    mb.box((0, -1.45, 1.23), (0.16, 0.16, 0.02), M['steel'])
    T.commit(mb, bn)

    # ---- assemble
    ad = bpy.data.armatures.new('RenaultFT_Rig'); arm = bpy.data.objects.new('RenaultFT_Rig', ad)
    T.col.objects.link(arm); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for name in T.order:
        par, head, tail = T.hierarchy[name]
        b = ad.edit_bones.new(name); b.head, b.tail, b.roll = head, tail, 0.0; eb[name] = b
    for name in T.order:
        if T.hierarchy[name][0]: eb[name].parent = eb[T.hierarchy[name][0]]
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
    cols = [L.collision_box('COL_Hull', (0, -0.05, 0.85), (1.05, 4.10, 1.10), parent=arm, col=T.col),
            L.collision_box('COL_Turret', (0, 0.10, 1.80), (1.16, 1.16, 0.70), parent=arm, col=T.col)]
    for sg, side in ((-1, 'L'), (1, 'R')):
        cols.append(L.collision_box(f'COL_Track_{side}', (sg * 0.70, -0.1, 0.60), (0.34, 4.35, 1.20), parent=arm, col=T.col))
    att = [L.empty(nm, p, parent=arm, col=T.col) for nm, p in (
        ('ATT_Muzzle', (0, 1.10, TZ + 0.28)), ('ATT_Exhaust', (0.30, -1.90, 1.32)), ('ATT_Engine_Smoke', (0.30, -1.60, 1.35)),
        ('ATT_Driver', (0, 0.95, 1.05)), ('ATT_Commander', (0, 0.10, TZ + 0.95)), ('ATT_Camera_Chase', (0, -6.0, 3.0)),
        ('ATT_Dust_L', (-0.70, -1.8, 0.05)), ('ATT_Dust_R', (0.70, -1.8, 0.05)), ('ATT_Shell_Eject', (0.20, 0.10, TZ + 0.30)),
        ('ATT_Hit_Fire_Fuel', (0, -1.3, 0.9)))]
    bpy.context.view_layer.update()
    L.bake_vertex_ao(objs, samples=10, max_dist=0.4, strength=0.8)

    # ---- animation
    arm.animation_data_create()
    for pb in arm.pose.bones: pb.rotation_mode = 'XYZ'
    names = [b.name for b in arm.pose.bones]

    def reset():
        for pb in arm.pose.bones: pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0)

    def new_action(name, end):
        a = bpy.data.actions.new(name); arm.animation_data.action = a; a.frame_start, a.frame_end = 0, end; reset()

    def kb(name, f, loc=None, rot=None):
        pb = arm.pose.bones[name]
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
                kb(f'Sprocket_{side}', f, rot=(-(t / 0.26), 0, 0)); kb(f'Idler_{side}', f, rot=(-(t / 0.56), 0, 0))
    track_clip('Track_Drive', ('L', 'R')); track_clip('Track_L', ('L',)); track_clip('Track_R', ('R',))
    for nm, seq in (('Hatches_Open', ((0, 0.0), (20, 1.0), (30, 1.0))), ('Hatches_Close', ((0, 1.0), (20, 0.0), (30, 0.0)))):
        new_action(nm, 30)
        for f, k in seq:
            kb('Cupola_L', f, rot=(0, RAD(-100) * k, 0)); kb('Cupola_R', f, rot=(0, RAD(100) * k, 0))
            kb('Driver_Flap_L', f, rot=(0, 0, RAD(-100) * k)); kb('Driver_Flap_R', f, rot=(0, 0, RAD(100) * k))
            kb('Engine_Hatch', f, rot=(RAD(-70) * k, 0, 0))
    new_action('Turret_Traverse', 90)
    for f, a in ((0, 0), (22, 90), (45, 0), (68, -90), (90, 0)): kb('Turret', f, rot=(0, 0, RAD(a)))
    new_action('Gun_Elevate', 40)
    for f, a in ((0, 0), (10, 10), (25, -8), (40, 0)): kb('Gun', f, rot=(RAD(a), 0, 0))
    new_action('Gun_Recoil', 14)
    for f, k in ((0, 0.0), (2, 1.0), (7, 0.3), (14, 0.0)): kb('Gun', f, loc=(0, -0.12 * k, 0))
    new_action('Engine_Idle', 12)
    for f, a in ((0, 0.0), (3, 0.25), (6, 0.0), (9, -0.25), (12, 0.0)):
        kb('Hull', f, loc=(0, 0, 0.003 * (1 if f % 6 == 3 else 0)), rot=(RAD(0.2 * a), RAD(0.2 * a), 0))
    arm.animation_data.action = None; reset()
    print(f'parts {len(objs)} bones {len(names)} TRIANGLES {L.triangle_count(objs)}')
    L.export_fbx(os.path.join(OUT, 'Renault_FT.fbx'), [arm] + objs + att + cols, with_anim=True)
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print(f'BOUNDS x(width) {mx.x - mn.x:.3f} y(length) {mx.y - mn.y:.3f} z(height) {mx.z - mn.z:.3f}  zmin {mn.z:.3f}')
    if preview:
        for c in cols: c.hide_render = True
        os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
        L.render_preview(os.path.join(OUT, 'previews', 'renault_ft.png'), objs, size=(900, 520),
                         views=(('q34', (0.9, 0.8, 0.35)), ('side', (1.0, 0.0, 0.1)), ('top', (0.0, 0.1, 1.0))), dist_mult=2.7)


if __name__ == '__main__':
    os.makedirs(TEXD, exist_ok=True)
    build('--preview' in sys.argv)
