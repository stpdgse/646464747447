"""Revision pass: small details that make it read as a real S51 (all placed on/at real surfaces)."""
import _path, math, bpy
from mathutils import Vector
from lib import *
from calib_s51 import *
from s51_body import FRAMEBLACK, CHROME, RUBBER, PAINT, COVER_POLY
import s51_engine as eng, s51_decals as dec, attach

def O(n): return bpy.data.objects[n]

def build(col="Details"):
    out = []; ch = CHROME(); fb = FRAMEBLACK(); rub = RUBBER(); paint = PAINT()
    steel = mat("SteelZinc", (0.55, 0.56, 0.58), 1.0, 0.3); eb = eng.EBLACK(); vinyl = mat("SeatVinyl", (0.018, 0.018, 0.02), 0, 0.5)
    tank = O("tank"); seat = O("seat_top")
    # --- tank: raised bead along the lower edge (both sides) + welded flange look
    for s in (-1, 1):
        pts = [(D(a, b - 16).x, D(a, b - 16).z) for a, b in [(858, 612), (900, 640), (960, 656), (1040, 665), (1100, 665), (1160, 654), (1210, 632), (1250, 606), (1272, 590)]]
        tb = dec.conform_tube(f"tank_bead_{s}", tank, pts, s, 0.0032, paint, col, lift=0.0006)
        if tb: out.append(tb)
        # side-cover rim bead following the cover outline
        cp = chaikin([(D(a, b).x, D(a, b).z) for a, b in COVER_POLY], 2)
        c0 = D(820, 750)
        inner = [(c0.x + (x - c0.x) * 0.94, c0.z + (z - c0.z) * 0.94) for x, z in cp] + [(c0.x + (cp[0][0] - c0.x) * 0.94, c0.z + (cp[0][1] - c0.z) * 0.94)]
        rb = dec.conform_tube(f"cover_rim_{s}", O(f"side_cover_{s}"), inner, s, 0.0034, paint, col, lift=0.0004)
        if rb: out.append(rb)
    # --- seat: transverse pleats conformed to the top surface
    for k in range(13):
        a = 372 + k * 33; x = D(a, 500).x
        pts = []
        for j in range(17):
            y = -0.118 + 0.236 * j / 16
            loc, nor = attach.hit(seat, (x, y + 0.0007, 1.3), (0.00002, 0.0, -1))
            if loc is not None: pts.append(loc + nor * 0.0009)
        if len(pts) > 6: out.append(tube(f"seat_pleat_{k}", pts, 0.0026, 8, 2, mat_=vinyl, col=col, spline=False))
    # --- rack: elastic cords (rubber) from the rack to the seat hump
    for s in (-1, 1):
        loc, nor = attach.hit(seat, (D(290, 500).x, 0.10 * s, 1.3), (0.00002, 0.0, -1))
        if loc is not None:
            out.append(tube(f"rack_cord_{s}", [D(98, 540, 0.040 * s), D(180, 508, 0.075 * s), loc + nor * 0.001], 0.0034, 8, 10, mat_=rub, col=col))
    # --- rear axle plates with chain-adjuster bolts
    for s in (-1, 1):
        y0 = 0.132 * s + 0.010 * s
        pl = [(REAR.x - 0.030, REAR.z + 0.022), (REAR.x + 0.052, REAR.z + 0.018), (REAR.x + 0.058, REAR.z - 0.018), (REAR.x - 0.030, REAR.z - 0.022)]
        out.append(extrude(f"axle_plate_{s}", chaikin(pl, 2), min(y0, y0 + 0.004 * s), max(y0, y0 + 0.004 * s), 0.0015, 1, fb, col))
        out.append(cyl(f"axle_plate_nut_{s}", 0.0105, 0.010, Vector((REAR.x, y0 + 0.007 * s, REAR.z)), (math.pi / 2, 0, 0), 6, steel, col))
        out.append(tube(f"chain_adjuster_{s}", [Vector((REAR.x + 0.050, y0, REAR.z)), Vector((REAR.x + 0.085, y0, REAR.z))], 0.0042, 8, 2, mat_=steel, col=col, spline=False))
    # --- engine: crankcase screws, drain plug, filler, head nuts, choke lever
    cc = O("crankcase")
    for s in (-1, 1):
        for k, (a, b) in enumerate([(945, 902), (1000, 890), (1070, 912), (938, 1002), (1010, 1016)]):
            p = D(a, b); l, n = attach.hit(cc, (p.x, s * 0.4, p.z), (0.00002, -s, 0))
            if l is not None:
                bolt = cyl(f"cs_bolt_{s}_{k}", 0.0048, 0.005, l + n * 0.0005, (0, 0, 0), 6, steel, col); attach.orient_z(bolt, n); out.append(bolt)
    out.append(cyl("drain_plug", 0.0085, 0.014, D(1030, 1022) + Vector((0, 0, -0.002)), (0, 0, 0), 6, steel, col))
    out.append(cyl("oil_filler", 0.0090, 0.014, D(960, 888) + Vector((0, 0.020, 0.002)), (0, 0, 0), 12, mat("RedPlug", (0.55, 0.05, 0.04), 0, 0.4), col))
    cb = D(1080, 884); lean = eng.LEAN; ax = Vector((math.sin(lean), 0, math.cos(lean))); zt = 0.010 + 9 * 0.0125
    for i, (dx, dy) in enumerate([(-0.036, -0.032), (0.036, -0.032), (-0.036, 0.032), (0.036, 0.032)]):
        c = cb + ax * (zt + 0.064) + Vector((math.cos(lean) * dx, dy, -math.sin(lean) * dx))
        out.append(cyl(f"head_nut_{i}", 0.0072, 0.010, c, (0, lean, 0), 6, steel, col))
    cp = D(962, 800)
    out.append(tube("choke_lever", [cp + Vector((-0.006, 0.0, 0.020)), cp + Vector((-0.012, 0.030, 0.034)), cp + Vector((-0.016, 0.052, 0.030))], 0.0030, 8, 6, mat_=ch, col=col))
    out.append(sphere("choke_knob", 0.0065, cp + Vector((-0.016, 0.052, 0.030)), seg=12, mat_=rub, col=col))
    # --- exhaust: weld rings, tail tip, header clamp
    x0 = D(980, 1034, -0.102)
    for k, sv in enumerate([0.405, 0.84]):
        out.append(lathe(f"exhaust_weld_{k}", [(0.0373 if k == 0 else 0.0373, sv), (0.0388, sv), (0.0388, sv + 0.006), (0.0373, sv + 0.006)], 56, ch, col, loc=x0, rot=(0, -math.pi / 2, 0)))
    out.append(lathe("exhaust_tip", [(0.0155, 0.880), (0.0195, 0.880), (0.0195, 0.925), (0.0155, 0.925)], 40, ch, col, loc=x0, rot=(0, -math.pi / 2, 0)))
    # --- front fender: black rubber mud flap at the rear end, left-hand switch buttons
    pf = [(D(a, b).x, D(a, b).z) for a, b in [(1252, 1034), (1292, 1034), (1296, 1098), (1268, 1136), (1252, 1106)]]
    out.append(extrude("front_flap", chaikin(pf, 2), -0.035, 0.035, 0.002, 1, rub, col))
    pcl = attach.bar_path(__import__("s51_front").bar_pts(1), 12)
    for k, u in enumerate([0.655, 0.690]):
        p, tan = attach.bar_at(pcl, u)
        out.append(cyl(f"switch_button_{k}", 0.0042, 0.006, p + Vector((0, 0, 0.0205)), (0, 0, 0), 10, mat("ButtonRed", (0.5, 0.05, 0.05), 0, 0.4), col))
    # --- number-plate style rear reflector on the flap
    out.append(extrude("rear_reflector", chaikin([(D(110, 770).x, D(110, 770).z), (D(86, 800).x, D(86, 800).z), (D(134, 800).x, D(134, 800).z)], 2), -0.018, 0.018, 0.001, 1, mat("ReflectorRed", (0.7, 0.03, 0.03), 0, 0.2, emit=(0.25, 0, 0)), col))
    return out
