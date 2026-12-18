"""Handlebar controls, cables, fuel tap, ignition switch, brake arms, saddle suspension, tail lamp."""
import math, bmesh, bpy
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
    for s in (-1, 1):                 # s=+1 left (+Y): clutch + twist shifter;  s=-1 right: brake + throttle
        yP = 0.205 * s
        perch = cyl(f"perch_{s}", 0.0145, 0.040, Vector((b0.x - 0.034, yP, b0.z + 0.018)), (math.pi / 2, 0, 0), 20, alu, col)
        out.append(perch)
        out.append(cyl(f"perch_screw_{s}", 0.0042, 0.012, Vector((b0.x - 0.034, yP, b0.z + 0.034)), (0, 0, 0), 8, steel, col))
        lev = [Vector((b0.x - 0.030, yP, b0.z + 0.020)), Vector((b0.x + 0.010, 0.222 * s, b0.z + 0.026)), Vector((b0.x + 0.065, 0.268 * s, b0.z + 0.016)),
               Vector((b0.x + 0.100, 0.312 * s, b0.z - 0.004))]
        out.append(tube(f"lever_{s}", lev, 0.0042, 10, 8, mat_=paintlev, col=col))
        out.append(sphere(f"lever_ball_{s}", 0.0078, lev[-1], seg=14, mat_=black, col=col))
        # grip sleeve details
        gl = 0.105 if s > 0 else 0.095
        sleeve = tube(f"grip_sleeve_{s}", [Vector((b0.x - 0.095, (0.325 - gl) * s, b0.z + 0.010)), Vector((b0.x - 0.105, 0.325 * s, b0.z - 0.020))], 0.0195, 20, 2, mat_=black, col=col, spline=False)
        out.append(sleeve)
        out.append(cyl(f"grip_end_{s}", 0.0165, 0.006, Vector((b0.x - 0.1065, 0.328 * s, b0.z - 0.0205)), (math.pi / 2, 0, 0), 20, black, col))
    # gear-selector band on the left twist grip (SR2: twist shifter 0-1-2)
    out.append(tube("shift_band", [Vector((b0.x - 0.088, 0.245, b0.z + 0.015)), Vector((b0.x - 0.091, 0.252, b0.z + 0.013))], 0.0215, 20, 2, mat_=mat("AluCast"), col=col, spline=False))
    # cables
    def cab(name, pts, r=0.0026):
        out.append(tube(name, pts, r, 8, 10, mat_=cable, col=col))
    cab("cable_front_brake", [Vector((b0.x - 0.03, -0.21, b0.z + 0.012)), D(1300, 150, -0.075), D(1352, 270, -0.095), D(1430, 460, -0.090), D(1488, 585, -0.075)])
    cb = eng.CRANK + Vector((-0.052, 0, 0.112)) + Vector((-0.040, 0, 0))
    cab("cable_throttle", [Vector((b0.x - 0.034, -0.215, b0.z + 0.010)), D(1292, 190, -0.045), D(1250, 300, -0.040), D(1150, 372, -0.035), D(1010, 380, -0.03), cb + Vector((0.0, 0.0, 0.082)), cb + Vector((0, 0, 0.072))], 0.0022)
    cab("cable_clutch", [Vector((b0.x - 0.034, 0.215, b0.z + 0.010)), D(1296, 190, 0.075), D(1330, 300, 0.085), D(1180, 395, 0.075), D(900, 450, 0.070), D(860, 560, 0.075), D(880, 592, 0.095)], 0.0026)
    # front brake arm on hub (right) with adjuster
    hub = FRONT
    out.append(tube("front_brake_arm", [hub + Vector((0, -0.054, 0)), hub + Vector((0.004, -0.066, -0.040)), hub + Vector((-0.006, -0.066, -0.085))], 0.0055, 10, 8, mat_=mat("BrakeArmRed", (0.55, 0.06, 0.04), 0, 0.4), col=col))
    out.append(cyl("brake_adjuster", 0.0055, 0.020, hub + Vector((-0.006, -0.066, -0.095)), (0, 0, 0), 14, chrome, col))
    # rear brake torque arm (back-pedal brake)
    out.append(tube("rear_torque_arm", [REAR + Vector((0, -0.054, 0)), REAR + Vector((0.08, -0.066, 0.010)), REAR + Vector((0.20, -0.064, 0.012))], 0.0055, 10, 8, mat_=steel, col=col))
    # fuel tap + line
    tap = D(1150, 392, -0.012)
    out.append(cyl("fuel_tap_body", 0.0085, 0.030, tap + Vector((0, 0, -0.012)), (0, 0, 0), 14, brass, col))
    out.append(tube("fuel_tap_lever", [tap + Vector((0, -0.006, -0.018)), tap + Vector((0.020, -0.036, -0.024))], 0.0028, 8, 4, mat_=brass, col=col))
    out.append(sphere("fuel_tap_knob", 0.0065, tap + Vector((0.020, -0.036, -0.024)), seg=10, mat_=black, col=col))
    out.append(tube("fuel_line", [tap + Vector((0, 0, -0.028)), D(1100, 430, 0.0), D(1050, 470, 0.015), cb + Vector((0.0, 0.036, -0.01))], 0.0030, 8, 12, mat_=mat("FuelLine", (0.85, 0.82, 0.55), 0, 0.25, alpha=None), col=col))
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
    # saddle spring (rear)
    out.append(tube("seat_spring", helix(D(838, 130) + Vector((0, 0, -0.035)), 0.017, 0.035, 5.5, 18), 0.0022, 6, 2, mat_=steel, col=col, spline=False))
    # front spring-bar
    out.append(tube("seat_front_spring", helix(D(690, 128) + Vector((0, 0, -0.045)), 0.0125, 0.040, 5.5, 18), 0.0018, 6, 2, mat_=steel, col=col, spline=False))
    return out

def taillamp(col="Lights"):
    chrome = mat("Chrome"); red = mat("TailLens", (0.6, 0.02, 0.02), 0, 0.1, emit=(0.5, 0.0, 0.0))
    c = D(58, 440)
    out = [box("tail_housing", (0.050, 0.060, 0.085), c, (0, 0, 0), 0.01, 3, chrome, col)]
    out.append(box("tail_lens", (0.006, 0.048, 0.070), c + Vector((-0.027, 0, 0)), (0, 0, 0), 0.004, 2, red, col))
    return out
