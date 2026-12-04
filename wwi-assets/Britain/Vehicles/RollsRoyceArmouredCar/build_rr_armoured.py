"""Rolls-Royce Armoured Car, 1914 Admiralty pattern (RNAS Armoured Car Squadrons). Run: python -I build_rr_armoured.py [--preview]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import wheeled_gen as W
RAD = math.radians
TUR = (0.0, -1.05, 1.60)                 # turret ring centre (x, y, z)


def body(P, parts, part, M, col, V, L):
    def hull(mb):
        mb.box((0, -0.35, 1.08), (1.70, 1.80, 0.95), M['paint'])                          # lower fighting compartment (12 mm plate)
        mb.box((0, 0.58, 1.40), (1.70, 0.05, 0.70), M['paint'])                            # driver's front plate
        mb.box((0, 0.58, 1.78), (1.70, 0.05, 0.04), M['steel'])                            # windscreen visor top
        for sx in (-1, 1):
            mb.box((sx * 0.85, -0.35, 1.35), (0.05, 1.80, 0.40), M['paint'])               # upper side plates
        mb.box((0, -1.35, 1.35), (1.70, 0.06, 1.0), M['paint'])                           # rear bulkhead (turret platform front)
        mb.box((0, 0.20, 1.92), (1.60, 1.5, 0.05), M['paint'])                             # cab roof
        mb.box((0, -1.90, 0.98), (1.70, 1.1, 0.06), M['paint'])                           # rear deck
        mb.box((0, -2.46, 1.05), (1.70, 0.05, 0.18), M['paint'])                           # tailboard
        for sx in (-1, 1):
            for k in range(3):
                mb.box((sx * 0.87, -0.1 - k * 0.45, 1.04), (0.03, 0.2, 0.28), M['steel'])  # louvres in the sides
        mb.box((0, 0.58, 1.55), (0.60, 0.07, 0.16), M['black'])                            # driver's vision slit
        for sx in (-1, 1):
            mb.box((sx * 0.45, 0.58, 1.55), (0.32, 0.07, 0.16), M['black'])
    part('Armour_Hull', 'Body', hull)
    def bonnet(mb):
        mb.box((0, 1.35, 1.25), (1.00, 1.30, 0.62), M['paint'], taper=(0.92, 1.0))         # armoured bonnet
        for sx in (-1, 1):
            for k in range(5):
                mb.box((sx * 0.50, 0.95 + k * 0.17, 1.30), (0.025, 0.06, 0.30), M['black'])
        mb.box((0, 2.04, 1.22), (0.52, 0.07, 0.62), M['steel'])                            # radiator shell (Rolls-Royce pattern)
        for k in range(-3, 4):
            mb.box((k * 0.065, 2.085, 1.22), (0.012, 0.01, 0.56), M['black'])
        mb.box((0, 2.09, 1.56), (0.16, 0.02, 0.07), M['brass'])
        for sx in (-1, 1):
            mb.cylinder(V(sx * 0.46, 1.95, 1.10), V(sx * 0.46, 2.12, 1.10), 0.10, 0.09, M['brass'], 12)     # headlamps
        mb.cylinder(V(0, 2.12, 0.62), V(0, 2.26, 0.62), 0.014, 0.014, M['steel'], 6)       # crank
    part('Bonnet_Radiator', 'Body', bonnet)
    def spare(mb):
        c = V(0.96, -0.5, 1.0)
        n = 14
        import math as m
        for k in range(n):
            a = 2 * m.pi * k / n
            mb.box((c.x, c.y + 0.42 * m.sin(a), c.z + 0.42 * m.cos(a)), (0.15, 0.2, 0.09), M['rubber'], rot=(-a, 0, 0))
        mb.cylinder(c + V(-0.06, 0, 0), c + V(0.06, 0, 0), 0.30, 0.30, M['wood'], 12)
    part('Spare_Wheel', 'Body', spare)
    def turret(mb):                                                                         # octagonal armoured turret, sloped sides, Vickers slot in the front plate
        cx, cy, cz = TUR
        n = 8; R0, R1, H = 0.78, 0.62, 0.78
        rings = []
        for z, r in ((cz, R0), (cz + H, R1)):
            rings.append([V(cx + r * m_c, cy + r * m_s, z) for m_c, m_s in ((math.cos(RAD(45 * k + 22.5)), math.sin(RAD(45 * k + 22.5))) for k in range(n))])
        mb.tube_ring_frame(rings, M['paint'], flat=True)
        mb.polygon_prism([(cx + R1 * math.cos(RAD(45 * k + 22.5)), cy + R1 * math.sin(RAD(45 * k + 22.5))) for k in range(n)], cz + H, cz + H + 0.04, M['paint'], plane='XY')   # roof
        mb.cylinder(V(cx, cy - 0.1, cz + H + 0.04), V(cx, cy - 0.1, cz + H + 0.14), 0.19, 0.19, M['steel'], 10)     # commander's hatch
        mb.box((cx, cy + R0 * 0.93, cz + 0.45), (0.10, 0.06, 0.22), M['black'])             # Vickers port in the front plate
        for sx in (-1, 1):
            mb.box((cx + sx * 0.55, cy + 0.2, cz + 0.45), (0.06, 0.04, 0.12), M['black'])    # side vision slits
    part('Turret', 'Turret', turret)
    def gun(mb):                                                                             # Vickers .303 with perforated water jacket
        cx, cy, cz = TUR
        mb.cylinder(V(cx, cy + 0.20, cz + 0.45), V(cx, cy + 1.00, cz + 0.45), 0.04, 0.035, M['steel'], 8)
        mb.cylinder(V(cx, cy + 0.25, cz + 0.45), V(cx, cy + 0.80, cz + 0.45), 0.055, 0.055, M['steel'], 10)
        mb.box((cx, cy - 0.10, cz + 0.45), (0.16, 0.34, 0.20), M['steel'])
        mb.box((cx - 0.12, cy - 0.10, cz + 0.45), (0.06, 0.26, 0.20), M['dark'] if 'dark' in M else M['black'])
    part('Vickers_Gun', 'Gun', gun)
    for nm, s in (('Door_L', -1), ('Door_R', 1)):
        def door(mb, s=s):
            mb.box((s * 0.88, 0.00, 1.10), (0.04, 0.75, 0.78), M['paint'])
            mb.box((s * 0.90, -0.25, 1.30), (0.02, 0.06, 0.04), M['brass'])
        part(nm, nm, door)
    def sw(mb):
        c = V(0.0, 0.40, 1.48)
        for k in range(16):
            a = 2 * math.pi * k / 16
            mb.cylinder(c + V(0.17 * math.cos(a), 0, 0.17 * math.sin(a)), c + V(0.17 * math.cos(a + 2 * math.pi / 16), 0, 0.17 * math.sin(a + 2 * math.pi / 16)), 0.012, 0.012, M['black'], 6)
        mb.cylinder(c + V(-0.17, 0, 0), c + V(0.17, 0, 0), 0.009, 0.009, M['black'], 6)
    part('Steering_Wheel', 'Steering_Wheel', sw)


def extra_anim(arm, new_action, keyb, all_rest):
    for nm, a in (('Turret_Traverse_Left', 90), ('Turret_Traverse_Right', -90)):
        new_action(nm, 40); all_rest(0)
        for f, v in ((0, 0), (20, a), (40, 0)): keyb('Turret', f, rot=(0, 0, v))
    new_action('Gun_Elevate', 30); all_rest(0)
    for f, v in ((0, 0), (15, 20), (30, 0)): keyb('Gun', f, rot=(v, 0, 0))
    new_action('Gun_Recoil', 6); all_rest(0)
    for f, y in ((0, 0), (1, -0.05), (6, 0)): keyb('Gun', f, loc=(0, y, 0))
    for nm, s in (('Door_Open_L', -1), ('Door_Open_R', 1)):
        new_action(nm, 24); all_rest(0)
        for f, a in ((0, 0), (12, 80 * s), (24, 0)): keyb('Door_L' if s < 0 else 'Door_R', f, rot=(0, 0, a))


P = dict(fbx='Rolls_Royce_Armoured_Car', seed=160, paint=(60, 64, 54), canvas=(100, 98, 80),
         wheelbase=3.43, track=1.42, wheel_r=0.43, tyre_w=0.14, spokes=10, dual_rear=True,
         frame_w=0.85, frame_h=0.15, overhang_f=0.75, overhang_r=0.75, y_front=2.40,
         length=4.93, width=1.93, height=2.54,
         body_fn=body, extra_anim=extra_anim,
         extra_bones=[('Steering_Wheel', (0.0, 0.40, 1.48), (0.0, 0.50, 1.48)), ('Turret', (TUR[0], TUR[1], TUR[2]), (TUR[0], TUR[1] + 0.2, TUR[2])),
                      ('Gun', (TUR[0], TUR[1], TUR[2] + 0.45), (TUR[0], TUR[1] + 0.3, TUR[2] + 0.45), 'Turret'),
                      ('Door_L', (-0.88, 0.37, 1.1), (-0.88, 0.47, 1.1)), ('Door_R', (0.88, 0.37, 1.1), (0.88, 0.47, 1.1))],
         attachments=[('ATT_Driver', (0.0, 0.30, 1.35)), ('ATT_Gunner', (TUR[0], TUR[1], TUR[2] + 0.4)), ('ATT_Muzzle', (TUR[0], TUR[1] + 1.0, TUR[2] + 0.45)),
                      ('ATT_Headlamp_L', (-0.46, 2.12, 1.10)), ('ATT_Headlamp_R', (0.46, 2.12, 1.10)), ('ATT_Exhaust', (0.5, -2.2, 0.55)),
                      ('ATT_Tow_Rear', (0, -2.5, 0.60)), ('ATT_Commander_Hatch', (TUR[0], TUR[1] - 0.1, TUR[2] + 0.9))])

if __name__ == '__main__':
    out = os.path.join(HERE, 'export'); os.makedirs(os.path.join(out, 'previews'), exist_ok=True)
    W.build(P, out, '--preview' in sys.argv)
