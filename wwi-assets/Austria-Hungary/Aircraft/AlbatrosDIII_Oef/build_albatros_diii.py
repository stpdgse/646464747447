"""Albatros D.III (Oef) series 153, Austro-Hungarian (Oeffag) fighter: sesquiplane with V-struts, plywood semi-monocoque fuselage,
inline engine under a metal nose, spinner, two machine guns, full cockpit, animated control surfaces (ailerons on the upper wing), gear, prop.
Run: /opt/venvs/wwi/bin/python -I build_albatros_diii.py [--preview]   Output: export/Albatros_DIII_Oef.fbx
Axes: +Y nose, +X right, Z up, 1 unit = 1 m. Conventions as the Fokker D.VII / Sopwith Camel builds (see their scripts)."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'Germany', 'Aircraft', 'FokkerDVII'))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
import wwi_lib as L  # noqa: E402
import build_fokker_dvii as D  # noqa: E402  (helpers only)

OUT = os.path.join(HERE, 'export'); TEXD = os.path.join(OUT, 'textures'); PREV = os.path.join(OUT, 'previews')


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


SPAN_U, SPAN_L = 9.00, 8.73              # cited (Wikipedia, D.III (Oef) series 153)
CH_U, CH_L = 1.60, 1.05                  # estimated chords (sesquiplane: lower chord about two thirds of the upper)
GAP, STAGGER = 1.50, 0.30
Z_U = 2.25
Z_L = Z_U - GAP
Y_LE_U = 1.10
Y_LE_L = Y_LE_U - STAGGER
WHEEL_R, WHEEL_W, TRACK = 0.38, 0.10, 1.80
AXLE_Y = 0.35
PROP_D = 2.75
HUB_Y, HUB_Z = 2.80, 1.14
Y_TAIL = -3.90
CH = CH_U


def marking_tex(path):
    s = 256
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    w = 30
    d.rectangle((128 - 100, 128 - w - 8, 128 + 100, 128 + w + 8), fill=(228, 226, 214, 255))
    d.rectangle((128 - w - 8, 128 - 100, 128 + w + 8, 128 + 100), fill=(228, 226, 214, 255))
    d.rectangle((128 - 92, 128 - w, 128 + 92, 128 + w), fill=(20, 20, 20, 255))
    d.rectangle((128 - w, 128 - 92, 128 + w, 128 + 92), fill=(20, 20, 20, 255))
    im.save(path)
    return path


def make_materials():
    def m(key, rgb, **kw):
        rough = kw.pop('rough', 0.9); met = kw.pop('metal', 0.0)
        return L.make_material('M_' + key, L.make_texture('t_' + key, rgb, TEXD, **kw), roughness=rough, metallic=met)
    M = {
        'pc10': m('albfabric', (150, 140, 112), pattern='canvas', grime=0.8, mud=0.4, streak=0.9, seed=121),
        'linen': m('alblinen', (168, 156, 122), pattern='canvas', grime=0.8, mud=0.3, streak=0.7, seed=122),
        'cowl': m('albcowl', (128, 130, 124), pattern='metal', grime=0.85, mud=0.4, seed=123, wear=0.5, rough=0.5, metal=0.5),
        'steel': m('albsteel', (82, 84, 84), pattern='metal', grime=0.6, mud=0.2, seed=124, rough=0.6, metal=0.6),
        'engine': m('albengine', (66, 68, 66), pattern='metal', grime=0.9, seed=125, rough=0.5, metal=0.6),
        'brass': m('albbrass', (146, 120, 72), pattern='metal', grime=0.6, seed=126, rough=0.5, metal=0.7),
        'wood': m('albwood', (128, 92, 58), pattern='wood', grime=0.5, seed=127, rough=0.8),
        'ply': m('albply', (150, 126, 90), pattern='plywood', grime=0.7, seed=128, rough=0.85),
        'leather': m('albleather', (94, 64, 42), pattern='canvas', grime=0.8, seed=129, rough=0.7),
        'rubber': m('albrubber', (34, 34, 32), pattern=None, grime=0.8, mud=0.7, seed=130),
        'strut': m('albstrut', (120, 112, 84), pattern='wood', grime=0.7, mud=0.3, seed=131, rough=0.8),
        'khaki': m('albkhaki', (120, 108, 84), pattern='canvas', grime=0.7, seed=132),
        'red': m('albred', (150, 38, 34), pattern='canvas', grime=0.6, seed=133),
        'white': m('albwhite', (206, 202, 190), pattern='canvas', grime=0.6, seed=134),
    }
    M['marking'] = L.make_material('M_marking', marking_tex(os.path.join(TEXD, 't_kreuz.png')), roughness=0.9, use_alpha=True)
    return M


def ring(y, hw, zb, zt):
    return D.fus_ring(y, hw, zb, zt)


FUS_FRONT = [(0.95, 0.36, 0.64, 1.55), (0.60, 0.36, 0.60, 1.54), (0.30, 0.36, 0.58, 1.52)]
FUS_REAR = [(0.30, 0.36, 0.58, 1.52), (-0.50, 0.34, 0.62, 1.48), (-1.50, 0.30, 0.72, 1.38), (-2.50, 0.22, 0.84, 1.24),
            (-3.45, 0.12, 0.94, 1.12), (-3.90, 0.03, 0.98, 1.04)]


def build_fuselage(M, col):
    parts = {}
    mb = L.MeshBuilder('Fuselage')
    cock = [ring(*r) for r in [(0.30, 0.36, 0.58, 1.52), (0.0, 0.36, 0.58, 1.50), (-0.50, 0.34, 0.62, 1.48)]]
    mb.tube_ring_frame([ring(*r) for r in FUS_FRONT], M['ply'], flat=False, close_ends=False)
    u_rings = [[r[i] for i in (1, 2, 3, 4, 5, 6, 7, 8, 9)] for r in cock]
    mb.tube_ring_frame(u_rings, M['ply'], flat=False, closed_ring=False, double_sided=True)
    mb.tube_ring_frame([ring(*r) for r in FUS_REAR[1:]], M['ply'], flat=False)
    for sgn in (-1, 1):                                                     # padded coaming
        for a_, b_ in zip(cock[:-1], cock[1:]):
            D.tube(mb, M['leather'], a_[1 if sgn > 0 else 9] + V(0, 0, 0.012), b_[1 if sgn > 0 else 9] + V(0, 0, 0.012), 0.028, 6)
    D.tube(mb, M['leather'], V(-0.33, 0.30, 1.50), V(0.33, 0.30, 1.50), 0.026, 6)
    D.tube(mb, M['leather'], V(-0.30, -0.50, 1.47), V(0.30, -0.50, 1.47), 0.026, 6)
    mb.box((0, -1.40, 1.40), (0.34, 1.60, 0.07), M['ply'], taper=(0.5, 1.0))          # headrest fairing / decking
    D.tube(mb, M['steel'], V(0, -3.85, 0.99), V(0, -3.92, 1.06), 0.02, 6)
    parts['Fuselage'] = mb.build(col)
    # metal nose cowling: elliptical rings, split top/bottom for damage
    for nm, a0, a1 in (('Cowl_Upper', -15, 195), ('Cowl_Lower', 195, 345)):
        mb = L.MeshBuilder(nm)
        rings = []
        for y, rx, rz in ((2.76, 0.18, 0.18), (2.68, 0.27, 0.28), (2.40, 0.30, 0.34), (1.70, 0.34, 0.40), (0.95, 0.36, 0.45)):
            pts = []
            for k in range(11):
                a = math.radians(a0 + (a1 - a0) * k / 10)
                pts.append(V(rx * math.cos(a), y, 1.095 + rz * math.sin(a)))
            rings.append(pts)
        mb.tube_ring_frame(rings, M['cowl'], flat=False, closed_ring=False, double_sided=True)
        if nm == 'Cowl_Upper':
            for yy in (1.30, 1.60, 1.90, 2.20):                           # louvres on the sides
                for sx in (-1, 1):
                    mb.box((sx * 0.335, yy, 1.30), (0.012, 0.18, 0.025), M['steel'])
            for k in range(6):                                              # rocker covers / valve gear poking through the top
                mb.box((0.0, 1.05 + k * 0.30, 1.585), (0.12, 0.10, 0.05), M['engine'])
        parts[nm] = mb.build(col)
    return parts


def build_engine(M, col):
    """Austro-Daimler 6-cylinder inline (200 hp): crankcase, six cylinders in a row, exhaust manifold + stack (right side), crank nose."""
    mb = L.MeshBuilder('Engine_AustroDaimler')
    mb.box((0, 1.72, 0.92), (0.34, 1.70, 0.22), M['engine'])                           # crankcase / sump
    for k in range(6):
        y = 0.98 + k * 0.30
        mb.cylinder(V(0, y, 0.98), V(0, y, 1.42), 0.075, 0.075, M['steel'], segs=10, flat=False)    # cylinder + water jacket
        mb.cylinder(V(0, y, 1.42), V(0, y, 1.48), 0.085, 0.075, M['engine'], segs=10, flat=False)
        D.tube(mb, M['steel'], V(0.075, y, 1.36), V(0.20, y, 1.20), 0.016, 5)           # exhaust port stub
    D.tube(mb, M['steel'], V(0.20, 0.98, 1.20), V(0.20, 2.60, 1.20), 0.026, 6)         # exhaust manifold (right side)
    D.tube(mb, M['steel'], V(0.20, 0.98, 1.20), V(0.22, 0.60, 1.55), 0.030, 6)         # exhaust stack up past the cockpit
    mb.cylinder(V(0, 2.72, HUB_Z), V(0, 2.50, HUB_Z), 0.06, 0.09, M['engine'], segs=12, flat=False)   # crank nose
    return mb.build(col)


def build_firewall(M, col):
    mb = L.MeshBuilder('Firewall_Tank')
    mb.box((0, 0.97, 1.08), (0.68, 0.03, 0.82), M['cowl'])
    mb.box((0, 0.74, 1.24), (0.50, 0.40, 0.34), M['steel'])                      # main fuel tank behind the engine
    mb.cylinder(V(0.16, 0.74, 1.41), V(0.16, 0.74, 1.48), 0.03, 0.03, M['brass'], segs=8)
    for sx in (-1, 1):
        D.tube(mb, M['steel'], V(sx * 0.20, 2.25, 0.82), V(sx * 0.22, 0.98, 0.78), 0.02, 6)      # engine bearers
    return mb.build(col)


def build_guns(M, col):
    out = []
    mb = L.MeshBuilder('Fuselage_Guns')
    for sx in (-1, 1):                                                              # two Schwarzlose MG on the decking, ahead of the pilot
        x = sx * 0.13
        mb.box((x, 0.50, 1.63), (0.10, 0.50, 0.11), M['steel'])                    # receiver
        mb.cylinder(V(x, 0.75, 1.63), V(x, 1.35, 1.63), 0.030, 0.026, M['steel'], segs=10, flat=False)   # barrel + jacket
        mb.cylinder(V(x, 1.35, 1.63), V(x, 1.40, 1.63), 0.014, 0.012, M['steel'], segs=8, flat=False)
        mb.box((x, 0.22, 1.63), (0.09, 0.08, 0.10), M['steel'])
        mb.box((x, 0.38, 1.70), (0.03, 0.05, 0.05), M['steel'])
    mb.box((0, 0.72, 1.69), (0.16, 0.05, 0.02), M['steel'])
    mb.cylinder(V(0, 0.76, 1.72), V(0, 1.10, 1.72), 0.022, 0.022, M['steel'], segs=8, flat=False)
    out.append(mb.build(col))
    return out


def build_cockpit(M, col):
    mb = L.MeshBuilder('Cockpit')
    mb.box((0, 0.05, 0.74), (0.52, 1.1, 0.03), M['ply'])                          # floor
    mb.box((0, -0.18, 0.98), (0.40, 0.08, 0.50), M['ply'])                        # seat back
    mb.box((0, -0.04, 0.84), (0.42, 0.40, 0.06), M['leather'])                    # seat cushion
    for sx in (-1, 1):
        mb.box((sx * 0.12, -0.20, 1.12), (0.06, 0.02, 0.45), M['khaki'], rot=(0, 0, 0))     # harness straps
        mb.box((sx * 0.16, -0.05, 0.89), (0.07, 0.40, 0.012), M['khaki'])         # lap belt
    mb.box((0, 0.38, 1.18), (0.58, 0.04, 0.26), M['ply'])                          # instrument panel
    for k, (x, z, r) in enumerate(((-0.17, 1.22, 0.040), (0.0, 1.22, 0.040), (0.17, 1.22, 0.040), (-0.10, 1.12, 0.030), (0.10, 1.12, 0.030))):
        mb.cylinder(V(x, 0.355, z), V(x, 0.340, z), r, r, M['brass'], segs=14, flat=False)        # dials (rev counter, altimeter, ...)
        mb.cylinder(V(x, 0.340, z), V(x, 0.336, z), r * 0.8, r * 0.8, M['steel'], segs=14, flat=False)
    mb.cylinder(V(0.0, 0.34, 1.02), V(0.0, 0.30, 1.02), 0.045, 0.045, M['brass'], segs=14, flat=False)  # compass
    for sx in (-1, 1):                                                             # magneto switches + fuel pressure pump
        mb.box((sx * 0.24, 0.33, 1.14), (0.03, 0.03, 0.04), M['brass'])
    mb.cylinder(V(0.25, 0.20, 0.96), V(0.25, 0.05, 0.96), 0.025, 0.025, M['steel'], segs=8, flat=False)  # pressure pump barrel
    mb.box((0.30, -0.10, 1.04), (0.02, 0.18, 0.10), M['steel'])                    # fuel cock panel
    mb.box((-0.30, 0.05, 1.00), (0.02, 0.26, 0.10), M['ply'])                      # throttle quadrant plate
    return mb.build(col)


def build_stick(M, col):
    mb = L.MeshBuilder('Control_Stick')
    mb.cylinder(V(0, 0.22, 0.76), V(0, 0.22, 1.18), 0.016, 0.014, M['steel'], segs=8, flat=False)
    mb.cylinder(V(-0.045, 0.22, 1.20), V(0.045, 0.22, 1.20), 0.016, 0.016, M['leather'], segs=8, flat=False)  # spade grip
    mb.box((0, 0.22, 1.215), (0.04, 0.025, 0.03), M['steel'])
    mb.cylinder(V(0.0, 0.22, 1.205), V(0.0, 0.236, 1.205), 0.010, 0.010, M['brass'], segs=6, flat=False)     # gun button
    return mb.build(col)


def build_rudder_bar(M, col):
    mb = L.MeshBuilder('Rudder_Bar')
    mb.cylinder(V(-0.26, 0.58, 0.80), V(0.26, 0.58, 0.80), 0.016, 0.016, M['steel'], segs=8, flat=False)
    for sx in (-1, 1):
        mb.box((sx * 0.20, 0.585, 0.82), (0.13, 0.05, 0.08), M['leather'])         # foot pads
        mb.box((sx * 0.20, 0.545, 0.86), (0.13, 0.015, 0.03), M['khaki'])           # foot strap
    return mb.build(col)


def build_throttle(M, col):
    mb = L.MeshBuilder('Throttle_Lever')
    mb.cylinder(V(-0.285, 0.05, 0.99), V(-0.285, 0.05, 1.14), 0.010, 0.010, M['steel'], segs=6, flat=False)
    mb.cylinder(V(-0.285, 0.05, 1.14), V(-0.285, 0.05, 1.17), 0.016, 0.016, M['brass'], segs=8, flat=False)
    mb.box((-0.285, 0.12, 1.04), (0.02, 0.07, 0.015), M['steel'])
    return mb.build(col)


def build_wings(M, col):
    parts = {}

    def wing(nm, side, x0, x1, y_le, z, chord, mat, f0=0.0, f1=1.0, thick=1.0, dihedral=0.0, tip=0.6):
        mb = L.MeshBuilder(nm)
        st = list(np.linspace(x0 + 0.0001, x1 - tip, 5)) + [x1 - tip * u for u in (0.75, 0.5, 0.28, 0.1, 0.0)]
        D.wing_half(mb, mat, side, x0, x1, y_le, z, chord, f0, (lambda x: f1), tip, thick, stations=st, dihedral=dihedral)
        return mb
    fh = 0.76
    for nm, side in (('Wing_Upper_R', 1), ('Wing_Upper_L', -1)):
        parts[nm] = wing(nm, side, 0.0, SPAN_U / 2, Y_LE_U, Z_U, CH_U, M['pc10'], 0.0, fh, 1.0, 0.0).build(col)
    for nm, side in (('Aileron_UR', 1), ('Aileron_UL', -1)):                         # ailerons on the upper wing only (unverified, see SPEC)
        mb = wing(nm, side, 1.2, SPAN_U / 2, Y_LE_U, Z_U, CH_U, M['pc10'], fh, 1.0, 1.0, 0.0)
        mb.box((side * 2.9, Y_LE_U - CH_U * 0.82, Z_U + 0.045), (0.02, 0.10, 0.07), M['steel'])
        parts[nm] = mb.build(col)
    dh = math.tan(math.radians(2.0))
    for nm, side in (('Wing_Lower_R', 1), ('Wing_Lower_L', -1)):
        parts[nm] = wing(nm, side, 0.30, SPAN_L / 2, Y_LE_L, Z_L, CH_L, M['linen'], 0.0, 1.0, 0.9, dh, tip=0.5).build(col)
    # upper-wing centre section with the radiator (offset to the right) and the trailing-edge cut-out
    mb = L.MeshBuilder('Centre_Section')
    mb.box((0, Y_LE_U - CH_U * 0.45, Z_U + 0.055), (0.90, CH_U * 0.70, 0.045), M['pc10'])
    mb.box((0.62, Y_LE_U - CH_U * 0.40, Z_U + 0.07), (0.46, CH_U * 0.55, 0.07), M['steel'])      # radiator block
    for k in range(5):
        mb.box((0.62, Y_LE_U - CH_U * 0.40 - 0.2 + k * 0.10, Z_U + 0.108), (0.44, 0.012, 0.012), M['engine'])
    mb.cylinder(V(0.42, Y_LE_U - CH_U * 0.35, Z_U + 0.06), V(0.20, Y_LE_U - CH_U * 0.30, 1.52), 0.022, 0.022, M['steel'], segs=6)  # header pipe
    parts['Centre_Section'] = mb.build(col)
    return parts


def build_struts(M, col):
    out = {}
    mb = L.MeshBuilder('Interplane_Struts')
    y_u = Y_LE_U - CH_U * 0.34
    y_l = Y_LE_L - CH_L * 0.34
    for sx in (-1, 1):                                                       # V-struts: apex on the lower spar, legs to the upper wing spar
        z_low = Z_L + dh_z(2.0) + 0.05
        D.streamline(mb, M['strut'], V(sx * 2.00, y_l, z_low), V(sx * 1.45, y_u, Z_U - 0.05), 0.13, 0.036)
        D.streamline(mb, M['strut'], V(sx * 2.00, y_l, z_low), V(sx * 2.55, y_u, Z_U - 0.05), 0.13, 0.036)
        D.tube(mb, M['steel'], V(sx * 1.45, y_u, Z_U - 0.07), V(sx * 4.30, y_u, Z_U - 0.07), 0.006, 4)   # flying wire to the tip
    out['Interplane_Struts'] = mb.build(col)
    mb = L.MeshBuilder('Cabane_Struts')
    for sx in (-1, 1):
        D.streamline(mb, M['strut'], V(sx * 0.30, 0.78, 1.50), V(sx * 0.42, Y_LE_U - CH_U * 0.20, Z_U - 0.05), 0.11, 0.034)   # front cabane
        D.streamline(mb, M['strut'], V(sx * 0.30, 0.18, 1.48), V(sx * 0.42, Y_LE_U - CH_U * 0.62, Z_U - 0.05), 0.11, 0.034)  # rear cabane
        for y in (Y_LE_U - CH_U * 0.20, Y_LE_U - CH_U * 0.62):
            D.tube(mb, M['steel'], V(sx * 0.42, y, Z_U - 0.06), V(sx * 2.00, y_l, Z_L + dh_z(2.0) + 0.05), 0.006, 4)
    out['Cabane_Struts'] = mb.build(col)
    return out


def dh_z(x):
    return math.tan(math.radians(2.0)) * x * 0.9


def build_tail(M, col):
    parts = {}
    zt = 1.00
    mb = L.MeshBuilder('Tailplane')
    for side in (-1, 1):
        D.wing_half(mb, M['linen'], side, 0.0, 1.45, Y_TAIL + 0.80, zt, 0.95, 0.0, lambda x: 0.55, 0.40, 1.0, sym=True, le_sweep=0.4,
                    stations=[0.0, 0.5, 0.9, 1.0, 1.10, 1.18, 1.45])
    parts['Tailplane'] = mb.build(col)
    for nm, side in (('Elevator_L', -1), ('Elevator_R', 1)):
        mb = L.MeshBuilder(nm)
        D.wing_half(mb, M['pc10'], side, 0.07, 1.45, Y_TAIL + 0.80, zt, 0.95, 0.55, None, 0.40, 1.0, sym=True, le_sweep=0.4,
                    stations=[0.07, 0.5, 0.9, 1.0, 1.10, 1.18, 1.45])
        parts[nm] = mb.build(col)
    mb = L.MeshBuilder('Fin')
    mb.polygon_prism([(Y_TAIL + 0.60, zt), (Y_TAIL + 0.60, zt + 0.62), (Y_TAIL + 0.30, zt + 0.56), (Y_TAIL + 0.05, zt)], -0.02, 0.02, M['pc10'], plane='YZ')
    parts['Fin'] = mb.build(col)
    mb = L.MeshBuilder('Rudder')
    ys = Y_TAIL + 0.05
    mb.polygon_prism([(ys, zt - 0.02), (ys - 0.12, zt + 0.06), (ys - 0.26, zt + 0.30), (ys - 0.30, zt + 0.52), (ys - 0.18, zt + 0.66),
                      (ys - 0.02, zt + 0.62), (ys + 0.17, zt + 0.50), (ys + 0.17, zt - 0.02)], -0.018, 0.018, M['pc10'], plane='YZ')
    for k, mat in enumerate((M['red'], M['white'], M['red'])):                       # red-white-red horizontal stripes (A-H national colours)
        z0 = zt + 0.04 + k * 0.19
        mb.box((0, ys - 0.06, z0 + 0.095), (0.044, 0.34, 0.185), mat)
    parts['Rudder'] = mb.build(col)
    mb = L.MeshBuilder('Tail_Skid')
    D.tube(mb, M['steel'], V(0, Y_TAIL - 0.04, 0.99), V(0, Y_TAIL - 0.30, 0.30), 0.02, 8)
    mb.box((0, Y_TAIL - 0.31, 0.27), (0.07, 0.15, 0.06), M['wood'])
    mb.cylinder(V(-0.05, Y_TAIL - 0.12, 0.70), V(0.05, Y_TAIL - 0.12, 0.70), 0.012, 0.012, M['rubber'], segs=6)
    parts['Tail_Skid'] = mb.build(col)
    return parts


def build_gear(M, col):
    parts = {}
    zc = WHEEL_R
    mb = L.MeshBuilder('Axle_Fairing')
    x = TRACK / 2 - 0.10
    for side in (-1, 1):
        D.wing_half(mb, M['pc10'], side, 0.0, x, AXLE_Y + 0.18, zc, 0.36, 0.0, None, 0.30, 0.9, sym=True, le_sweep=0.2,
                    stations=[0.0, 0.3, 0.6, 0.72, 0.62, 0.80, 0.84])
        D.tube(mb, M['steel'], V(side * (x - 0.02), AXLE_Y, zc), V(side * (TRACK / 2 + 0.05), AXLE_Y, zc), 0.022, 8)
    parts['Axle_Fairing'] = mb.build(col)
    mb = L.MeshBuilder('Gear_Struts')
    for sx in (-1, 1):
        for y_top, y_bot in ((0.62, AXLE_Y + 0.16), (-0.02, AXLE_Y - 0.12)):
            D.streamline(mb, M['strut'], V(sx * 0.28, y_top, 0.62), V(sx * (TRACK / 2 - 0.12), y_bot, zc + 0.06), 0.10, 0.04)
    D.tube(mb, M['steel'], V(-0.28, 0.62, 0.62), V(0.28, 0.62, 0.62), 0.02, 6)
    D.tube(mb, M['steel'], V(-0.28, -0.02, 0.62), V(0.28, -0.02, 0.62), 0.02, 6)
    parts['Gear_Struts'] = mb.build(col)
    for nm, sx in (('Wheel_L', -1), ('Wheel_R', 1)):
        mb = L.MeshBuilder(nm)
        cx = sx * TRACK / 2
        mb.cylinder(V(cx - WHEEL_W / 2, AXLE_Y, zc), V(cx + WHEEL_W / 2, AXLE_Y, zc), WHEEL_R, WHEEL_R, M['rubber'], segs=18)
        for s_ in (-1, 1):
            xx = cx + s_ * (WHEEL_W / 2 + 0.004)
            mb.cylinder(V(xx, AXLE_Y, zc), V(xx + s_ * 0.012, AXLE_Y, zc), WHEEL_R * 0.88, WHEEL_R * 0.80, M['pc10'], segs=18)
        mb.cylinder(V(cx - 0.07, AXLE_Y, zc), V(cx + 0.07, AXLE_Y, zc), 0.04, 0.04, M['steel'], segs=8)
        parts[nm] = mb.build(col)
    return parts


def build_prop(M, col):
    mb = L.MeshBuilder('Propeller')
    R = PROP_D / 2
    rs = [0.16, 0.30, 0.52, 0.85, 1.10, R]
    chords = [0.20, 0.23, 0.25, 0.23, 0.18, 0.12]
    thick = [0.050, 0.044, 0.036, 0.028, 0.022, 0.016]
    twist = [38, 30, 22, 16, 12, 9]
    for sgn in (1, -1):
        rings = []
        for r, c, t, a in zip(rs, chords, thick, twist):
            ang = math.radians(a)
            ca, sa = math.cos(ang), math.sin(ang)
            rings.append([V(u_ * c * ca - v_ * t * sa, HUB_Y + u_ * c * sa + v_ * t * ca, HUB_Z + sgn * r)
                          for u_, v_ in ((-0.5, 0), (-0.25, 0.5), (0.25, 0.5), (0.5, 0), (0.25, -0.5), (-0.25, -0.5))])
        mb.tube_ring_frame(rings, M['wood'], flat=False)
        mb.box((0, HUB_Y + 0.004, HUB_Z + sgn * (R - 0.04)), (0.12, 0.016, 0.07), M['brass'])
    mb.cylinder(V(0, HUB_Y - 0.03, HUB_Z), V(0, HUB_Y + 0.05, HUB_Z), 0.15, 0.15, M['steel'], segs=14)       # backplate
    mb.cylinder(V(0, HUB_Y + 0.05, HUB_Z), V(0, HUB_Y + 0.30, HUB_Z), 0.15, 0.015, M['cowl'], segs=16, flat=False)   # spinner (often removed in service)
    return mb.build(col)


def build_markings(M, col):
    mb = L.MeshBuilder('Markings')

    def disc(c, normal, r):
        c = V(c)
        if normal == 'x':
            pts = [c + V(0, -r, -r), c + V(0, r, -r), c + V(0, r, r), c + V(0, -r, r)]
        else:
            pts = [c + V(-r, -r, 0), c + V(r, -r, 0), c + V(r, r, 0), c + V(-r, r, 0)]
        mb.quad(*pts, M['marking'])
        for f in mb.bm.faces[-1:]:
            for l, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
                l[mb.uv].uv = uv
    for sx in (-1, 1):
        disc((sx * 0.363, -1.85, 1.03), 'x', 0.30)                                # white-bordered cross pattee on the fuselage sides
    disc((2.6, Y_LE_U - CH_U * 0.45, Z_U + 0.052), 'z', 0.42)
    disc((-2.6, Y_LE_U - CH_U * 0.45, Z_U + 0.052), 'z', 0.42)
    for sx in (-1, 1):
        disc((sx * 2.9, Y_LE_L - CH_L * 0.45, Z_L - 0.04 - 0.004 + dh_z(2.9)), 'z', 0.34)
    return mb.build(col)


BONES = [
    ('Root', (0, AXLE_Y, WHEEL_R), (0, AXLE_Y, WHEEL_R + 0.25), None),
    ('Body', (0, AXLE_Y, WHEEL_R + 0.1), (0, AXLE_Y, WHEEL_R + 0.35), 'Root'),
    ('Prop', (0, HUB_Y, HUB_Z), (0, HUB_Y + 0.2, HUB_Z), 'Body'),
    ('Aileron_UL', (-1.2, Y_LE_U - CH_U * 0.76, Z_U), (-4.4, Y_LE_U - CH_U * 0.76, Z_U), 'Body'),
    ('Aileron_UR', (1.2, Y_LE_U - CH_U * 0.76, Z_U), (4.4, Y_LE_U - CH_U * 0.76, Z_U), 'Body'),
    ('Elevator_L', (-0.07, Y_TAIL + 0.40, 1.00), (-1.45, Y_TAIL + 0.40, 1.00), 'Body'),
    ('Elevator_R', (0.07, Y_TAIL + 0.40, 1.00), (1.45, Y_TAIL + 0.40, 1.00), 'Body'),
    ('Rudder', (0, Y_TAIL + 0.22, 1.00), (0, Y_TAIL + 0.22, 1.70), 'Body'),
    ('Stick', (0, 0.22, 0.76), (0, 0.22, 1.20), 'Body'),
    ('RudderBar', (0, 0.58, 0.80), (0, 0.58, 0.95), 'Body'),
    ('Throttle', (-0.285, 0.05, 0.99), (-0.285, 0.05, 1.17), 'Body'),
    ('Gear', (0, AXLE_Y, WHEEL_R), (0, AXLE_Y, WHEEL_R + 0.2), 'Body'),
    ('Wheel_L', (-TRACK / 2 - 0.12, AXLE_Y, WHEEL_R), (-TRACK / 2 + 0.12, AXLE_Y, WHEEL_R), 'Gear'),
    ('Wheel_R', (TRACK / 2 - 0.12, AXLE_Y, WHEEL_R), (TRACK / 2 + 0.12, AXLE_Y, WHEEL_R), 'Gear'),
    ('Tail_Skid', (0, Y_TAIL - 0.02, 0.98), (0, Y_TAIL - 0.30, 0.34), 'Body'),
]


def make_rig():
    data = bpy.data.armatures.new('Albatros_DIII_Oef_Rig')
    arm = bpy.data.objects.new('Albatros_DIII_Oef_Rig', data)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for name, head, tail, parent in BONES:
        b = data.edit_bones.new(name)
        b.head, b.tail = V(head), V(tail)
        if parent:
            b.parent = eb[parent]
        eb[name] = b
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.view_layer.update()
    return arm


def park_pitch():
    """Nose-up angle (about the axle) that puts the tail-skid shoe on the ground."""
    dy, dz = (Y_TAIL - 0.31) - AXLE_Y, 0.27 - WHEEL_R
    lo, hi = 0.0, 0.5
    for _ in range(40):
        mid = (lo + hi) / 2
        z = WHEEL_R + dz * math.cos(mid) + dy * math.sin(mid)
        if z > 0.03 + 0.0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def make_animations(arm, pitch_park):
    K, N, R = D.key, D.new_action, D.reset_pose
    def clip(name, items, end=30):
        N(arm, name, end)
        for f, k in ((0, 0.0), (end // 2, 1.0), (end, 0.0)):
            for bone, rot in items:
                K(arm, bone, f, rot=tuple(r * k for r in rot))
    L_AIL = ('Aileron_UL',)
    R_AIL = ('Aileron_UR',)
    clip('Control_Roll_Left', [(b, (0, -25, 0)) for b in L_AIL] + [(b, (0, 25, 0)) for b in R_AIL] + [('Stick', (0, 0, -18))])
    clip('Control_Roll_Right', [(b, (0, 25, 0)) for b in L_AIL] + [(b, (0, -25, 0)) for b in R_AIL] + [('Stick', (0, 0, 18))])
    clip('Control_Pitch_Up', [('Elevator_L', (0, -28, 0)), ('Elevator_R', (0, 28, 0)), ('Stick', (-18, 0, 0))])
    clip('Control_Pitch_Down', [('Elevator_L', (0, 28, 0)), ('Elevator_R', (0, -28, 0)), ('Stick', (18, 0, 0))])
    clip('Control_Yaw_Left', [('Rudder', (0, -30, 0)), ('RudderBar', (0, 0, 20))])
    clip('Control_Yaw_Right', [('Rudder', (0, 30, 0)), ('RudderBar', (0, 0, -20))])
    N(arm, 'Throttle_Sweep', 30)
    for f, a in ((0, 0), (15, 40), (30, 0)):
        K(arm, 'Throttle', f, rot=(a, 0, 0))
    N(arm, 'Prop_Spin', 8)
    for f, a in ((0, 0), (8, 360)):
        K(arm, 'Prop', f, rot=(0, a, 0))
    N(arm, 'Wheels_Roll', 20)
    for f, a in ((0, 0), (20, 360)):
        K(arm, 'Wheel_L', f, rot=(0, a, 0))
        K(arm, 'Wheel_R', f, rot=(0, a, 0))
    N(arm, 'Gear_Compress', 30)
    for f, z, sk in ((0, 0.0, 0), (8, 0.06, 10), (16, 0.0, 0), (24, 0.02, 4), (30, 0.0, 0)):
        K(arm, 'Gear', f, loc=(0, 0, z))
        K(arm, 'Tail_Skid', f, rot=(sk, 0, 0))
    N(arm, 'Pose_Flight', 1)
    for f in (0, 1):
        K(arm, 'Body', f, rot=(0, 0, 0))
    N(arm, 'Pose_Parked', 1)
    for f in (0, 1):
        K(arm, 'Root', f, rot=(math.degrees(pitch_park), 0, 0))
    arm.animation_data.action = bpy.data.actions['Pose_Flight']
    R(arm)


def main(preview=False):
    L.reset_scene()
    os.makedirs(TEXD, exist_ok=True)
    col = L.collection('Albatros_DIII_Oef')
    M = make_materials()
    arm = make_rig()
    visible, bone_of = [], {}

    def add(ob, bone):
        bone_of[ob.name] = bone
        visible.append(ob)
    for nm, ob in build_fuselage(M, col).items():
        add(ob, 'Body')
    add(build_engine(M, col), 'Body')
    add(build_firewall(M, col), 'Body')
    for g in build_guns(M, col):
        add(g, 'Body')
    add(build_cockpit(M, col), 'Body')
    add(build_stick(M, col), 'Stick')
    add(build_rudder_bar(M, col), 'RudderBar')
    add(build_throttle(M, col), 'Throttle')
    for nm, ob in build_wings(M, col).items():
        add(ob, nm if nm.startswith('Aileron') else 'Body')
    for nm, ob in build_struts(M, col).items():
        add(ob, 'Body')
    for nm, ob in build_tail(M, col).items():
        add(ob, nm if nm in ('Elevator_L', 'Elevator_R', 'Rudder', 'Tail_Skid') else 'Body')
    for nm, ob in build_gear(M, col).items():
        add(ob, nm if nm.startswith('Wheel') else 'Gear' if nm == 'Axle_Fairing' else 'Body')
    add(build_prop(M, col), 'Prop')
    add(build_markings(M, col), 'Body')
    L.bake_vertex_ao(visible, samples=16, max_dist=0.7, strength=0.8)
    for ob in visible:
        D.parent_to_bone(ob, arm, bone_of[ob.name])
    att = []
    for n_, p in (('ATT_Muzzle_L', (-0.13, 1.40, 1.63)), ('ATT_Muzzle_R', (0.13, 1.40, 1.63)), ('ATT_Pilot_Seat', (0, -0.04, 0.95)),
                  ('ATT_Pilot_Eye', (0, -0.10, 1.32)), ('ATT_Camera_Chase', (0, -9.0, 3.0)), ('ATT_Smoke_Engine', (0, 2.0, 1.12)), ('ATT_Exhaust', (0.22, 0.60, 1.55)),
                  ('ATT_Fire_Fuel', (0, 0.74, 1.16)), ('ATT_Wing_Tip_L', (-4.5, Y_LE_U - CH_U * 0.5, Z_U)),
                  ('ATT_Wing_Tip_R', (4.5, Y_LE_U - CH_U * 0.5, Z_U)), ('ATT_Tail_Light', (0, Y_TAIL - 0.3, 1.0)), ('ATT_Shell_Eject', (0, 0.55, 1.58))):
        att.append(L.empty(n_, p, parent=arm, col=col))
    cols = [L.collision_box('COL_Fuselage', (0, -0.60, 1.05), (0.72, 7.2, 0.95), parent=arm, col=col),
            L.collision_box('COL_Wing_Upper', (0, Y_LE_U - CH_U / 2, Z_U), (9.0, CH_U, 0.12), parent=arm, col=col),
            L.collision_box('COL_Wing_Lower', (0, Y_LE_L - CH_L / 2, Z_L), (8.7, CH_L, 0.12), parent=arm, col=col),
            L.collision_box('COL_Tail', (0, Y_TAIL + 0.3, 1.1), (2.5, 0.8, 0.9), parent=arm, col=col)]
    make_animations(arm, park_pitch())
    tris = L.triangle_count(visible)
    print(f'VISIBLE: {len(visible)} TRIANGLES: {tris} parked pitch {math.degrees(park_pitch()):.2f} deg')
    L.export_fbx(os.path.join(OUT, 'Albatros_DIII_Oef.fbx'), [arm] + visible + att + cols, with_anim=True)
    mn, mx = V((1e9,) * 3), V((-1e9,) * 3)
    for ob in visible:
        for c in ob.bound_box:
            w = ob.matrix_world @ V(c)
            mn, mx = V(map(min, mn, w)), V(map(max, mx, w))
    print('BOUNDS x(span) %.3f y(length) %.3f z(height) %.3f' % (mx.x - mn.x, mx.y - mn.y, mx.z - mn.z))
    if preview:
        for c_ in cols:
            c_.hide_render = True
        os.makedirs(PREV, exist_ok=True)
        D.reset_pose(arm)
        arm.animation_data.action = bpy.data.actions['Pose_Parked']
        bpy.context.scene.frame_set(0)
        bpy.context.view_layer.update()
        L.render_preview(os.path.join(PREV, 'albatros_diii.png'), visible, size=(1100, 650),
                         views=(('front3q', (0.75, 1.0, 0.35)), ('rear3q', (-0.8, -1.0, 0.4)), ('side', (1.0, 0.02, 0.1)), ('top', (0.02, 0.15, 1.0))))


if __name__ == '__main__':
    main('--preview' in sys.argv)
