"""Short Magazine Lee-Enfield (SMLE) No. 1 Mk III geometry shared by the standalone weapon build and the British rifleman rig.

Local frame: origin at the trigger-grip (wrist) point, +Y = muzzle direction, +Z = up, +X = right of the shooter.
Real data: overall length 1.132 m (butt plate y=-0.300 .. muzzle y=+0.832), barrel 0.640 m, mass 3.96 kg (8.73 lb),
10-round detachable box magazine (charger-loaded), rear-locking Lee bolt with bent handle, ramp rear sight + volley sights,
winged fore-sight protector, walnut stock to near the muzzle with two bands and nose cap, sling swivels.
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
    mb = L.MeshBuilder('SMLE_Stock')
    _stock(mb, M['wood'], [
        (-0.300, -0.020, 0.066, 0.018), (-0.260, -0.028, 0.060, 0.019), (-0.200, -0.038, 0.050, 0.018),
        (-0.120, -0.036, 0.036, 0.016), (-0.070, -0.040, 0.036, 0.017),
        (-0.010, -0.050, 0.048, 0.020), (0.030, -0.040, 0.040, 0.021),
        (0.200, -0.020, 0.033, 0.020), (0.450, -0.012, 0.028, 0.019), (0.700, -0.004, 0.025, 0.017), (0.770, 0.000, 0.022, 0.015)])
    mb.box((0, -0.301, -0.020), (0.040, 0.012, 0.136), M['steel'])                 # butt plate
    for yy in (0.450, 0.690):                                                       # two barrel bands
        mb.cylinder((0, yy - 0.012, -0.004), (0, yy + 0.012, -0.004), 0.031, 0.031, M['steel'], segs=16, flat=False)
    mb.cylinder((0, 0.765, 0.004), (0, 0.800, 0.004), 0.027, 0.023, M['steel'], segs=16, flat=False)   # nose cap
    mb.box((0, 0.795, -0.020), (0.016, 0.040, 0.014), M['steel'])                  # bayonet boss
    mb.box((0.026, 0.12, -0.040), (0.006, 0.02, 0.020), M['steel'])                # sling swivel plate
    mb.cylinder((0, -0.010, -0.082), (0, -0.010, -0.058), 0.008, 0.008, M['steel'], segs=6)
    return mb.build(col)


def build_metal(M, col):
    mb = L.MeshBuilder('SMLE_Barrel_Receiver')
    mb.cylinder((0, 0.075, 0.022), (0, 0.832, 0.022), 0.0122, 0.0100, M['steel'], segs=16, flat=False)
    mb.cylinder((0, 0.810, 0.022), (0, 0.832, 0.022), 0.0128, 0.0128, M['steel'], segs=16, flat=False)    # muzzle
    mb.box((0, 0.815, 0.044), (0.004, 0.006, 0.020), M['steel'])                                          # fore-sight blade
    for sx in (-0.014, 0.014):
        mb.box((sx, 0.812, 0.040), (0.004, 0.030, 0.030), M['steel'])                                     # protector ears
    mb.cylinder((0, -0.060, 0.022), (0, 0.110, 0.022), 0.0190, 0.0172, M['steel'], segs=18, flat=False)  # receiver
    mb.box((0, -0.050, 0.002), (0.030, 0.130, 0.038), M['steel'])
    mb.box((0, 0.020, -0.092), (0.034, 0.150, 0.075), M['steel'])                                         # 10-round box magazine
    mb.box((0, 0.020, -0.132), (0.036, 0.156, 0.010), M['steel'])
    mb.box((0, 0.010, -0.100), (0.016, 0.090, 0.008), M['steel'])                                         # trigger guard
    mb.box((0, 0.062, -0.082), (0.016, 0.008, 0.030), M['steel'])
    mb.box((0, -0.036, -0.082), (0.016, 0.008, 0.030), M['steel'])
    mb.box((0, 0.002, -0.058), (0.006, 0.010, 0.030), M['steel'], rot=(math.radians(12), 0, 0))
    mb.box((0, 0.170, 0.038), (0.022, 0.080, 0.014), M['steel'])                                          # ramp rear sight base
    mb.box((0, 0.185, 0.054), (0.012, 0.075, 0.006), M['steel'], rot=(math.radians(-8), 0, 0))
    mb.box((0, 0.200, 0.060), (0.016, 0.012, 0.010), M['steel'])
    mb.box((-0.028, 0.080, 0.012), (0.016, 0.060, 0.012), M['steel'])                                     # volley sight dial (left side)
    mb.cylinder((-0.040, 0.080, 0.012), (-0.028, 0.080, 0.012), 0.012, 0.012, M['steel'], segs=10, flat=False)
    mb.cylinder((0, -0.150, 0.022), (0, -0.108, 0.022), 0.014, 0.016, M['steel'], segs=16, flat=False)   # bolt-head / cocking piece housing
    mb.box((0, -0.138, 0.044), (0.040, 0.012, 0.008), M['steel'], rot=(0, 0, math.radians(18)))           # safety catch
    return mb.build(col)


def build_bolt(M, col):
    """The Mauser bolt (separate part, animated): bolt body, bent handle with ball knob, cocking piece."""
    mb = L.MeshBuilder('SMLE_Bolt')
    y0 = -0.070
    mb.cylinder((0, -0.128, 0.022), (0, -0.010, 0.022), 0.0105, 0.0105, M['steel'], segs=8, flat=False)
    mb.cylinder((0, -0.150, 0.022), (0, -0.128, 0.022), 0.0075, 0.0075, M['steel'], segs=6, flat=False)   # cocking piece
    mb.cylinder((0, y0, 0.022), (0.058, y0 - 0.004, 0.012), 0.0065, 0.0065, M['steel'], segs=6, flat=False)   # handle stem
    mb.cylinder((0.058, y0 - 0.004, 0.012), (0.066, y0 - 0.010, -0.004), 0.0062, 0.0062, M['steel'], segs=6, flat=False)   # bend
    mb.cylinder((0.066, y0 - 0.010, -0.004), (0.068, y0 - 0.012, -0.020), 0.0105, 0.0105, M['steel'], segs=8, flat=False)  # ball knob
    return mb.build(col)


def build_sling(M, col):
    mb = L.MeshBuilder('SMLE_Sling')
    pts = [V(0.02, -0.018, -0.070), V(0.045, 0.01, -0.12), V(0.03, 0.12, -0.12), V(0.032, 0.22, -0.08), V(0.03, 0.30, -0.04),
           V(0.03, 0.42, -0.040), V(0.026, 0.45, -0.025)]
    for a, b in zip(pts[:-1], pts[1:]):
        d = (b - a)
        n = V(0, 0, 1).cross(d).normalized() * 0.014 if abs(d.z) < abs(d.length) * 0.9 else V(1, 0, 0) * 0.014
        mb.quad(a - n, a + n, b + n, b - n, M['leather'], double_sided=True)
    return mb.build(col)


def build_all(M, col):
    return {'SMLE_Stock': build_stock(M, col), 'SMLE_Barrel_Receiver': build_metal(M, col), 'SMLE_Bolt': build_bolt(M, col),
            'SMLE_Sling': build_sling(M, col)}


# useful points in the rifle's local frame (for IK / sockets)
GRIP_R = V(0.0, -0.025, -0.035)       # shooter's right hand (wrist area of the grip)
GRIP_L = V(0.0, 0.300, -0.030)        # left hand under the forestock between the bands
BUTT = V(0.0, -0.300, -0.020)
MUZZLE = V(0.0, 0.832, 0.022)
