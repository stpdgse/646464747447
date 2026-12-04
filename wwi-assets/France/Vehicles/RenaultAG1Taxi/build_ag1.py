"""Renault AG1 landaulet 'Taxi de la Marne' (France, 1905-1914; 600 taxis ferried troops to the Marne in Sept 1914). Run: python -I build_ag1.py [--preview]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import wheeled_gen as W
RAD = math.radians


def body(P, parts, part, M, col, V, L):
    X = 0.66
    def cabin(mb):
        mb.box((0, -0.30, 0.70), (2 * 0.62, 1.50, 0.06), M['black'])                           # floor
        for s in (-1, 1):
            mb.box((s * 0.62, -0.30, 0.98), (0.04, 1.50, 0.50), M['paint'])                    # side panels
            mb.box((s * 0.62, -0.62, 1.52), (0.04, 0.70, 0.54), M['steel'])                    # side glass (rear passenger)
            mb.box((s * 0.62, 0.12, 1.30), (0.04, 0.14, 0.30), M['paint'])
            mb.box((s * 0.71, -0.30, 0.55), (0.14, 1.50, 0.025), M['black'])                   # running boards
        mb.box((0, -1.06, 1.25), (1.24, 0.04, 1.10), M['paint'])                               # rear panel
        mb.box((0, 0.40, 1.20), (1.24, 0.04, 0.95), M['paint'])                                # partition behind driver
        mb.box((0, -0.55, 0.90), (1.10, 0.55, 0.14), M['leather'])                             # rear bench seat
        mb.box((0, -0.86, 1.15), (1.10, 0.10, 0.40), M['leather'])
        mb.box((0, -0.30, 2.08), (1.28, 0.60, 0.04), M['paint'])                               # fixed roof section (over passengers)
        for s in (-1, 1): mb.box((s * 0.62, -0.30, 1.82), (0.04, 0.60, 0.46), M['paint'])
    part('Cabin', 'Body', cabin)
    def driver(mb):
        mb.box((0, 0.65, 0.90), (1.20, 0.10, 0.50), M['paint'])                                # dash / scuttle
        mb.box((0, 0.88, 0.82), (1.10, 0.50, 0.14), M['leather'])                              # driver bench
        mb.box((0, 1.00, 0.76), (1.00, 0.10, 0.50), M['paint'])
        mb.box((0, 0.88, 1.10), (1.10, 0.06, 0.40), M['leather'])
        for s in (-1, 1): mb.box((s * 0.58, 1.00, 1.74), (0.025, 0.025, 0.80), M['brass'])
        mb.box((0, 1.00, 2.12), (1.20, 0.025, 0.025), M['brass'])                              # windscreen frame/top
        mb.quad(V(-0.57, 1.00, 1.40), V(0.57, 1.00, 1.40), V(0.57, 1.00, 2.10), V(-0.57, 1.00, 2.10), M['steel'], double_sided=True)
    part('Driver_Area', 'Body', driver)
    def bonnet(mb):
        mb.box((0, 1.43, 1.10), (0.62, 0.90, 0.32), M['paint'], taper=(0.85, 1.0))             # sloped hood
        mb.box((0, 1.92, 1.06), (0.56, 0.05, 0.50), M['brass'])                                # radiator (behind the engine on the AG1: front-mounted cooler shown)
        for k in range(-3, 4): mb.box((k * 0.07, 1.955, 1.06), (0.014, 0.01, 0.44), M['black'])
        mb.cylinder(V(0, 1.92, 1.33), V(0, 1.92, 1.38), 0.03, 0.025, M['brass'], 8)
        for s in (-1, 1):
            mb.cylinder(V(s * 0.45, 1.68, 1.12), V(s * 0.45, 1.80, 1.12), 0.10, 0.09, M['brass'], 12)   # headlamps
    part('Bonnet', 'Body', bonnet)
    def hood(mb):                                                                               # folded landaulet hood at the rear
        for y in (-0.62, -0.80, -0.98):
            mb.box((0, y, 1.78), (1.20, 0.03, 0.03), M['black'])
        mb.box((0, -0.80, 1.96), (1.22, 0.55, 0.16), M['canvas'])
        mb.box((0, -1.08, 1.70), (1.0, 0.05, 0.30), M['canvas'])
    part('Folded_Hood', 'Body', hood)
    def sw(mb):
        c = V(0.0, 0.78, 1.10)
        n = 18
        for k in range(n):
            a = 2 * math.pi * k / n
            mb.cylinder(c + V(0.20 * math.cos(a), 0.0, 0.20 * math.sin(a)), c + V(0.20 * math.cos(a + 2 * math.pi / n), 0.0, 0.20 * math.sin(a + 2 * math.pi / n)), 0.012, 0.012, M['black'], 6)
        for k in range(2):
            mb.cylinder(c + V(-0.20 * math.cos(k * math.pi / 2), 0, -0.20 * math.sin(k * math.pi / 2)), c + V(0.20 * math.cos(k * math.pi / 2), 0, 0.20 * math.sin(k * math.pi / 2)), 0.009, 0.009, M['black'], 6)
        mb.cylinder(c + V(0, 0.02, 0), c + V(0, 0.0, -0.36), 0.018, 0.018, M['steel'], 6)
    part('Steering_Wheel', 'Steering_Wheel', sw)
    for nm, s in (('Door_L', -1), ('Door_R', 1)):
        def door(mb, s=s):
            mb.box((s * 0.65, -0.62, 1.10), (0.035, 0.70, 0.90), M['paint'])
            mb.box((s * 0.675, -0.38, 1.22), (0.025, 0.06, 0.04), M['brass'])
        part(nm, nm, door)


def extra_anim(arm, new_action, keyb, all_rest):
    for nm, sgn in (('Door_Open_L', -1), ('Door_Open_R', 1)):
        new_action(nm, 24); all_rest(0)
        b = 'Door_L' if sgn < 0 else 'Door_R'
        for f, a in ((0, 0), (12, 80 * sgn), (24, 0)): keyb(b, f, rot=(0, 0, a))


P = dict(fbx='Renault_AG1_Taxi', seed=220, paint=(44, 52, 78), canvas=(40, 36, 32),
         wheelbase=2.62, track=1.25, wheel_r=0.36, tyre_w=0.085, spokes=12,
         frame_w=0.72, frame_h=0.16, overhang_f=0.50, overhang_r=0.46, y_front=1.81,
         length=3.70, width=1.60, height=2.10,
         body_fn=body, extra_anim=extra_anim,
         extra_bones=[('Steering_Wheel', (0, 0.78, 1.10), (0, 0.88, 1.10)),
                      ('Door_L', (-0.65, -0.28, 1.10), (-0.65, -0.18, 1.10)), ('Door_R', (0.65, -0.28, 1.10), (0.65, -0.18, 1.10))],
         attachments=[('ATT_Driver', (0.0, 0.88, 0.95)), ('ATT_Passenger', (0.0, -0.55, 0.95)), ('ATT_Headlamp_L', (-0.45, 1.80, 1.12)),
                      ('ATT_Headlamp_R', (0.45, 1.80, 1.12)), ('ATT_Tow', (0, 1.83, 0.55)), ('ATT_Exhaust', (0.3, -1.4, 0.45))])

if __name__ == '__main__':
    out = os.path.join(HERE, 'export'); os.makedirs(os.path.join(out, 'previews'), exist_ok=True)
    W.build(P, out, '--preview' in sys.argv)
