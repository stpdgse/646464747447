import _path, math
from mathutils import Vector
from lib import *
from calib_rt import *
from rt_body import BLACK, CHROME
import rt_engine

def build(col="Details"):
    ch = CHROME(); bk = BLACK(); out = []
    cable = mat("CableBlack", (0.01, 0.01, 0.012), 0.2, 0.45); brass = mat("Brass", (0.75, 0.55, 0.2), 1.0, 0.3)
    fuel = mat("FuelLine", (0.85, 0.82, 0.55), 0, 0.25)
    b0 = D(1066, 212)
    cp_ = D(772, 548)
    def cab(name, pts, r=0.0027): out.append(tube(name, pts, r, 8, 12, mat_=cable, col=col))
    # brake cable (right lever -> front drum arm), clutch cable (left lever -> gearbox), throttle cable (right twist grip -> carb)
    cab("cable_brake", [Vector((b0.x - 0.100, -0.240, b0.z + 0.040)), D(1090, 230, -0.130), D(1128, 340, -0.128), D(1230, 520, -0.125), FRONT + Vector((-0.115, -0.092, 0.120))])
    cab("cable_clutch", [Vector((b0.x - 0.100, 0.240, b0.z + 0.040)), D(1090, 235, 0.125), D(1060, 330, 0.130), D(900, 560, 0.125), D(840, 640, 0.115)], 0.0030)
    cab("cable_throttle", [Vector((b0.x - 0.128, -0.270, b0.z + 0.012)), D(1085, 240, -0.060), D(1040, 330, -0.062), D(940, 440, -0.060), D(810, 500, -0.040), cp_ + Vector((0, 0, 0.075))], 0.0024)
    # fuel tap (petcock) under the tank + fuel line to carb bowl
    tap = D(905, 410, 0.060)
    out.append(cyl("fuel_tap", 0.011, 0.030, tap + Vector((0, 0, -0.005)), (0, 0, 0), 16, brass, col))
    out.append(tube("fuel_tap_lever", [tap + Vector((0, 0.009, -0.01)), tap + Vector((-0.020, 0.040, -0.022))], 0.0028, 8, 4, mat_=brass, col=col, spline=False))
    out.append(tube("fuel_line", [tap + Vector((0, 0, -0.020)), D(880, 470, 0.075), D(800, 540, 0.060), cp_ + Vector((0.0, 0.040, -0.040))], 0.0032, 8, 12, mat_=fuel, col=col))
    # teardrop tool-box lids with chrome beads, both sides under the saddle
    pts = [(598, 490), (690, 505), (706, 598), (644, 620), (592, 568)]
    for s in (-1, 1):
        poly = [(D(a, b).x, D(a, b).z) for a, b in pts]
        y0 = 0.108 * s
        out.append(extrude(f"toolbox_lid_{s}", chaikin(poly, 3), min(y0, y0 + 0.012 * s), max(y0, y0 + 0.012 * s), 0.0035, 3, bk, col))
        yb = y0 + 0.012 * s
        inner = [(D(a, b).x + (D(645, 585).x - D(a, b).x) * 0.12, D(a, b).z + (D(645, 585).z - D(a, b).z) * 0.12) for a, b in pts]
        out.append(tube(f"toolbox_bead_{s}", [Vector((p[0], yb, p[1])) for p in inner], 0.0012, 6, 5, mat_=ch, col=col, closed=True))
    # ignition + dynamo wiring
    out.append(tube("ht_lead_clip", [D(930, 470, 0.045), D(930, 500, 0.058)], 0.003, 6, 2, mat_=cable, col=col, spline=False))
    # licence-plate bracket + reflector at the tail
    out.append(box("plate_bracket", (0.004, 0.17, 0.016), D(70, 560), (0, 0, 0), 0.001, 1, bk, col))
    return out
