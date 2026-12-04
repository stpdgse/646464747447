"""Austin armoured car (Series 1914; Russian service / Austin-Putilov family): twin side-by-side Maxim turrets. Run: python -I build_austin.py [--preview]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import wheeled_gen as W
RAD = math.radians
TL = (-0.50, -0.95, 1.66); TR = (0.50, -0.95, 1.66)         # turret centres


def octa(mb, mat, c, r0, r1, h, V, steel):
    rings = []
    for z, r in ((c[2], r0), (c[2] + h, r1)):
        rings.append([V(c[0] + r * math.cos(RAD(45 * k + 22.5)), c[1] + r * math.sin(RAD(45 * k + 22.5)), z) for k in range(8)])
    mb.tube_ring_frame(rings, mat, flat=True)
    mb.polygon_prism([(c[0] + r1 * math.cos(RAD(45 * k + 22.5)), c[1] + r1 * math.sin(RAD(45 * k + 22.5))) for k in range(8)], c[2] + h, c[2] + h + 0.04, mat, plane='XY')
    mb.cylinder(V(c[0], c[1] - 0.05, c[2] + h + 0.04), V(c[0], c[1] - 0.05, c[2] + h + 0.13), 0.15, 0.15, steel, 10)


def body(P, parts, part, M, col, V, L):
    def hull(mb):
        mb.box((0, -0.30, 1.05), (1.80, 2.60, 1.0), M['paint'])                           # armoured body
        mb.box((0, 0.95, 1.55), (1.80, 0.05, 0.60), M['paint'])                            # driver front plate
        for sx in (-1, 1):
            mb.box((sx * 0.90, -0.30, 1.50), (0.05, 2.60, 0.45), M['paint'])
        mb.box((0, 0.55, 1.90), (1.70, 0.8, 0.05), M['paint'])                             # cab roof
        mb.box((0, -1.62, 1.10), (1.80, 0.05, 0.9), M['paint'])                            # rear plate
        mb.box((0, -1.1, 1.62), (1.80, 1.1, 0.05), M['paint'])                             # turret deck
        for k in range(3):
            mb.box((0, 0.95, 1.58 + 0.0), (0.45 if k == 1 else 0.28, 0.07, 0.12), M['black'] if False else M['steel'], rot=(0, 0, 0)) if False else None
        for sx in (-1, 1):
            mb.box((sx * 0.45, 0.96, 1.62), (0.30, 0.06, 0.12), M['black'])                # vision slits
    part('Armour_Hull', 'Body', hull)
    def bonnet(mb):
        mb.box((0, 1.60, 1.20), (0.95, 1.25, 0.60), M['paint'], taper=(0.9, 1.0))
        mb.box((0, 2.26, 1.15), (0.55, 0.07, 0.62), M['steel'])
        for k in range(-3, 4): mb.box((k * 0.07, 2.30, 1.15), (0.012, 0.01, 0.55), M['black'])
        for sx in (-1, 1): mb.cylinder(V(sx * 0.46, 2.10, 1.05), V(sx * 0.46, 2.28, 1.05), 0.10, 0.09, M['brass'], 12)
    part('Bonnet_Radiator', 'Body', bonnet)
    for nm, c, b in (('Turret_L', TL, 'Turret_L'), ('Turret_R', TR, 'Turret_R')):
        def t(mb, c=c): octa(mb, M['paint'], c, 0.45, 0.38, 1.0, V, M['steel'])
        part(nm, b, t)
    for nm, c, b in (('Maxim_L', TL, 'Gun_L'), ('Maxim_R', TR, 'Gun_R')):
        def g(mb, c=c):
            mb.cylinder(V(c[0], c[1] + 0.15, c[2] + 0.70), V(c[0], c[1] + 0.95, c[2] + 0.70), 0.05, 0.045, M['steel'], 10)       # Maxim water jacket (shielded)
            mb.box((c[0], c[1] - 0.05, c[2] + 0.70), (0.14, 0.36, 0.18), M['steel'])
            mb.cylinder(V(c[0], c[1] + 0.95, c[2] + 0.70), V(c[0], c[1] + 1.05, c[2] + 0.70), 0.013, 0.012, M['black'], 6)
        part(nm, b, g)
    def sw(mb):
        c = V(0.0, 0.50, 1.50)
        for k in range(16):
            a = 2 * math.pi * k / 16
            mb.cylinder(c + V(0.18 * math.cos(a), 0, 0.18 * math.sin(a)), c + V(0.18 * math.cos(a + 2 * math.pi / 16), 0, 0.18 * math.sin(a + 2 * math.pi / 16)), 0.012, 0.012, M['black'], 6)
        mb.cylinder(c + V(-0.18, 0, 0), c + V(0.18, 0, 0), 0.009, 0.009, M['black'], 6)
    part('Steering_Wheel', 'Steering_Wheel', sw)


def extra_anim(arm, new_action, keyb, all_rest):
    for nm, a in (('Turrets_Traverse_Left', 90), ('Turrets_Traverse_Right', -90)):
        new_action(nm, 40); all_rest(0)
        for f, v in ((0, 0), (20, a), (40, 0)): keyb('Turret_L', f, rot=(0, 0, v)); keyb('Turret_R', f, rot=(0, 0, v))
    new_action('Guns_Recoil', 4); all_rest(0)
    for f, y in ((0, 0), (1, -0.04), (4, 0)): keyb('Gun_L', f, loc=(0, y, 0)); keyb('Gun_R', f, loc=(0, y, 0))


P = dict(fbx='Austin_Armoured_Car', seed=170, paint=(70, 76, 62), canvas=(100, 98, 80),
         wheelbase=3.40, track=1.50, wheel_r=0.42, tyre_w=0.14, spokes=10, dual_rear=True,
         frame_w=0.85, frame_h=0.15, overhang_f=0.75, overhang_r=0.70, y_front=2.55,
         length=4.90, width=2.03, height=2.84,
         body_fn=body, extra_anim=extra_anim,
         extra_bones=[('Steering_Wheel', (0.0, 0.50, 1.50), (0.0, 0.60, 1.50)),
                      ('Turret_L', TL, (TL[0], TL[1] + 0.2, TL[2])), ('Turret_R', TR, (TR[0], TR[1] + 0.2, TR[2])),
                      ('Gun_L', (TL[0], TL[1], TL[2] + 0.70), (TL[0], TL[1] + 0.3, TL[2] + 0.70), 'Turret_L'),
                      ('Gun_R', (TR[0], TR[1], TR[2] + 0.70), (TR[0], TR[1] + 0.3, TR[2] + 0.70), 'Turret_R')],
         attachments=[('ATT_Driver', (0.0, 0.40, 1.40)), ('ATT_Gunner_L', (TL[0], TL[1], TL[2] + 0.4)), ('ATT_Gunner_R', (TR[0], TR[1], TR[2] + 0.4)),
                      ('ATT_Muzzle_L', (TL[0], TL[1] + 1.05, TL[2] + 0.70)), ('ATT_Muzzle_R', (TR[0], TR[1] + 1.05, TR[2] + 0.70)), ('ATT_Tow_Rear', (0, -1.7, 0.6)), ('ATT_Exhaust', (0.5, -1.6, 0.5))])

if __name__ == '__main__':
    out = os.path.join(HERE, 'export'); os.makedirs(os.path.join(out, 'previews'), exist_ok=True)
    W.build(P, out, '--preview' in sys.argv)
