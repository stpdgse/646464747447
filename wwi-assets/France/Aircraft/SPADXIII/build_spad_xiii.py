"""SPAD S.XIII (France): equal-span single-bay biplane, inline V8 with a front radiator, two Vickers guns, full cockpit, animated controls
(ailerons on the upper wing). Run: /opt/venvs/wwi/bin/python -I build_spad_xiii.py [--preview]   Output: export/SPAD_XIII.fbx
Axes: +Y nose, +X right, Z up, 1 unit = 1 m. Conventions as the Fokker D.VII / Sopwith Camel builds."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'Germany', 'Aircraft', 'FokkerDVII'))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
import wwi_lib as L  # noqa: E402
import build_fokker_dvii as D  # noqa: E402  (helpers only; its main() is not run)

OUT = os.environ.get('WWI_OUT') or os.path.join(HERE, 'export')
VARIANT = os.environ.get('WWI_VARIANT', 'fr')   # fr | us | it : national roundel
ROUNDELS = {'fr': ((150, 42, 38), (178, 176, 166), (40, 52, 110)), 'us': ((40, 52, 110), (178, 176, 166), (150, 42, 38)), 'it': ((52, 110, 70), (178, 176, 166), (150, 42, 38))}
TEXD = os.path.join(OUT, 'textures')
PREV = os.path.join(OUT, 'previews')


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


SPAN_U, SPAN_L = 8.25, 8.25
CH = 1.40
GAP, STAGGER = 1.25, 0.10
Z_U = 2.15
Z_L = Z_U - GAP
Y_LE_U = 0.90
Y_LE_L = Y_LE_U - STAGGER
WHEEL_R, WHEEL_W, TRACK = 0.35, 0.09, 1.70
AXLE_Y = 0.30
PROP_D = 2.60
HUB_Y, HUB_Z = 2.62, 1.12
Y_TAIL = -3.10


def marking_tex(path):
    s = 256
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for r, c in ((126, ROUNDELS[VARIANT][0]), (88, ROUNDELS[VARIANT][1]), (50, ROUNDELS[VARIANT][2])):
        d.ellipse((128 - r, 128 - r, 128 + r, 128 + r), fill=c + (255,))
    im.save(path)
    return path


def make_materials():
    def m(key, rgb, **kw):
        rough = kw.pop('rough', 0.9)
        met = kw.pop('metal', 0.0)
        return L.make_material('M_' + key, L.make_texture('t_' + key, rgb, TEXD, **kw), roughness=rough, metallic=met)
    M = {
        'pc10': m('pc10', (120, 112, 84), pattern='canvas', grime=0.8, mud=0.4, streak=0.9, seed=101),
        'linen': m('linen', (168, 154, 118), pattern='canvas', grime=0.8, mud=0.3, streak=0.7, seed=102),
        'cowl': m('spadcowl', (150, 152, 144), pattern='metal', grime=0.85, mud=0.4, seed=103, wear=0.5, rough=0.5, metal=0.5),
        'steel': m('camelsteel', (82, 84, 84), pattern='metal', grime=0.6, mud=0.2, seed=104, rough=0.6, metal=0.6),
        'engine': m('camelengine', (70, 72, 70), pattern='metal', grime=0.9, seed=105, rough=0.5, metal=0.6),
        'brass': m('camelbrass', (146, 120, 72), pattern='metal', grime=0.6, seed=106, rough=0.5, metal=0.7),
        'wood': m('camelwood', (128, 92, 58), pattern='wood', grime=0.5, seed=107, rough=0.8),
        'ply': m('camelply', (150, 126, 90), pattern='plywood', grime=0.7, seed=108, rough=0.85),
        'leather': m('camelleather', (94, 64, 42), pattern='canvas', grime=0.8, seed=109, rough=0.7),
        'rubber': m('camelrubber', (34, 34, 32), pattern=None, grime=0.8, mud=0.7, seed=110),
        'strut': m('camelstrut', (120, 116, 90), pattern='wood', grime=0.7, mud=0.3, seed=111, rough=0.8),
        'khaki': m('camelkhaki', (120, 108, 84), pattern='canvas', grime=0.7, seed=112),
        'red': m('spadred', (150, 38, 34), pattern='canvas', grime=0.6, seed=113),
        'blue': m('spadblue', (40, 52, 110), pattern='canvas', grime=0.6, seed=114),
        'white': m('spadwhite', (206, 202, 190), pattern='canvas', grime=0.6, seed=115),
    }
    M['marking'] = L.make_material('M_marking', marking_tex(os.path.join(TEXD, 't_roundel.png')), roughness=0.9, use_alpha=True)
    return M


def ring(y, hw, zb, zt):
    return D.fus_ring(y, hw, zb, zt)


FUS_FRONT = [(0.92, 0.30, 0.74, 1.44), (0.55, 0.31, 0.72, 1.40), (0.30, 0.30, 0.71, 1.36)]
FUS_REAR = [(0.30, 0.30, 0.71, 1.36), (-0.45, 0.28, 0.72, 1.32), (-1.30, 0.22, 0.76, 1.24), (-2.10, 0.15, 0.84, 1.14),
            (-2.80, 0.08, 0.92, 1.05), (-3.10, 0.03, 0.96, 1.02)]


def build_fuselage(M, col):
    parts = {}
    mb = L.MeshBuilder('Fuselage')
    mb.tube_ring_frame([ring(*r) for r in FUS_FRONT], M['ply'], flat=False, close_ends=False)
    cock = [ring(*r) for r in [(0.30, 0.30, 0.71, 1.36), (0.0, 0.30, 0.71, 1.32), (-0.45, 0.28, 0.72, 1.32)]]
    u_rings = [[r[i] for i in (1, 2, 3, 4, 5, 6, 7, 8, 9)] for r in cock]
    mb.tube_ring_frame(u_rings, M['pc10'], flat=False, closed_ring=False, double_sided=True)
    mb.tube_ring_frame([ring(*r) for r in FUS_REAR[1:]], M['pc10'], flat=False)
    for sgn in (-1, 1):                                                     # padded coaming
        for a_, b_ in zip(cock[:-1], cock[1:]):
            D.tube(mb, M['leather'], a_[1 if sgn > 0 else 9] + V(0, 0, 0.012), b_[1 if sgn > 0 else 9] + V(0, 0, 0.012), 0.028, 6)
    D.tube(mb, M['leather'], V(-0.30, 0.32, 1.375), V(0.30, 0.32, 1.375), 0.026, 6)
    D.tube(mb, M['leather'], V(-0.26, -0.36, 1.31), V(0.26, -0.36, 1.31), 0.026, 6)
    mb.box((0, -0.95, 1.27), (0.34, 1.20, 0.07), M['pc10'], taper=(0.5, 1.0))       # turtle decking
    D.tube(mb, M['steel'], V(0, -3.05, 0.97), V(0, -3.12, 1.05), 0.02, 6)
    parts['Fuselage'] = mb.build(col)
    # sloped metal nose (elliptical rings), split top/bottom for damage; the radiator face closes the front
    for nm, a0, a1 in (('Cowl_Upper', -15, 195), ('Cowl_Lower', 195, 345)):
        mb = L.MeshBuilder(nm)
        rings = []
        for y, rx, rz in ((2.42, 0.27, 0.34), (2.10, 0.28, 0.36), (1.65, 0.30, 0.38), (1.25, 0.30, 0.40), (0.92, 0.30, 0.355)):
            pts = []
            for k in range(11):
                a = math.radians(a0 + (a1 - a0) * k / 10)
                pts.append(V(rx * math.cos(a), y, 1.09 + rz * math.sin(a)))
            rings.append(pts)
        mb.tube_ring_frame(rings, M['cowl'], flat=False, closed_ring=False, double_sided=True)
        if nm == 'Cowl_Upper':
            for sx in (-1, 1):
                for yy in (1.45, 1.70, 1.95):
                    mb.box((sx * 0.29, yy, 1.30), (0.012, 0.16, 0.025), M['steel'])
        parts[nm] = mb.build(col)
    return parts


def build_engine(M, col):
    """Hispano-Suiza 8 V8 (static, under the cowl) and the front radiator (honeycomb face)."""
    mb = L.MeshBuilder('Engine_HispanoSuiza8')
    mb.box((0, 1.55, 0.92), (0.30, 1.30, 0.20), M['engine'])
    for sgn in (-1, 1):                                                     # two 4-cylinder banks at 90 degrees
        mb.box((sgn * 0.13, 1.55, 1.16), (0.12, 1.20, 0.22), M['steel'], rot=(0, sgn * math.radians(45), 0))
    D.tube(mb, M['steel'], V(0.28, 1.00, 1.20), V(0.28, 2.20, 1.20), 0.022, 6)
    D.tube(mb, M['steel'], V(-0.28, 1.00, 1.20), V(-0.28, 2.20, 1.20), 0.022, 6)
    mb.cylinder(V(0, 2.48, HUB_Z), V(0, 2.40, HUB_Z), 0.34, 0.34, M['engine'], segs=20, flat=False)        # radiator core
    for k in range(-3, 4):
        mb.box((k * 0.085, 2.485, HUB_Z), (0.012, 0.01, 0.60), M['steel'])                                  # honeycomb grille bars
        mb.box((0, 2.486, HUB_Z + k * 0.085), (0.60, 0.01, 0.012), M['steel'])
    mb.cylinder(V(0, 2.62, HUB_Z), V(0, 2.48, HUB_Z), 0.05, 0.07, M['steel'], segs=10, flat=False)
    return mb.build(col)


def build_firewall(M, col):
    mb = L.MeshBuilder('Firewall_Tank')
    mb.box((0, 0.97, 1.08), (0.60, 0.03, 0.62), M['cowl'])
    mb.box((0, 0.74, 1.16), (0.50, 0.40, 0.34), M['steel'])                      # main fuel tank behind the engine
    mb.cylinder(V(0.16, 0.74, 1.33), V(0.16, 0.74, 1.40), 0.03, 0.03, M['brass'], segs=8)
    for sx in (-1, 1):
        D.tube(mb, M['steel'], V(sx * 0.22, 2.25, 0.70), V(sx * 0.22, 0.98, 0.78), 0.02, 6)      # engine bearers
    return mb.build(col)


def build_guns(M, col):
    out = []
    mb = L.MeshBuilder('Hump_Guns')
    mb.box((0, 0.62, 1.50), (0.50, 0.95, 0.14), M['pc10'], taper=(0.7, 1.0))      # the Camel hump decking
    for sx in (-1, 1):
        x = sx * 0.095
        mb.box((x, 0.56, 1.48), (0.13, 0.62, 0.15), M['steel'])                   # Vickers receiver / water jacket
        mb.cylinder(V(x, 0.88, 1.50), V(x, 1.55, 1.50), 0.036, 0.034, M['steel'], segs=12, flat=False)   # barrel jacket
        mb.cylinder(V(x, 1.55, 1.50), V(x, 1.62, 1.50), 0.016, 0.014, M['steel'], segs=8, flat=False)
        mb.box((x, 0.28, 1.50), (0.12, 0.10, 0.12), M['steel'])                   # breech block
        mb.box((x, 0.50, 1.585), (0.06, 0.40, 0.014), M['steel'])                 # cocking handle rail
        mb.box((x, 0.42, 1.60), (0.032, 0.04, 0.05), M['steel'])
    mb.box((0, 0.75, 1.585), (0.16, 0.05, 0.02), M['steel'])                      # Aldis sight mount
    mb.cylinder(V(0, 0.80, 1.62), V(0, 1.18, 1.62), 0.022, 0.022, M['steel'], segs=8, flat=False)     # Aldis tube sight
    mb.cylinder(V(0, 0.34, 1.60), V(0, 0.34, 1.64), 0.07, 0.07, M['brass'], segs=10)                   # ring-and-bead mount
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
    fh = 0.74
    for nm, side in (('Wing_Upper_R', 1), ('Wing_Upper_L', -1)):
        mb = wing(nm, side, 0.0, SPAN_U / 2, Y_LE_U, Z_U, CH, M['pc10'], 0.0, fh, 1.0, 0.0)
        parts[nm] = mb.build(col)
    for nm, side in (('Aileron_UR', 1), ('Aileron_UL', -1)):
        mb = wing(nm, side, 1.0, SPAN_U / 2, Y_LE_U, Z_U, CH, M['pc10'], fh, 1.0, 1.0, 0.0)
        mb.box((side * 2.3, Y_LE_U - CH * 0.80, Z_U + 0.045), (0.02, 0.10, 0.07), M['steel'])
        parts[nm] = mb.build(col)
    dh = math.tan(math.radians(1.25))
    for nm, side in (('Wing_Lower_R', 1), ('Wing_Lower_L', -1)):
        mb = wing(nm, side, 0.30, SPAN_L / 2, Y_LE_L, Z_L, CH, M['linen'], 0.0, 1.0, 0.9, dh)
        parts[nm] = mb.build(col)
    # centre section: upper wing sits on a faired cut-out with the gravity tank / pilot's cut-away
    mb = L.MeshBuilder('Centre_Section')
    mb.box((0, Y_LE_U - CH * 0.45, Z_U + 0.055), (0.90, CH * 0.72, 0.045), M['pc10'])
    parts['Centre_Section'] = mb.build(col)
    return parts


def build_struts(M, col):
    out = {}
    mb = L.MeshBuilder('Interplane_Struts')
    for sx in (-1, 1):
        for yy_u, x in ((Y_LE_U - CH * 0.18, 2.00), (Y_LE_U - CH * 0.62, 2.00)):
            xz = x
            z_low = Z_L + dh_z(xz) + 0.05
            D.streamline(mb, M['strut'], V(sx * xz, yy_u - STAGGER * (1 if yy_u < Y_LE_U - CH * 0.4 else 0) * 0.0, z_low), V(sx * xz, yy_u, Z_U - 0.05), 0.12, 0.034)
    out['Interplane_Struts'] = mb.build(col)
    mb = L.MeshBuilder('Cabane_Struts')
    for sx in (-1, 1):
        D.streamline(mb, M['strut'], V(sx * 0.30, 0.78, 1.38), V(sx * 0.42, Y_LE_U - CH * 0.18, Z_U - 0.05), 0.11, 0.034)   # front cabane
        D.streamline(mb, M['strut'], V(sx * 0.30, 0.18, 1.34), V(sx * 0.42, Y_LE_U - CH * 0.62, Z_U - 0.05), 0.11, 0.034)  # rear cabane
    # bracing wires (flying + landing) - thin cylinders
    for sx in (-1, 1):
        for y in (Y_LE_U - CH * 0.18, Y_LE_U - CH * 0.62):
            D.tube(mb, M['steel'], V(sx * 0.42, y, Z_U - 0.06), V(sx * 2.00, y, Z_L + dh_z(2.00) + 0.05), 0.006, 4)
            D.tube(mb, M['steel'], V(sx * 0.30, y - 0.1, 1.30), V(sx * 2.00, y, Z_U - 0.06), 0.006, 4)
    out['Cabane_Struts'] = mb.build(col)
    return out


def dh_z(x):
    return math.tan(math.radians(1.25)) * x * 0.9


def build_tail(M, col):
    parts = {}
    zt = 1.00
    mb = L.MeshBuilder('Tailplane')
    for side in (-1, 1):
        D.wing_half(mb, M['linen'], side, 0.0, 1.25, Y_TAIL + 0.70, zt, 0.80, 0.0, lambda x: 0.55, 0.40, 1.0, sym=True, le_sweep=0.4,
                    stations=[0.0, 0.5, 0.9, 1.0, 1.10, 1.18, 1.25])
    parts['Tailplane'] = mb.build(col)
    for nm, side in (('Elevator_L', -1), ('Elevator_R', 1)):
        mb = L.MeshBuilder(nm)
        D.wing_half(mb, M['pc10'], side, 0.07, 1.25, Y_TAIL + 0.70, zt, 0.80, 0.55, None, 0.40, 1.0, sym=True, le_sweep=0.4,
                    stations=[0.07, 0.5, 0.9, 1.0, 1.10, 1.18, 1.25])
        parts[nm] = mb.build(col)
    mb = L.MeshBuilder('Fin')
    mb.polygon_prism([(Y_TAIL + 0.50, zt), (Y_TAIL + 0.50, zt + 0.55), (Y_TAIL + 0.22, zt + 0.50), (Y_TAIL + 0.05, zt)], -0.02, 0.02, M['pc10'], plane='YZ')
    parts['Fin'] = mb.build(col)
    mb = L.MeshBuilder('Rudder')
    ys = Y_TAIL + 0.05
    mb.polygon_prism([(ys, zt - 0.02), (ys - 0.12, zt + 0.06), (ys - 0.26, zt + 0.30), (ys - 0.30, zt + 0.52), (ys - 0.18, zt + 0.66),
                      (ys - 0.02, zt + 0.62), (ys + 0.17, zt + 0.50), (ys + 0.17, zt - 0.02)], -0.018, 0.018, M['pc10'], plane='YZ')
    zt_ = zt + 0.20
    for k, mat in enumerate((M['blue'], M['white'], M['red'])):
        mb.box((0, ys + 0.10 - k * 0.15, zt_ + 0.15), (0.044, 0.14, 0.30), mat)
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
                    stations=[0.0, 0.3, 0.6, 0.72, 0.76, 0.80, 0.84])
        D.tube(mb, M['steel'], V(side * (x - 0.02), AXLE_Y, zc), V(side * (TRACK / 2 + 0.05), AXLE_Y, zc), 0.022, 8)
    parts['Axle_Fairing'] = mb.build(col)
    mb = L.MeshBuilder('Gear_Struts')
    for sx in (-1, 1):
        for y_top, y_bot in ((0.62, AXLE_Y + 0.16), (-0.02, AXLE_Y - 0.12)):
            D.streamline(mb, M['strut'], V(sx * 0.28, y_top, 0.76), V(sx * (TRACK / 2 - 0.12), y_bot, zc + 0.06), 0.10, 0.04)
    D.tube(mb, M['steel'], V(-0.28, 0.62, 0.76), V(0.28, 0.62, 0.76), 0.02, 6)
    D.tube(mb, M['steel'], V(-0.28, -0.02, 0.76), V(0.28, -0.02, 0.76), 0.02, 6)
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
    rs = [0.12, 0.28, 0.5, 0.8, 1.05, R]
    chords = [0.20, 0.23, 0.24, 0.22, 0.17, 0.11]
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
    mb.cylinder(V(0, HUB_Y - 0.03, HUB_Z), V(0, HUB_Y + 0.04, HUB_Z), 0.09, 0.09, M['steel'], segs=12)
    mb.cylinder(V(0, HUB_Y + 0.04, HUB_Z), V(0, HUB_Y + 0.14, HUB_Z), 0.065, 0.04, M['steel'], segs=10)
    for k in range(6):
        a = k * math.pi / 3
        mb.cylinder(V(0.07 * math.cos(a), HUB_Y + 0.04, HUB_Z + 0.07 * math.sin(a)), V(0.07 * math.cos(a), HUB_Y + 0.06, HUB_Z + 0.07 * math.sin(a)),
                    0.011, 0.011, M['brass'], segs=5)
    return mb.build(col)


def build_markings(M, col):
    mb = L.MeshBuilder('Markings')

    def disc(c, normal, r, flip=1.0):
        c = V(c)
        if normal == 'x':
            pts = [c + V(0, -r, -r), c + V(0, r, -r), c + V(0, r, r), c + V(0, -r, r)]
        else:
            pts = [c + V(-r, -r, 0), c + V(r, -r, 0), c + V(r, r, 0), c + V(-r, r, 0)]
        mb.quad(*pts, M['marking'])
        for f in mb.bm.faces[-1:]:
            uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
            for l, uv in zip(f.loops, uvs):
                l[mb.uv].uv = uv
    for sx in (-1, 1):
        disc((sx * 0.301, -1.55, 1.00), 'x', 0.30)
    disc((1.60, Y_LE_U - CH * 0.4, Z_U + 0.046 + 0.002), 'z', 0.38)
    disc((-1.60, Y_LE_U - CH * 0.4, Z_U + 0.046 + 0.002), 'z', 0.38)
    for sx in (-1, 1):
        disc((sx * 1.65, Y_LE_L - CH * 0.4, Z_L - 0.04 - 0.004 + dh_z(1.65)), 'z', 0.38)
    return mb.build(col)


BONES = [
    ('Root', (0, AXLE_Y, WHEEL_R), (0, AXLE_Y, WHEEL_R + 0.25), None),
    ('Body', (0, AXLE_Y, WHEEL_R + 0.1), (0, AXLE_Y, WHEEL_R + 0.35), 'Root'),
    ('Prop', (0, HUB_Y, HUB_Z), (0, HUB_Y + 0.2, HUB_Z), 'Body'),
    ('Aileron_UL', (-1.0, Y_LE_U - CH * 0.74, Z_U), (-4.0, Y_LE_U - CH * 0.74, Z_U), 'Body'),
    ('Aileron_UR', (1.0, Y_LE_U - CH * 0.74, Z_U), (4.0, Y_LE_U - CH * 0.74, Z_U), 'Body'),
    ('Elevator_L', (-0.07, Y_TAIL + 0.30, 1.00), (-1.25, Y_TAIL + 0.30, 1.00), 'Body'),
    ('Elevator_R', (0.07, Y_TAIL + 0.30, 1.00), (1.25, Y_TAIL + 0.30, 1.00), 'Body'),
    ('Rudder', (0, Y_TAIL + 0.22, 1.00), (0, Y_TAIL + 0.22, 1.66), 'Body'),
    ('Stick', (0, 0.22, 0.76), (0, 0.22, 1.20), 'Body'),
    ('RudderBar', (0, 0.58, 0.80), (0, 0.58, 0.95), 'Body'),
    ('Throttle', (-0.285, 0.05, 0.99), (-0.285, 0.05, 1.17), 'Body'),
    ('Gear', (0, AXLE_Y, WHEEL_R), (0, AXLE_Y, WHEEL_R + 0.2), 'Body'),
    ('Wheel_L', (-TRACK / 2 - 0.12, AXLE_Y, WHEEL_R), (-TRACK / 2 + 0.12, AXLE_Y, WHEEL_R), 'Gear'),
    ('Wheel_R', (TRACK / 2 - 0.12, AXLE_Y, WHEEL_R), (TRACK / 2 + 0.12, AXLE_Y, WHEEL_R), 'Gear'),
    ('Tail_Skid', (0, Y_TAIL - 0.02, 0.98), (0, Y_TAIL - 0.30, 0.34), 'Body'),
]


def make_rig():
    data = bpy.data.armatures.new('SPAD_XIII_Rig')
    arm = bpy.data.objects.new('SPAD_XIII_Rig', data)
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
    col = L.collection('SPAD_XIII')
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
    for n_, p in (('ATT_Muzzle_L', (-0.095, 1.62, 1.50)), ('ATT_Muzzle_R', (0.095, 1.62, 1.50)), ('ATT_Pilot_Seat', (0, -0.04, 0.95)),
                  ('ATT_Pilot_Eye', (0, -0.10, 1.32)), ('ATT_Camera_Chase', (0, -9.0, 3.0)), ('ATT_Smoke_Engine', (0, 2.0, 1.12)),
                  ('ATT_Fire_Fuel', (0, 0.74, 1.16)), ('ATT_Wing_Tip_L', (-4.12, Y_LE_U - CH * 0.5, Z_U)),
                  ('ATT_Wing_Tip_R', (4.12, Y_LE_U - CH * 0.5, Z_U)), ('ATT_Tail_Light', (0, Y_TAIL - 0.3, 1.0)), ('ATT_Shell_Eject', (0, 0.55, 1.46))):
        att.append(L.empty(n_, p, parent=arm, col=col))
    cols = [L.collision_box('COL_Fuselage', (0, -0.30, 1.05), (0.7, 6.4, 0.8), parent=arm, col=col),
            L.collision_box('COL_Wing_Upper', (0, Y_LE_U - CH / 2, Z_U), (8.25, CH, 0.12), parent=arm, col=col),
            L.collision_box('COL_Wing_Lower', (0, Y_LE_L - CH / 2, Z_L), (8.25, CH, 0.12), parent=arm, col=col),
            L.collision_box('COL_Tail', (0, Y_TAIL + 0.3, 1.1), (2.5, 0.8, 0.9), parent=arm, col=col)]
    make_animations(arm, park_pitch())
    tris = L.triangle_count(visible)
    print(f'VISIBLE: {len(visible)} TRIANGLES: {tris} parked pitch {math.degrees(park_pitch()):.2f} deg')
    L.export_fbx(os.path.join(OUT, 'SPAD_XIII.fbx'), [arm] + visible + att + cols, with_anim=True)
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
        L.render_preview(os.path.join(PREV, 'spad_xiii.png'), visible, size=(1100, 650),
                         views=(('front3q', (0.75, 1.0, 0.35)), ('rear3q', (-0.8, -1.0, 0.4)), ('side', (1.0, 0.02, 0.1)), ('top', (0.02, 0.15, 1.0))))


if __name__ == '__main__':
    main('--preview' in sys.argv)
