"""Lebel Mle 1886/93 geometry (shared by the standalone weapon build and the French rifleman rig).

Local frame: origin at the trigger-grip (wrist) point, +Y = muzzle, +Z up, +X = right of the shooter.
Data: overall length 1.306 m (butt plate y=-0.300 .. muzzle y=+1.006), barrel 0.800 m, mass 4.18 kg unloaded, 8x50R Lebel,
8-round tubular magazine under the barrel (+1 lifter +1 chamber), bolt action with straight bolt handle ending in a ball.
Sources: see SPEC.md in this folder.
"""
import math
import bpy
from mathutils import Vector
import wwi_lib as L
import smle


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


def build_stock(M, col):
    mb = L.MeshBuilder('Lebel_Stock')
    smle._stock(mb, M['wood'], [
        (-0.300, -0.020, 0.064, 0.018), (-0.260, -0.028, 0.058, 0.019), (-0.200, -0.036, 0.048, 0.018),
        (-0.120, -0.034, 0.036, 0.016), (-0.070, -0.040, 0.036, 0.017),
        (-0.010, -0.050, 0.046, 0.020), (0.030, -0.040, 0.040, 0.021),
        (0.250, -0.020, 0.034, 0.021), (0.550, -0.012, 0.030, 0.020), (0.850, -0.006, 0.027, 0.018), (0.960, 0.000, 0.024, 0.016)])
    mb.box((0, -0.301, -0.020), (0.040, 0.012, 0.132), M['steel'])
    for yy in (0.420, 0.680, 0.930):                                                      # three barrel bands
        mb.cylinder((0, yy - 0.012, -0.004), (0, yy + 0.012, -0.004), 0.033, 0.033, M['steel'], segs=16, flat=False)
    mb.cylinder((0, 0.955, 0.004), (0, 0.990, 0.004), 0.028, 0.024, M['steel'], segs=16, flat=False)   # nose cap
    mb.box((0.026, 0.20, -0.040), (0.006, 0.02, 0.020), M['steel'])                       # sling swivel plate
    return mb.build(col)


def build_metal(M, col):
    mb = L.MeshBuilder('Lebel_Barrel_Receiver')
    mb.cylinder((0, 0.075, 0.022), (0, 1.006, 0.022), 0.0125, 0.0100, M['steel'], segs=16, flat=False)    # 0.800 m barrel
    mb.cylinder((0, 0.985, 0.022), (0, 1.006, 0.022), 0.0128, 0.0128, M['steel'], segs=16, flat=False)
    mb.box((0, 0.992, 0.040), (0.004, 0.008, 0.016), M['steel'])                                          # foresight
    mb.cylinder((0, 0.150, -0.012), (0, 0.940, -0.012), 0.0115, 0.0115, M['steel'], segs=10, flat=False)  # magazine tube
    mb.cylinder((0, -0.060, 0.022), (0, 0.110, 0.022), 0.0185, 0.0170, M['steel'], segs=18, flat=False)   # receiver
    mb.box((0, -0.050, 0.002), (0.030, 0.130, 0.038), M['steel'])
    mb.box((0, 0.020, -0.062), (0.032, 0.110, 0.040), M['steel'])                                         # cut-off / lifter housing
    mb.box((0, 0.010, -0.100), (0.016, 0.090, 0.008), M['steel'])                                         # trigger guard
    mb.box((0, 0.062, -0.082), (0.016, 0.008, 0.030), M['steel'])
    mb.box((0, -0.036, -0.082), (0.016, 0.008, 0.030), M['steel'])
    mb.box((0, 0.002, -0.058), (0.006, 0.010, 0.030), M['steel'], rot=(math.radians(12), 0, 0))
    mb.box((0, 0.200, 0.040), (0.022, 0.080, 0.014), M['steel'])                                          # tangent rear sight base
    mb.box((0, 0.215, 0.056), (0.012, 0.075, 0.006), M['steel'], rot=(math.radians(-8), 0, 0))
    mb.cylinder((0, -0.150, 0.022), (0, -0.108, 0.022), 0.014, 0.016, M['steel'], segs=16, flat=False)
    return mb.build(col)


def build_bolt(M, col):
    mb = L.MeshBuilder('Lebel_Bolt')
    y0 = -0.070
    mb.cylinder((0, -0.128, 0.022), (0, -0.010, 0.022), 0.0105, 0.0105, M['steel'], segs=8, flat=False)
    mb.cylinder((0, -0.150, 0.022), (0, -0.128, 0.022), 0.0075, 0.0075, M['steel'], segs=6, flat=False)
    mb.cylinder((0, y0, 0.022), (0.060, y0 - 0.004, 0.018), 0.0065, 0.0065, M['steel'], segs=6, flat=False)   # straight handle
    mb.cylinder((0.060, y0 - 0.004, 0.018), (0.080, y0 - 0.006, 0.012), 0.0105, 0.0105, M['steel'], segs=8, flat=False)  # ball
    return mb.build(col)


def build_sling(M, col):
    mb = L.MeshBuilder('Lebel_Sling')
    pts = [V(0.02, -0.018, -0.070), V(0.045, 0.01, -0.12), V(0.03, 0.15, -0.12), V(0.032, 0.30, -0.08), V(0.03, 0.42, -0.04),
           V(0.03, 0.60, -0.040), V(0.026, 0.68, -0.025)]
    for a, b in zip(pts[:-1], pts[1:]):
        d = b - a
        n = V(0, 0, 1).cross(d).normalized() * 0.014 if abs(d.z) < abs(d.length) * 0.9 else V(1, 0, 0) * 0.014
        mb.quad(a - n, a + n, b + n, b - n, M['leather'], double_sided=True)
    return mb.build(col)


def build_all(M, col):
    return {'Lebel_Stock': build_stock(M, col), 'Lebel_Barrel_Receiver': build_metal(M, col), 'Lebel_Bolt': build_bolt(M, col),
            'Lebel_Sling': build_sling(M, col)}


GRIP_R = V(0.0, -0.025, -0.035)
GRIP_L = V(0.0, 0.380, -0.030)
BUTT = V(0.0, -0.300, -0.020)
MUZZLE = V(0.0, 1.006, 0.022)
