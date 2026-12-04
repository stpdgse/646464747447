"""LGOC B-type omnibus (London General, 1910-14; shipped to France 1914-18 as troop/supply transport). Run: python -I build_btype.py [--preview]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import wheeled_gen as W
RAD = math.radians


def body(P, parts, part, M, col, V, L):
    X = 0.96                                                                              # half body width (bus 2.083 wide overall, cited)
    def lower(mb):
        mb.box((0, -0.55, 0.95), (2 * X, 4.4, 0.05), M['black'])                         # floor
        for s in (-1, 1):
            mb.box((s * X, -0.55, 1.18), (0.05, 4.4, 0.55), M['paint'])                  # lower panel
            for k in range(5):
                y = -2.3 + 0.9 * k
                mb.box((s * X, y, 1.80), (0.05, 0.75, 0.62), M['steel'])                 # window glazing (dark)
                mb.box((s * X, y - 0.43, 1.80), (0.06, 0.06, 0.66), M['paint'])
            mb.box((s * X, -0.55, 2.56), (0.06, 4.4, 0.12), M['paint'])
            mb.box((s * X, -0.55, 2.34), (0.05, 4.4, 0.42), M['paint'])                  # upper panel band (route boards)                  # rocker/waist rail
        mb.box((0, 1.65, 1.80), (2 * X, 0.05, 1.70), M['paint'])                         # front bulkhead
        mb.box((0, -2.78, 1.85), (2 * X, 0.05, 1.70), M['paint'])                        # rear bulkhead (platform side is open on the nearside)
        mb.box((0, -0.55, 2.62), (2 * X, 4.4, 0.06), M['paint'])                         # upper-deck floor
        for k in range(4):
            mb.box((0, -2.0 + k * 1.1, 1.20), (0.7, 0.45, 0.06), M['wood'])              # lower-saloon bench seating
        mb.box((0, -1.8, 1.10), (1.9, 0.05, 0.4), M['wood'])
    part('Body_Lower', 'Body', lower)
    def upper(mb):
        for s in (-1, 1):
            mb.box((s * X, -0.55, 2.95), (0.05, 4.4, 0.60), M['paint'])                  # upper-deck side panels with route boards
            for k in range(8):
                mb.cylinder(V(s * (X - 0.02), -2.5 + k * 0.62, 3.25), V(s * (X - 0.02), -2.5 + k * 0.62, 3.80), 0.020, 0.020, M['steel'], 6)   # rail stanchions
            mb.box((s * (X - 0.02), -0.55, 3.80), (0.04, 4.4, 0.04), M['steel'])
        for k in range(7):
            for s in (-1, 1):
                mb.box((s * 0.45, -2.3 + k * 0.65, 2.88), (0.40, 0.38, 0.12), M['wood'])    # knifeboard (back-to-back) seat blocks
        mb.box((0, -0.55, 3.00), (0.14, 4.4, 0.40), M['wood'])                           # central knifeboard
        mb.box((0, 1.65, 3.10), (2 * X, 0.05, 0.80), M['paint'])                         # front dash board
        mb.box((0, -2.78, 3.45), (1.4, 0.05, 0.60), M['paint'])                          # rear advertisement board
    part('Body_Upper', 'Body', upper)
    def front(mb):
        mb.box((0, 2.25, 1.15), (1.10, 0.80, 0.70), M['paint'])                          # bonnet / radiator housing (forward driver's position)
        mb.box((0, 2.78, 1.10), (0.95, 0.06, 0.62), M['brass'])                          # radiator
        for k in range(-4, 5): mb.box((k * 0.09, 2.815, 1.10), (0.02, 0.01, 0.55), M['black'])
        mb.box((0, 1.85, 1.35), (1.7, 0.70, 0.06), M['wood'])                            # driver's seat platform
        mb.box((0, 1.80, 1.50), (0.7, 0.10, 0.45), M['leather'])
        for s in (-1, 1):
            mb.cylinder(V(s * 0.75, 2.62, 1.40), V(s * 0.75, 2.78, 1.40), 0.10, 0.09, M['brass'], 12)    # lamps
        mb.box((0, 1.70, 2.00), (1.5, 0.04, 0.52), M['steel'])                           # windscreen frame stub
    part('Front_Radiator', 'Body', front)
    def stairs(mb):
        for k in range(8):
            mb.box((0.80, -3.0 - 0.05 * k, 0.95 + 0.17 * k), (0.60, 0.06, 0.04), M['wood'])   # open outside staircase (nearside, rear)
        for s in (0.5, 1.1): mb.cylinder(V(s, -2.95, 0.95), V(s, -3.35, 2.25), 0.020, 0.020, M['steel'], 6)
        mb.box((0.0, -3.05, 0.95), (2.0, 0.55, 0.06), M['wood'])                         # rear platform
        mb.cylinder(V(-0.9, -3.30, 0.95), V(-0.9, -3.30, 2.2), 0.025, 0.025, M['steel'], 6)  # grab pole
    part('Stairs_Platform', 'Body', stairs)
    def sw(mb):
        c = V(0.0, 1.85, 1.65)
        n = 18
        for k in range(n):
            a = 2 * math.pi * k / n
            mb.cylinder(c + V(0.22 * math.cos(a), 0.0, 0.22 * math.sin(a)), c + V(0.22 * math.cos(a + 2 * math.pi / n), 0.0, 0.22 * math.sin(a + 2 * math.pi / n)), 0.014, 0.014, M['black'], 6)
        for k in range(3):
            mb.cylinder(c, c + V(0.22 * math.cos(k * 2.09), 0, 0.22 * math.sin(k * 2.09)), 0.010, 0.010, M['black'], 6)
        mb.cylinder(c + V(0, 0.02, 0), c + V(0, -0.30, -0.45), 0.02, 0.02, M['steel'], 6)
    part('Steering_Wheel', 'Steering_Wheel', sw)
    def door(mb):
        mb.box((0.96, -2.00, 1.50), (0.04, 0.8, 1.5), M['paint'])
        mb.box((0.99, -2.30, 1.55), (0.025, 0.05, 0.05), M['brass'])
    part('Door_R', 'Door_R', door)


def extra_anim(arm, new_action, keyb, all_rest):
    new_action('Door_Open_R', 24); all_rest(0)
    for f, a in ((0, 0), (12, 80), (24, 0)): keyb('Door_R', f, rot=(0, 0, a))


P = dict(fbx='LGOC_B_Type', seed=210, paint=(104, 36, 32), canvas=(96, 90, 70),
         wheelbase=3.90, track=1.62, wheel_r=0.46, rear_wheel_r=0.46, tyre_w=0.14, spokes=12, dual_rear=False,
         frame_w=1.00, frame_h=0.20, overhang_f=1.15, overhang_r=1.88, y_front=3.10,
         length=6.925, width=2.083, height=3.85,
         body_fn=body, extra_anim=extra_anim,
         extra_bones=[('Steering_Wheel', (0, 1.85, 1.65), (0, 1.95, 1.65)), ('Door_R', (0.96, -1.60, 1.0), (0.96, -1.50, 1.0))],
         attachments=[('ATT_Driver', (0.0, 1.85, 1.55)), ('ATT_Conductor', (0.0, -3.0, 1.25)), ('ATT_Headlamp_L', (-0.75, 2.78, 1.40)),
                      ('ATT_Headlamp_R', (0.75, 2.78, 1.40)), ('ATT_Tow', (0, 3.12, 0.55)), ('ATT_Exhaust', (0.4, -3.4, 0.5)),
                      ('ATT_Upper_Deck', (0.0, -0.5, 2.7)), ('ATT_Passenger_Lower', (0.0, -0.5, 1.25))])

if __name__ == '__main__':
    out = os.path.join(HERE, 'export'); os.makedirs(os.path.join(out, 'previews'), exist_ok=True)
    W.build(P, out, '--preview' in sys.argv)
