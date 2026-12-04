"""Handley Page O/400 heavy night bomber (Britain, 1918). Twin Rolls-Royce Eagle VIII tractor engines, biplane tail, bomb bay.
Run: /opt/venvs/wwi/bin/python -I build_hp_o400.py [--preview]   Output: export/HP_O400.fbx
Axes +Y forward, +X right, Z up, 1 unit = 1 m. Reuses wing/strut helpers from the Fokker D.VII build."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'Germany', 'Aircraft', 'FokkerDVII'))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import wwi_lib as L  # noqa: E402
import build_fokker_dvii as D  # noqa: E402
V = D.V; RAD = math.radians
OUT = os.path.join(HERE, 'export'); TEXD = os.path.join(OUT, 'textures')
D.TEXD = TEXD
SPAN_U, SPAN_L = 30.48, 26.8
CH = 3.35
GAP = 4.00
Z_L = 2.35
Z_U = Z_L + GAP
Y_LE = 1.10                       # leading edge (both wings, small stagger ignored)
NAC_X = 3.65
NAC_Z = 4.25
WHEEL_R = 0.60
Y_NOSE, Y_TAIL = 7.20, -11.95


def mats():
    def m(key, rgb, rough=0.9, metal=0.0, **kw):
        return L.make_material('M_' + key, L.make_texture('t_' + key, rgb, TEXD, **kw), roughness=rough, metallic=metal)
    M = {'fab': m('hp_fab', (118, 122, 96), pattern='canvas', grime=0.8, mud=0.5, streak=0.9, seed=111),
         'fabu': m('hp_fabu', (150, 146, 120), pattern='canvas', grime=0.8, mud=0.3, streak=0.7, seed=112),
         'steel': m('hp_steel', (82, 84, 84), 0.6, 0.6, pattern='metal', grime=0.6, wear=0.4, seed=113),
         'engine': m('hp_engine', (72, 74, 72), 0.5, 0.6, pattern='metal', grime=0.9, seed=114, wear=0.3),
         'cowl': m('hp_cowl', (130, 134, 122), 0.55, 0.45, pattern='metal', grime=0.8, mud=0.4, panel_lines=4, seed=115, wear=0.5),
         'wood': m('hp_wood', (128, 92, 58), 0.8, 0.0, pattern='wood', grime=0.5, mud=0.1, seed=116),
         'ply': m('hp_ply', (150, 126, 90), 0.85, 0.0, pattern='plywood', grime=0.7, mud=0.15, seed=117),
         'rubber': m('hp_rubber', (34, 34, 32), 0.95, 0.0, pattern=None, grime=0.8, mud=0.7, seed=118),
         'bomb': m('hp_bomb', (92, 90, 70), 0.8, 0.3, pattern='metal', grime=0.8, seed=119),
         'brass': m('hp_brass', (146, 120, 72), 0.5, 0.7, pattern='metal', grime=0.6, seed=120),
         'blue': m('hp_blue', (30, 50, 110), pattern=None, grime=0.3, seed=121),
         'white': m('hp_white', (200, 196, 184), pattern=None, grime=0.3, seed=122),
         'red': m('hp_red', (150, 40, 36), pattern=None, grime=0.3, seed=123)}
    return M


def build():
    L.reset_scene(); os.makedirs(TEXD, exist_ok=True)
    col = L.collection('HP_O400'); M = mats(); parts = []     # (obj, bone)

    def add(name, bone, fn):
        mb = L.MeshBuilder(name); fn(mb); parts.append((mb.build(col), bone))

    # ---------------- fuselage (boxy slab-sided body, stations: y, hw, zb, zt)
    ST = [(Y_NOSE, 0.28, 2.55, 3.30), (6.5, 0.55, 2.30, 3.55), (5.4, 0.72, 2.10, 3.75), (3.5, 0.78, 1.95, 3.85), (0.0, 0.78, 1.90, 3.85),
          (-3.5, 0.75, 1.95, 3.80), (-6.5, 0.55, 2.15, 3.50), (-9.0, 0.28, 2.35, 3.20), (-10.1, 0.08, 2.55, 3.05)]
    def fus(mb):
        mb.tube_ring_frame([D.fus_ring(*s) for s in ST], M['fab'], flat=False)
        # nose gunner cockpit coaming, pilot cockpit, rear gunner cockpit (dark openings suggested with boxes)
        for y0, w in ((6.9, 0.34), (2.0, 0.60), (-5.6, 0.44)):
            mb.box((0, y0, 3.88 if y0 == 2.0 else 3.62), (w, 0.8, 0.06), M['ply'])
        mb.box((0, 6.6, 3.58), (0.30, 0.5, 0.40), M['steel'])                                     # Scarff-style ring base (nose)
        mb.cylinder(V(0, -5.6, 3.62), V(0, -5.6, 3.80), 0.46, 0.46, M['steel'], 14)                    # Scarff ring (dorsal-rear)
    add('Fuselage', 'Body', fus)
    def bay(mb):
        mb.box((0, -0.6, 1.88), (0.9, 3.2, 0.04), M['ply'])
    add('Bomb_Bay_Floor', 'Body', bay)
    # ---------------- wings
    def wing_parts(nm_prefix, span, z, mat, ail=False, tip=1.4):
        x1 = span / 2
        tip_st = [x1 - tip * u for u in (0.75, 0.5, 0.28, 0.1, 0.0)]
        for side, sn in ((1, 'R'), (-1, 'L')):
            if not ail:
                mb = L.MeshBuilder(f'{nm_prefix}_{sn}')
                st = [0.0, 1.0, 3.0, 5.0, 7.0, 9.0, 11.0, 13.0] + tip_st
                D.wing_half(mb, mat, side, 0.0, x1, Y_LE, z, CH, 0.0, None, tip, 1.0, stations=[s for s in st if s <= x1])
                parts.append((mb.build(col), 'Body'))
            else:
                xi = 8.2
                mb = L.MeshBuilder(f'{nm_prefix}_{sn}')
                D.wing_half(mb, mat, side, 0.0, xi, Y_LE, z, CH, 0.0, lambda x: 1.0, 1.0, 1.0, stations=[0.0, 1.5, 3.0, 5.0, 7.0, xi - 0.01])
                parts.append((mb.build(col), 'Body'))
                mb = L.MeshBuilder(f'Aileron_{sn}')
                st = [xi, 9.5, 11.0, 13.0] + tip_st
                D.wing_half(mb, mat, side, xi, x1, Y_LE, z, CH, 0.72, None, tip, 1.0, stations=[s for s in st if s <= x1])
                mb.box((side * 11.0, Y_LE - CH * 0.78, z + 0.12), (0.04, 0.18, 0.14), M['steel'])      # control horn
                parts.append((mb.build(col), f'Aileron_{sn}'))
    wing_parts('Wing_Upper', SPAN_U, Z_U, M['fabu'], ail=True)
    wing_parts('Wing_Lower', SPAN_L, Z_L, M['fab'], tip=1.2)
    # ---------------- struts, cabane, wires
    def struts(mb):
        for sx in (-1, 1):
            for xs in (NAC_X, 7.4, 10.6, 13.0):
                for f in (0.18, 0.72):
                    top = V(sx * xs, Y_LE - f * CH, Z_U - 0.03); bot = V(sx * xs, Y_LE - f * CH, Z_L + 0.03)
                    D.streamline(mb, M['wood'], bot, top, 0.18, 0.07)
                    mb.box(tuple(top), (0.10, 0.10, 0.05), M['steel']); mb.box(tuple(bot), (0.10, 0.10, 0.05), M['steel'])
                if xs < 12:
                    D.tube(mb, M['steel'], V(sx * xs, Y_LE - 0.18 * CH, Z_L + 0.05), V(sx * (xs + 3.0 if xs < 11 else xs + 2.4), Y_LE - 0.72 * CH, Z_U - 0.05), 0.008, 3)
            for f in (0.18, 0.72):                                      # fuselage cabane struts
                D.streamline(mb, M['wood'], V(sx * 0.5, Y_LE - f * CH, 3.8), V(sx * 0.9, Y_LE - f * CH, Z_U - 0.05), 0.16, 0.06)
    add('Interplane_Struts', 'Body', struts)
    # ---------------- nacelles with Rolls-Royce Eagle VIII, radiator, props
    PY = 4.20                                     # prop hub y
    for sx, sn in ((-1, 'L'), (1, 'R')):
        def nac(mb, sx=sx):
            x = sx * NAC_X
            mb.tube_ring_frame([[Vector((x + math.cos(a) * r, y, NAC_Z + math.sin(a) * r * 0.9)) for a in [k * math.tau / 12 for k in range(12)]]
                                for y, r in ((3.9, 0.46), (3.3, 0.55), (1.8, 0.62), (0.0, 0.58), (-1.6, 0.38), (-2.6, 0.12))], M['cowl'], flat=False)
            mb.box((x, 3.92, NAC_Z - 0.1), (0.9, 0.08, 0.95), M['engine'])                              # honeycomb radiator
            for k in range(6):
                mb.box((x + sx * 0.0, 3.94, NAC_Z - 0.5 + k * 0.2), (0.88, 0.02, 0.03), M['steel'])
            for k in range(6):
                mb.cylinder(V(x - 0.15, 3.0 - k * 0.38, NAC_Z + 0.52), V(x - 0.15, 3.0 - k * 0.38, NAC_Z + 0.70), 0.05, 0.04, M['steel'], 6)    # exhaust stubs
            mb.cylinder(V(x + sx * 0.55, 2.4, NAC_Z + 0.25), V(x + sx * 0.55, 0.2, NAC_Z + 0.25), 0.07, 0.05, M['steel'], 8)
            mb.box((x, 0.5, NAC_Z - 0.55), (0.9, 3.0, 0.10), M['ply'])                                   # nacelle platform
            D.streamline(mb, M['wood'], V(x, 3.2, NAC_Z - 0.55), V(x, 3.2, Z_L + 0.05), 0.2, 0.06)       # nacelle strut front
            mb.cylinder(V(x, 0.0, NAC_Z - 0.58), V(x, 0.0, 1.55), 0.045, 0.045, M['steel'], 6)
            mb.cylinder(V(x, 0.0, NAC_Z + 0.5), V(x, 0.0, Z_U - 0.03), 0.045, 0.045, M['steel'], 6)
        add(f'Nacelle_{sn}', 'Body', nac)
        def prop(mb, sx=sx):
            x = sx * NAC_X; R = 2.05
            for blade in range(2):
                ang0 = blade * math.pi / 2 + math.pi / 4
                for sg in (1, -1):
                    rings = []
                    for r, c, t, tw in zip([0.18, 0.5, 0.9, 1.35, R], [0.30, 0.38, 0.40, 0.34, 0.20], [0.07, 0.06, 0.05, 0.04, 0.03], [38, 28, 20, 14, 10]):
                        a = RAD(tw); ring = []
                        for u_, v_ in ((-0.5, 0), (-0.25, 0.5), (0.25, 0.5), (0.5, 0), (0.25, -0.5), (-0.25, -0.5)):
                            u, v = u_ * c, v_ * t
                            lx = u * math.cos(a) - v * math.sin(a); ly = u * math.sin(a) + v * math.cos(a)
                            px, pz = sg * r * math.cos(ang0 + 0), sg * r * math.sin(ang0 + 0)
                            ring.append(Vector((x + px + lx * -math.sin(ang0) * 0 + 0, PY + ly, NAC_Z + pz)) + Vector((lx * math.sin(ang0), 0, -lx * math.cos(ang0))))
                        rings.append(ring)
                    mb.tube_ring_frame(rings, M['wood'], flat=False)
            mb.cylinder(V(x, PY - 0.06, NAC_Z), V(x, PY + 0.10, NAC_Z), 0.13, 0.13, M['steel'], 12)
            mb.cylinder(V(x, PY + 0.10, NAC_Z), V(x, PY + 0.32, NAC_Z), 0.10, 0.05, M['steel'], 10)
        add(f'Prop_{sn}', f'Prop_{sn}', prop)
    # ---------------- tail: biplane tailplane + twin fins/rudders
    TY = -9.05
    def tail(mb):
        for z in (2.75, 4.25):
            for side in (-1, 1):
                D.wing_half(mb, M['fab'], side, 0.0, 3.0, TY, z, 1.9, 0.0, lambda x: 0.58, 0.9, 1.0, sym=True, le_sweep=0.4, stations=[0.0, 0.8, 1.6, 2.1, 2.5, 2.75, 3.0])
        for sx in (-1.5, 1.5):
            for f in (0.15, 0.50):
                D.streamline(mb, M['wood'], V(sx, TY - f * 1.9, 2.8), V(sx, TY - f * 1.9, 4.2), 0.14, 0.05)
    add('Tailplane', 'Body', tail)
    for side, sn in ((-1, 'L'), (1, 'R')):
        def elev(mb, side=side):
            for z in (2.75, 4.25):
                D.wing_half(mb, M['fab'], side, 0.1, 3.0, TY, z, 1.9, 0.58, None, 0.9, 1.0, sym=True, le_sweep=0.4, stations=[0.1, 0.8, 1.6, 2.1, 2.5, 2.75, 3.0])
        add(f'Elevator_{sn}', f'Elevator_{sn}', elev)
    for sx, sn in ((-1.5, 'L'), (1.5, 'R')):
        def fin(mb, sx=sx):
            mb.polygon_prism([(TY - 0.5, 2.60), (TY - 1.55, 2.60), (TY - 1.55, 5.10), (TY - 0.5, 4.30)], sx - 0.03, sx + 0.03, M['fab'], plane='YZ')
        add(f'Fin_{sn}', 'Body', fin)
        def rud(mb, sx=sx):
            mb.polygon_prism([(TY - 1.55, 2.60), (TY - 2.75, 2.60), (TY - 2.90, 4.40), (TY - 2.40, 5.35), (TY - 1.55, 5.10)], sx - 0.025, sx + 0.025, M['fab'], plane='YZ')
            mb.box((sx, TY - 2.1, 4.05), (0.07, 0.10, 0.12), M['steel'])
        add(f'Rudder_{sn}', f'Rudder_{sn}', rud)
    def skid(mb):
        D.streamline(mb, M['wood'], V(0, -9.6, 2.3), V(0, -10.4, 1.4), 0.2, 0.08)
        mb.box((0, -10.5, 1.32), (0.08, 0.28, 0.06), M['steel'])
    add('Tail_Skid', 'Tail_Skid', skid)
    # ---------------- undercarriage: twin wheel pairs under each nacelle
    for sx, sn in ((-1, 'L'), (1, 'R')):
        def legs(mb, sx=sx):
            x = sx * NAC_X
            for dx in (-0.55, 0.55):
                mb.cylinder(V(x + dx * 0.4, 3.1, Z_L - 0.05), V(x + dx, 3.2, WHEEL_R + 0.02), 0.04, 0.04, M['steel'], 6)
                mb.cylinder(V(x + dx * 0.4, 0.3, Z_L - 0.05), V(x + dx, 0.2, WHEEL_R + 0.02), 0.04, 0.04, M['steel'], 6)
            mb.cylinder(V(x - 0.55, 3.2, WHEEL_R), V(x + 0.55, 3.2, WHEEL_R), 0.04, 0.04, M['steel'], 8)
            mb.cylinder(V(x - 0.55, 0.2, WHEEL_R), V(x + 0.55, 0.2, WHEEL_R), 0.04, 0.04, M['steel'], 8)
            mb.cylinder(V(x, 3.2, WHEEL_R), V(x, 0.2, WHEEL_R), 0.05, 0.05, M['steel'], 8)               # skid-axle tube
            mb.cylinder(V(x, 0.2, WHEEL_R + 0.05), V(x, 0.2, Z_L + 0.10), 0.035, 0.035, M['steel'], 8)
        add(f'Gear_{sn}', 'Body', legs)
        def wh(mb, sx=sx):
            x = sx * NAC_X
            for dx in (-0.55, 0.55):
                for yy in (0.2, 3.2):
                    pass
            for dx in (-0.55, 0.55):
                mb.cylinder(V(x + dx - 0.07, 1.7, WHEEL_R), V(x + dx + 0.07, 1.7, WHEEL_R), WHEEL_R, WHEEL_R, M['rubber'], 20)
                mb.cylinder(V(x + dx - 0.075, 1.7, WHEEL_R), V(x + dx + 0.075, 1.7, WHEEL_R), 0.26, 0.26, M['wood'], 10)
        add(f'Wheels_{sn}', f'Wheel_{sn}', wh)
    # ---------------- bomb bay: doors + 8 x 112 lb bombs (hung in bay)
    for side, sn in ((-1, 'L'), (1, 'R')):
        def door(mb, side=side):
            mb.box((side * 0.45, -0.6, 1.88), (0.42, 3.0, 0.03), M['ply'])
        add(f'BombDoor_{sn}', f'BombDoor_{sn}', door)
    for k in range(8):
        def bomb(mb, k=k):
            bx = (-0.30, 0.30)[k % 2]; by = 0.6 - (k // 2) * 0.62
            mb.cylinder(V(bx, by - 0.20, 2.35), V(bx, by + 0.20, 2.35), 0.08, 0.08, M['bomb'], 10)
            mb.cylinder(V(bx, by + 0.20, 2.35), V(bx, by + 0.30, 2.35), 0.08, 0.02, M['bomb'], 10)
            mb.cylinder(V(bx, by - 0.26, 2.35), V(bx, by - 0.20, 2.35), 0.04, 0.08, M['bomb'], 10)
            mb.box((bx, by - 0.28, 2.35), (0.16, 0.06, 0.012), M['steel']); mb.box((bx, by - 0.28, 2.35), (0.012, 0.06, 0.16), M['steel'])
        add(f'Bomb_{k}', f'Bomb_{k}', bomb)
    # ---------------- roundels (RAF type): upper wings + fuselage sides
    def roundel(mb, cx, cy, cz, nx, r=0.9):
        n = V(nx, 0, 0) if nx else V(0, 0, 1)
        for rr, mt, dz in ((r, M['blue'], 0.012), (r * 0.66, M['white'], 0.018), (r * 0.33, M['red'], 0.024)):
            if nx:
                mb.cylinder(V(cx, cy, cz), V(cx + nx * dz, cy, cz), rr, rr, mt, 20)
            else:
                mb.cylinder(V(cx, cy, cz), V(cx, cy, cz + dz), rr, rr, mt, 20)
    def mark(mb):
        for sx in (-1, 1):
            roundel(mb, sx * 9.0, Y_LE - CH * 0.45, Z_U + 0.145, 0, 0.95)
            roundel(mb, sx * 0.80, -2.0, 2.95, sx, 0.50)
    add('Markings', 'Body', mark)

    # ---------------- rig
    BONES = [('Root', (0, 0, 0), (0, 0, 0.3), None), ('Body', (0, 0, 1.0), (0, 0, 1.3), 'Root'),
             ('Prop_L', (-NAC_X, PY, NAC_Z), (-NAC_X, PY + 0.3, NAC_Z), 'Body'), ('Prop_R', (NAC_X, PY, NAC_Z), (NAC_X, PY + 0.3, NAC_Z), 'Body'),
             ('Aileron_L', (-8.2, Y_LE - 0.72 * CH, Z_U), (-15.0, Y_LE - 0.72 * CH, Z_U), 'Body'), ('Aileron_R', (8.2, Y_LE - 0.72 * CH, Z_U), (15.0, Y_LE - 0.72 * CH, Z_U), 'Body'),
             ('Elevator_L', (-0.1, -9.05 - 0.58 * 1.9, 3.5), (-3.0, -9.05 - 0.58 * 1.9, 3.5), 'Body'), ('Elevator_R', (0.1, -9.05 - 0.58 * 1.9, 3.5), (3.0, -9.05 - 0.58 * 1.9, 3.5), 'Body'),
             ('Rudder_L', (-1.5, -9.05 - 1.55, 2.6), (-1.5, -9.05 - 1.55, 5.1), 'Body'), ('Rudder_R', (1.5, -9.05 - 1.55, 2.6), (1.5, -9.05 - 1.55, 5.1), 'Body'),
             ('Wheel_L', (-NAC_X - 0.2, 1.7, WHEEL_R), (-NAC_X + 0.2, 1.7, WHEEL_R), 'Body'), ('Wheel_R', (NAC_X - 0.2, 1.7, WHEEL_R), (NAC_X + 0.2, 1.7, WHEEL_R), 'Body'),
             ('Tail_Skid', (0, -9.6, 2.3), (0, -10.4, 1.4), 'Body'),
             ('BombDoor_L', (-0.03, -0.6, 1.88), (-0.03, 0.6, 1.88), 'Body'), ('BombDoor_R', (0.03, -0.6, 1.88), (0.03, 0.6, 1.88), 'Body')]
    for k in range(8):
        BONES.append((f'Bomb_{k}', ((-0.30, 0.30)[k % 2], 0.6 - (k // 2) * 0.62, 2.35), ((-0.30, 0.30)[k % 2], 0.6 - (k // 2) * 0.62 + 0.1, 2.35), 'Body'))
    ad = bpy.data.armatures.new('HP_O400_Rig'); arm = bpy.data.objects.new('HP_O400_Rig', ad); col.objects.link(arm)
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT'); eb = {}
    for nm, h, t, p in BONES:
        b = ad.edit_bones.new(nm); b.head, b.tail = Vector(h), Vector(t)
        if p: b.parent = eb[p]
        eb[nm] = b
    bpy.ops.object.mode_set(mode='OBJECT'); bpy.context.view_layer.update()
    meshes = [o for o, _ in parts]
    cols = [L.collision_box('COL_Fuselage', (0, -1.0, 2.9), (1.6, 19.0, 2.0), parent=arm, col=col),
            L.collision_box('COL_Wing_Upper', (0, Y_LE - CH / 2, Z_U), (SPAN_U, CH, 0.25), parent=arm, col=col),
            L.collision_box('COL_Wing_Lower', (0, Y_LE - CH / 2, Z_L), (SPAN_L, CH, 0.25), parent=arm, col=col),
            L.collision_box('COL_Tail', (0, -9.8, 3.7), (6.0, 1.8, 3.0), parent=arm, col=col)]
    for sx, sn in ((-1, 'L'), (1, 'R')): cols.append(L.collision_box(f'COL_Gear_{sn}', (sx * NAC_X, 1.7, 0.7), (1.5, 3.4, 1.4), parent=arm, col=col))
    att = [L.empty(n, p, parent=arm, col=col) for n, p in (('ATT_Pilot', (0, 2.0, 3.3)), ('ATT_Gunner_Nose', (0, 6.8, 3.4)), ('ATT_Gunner_Rear', (0, -5.6, 3.5)),
           ('ATT_Muzzle_Nose', (0, 7.5, 3.7)), ('ATT_Muzzle_Rear', (0, -6.0, 4.1)), ('ATT_Engine_Smoke_L', (-NAC_X, 4.0, NAC_Z)), ('ATT_Engine_Smoke_R', (NAC_X, 4.0, NAC_Z)),
           ('ATT_Bomb_Release', (0, 0.0, 1.85)), ('ATT_Wing_Tip_L', (-15.2, Y_LE - 1.5, Z_U)), ('ATT_Wing_Tip_R', (15.2, Y_LE - 1.5, Z_U)), ('ATT_Tail_Light', (0, -10.5, 3.0)),
           ('ATT_Camera_Chase', (0, -26, 9)), ('ATT_Fire_Fuel', (0, 3.0, 3.0)))]
    bpy.context.view_layer.update()
    L.bake_vertex_ao(meshes, samples=10, max_dist=1.2, strength=0.8)
    for o, bn in parts: D.parent_to_bone(o, arm, bn)
    # ---------------- animation
    k = lambda b, f, **kw: D.key(arm, b, f, **kw)
    def clip(nm, end): D.new_action(arm, nm, end)
    clip('Props_Spin', 6)
    for f, a in ((0, 0), (6, -360)):
        k('Prop_L', f, rot=(0, a, 0)); k('Prop_R', f, rot=(0, -a, 0))
    for nm, sgn in (('Roll_Left', 1), ('Roll_Right', -1)):
        clip(nm, 30)
        for f, a in ((0, 0), (15, 18), (30, 0)): k('Aileron_L', f, rot=(a * sgn, 0, 0)); k('Aileron_R', f, rot=(-a * sgn, 0, 0))
    for nm, sgn in (('Pitch_Up', 1), ('Pitch_Down', -1)):
        clip(nm, 30)
        for f, a in ((0, 0), (15, 22), (30, 0)): k('Elevator_L', f, rot=(a * sgn, 0, 0)); k('Elevator_R', f, rot=(a * sgn, 0, 0))
    for nm, sgn in (('Yaw_Left', 1), ('Yaw_Right', -1)):
        clip(nm, 30)
        for f, a in ((0, 0), (15, 28), (30, 0)): k('Rudder_L', f, rot=(0, 0, a * sgn)); k('Rudder_R', f, rot=(0, 0, a * sgn))
    clip('Wheels_Spin', 12)
    for f, a in ((0, 0), (12, -360)): k('Wheel_L', f, rot=(a, 0, 0)); k('Wheel_R', f, rot=(a, 0, 0))
    for nm, seq in (('BombDoors_Open', ((0, 0.0), (20, 1.0), (30, 1.0))), ('BombDoors_Close', ((0, 1.0), (20, 0.0), (30, 0.0)))):
        clip(nm, 30)
        for f, v in seq: k('BombDoor_L', f, rot=(0, RAD(-80) * v, 0)); k('BombDoor_R', f, rot=(0, RAD(80) * v, 0))
    clip('Bombs_Drop', 30)
    for i in range(8):
        for f, z in ((0, 0), (4 * i, 0), (4 * i + 20, -9.0)): k(f'Bomb_{i}', f, loc=(0, 0, z))
    clip('Pose_Parked', 1)
    D.reset_pose(arm); arm.animation_data.action = None
    D.export = None
    L.export_fbx(os.path.join(OUT, 'HP_O400.fbx'), [arm] + meshes + att + cols, with_anim=True)
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print('TRIANGLES', L.triangle_count(meshes), 'BOUNDS', tuple(round(v, 2) for v in (mx - mn)), 'MIN', tuple(round(v, 2) for v in mn))
    if '--preview' in sys.argv:
        for c in cols: c.hide_render = True
        os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
        L.render_preview(os.path.join(OUT, 'previews', 'hp_o400.png'), meshes, size=(1100, 650), views=(('q34', (0.8, 0.9, 0.35)), ('side', (1.0, 0.0, 0.1)), ('top', (0.0, 0.1, 1.0))), dist_mult=1.6)


if __name__ == '__main__':
    os.makedirs(TEXD, exist_ok=True); build()
