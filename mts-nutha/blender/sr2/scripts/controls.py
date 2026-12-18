"""Handlebar controls, cables, fuel tap, ignition switch, brake arms, saddle suspension, tail lamp."""
import math, bmesh, bpy, os, sys
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'common'))
import attach
from mathutils import Vector
from lib import *
from calib import *
import engine as eng

BAR = D(1236, 40)

def helix(c, r, h, turns, n=18, axis='Z'):
    pts = []
    for i in range(int(turns * n) + 1):
        a = 2 * math.pi * i / n
        t = i / (turns * n)
        pts.append(c + Vector((r * math.cos(a), r * math.sin(a), h * t)))
    return pts

def controls(col="Controls"):
    chrome = mat("Chrome"); steel = mat("SteelZinc"); black = mat("BlackRubber"); alu = mat("AluCast")
    cable = mat("CableBlack", (0.01, 0.01, 0.012), 0.2, 0.45); brass = mat("Brass", (0.75, 0.55, 0.2), 1.0, 0.3)
    paintlev = mat("LeverAlu", (0.72, 0.73, 0.75), 1.0, 0.25)
    out = []
    b0 = BAR
    import fork as _fork
    PERCH = {}
    for s in (-1, 1):                 # s=+1 left (+Y): clutch + twist shifter;  s=-1 right: brake + throttle
        pc = attach.bar_path(_fork.bar_pts(s), 12)
        pp, tan = attach.bar_at(pc, 0.52)
        out.append(tube(f"perch_{s}", attach.bar_segment(pc, 0.49, 0.56, 6), 0.0155, 18, 2, mat_=alu, col=col, spline=False))
        out.append(cyl(f"perch_lug_{s}", 0.0085, 0.020, pp + Vector((0.020, 0.0, 0.006)), (math.pi / 2, 0, 0), 14, alu, col))
        out.append(cyl(f"perch_screw_{s}", 0.0042, 0.010, pp + Vector((0.0, 0.0, 0.0165)), (0, 0, 0), 8, steel, col))
        lev = [pp + Vector((0.020, 0.0, 0.006)), pp + Vector((0.048, 0.018 * s, 0.014)), pp + Vector((0.080, 0.058 * s, 0.002)), pp + Vector((0.095, 0.100 * s, -0.016))]
        out.append(tube(f"lever_{s}", lev, 0.0042, 10, 8, mat_=paintlev, col=col))
        out.append(sphere(f"knob_lever_{s}", 0.0078, lev[-1], seg=14, mat_=black, col=col))
        PERCH[s] = pp
    # gear-selector band on the left twist grip (SR2: twist shifter 0-1-2), sits on the grip
    pcl = attach.bar_path(_fork.bar_pts(1), 12)
    out.append(tube("shift_band", attach.bar_segment(pcl, 0.74, 0.77, 4), 0.0188, 20, 2, mat_=mat("AluCast"), col=col, spline=False))
    # cables
    def cab(name, pts, r=0.0026):
        out.append(tube(name, pts, r, 8, 10, mat_=cable, col=col))
    cab("cable_front_brake", [PERCH[-1] + Vector((0.0, 0.0, 0.0)), D(1300, 150, -0.075), D(1352, 270, -0.095), D(1430, 460, -0.090), D(1488, 585, -0.075)])
    cb = eng.CRANK + Vector((-0.052, 0, 0.112)) + Vector((-0.040, 0, 0))
    cab("cable_throttle", [PERCH[-1] + Vector((0.0, -0.01, 0.004)), D(1292, 190, -0.045), D(1250, 300, -0.040), D(1150, 372, -0.035), D(1010, 380, -0.03), cb + Vector((0.0, 0.0, 0.082)), cb + Vector((0, 0, 0.072))], 0.0022)
    cab("cable_clutch", [PERCH[1] + Vector((0.0, 0.0, 0.0)), D(1296, 190, 0.075), D(1330, 300, 0.085), D(1180, 395, 0.075), D(900, 450, 0.070), D(860, 560, 0.075), D(880, 592, 0.095)], 0.0026)
    # front brake arm on hub (right) with adjuster
    hub = FRONT
    out.append(tube("front_brake_arm", [hub + Vector((0, -0.054, 0)), hub + Vector((0.004, -0.066, -0.040)), hub + Vector((-0.006, -0.066, -0.085))], 0.0055, 10, 8, mat_=mat("BrakeArmRed", (0.55, 0.06, 0.04), 0, 0.4), col=col))
    out.append(cyl("brake_adjuster", 0.0055, 0.020, hub + Vector((-0.006, -0.066, -0.095)), (0, 0, 0), 14, chrome, col))
    # rear brake torque arm (back-pedal brake)
    # ignition switch (in the headlamp shell) + choke/starter lever stub on the air filter
    out.append(cyl("ignition_switch", 0.0085, 0.020, D(1392, 60) + Vector((0, 0.030, 0.0)), (0, 0, 0), 14, chrome, col))
    out.append(cyl("ignition_key_barrel", 0.0060, 0.008, D(1392, 60) + Vector((0, 0.030, 0.012)), (0, 0, 0), 14, black, col))
    return out

def seat_support(col="Seat"):
    steel = mat("SteelZinc"); chrome = mat("Chrome")
    out = []
    pivot = D(770, 205)
    for s in (-1, 1):
        y = 0.050 * s
        out.append(tube(f"seat_rail_{s}", [D(655, 98, y), D(700, 120, y * 1.1), pivot + Vector((0, y * 1.0, 0.0)), D(850, 138, y * 1.2)], 0.0055, 10, 8, mat_=steel, col=col))
        out.append(tube(f"seat_strut_{s}", [pivot + Vector((0.0, y * 0.8, 0.0)), D(836, 128, y * 1.15)], 0.0045, 8, 2, mat_=steel, col=col, spline=False))
    out.append(cyl("seat_pivot_bolt", 0.0065, 0.130, pivot, (math.pi / 2, 0, 0), 12, chrome, col))
    out.append(cyl("seat_clamp", 0.016, 0.040, pivot + Vector((0, 0, -0.018)), (math.pi / 2, 0, 0), 18, steel, col))
    return out

def taillamp(col="Lights"):
    return []   # built on the fender surface in attach_sr2.py
