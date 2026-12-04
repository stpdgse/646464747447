"""Lancia IZ (Ansaldo-Lancia) armoured car: central turret with a secondary cupola on top (the original IZ layout). Run: python -I build_lancia.py [--preview]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import wheeled_gen as W
RAD = math.radians
TC = (0.0, -0.35, 1.75)                       # main turret
CC = (0.0, -0.35, 2.32)                       # top cupola


def body(P, parts, part, M, col, V, L):
    def hull(mb):
        mb.box((0, -0.45, 1.10), (1.75, 3.40, 0.95), M['paint'])
        for sx in (-1, 1): mb.box((sx * 0.875, -0.45, 1.58), (0.05, 3.40, 0.40), M['paint'])
        mb.box((0, 1.30, 1.45), (1.75, 0.05, 0.50), M['paint'])                           # cab front
        mb.box((0, 0.65, 1.72), (1.75, 1.3, 0.05), M['paint'])                             # cab roof
        mb.box((0, -2.17, 1.20), (1.75, 0.05, 1.05), M['paint'])                           # rear plate
        mb.box((0, -0.35, 1.76), (1.75, 2.0, 0.05), M['paint'])                            # turret deck
        for sx in (-1, 1):
            mb.box((sx * 0.88, 0.2, 1.30), (0.03, 0.40, 0.10), M['black'])                 # side vision slits
    part('Armour_Hull', 'Body', hull)
    def bonnet(mb):
        mb.box((0, 1.95, 1.20), (0.95, 1.10, 0.55), M['paint'], taper=(0.9, 1.0))
        mb.box((0, 2.52, 1.15), (0.50, 0.07, 0.60), M['steel'])
        for k in range(-3, 4): mb.box((k * 0.065, 2.56, 1.15), (0.012, 0.01, 0.52), M['black'])
        for sx in (-1, 1): mb.cylinder(V(sx * 0.44, 2.40, 1.05), V(sx * 0.44, 2.58, 1.05), 0.09, 0.08, M['brass'], 12)
    part('Bonnet_Radiator', 'Body', bonnet)
    def drum(mb, c, r0, r1, h):
        rings = []
        for z, r in ((c[2], r0), (c[2] + h, r1)):
            rings.append([V(c[0] + r * math.cos(RAD(30 * k)), c[1] + r * math.sin(RAD(30 * k)), z) for k in range(12)])
        mb.tube_ring_frame(rings, M['paint'], flat=True)
        mb.polygon_prism([(c[0] + r1 * math.cos(RAD(30 * k)), c[1] + r1 * math.sin(RAD(30 * k))) for k in range(12)], c[2] + h, c[2] + h + 0.04, M['paint'], plane='XY')
    def t1(mb): drum(mb, TC, 0.72, 0.62, 0.62)
    part('Turret_Main', 'Turret', t1)
    def t2(mb):
        drum(mb, CC, 0.34, 0.30, 0.36)
        mb.cylinder(V(CC[0], CC[1] - 0.05, CC[2] + 0.40), V(CC[0], CC[1] - 0.05, CC[2] + 0.46), 0.14, 0.14, M['steel'], 8)
    part('Cupola', 'Cupola', t2)
    def g1(mb):
        c = TC
        mb.cylinder(V(c[0], c[1] + 0.2, c[2] + 0.32), V(c[0], c[1] + 0.95, c[2] + 0.32), 0.045, 0.04, M['steel'], 8)
        mb.box((c[0], c[1] - 0.05, c[2] + 0.32), (0.14, 0.36, 0.18), M['steel'])
    part('MG_Main', 'Gun_Main', g1)
    def g2(mb):
        c = CC
        mb.cylinder(V(c[0], c[1] + 0.12, c[2] + 0.20), V(c[0], c[1] + 0.62, c[2] + 0.20), 0.04, 0.035, M['steel'], 8)
        mb.box((c[0], c[1] - 0.03, c[2] + 0.20), (0.11, 0.26, 0.14), M['steel'])
    part('MG_Cupola', 'Gun_Cupola', g2)
    def sw(mb):
        c = V(0.0, 0.60, 1.50)
        for k in range(16):
            a = 2 * math.pi * k / 16
            mb.cylinder(c + V(0.18 * math.cos(a), 0, 0.18 * math.sin(a)), c + V(0.18 * math.cos(a + 2 * math.pi / 16), 0, 0.18 * math.sin(a + 2 * math.pi / 16)), 0.012, 0.012, M['black'], 6)
    part('Steering_Wheel', 'Steering_Wheel', sw)


def extra_anim(arm, new_action, keyb, all_rest):
    for nm, a in (('Turret_Traverse_Left', 90), ('Turret_Traverse_Right', -90)):
        new_action(nm, 40); all_rest(0)
        for f, v in ((0, 0), (20, a), (40, 0)): keyb('Turret', f, rot=(0, 0, v))
    for nm, a in (('Cupola_Traverse_Left', 120), ('Cupola_Traverse_Right', -120)):
        new_action(nm, 40); all_rest(0)
        for f, v in ((0, 0), (20, a), (40, 0)): keyb('Cupola', f, rot=(0, 0, v))
    new_action('Guns_Recoil', 4); all_rest(0)
    for f, y in ((0, 0), (1, -0.04), (4, 0)): keyb('Gun_Main', f, loc=(0, y, 0)); keyb('Gun_Cupola', f, loc=(0, y, 0))


P = dict(fbx='Lancia_IZ', seed=180, paint=(98, 96, 78), canvas=(100, 98, 80),
         wheelbase=3.40, track=1.45, wheel_r=0.45, tyre_w=0.14, spokes=10, dual_rear=True,
         frame_w=0.85, frame_h=0.15, overhang_f=0.80, overhang_r=1.00, y_front=2.58,
         length=5.40, width=1.82, height=2.80,
         body_fn=body, extra_anim=extra_anim,
         extra_bones=[('Steering_Wheel', (0.0, 0.60, 1.50), (0.0, 0.70, 1.50)),
                      ('Turret', TC, (TC[0], TC[1] + 0.2, TC[2])), ('Cupola', CC, (CC[0], CC[1] + 0.2, CC[2]), 'Turret'),
                      ('Gun_Main', (TC[0], TC[1], TC[2] + 0.32), (TC[0], TC[1] + 0.3, TC[2] + 0.32), 'Turret'),
                      ('Gun_Cupola', (CC[0], CC[1], CC[2] + 0.2), (CC[0], CC[1] + 0.3, CC[2] + 0.2), 'Cupola')],
         attachments=[('ATT_Driver', (0.0, 0.55, 1.40)), ('ATT_Gunner_Main', (TC[0], TC[1], TC[2] + 0.4)), ('ATT_Gunner_Cupola', (CC[0], CC[1], CC[2] + 0.25)),
                      ('ATT_Muzzle_Main', (TC[0], TC[1] + 0.95, TC[2] + 0.32)), ('ATT_Muzzle_Cupola', (CC[0], CC[1] + 0.62, CC[2] + 0.2)), ('ATT_Tow_Rear', (0, -2.3, 0.6))])

if __name__ == '__main__':
    out = os.path.join(HERE, 'export'); os.makedirs(os.path.join(out, 'previews'), exist_ok=True)
    W.build(P, out, '--preview' in sys.argv)
