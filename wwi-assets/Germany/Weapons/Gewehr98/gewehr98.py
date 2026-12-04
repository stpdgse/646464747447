"""Gewehr 98 geometry shared by the standalone weapon build and the rifleman rig.

Local frame: origin at the trigger-grip (wrist) point, +Y = muzzle direction, +Z = up, +X = right of the shooter.
Real data: overall length 1.250 m (butt plate y=-0.375 .. muzzle y=+0.875), barrel 0.740 m, mass 4.1 kg,
5-round internal box magazine, Mauser turn-bolt with bent handle, tangent rear sight, hooded front sight,
walnut stock with upper/lower band and nose cap, cleaning rod under the barrel, sling swivels.
Sources: see SPEC.md in this folder.
"""
import math
import bpy
from mathutils import Vector
import wwi_lib as L


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


def _ring(c, ra, rb, segs, up=V(0, 0, 1)):
    """Ellipse around the +Y axis: ra along `up` (vertical), rb horizontal."""
    pts = []
    for k in range(segs):
        t = 2 * math.pi * k / segs
        pts.append(V(c[0] + rb * math.cos(t), c[1], c[2] + ra * math.sin(t)))
    return pts


def _stock(mb, mat, stations, segs=14):
    mb.tube_ring_frame([_ring((0, y, z), ra, rb, segs) for (y, z, ra, rb) in stations], mat, flat=False)


def build_stock(M, col, off=V(0, 0, 0)):
    mb = L.MeshBuilder('Gew98_Stock')
    _stock(mb, M['wood'], [
        (-0.375, -0.020, 0.066, 0.018), (-0.330, -0.030, 0.060, 0.019), (-0.250, -0.040, 0.048, 0.018),
        (-0.150, -0.036, 0.034, 0.016), (-0.080, -0.040, 0.036, 0.017),
        (-0.010, -0.050, 0.048, 0.020), (0.030, -0.040, 0.040, 0.020),            # pistol grip -> forestock
        (0.200, -0.016, 0.031, 0.019), (0.450, -0.010, 0.026, 0.018), (0.620, -0.004, 0.022, 0.016)])
    mb.box((0, -0.376, -0.020), (0.040, 0.012, 0.136), M['steel'])                 # butt plate
    mb.box((0, -0.372, -0.060), (0.030, 0.014, 0.020), M['steel'])                 # toe plate
    for yy in (0.200, 0.450):                                                       # lower / upper band
        mb.cylinder((0, yy - 0.012, -0.010), (0, yy + 0.012, -0.010), 0.030, 0.030, M['steel'], segs=16, flat=False)
    mb.cylinder((0, 0.600, 0.002), (0, 0.640, 0.002), 0.028, 0.024, M['steel'], segs=16, flat=False)   # nose cap
    mb.box((0, 0.632, -0.026), (0.016, 0.040, 0.014), M['steel'])                  # bayonet lug
    mb.box((0.026, 0.12, -0.040), (0.006, 0.02, 0.020), M['steel'])                # side sling slot / swivel
    mb.cylinder((0, -0.018, -0.080), (0, -0.018, -0.056), 0.008, 0.008, M['steel'], segs=6)   # swivel
    return mb.build(col)


