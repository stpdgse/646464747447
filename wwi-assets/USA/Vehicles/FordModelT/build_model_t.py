"""Ford Model T touring car, 1917 (also the British/Empire and French staff-car workhorse). Run: python -I build_model_t.py [--preview]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import wheeled_gen as W
RAD = math.radians


def body(P, parts, part, M, col, V, L):
    ZA = P['wheel_r']
    def tub(mb):
        for s in (-1, 1):
            mb.box((s * 0.62, -0.45, 0.88), (0.05, 1.70, 0.40), M['paint'])                       # side panels
            mb.box((s * 0.74, -0.45, 0.52), (0.20, 1.90, 0.03), M['black'])                       # running boards
        mb.box((0, -1.30, 0.88), (1.30, 0.05, 0.40), M['paint'])                                  # rear panel
        mb.box((0, -0.45, 0.66), (1.24, 1.70, 0.05), M['black'])                                  # floor
        mb.box((0, 0.58, 0.95), (1.30, 0.06, 0.55), M['paint'])                                   # dash / cowl
        mb.box((0, 0.35, 0.69), (1.24, 0.40, 0.03), M['wood'])                                     # foot boards
        mb.box((0, -0.02, 0.80), (1.18, 0.50, 0.12), M['leather'])                                 # front seat base
        mb.box((0, -0.28, 1.00), (1.18, 0.10, 0.34), M['leather'])                                 # front seat back
        mb.box((0, -0.80, 0.80), (1.18, 0.50, 0.12), M['leather'])                                 # rear seat base
        mb.box((0, -1.08, 1.00), (1.18, 0.10, 0.34), M['leather'])                                 # rear seat back
        mb.cylinder(V(0.0, 0.58, 0.95), V(0.0, 0.46, 1.08), 0.018, 0.018, M['steel'], 6)         # steering column
        mb.cylinder(V(0, -1.46, 0.62), V(0, -1.30, 0.62), 0.12, 0.12, M['black'], 10)            # fuel tank (rear) stub
        mb.box((0.0, -1.42, 0.60), (0.80, 0.18, 0.20), M['black'])                                # rear tool/tank box
    part('Body_Tub', 'Body', tub)
    def bonnet(mb):
        mb.box((0, 1.00, 1.08), (0.46, 0.90, 0.28), M['paint'], taper=(0.84, 1.0))               # engine cover
        mb.box((0, 1.00, 1.24), (0.08, 0.88, 0.02), M['steel'])                                   # hinge strip
        for s in (-1, 1):
            for k in range(4):
                mb.box((s * 0.236, 0.75 + k * 0.1, 1.08), (0.008, 0.03, 0.12), M['black'])        # louvres
        mb.box((0, 1.56, 0.98), (0.42, 0.10, 0.56), M['brass'])                                   # radiator shell
        for k in range(-3, 4):
            mb.box((k * 0.05, 1.615, 0.98), (0.012, 0.008, 0.48), M['black'])                    # core
        mb.cylinder(V(0, 1.56, 1.26), V(0, 1.56, 1.31), 0.035, 0.03, M['brass'], 8)              # radiator cap
        mb.cylinder(V(0, 1.62, 0.62), V(0, 1.72, 0.62), 0.014, 0.014, M['steel'], 6)             # starting crank
        mb.box((0, 1.74, 0.62), (0.015, 0.03, 0.10), M['steel'])
        for s in (-1, 1):
            mb.cylinder(V(s * 0.42, 1.32, 1.14), V(s * 0.42, 1.44, 1.14), 0.11, 0.10, M['brass'], 12)   # headlamps
            mb.cylinder(V(s * 0.42, 1.44, 1.14), V(s * 0.42, 1.455, 1.14), 0.09, 0.09, M['steel'], 12)
            mb.cylinder(V(s * 0.42, 1.32, 1.02), V(s * 0.42, 1.32, 1.14), 0.012, 0.012, M['black'], 6)
    part('Bonnet_Radiator', 'Body', bonnet)
    def screen(mb):
        for s in (-1, 1):
            mb.box((s * 0.60, 0.55, 1.30), (0.025, 0.025, 0.52), M['brass'])
        mb.box((0, 0.55, 1.56), (1.20, 0.025, 0.025), M['brass'])
        mb.box((0, 0.55, 1.14), (1.20, 0.025, 0.025), M['brass'])
        mb.quad(V(-0.59, 0.55, 1.15), V(0.59, 0.55, 1.15), V(0.59, 0.55, 1.55), V(-0.59, 0.55, 1.55), M['steel'], double_sided=True)
    part('Windscreen', 'Body', screen)
    def hood(mb):                                                                                # folded-up canvas top on bows
        for y in (0.45, -0.20, -0.75, -1.30):
            for s in (-1, 1):
                mb.box((s * 0.62, y, 1.60), (0.025, 0.025, 0.55), M['black'])
            mb.box((0, y, 1.86), (1.28, 0.03, 0.03), M['black'])
        for y0, y1 in ((0.45, -0.20), (-0.20, -0.75), (-0.75, -1.30)):
            mb.box((0, (y0 + y1) / 2, 1.88), (1.30, abs(y1 - y0), 0.012), M['canvas'])
        mb.box((0, 0.45, 1.88), (1.30, 0.05, 0.03), M['canvas'])
        for s in (-1, 1):
            mb.box((s * 0.65, -0.425, 1.62), (0.010, 1.75, 0.50), M['canvas'])                    # side curtains rolled
    part('Hood', 'Body', hood)
    for nm, s, bn in (('Door_L', -1, 'Door_L'), ('Door_R', 1, 'Door_R')):
        def door(mb, s=s):
            mb.box((s * 0.66, -0.20, 0.92), (0.035, 0.60, 0.46), M['paint'])
            mb.box((s * 0.68, -0.40, 1.05), (0.025, 0.05, 0.04), M['brass'])                      # handle
            mb.box((s * 0.665, -0.20, 1.17), (0.040, 0.60, 0.02), M['black'])
        part('Door_' + ('L' if s < 0 else 'R'), bn, door)
    def wheel(mb):
        mb.cylinder(V(0.28, 0.36, 1.16), V(0.28, 0.36, 1.16), 0.01, 0.01, M['black'], 3)
        pts = 16
        for k in range(pts):
            a = 2 * math.pi * k / pts
            mb.box((0.0, 0.42 + 0.0 * math.sin(a) + 0.0, 0.0), (0.001, 0.001, 0.001), M['black'])
    # steering wheel (ring + spokes) pivots at the column top
    def sw(mb):
        c = V(0.0, 0.46, 1.08)
        n = 16
        for k in range(n):
            a = 2 * math.pi * k / n
            mb.cylinder(c + V(0.17 * math.cos(a), 0.0, 0.17 * math.sin(a)), c + V(0.17 * math.cos(a + 2 * math.pi / n), 0.0, 0.17 * math.sin(a + 2 * math.pi / n)), 0.012, 0.012, M['black'], 6)
        for k in range(2):
            mb.cylinder(c + V(-0.17 * math.cos(k * math.pi / 2), 0, -0.17 * math.sin(k * math.pi / 2)), c + V(0.17 * math.cos(k * math.pi / 2), 0, 0.17 * math.sin(k * math.pi / 2)), 0.009, 0.009, M['black'], 6)
        mb.cylinder(c + V(0, 0.01, 0), c + V(0, -0.03, 0), 0.025, 0.025, M['brass'], 8)
    part('Steering_Wheel', 'Steering_Wheel', sw)


def extra_anim(arm, new_action, keyb, all_rest):
    for nm, sgn in (('Door_Open_L', -1), ('Door_Open_R', 1)):
        new_action(nm, 24); all_rest(0)
        b = 'Door_L' if sgn < 0 else 'Door_R'
        for f, a in ((0, 0), (12, 70 * sgn), (24, 0)): keyb(b, f, rot=(0, 0, a))


P = dict(fbx='Ford_Model_T', seed=120, paint=(46, 52, 44), canvas=(112, 106, 80),
         wheelbase=2.54, track=1.42, wheel_r=0.38, tyre_w=0.095, spokes=12,
         frame_w=0.80, frame_h=0.17, overhang_f=0.33, overhang_r=0.40, y_front=1.58,
         length=3.40, width=1.68, height=1.88,
         body_fn=body, extra_anim=extra_anim,
         extra_bones=[('Steering_Wheel', (0, 0.46, 1.08), (0, 0.56, 1.08)),
                      ('Door_L', (-0.66, 0.10, 0.92), (-0.66, 0.20, 0.92)), ('Door_R', (0.66, 0.10, 0.92), (0.66, 0.20, 0.92))],
         attachments=[('ATT_Driver', (0.0, 0.05, 0.95)), ('ATT_Passenger', (0.0, -0.85, 0.95)),
                      ('ATT_Headlamp_L', (-0.42, 1.44, 1.14)), ('ATT_Headlamp_R', (0.42, 1.44, 1.14)),
                      ('ATT_Tow', (0, 1.74, 0.55)), ('ATT_Exhaust', (0.3, -1.45, 0.45))])

if __name__ == '__main__':
    out = os.path.join(HERE, 'export'); os.makedirs(os.path.join(out, 'previews'), exist_ok=True)
    W.build(P, out, '--preview' in sys.argv)
