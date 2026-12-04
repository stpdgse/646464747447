"""US Army Standard B 'Liberty' 3-5 ton truck (1917). Run: python -I build_liberty.py [--preview]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import wheeled_gen as W


def body(P, parts, part, M, col, V, L):
    def cab(mb):
        mb.box((0, 1.00, 1.55), (1.80, 0.06, 0.80), M['paint'])                          # firewall/cowl
        mb.box((0, 0.55, 1.15), (1.80, 1.00, 0.08), M['wood'])                           # cab floor
        for s in (-1, 1):
            mb.box((s * 0.90, 0.50, 1.38), (0.05, 1.00, 0.40), M['paint'])               # cab side panels
        mb.box((0, 0.35, 1.45), (1.50, 0.50, 0.12), M['leather'])                        # seat
        mb.box((0, 0.08, 1.68), (1.50, 0.10, 0.45), M['leather'])                        # seat back
        mb.box((0, 0.95, 1.38), (1.6, 0.08, 0.30), M['black'])                           # dash
        mb.cylinder(V(0.38, 0.95, 1.50), V(0.38, 0.62, 1.78), 0.02, 0.02, M['steel'], 6)  # steering column
        for s in (-1, 1):
            mb.box((s * 1.0, 0.80, 0.62 + 0.0), (0.25, 1.0, 0.03), M['black'])           # running boards
            mb.box((s * 0.90, 1.30, 1.32), (0.04, 0.35, 0.30), M['paint'])
    part('Cab', 'Body', cab)
    def bonnet(mb):
        mb.box((0, 1.75, 1.52), (0.90, 1.55, 0.62), M['paint'], taper=(0.88, 1.0))
        for s in (-1, 1):
            for k in range(7):
                mb.box((s * 0.455, 1.25 + k * 0.17, 1.52), (0.01, 0.05, 0.38), M['black'])
        mb.box((0, 2.60, 1.40), (0.86, 0.14, 0.92), M['steel'])                          # radiator shell
        for k in range(-5, 6):
            mb.box((k * 0.07, 2.675, 1.40), (0.02, 0.01, 0.80), M['black'])
        mb.cylinder(V(0, 2.60, 1.88), V(0, 2.60, 1.95), 0.05, 0.04, M['brass'], 8)
        for s in (-1, 1):
            mb.cylinder(V(s * 0.60, 2.35, 1.62), V(s * 0.60, 2.52, 1.62), 0.12, 0.11, M['brass'], 12)   # headlamps
            mb.cylinder(V(s * 0.60, 2.52, 1.62), V(s * 0.60, 2.535, 1.62), 0.10, 0.10, M['steel'], 12)
        mb.cylinder(V(0, 2.66, 0.85), V(0, 2.78, 0.85), 0.015, 0.015, M['steel'], 6)    # starting crank
    part('Bonnet_Radiator', 'Body', bonnet)
    def screen(mb):
        for s in (-1, 1):
            mb.box((s * 0.88, 0.98, 1.80), (0.03, 0.03, 0.70), M['black'])
        mb.box((0, 0.98, 2.15), (1.76, 0.03, 0.03), M['black'])
        mb.quad(V(-0.87, 0.98, 1.50), V(0.87, 0.98, 1.50), V(0.87, 0.98, 2.14), V(-0.87, 0.98, 2.14), M['steel'], double_sided=True)
    part('Windscreen', 'Body', screen)
    def bed(mb):
        z0, y0, y1, w = 1.20, -0.30, -3.78, 2.18
        mb.box((0, (y0 + y1) / 2, z0), (w, y0 - y1, 0.08), M['wood'])                    # floor
        for s in (-1, 1):
            mb.box((s * w / 2, (y0 + y1) / 2, z0 + 0.25), (0.05, y0 - y1, 0.42), M['wood'])   # side boards
            for k in range(5):
                mb.box((s * (w / 2 + 0.03), y0 - 0.2 - k * 0.80, z0 + 0.25), (0.03, 0.06, 0.44), M['black'])  # stakes
        mb.box((0, y0 + 0.02, z0 + 0.25), (w, 0.05, 0.42), M['wood'])                    # headboard
        for k in range(6):
            mb.box((0, y0 - 0.1 - k * 0.65, z0 - 0.08), (w - 0.1, 0.10, 0.08), M['wood'])     # cross-bearers
    part('Cargo_Bed', 'Body', bed)
    def gate(mb):
        mb.box((0, -3.80, 1.45), (2.18, 0.05, 0.42), M['wood'])
        for s in (-1, 1):
            mb.box((s * 0.6, -3.825, 1.45), (0.14, 0.03, 0.12), M['steel'])
    part('Tailgate', 'Tailgate', gate)
    def cover(mb):
        for y in (-0.50, -1.30, -2.10, -2.90, -3.55):
            for s in (-1, 1):
                mb.box((s * 1.08, y, 1.95), (0.03, 0.03, 1.00), M['black'])
            mb.box((0, y, 2.46), (2.20, 0.03, 0.03), M['black'])
        mb.box((0, -2.10, 2.48), (2.24, 3.30, 0.012), M['canvas'])
        for s in (-1, 1):
            mb.box((s * 1.10, -2.10, 1.98), (0.010, 3.30, 0.90), M['canvas'])
    part('Canvas_Cover', 'Body', cover)
    def sw(mb):
        c = V(0.38, 0.62, 1.78)
        n = 16
        import math as m
        for k in range(n):
            a = 2 * m.pi * k / n
            mb.cylinder(c + V(0.20 * m.cos(a), 0.0, 0.20 * m.sin(a)), c + V(0.20 * m.cos(a + 2 * m.pi / n), 0.0, 0.20 * m.sin(a + 2 * m.pi / n)), 0.014, 0.014, M['black'], 6)
        mb.cylinder(c + V(-0.20, 0, 0), c + V(0.20, 0, 0), 0.010, 0.010, M['black'], 6)
        mb.cylinder(c + V(0, 0, -0.20), c + V(0, 0, 0.20), 0.010, 0.010, M['black'], 6)
    part('Steering_Wheel', 'Steering_Wheel', sw)


def extra_anim(arm, new_action, keyb, all_rest):
    new_action('Tailgate_Open', 24); all_rest(0)
    for f, a in ((0, 0), (24, 88)): keyb('Tailgate', f, rot=(a, 0, 0))


P = dict(fbx='Liberty_Truck', seed=140, paint=(70, 74, 56), canvas=(112, 106, 80),
         wheelbase=4.08, track=1.62, wheel_r=0.46, rear_wheel_r=0.50, tyre_w=0.13, spokes=10, dual_rear=True,
         frame_w=0.92, frame_h=0.49, overhang_f=0.60, overhang_r=1.66, y_front=2.62,
         length=6.60, width=2.26, height=2.60,
         body_fn=body, extra_anim=extra_anim,
         extra_bones=[('Steering_Wheel', (0.38, 0.62, 1.78), (0.38, 0.72, 1.78)), ('Tailgate', (0, -3.80, 1.24), (0, -3.87, 1.24))],
         attachments=[('ATT_Driver', (0.38, 0.35, 1.55)), ('ATT_Passenger', (-0.38, 0.35, 1.55)), ('ATT_Cargo_Center', (0, -2.1, 1.3)),
                      ('ATT_Headlamp_L', (-0.60, 2.53, 1.62)), ('ATT_Headlamp_R', (0.60, 2.53, 1.62)), ('ATT_Tow_Front', (0, 2.75, 0.75)),
                      ('ATT_Tow_Rear', (0, -3.88, 0.85))])

if __name__ == '__main__':
    out = os.path.join(HERE, 'export'); os.makedirs(os.path.join(out, 'previews'), exist_ok=True)
    W.build(P, out, '--preview' in sys.argv)