def build_metal(M, col):
    mb = L.MeshBuilder('Gew98_Barrel_Receiver')
    # barrel (tapered) + muzzle + hooded front sight
    mb.cylinder((0, 0.075, 0.022), (0, 0.875, 0.022), 0.0118, 0.0098, M['steel'], segs=16, flat=False)
    mb.cylinder((0, 0.850, 0.022), (0, 0.875, 0.022), 0.0125, 0.0125, M['steel'], segs=16, flat=False)   # muzzle crown
    mb.cylinder((0, 0.820, 0.034), (0, 0.868, 0.034), 0.0155, 0.0155, M['steel'], segs=8, flat=False)    # sight hood
    mb.box((0, 0.846, 0.045), (0.004, 0.006, 0.020), M['steel'])                                         # blade
    # receiver ring + body
    mb.cylinder((0, -0.040, 0.022), (0, 0.105, 0.022), 0.0185, 0.0170, M['steel'], segs=18, flat=False)
    mb.box((0, -0.045, 0.002), (0.030, 0.110, 0.038), M['steel'])                                         # receiver bridge
    # magazine box under the receiver
    mb.box((0, 0.018, -0.082), (0.030, 0.092, 0.058), M['steel'])
    mb.box((0, 0.018, -0.114), (0.032, 0.096, 0.010), M['steel'])                                         # floor plate
    # trigger guard + trigger
    mb.box((0, 0.010, -0.098), (0.016, 0.090, 0.008), M['steel'])
    mb.box((0, 0.062, -0.082), (0.016, 0.008, 0.030), M['steel'])
    mb.box((0, -0.036, -0.082), (0.016, 0.008, 0.030), M['steel'])
    mb.box((0, 0.002, -0.058), (0.006, 0.010, 0.030), M['steel'], rot=(math.radians(12), 0, 0))
    # tangent rear sight: base, leaf, slider
    mb.box((0, 0.150, 0.040), (0.020, 0.060, 0.016), M['steel'])
    mb.box((0, 0.165, 0.058), (0.012, 0.075, 0.006), M['steel'], rot=(math.radians(-6), 0, 0))
    mb.box((0, 0.178, 0.064), (0.016, 0.012, 0.012), M['steel'])
    # cleaning rod under the barrel
    mb.cylinder((0, 0.120, -0.036), (0, 0.600, -0.030), 0.0045, 0.0045, M['steel'], segs=5, flat=False)
    # rear receiver tang / safety wing housing
    mb.cylinder((0, -0.150, 0.022), (0, -0.108, 0.022), 0.014, 0.016, M['steel'], segs=16, flat=False)
    mb.box((0, -0.138, 0.044), (0.040, 0.012, 0.008), M['steel'], rot=(0, 0, math.radians(18)))           # safety wing
    return mb.build(col)


def build_bolt(M, col):
    """The Mauser bolt (separate part, animated): bolt body, bent handle with ball knob, cocking piece."""
    mb = L.MeshBuilder('Gew98_Bolt')
    y0 = -0.070
    mb.cylinder((0, -0.128, 0.022), (0, -0.010, 0.022), 0.0105, 0.0105, M['steel'], segs=8, flat=False)
    mb.cylinder((0, -0.150, 0.022), (0, -0.128, 0.022), 0.0075, 0.0075, M['steel'], segs=6, flat=False)   # cocking piece
    mb.cylinder((0, y0, 0.022), (0.058, y0 - 0.004, 0.012), 0.0065, 0.0065, M['steel'], segs=6, flat=False)   # handle stem
    mb.cylinder((0.058, y0 - 0.004, 0.012), (0.066, y0 - 0.010, -0.004), 0.0062, 0.0062, M['steel'], segs=6, flat=False)   # bend
    mb.cylinder((0.066, y0 - 0.010, -0.004), (0.068, y0 - 0.012, -0.020), 0.0105, 0.0105, M['steel'], segs=8, flat=False)  # ball knob
    return mb.build(col)


def build_sling(M, col):
    mb = L.MeshBuilder('Gew98_Sling')
    pts = [V(0.02, -0.018, -0.070), V(0.045, 0.01, -0.12), V(0.03, 0.12, -0.12), V(0.032, 0.22, -0.08), V(0.03, 0.30, -0.04),
           V(0.03, 0.42, -0.040), V(0.026, 0.45, -0.025)]
    for a, b in zip(pts[:-1], pts[1:]):
        d = (b - a)
        n = V(0, 0, 1).cross(d).normalized() * 0.014 if abs(d.z) < abs(d.length) * 0.9 else V(1, 0, 0) * 0.014
        mb.quad(a - n, a + n, b + n, b - n, M['leather'], double_sided=True)
    return mb.build(col)


def build_all(M, col):
    return {'Gew98_Stock': build_stock(M, col), 'Gew98_Barrel_Receiver': build_metal(M, col), 'Gew98_Bolt': build_bolt(M, col),
            'Gew98_Sling': build_sling(M, col)}


# useful points in the rifle's local frame (for IK / sockets)
GRIP_R = V(0.0, -0.025, -0.035)       # shooter's right hand (wrist area of the grip)
GRIP_L = V(0.0, 0.330, -0.030)        # left hand under the forestock between the bands
BUTT = V(0.0, -0.375, -0.020)
MUZZLE = V(0.0, 0.875, 0.022)
