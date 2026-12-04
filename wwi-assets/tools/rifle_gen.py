"""Parametric bolt-action rifle geometry used by the faction rifles (M1917, Mosin M1891, Carcano M91, Mannlicher M95).
Local frame as the SMLE/Lebel modules: origin at the trigger grip, +Y muzzle, +Z up, +X right; butt plate y=-0.300.
Overall length and barrel length are parameters taken from each rifle's SPEC.md."""
import math
import types
import wwi_lib as L
from mathutils import Vector


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


def _ring(c, ra, rb, segs):
    return [V(c[0] + rb * math.cos(2 * math.pi * k / segs), c[1], c[2] + ra * math.sin(2 * math.pi * k / segs)) for k in range(segs)]


def make(prefix, length, barrel, mag='internal', bolt='bent', bands=(0.42, 0.68), stock_gap=0.04, sight='tangent', swivel_y=0.2, grip_l=0.32):
    butt, muzzle = -0.300, length - 0.300
    rec_front = muzzle - barrel
    s_end = muzzle - stock_gap
    mod = types.SimpleNamespace()
    mod.BUTT = V(0, butt, -0.020); mod.MUZZLE = V(0, muzzle, 0.022)
    mod.GRIP_R = V(0, -0.025, -0.035); mod.GRIP_L = V(0, grip_l, -0.030)

    def stock(M, col):
        mb = L.MeshBuilder(f'{prefix}_Stock')
        st = [(-0.300, -0.020, 0.064, 0.018), (-0.260, -0.028, 0.058, 0.019), (-0.200, -0.036, 0.048, 0.018), (-0.120, -0.034, 0.036, 0.016),
              (-0.070, -0.040, 0.036, 0.017), (-0.010, -0.050, 0.046, 0.020), (0.030, -0.040, 0.040, 0.021),
              (0.30 * s_end, -0.020, 0.034, 0.021), (0.62 * s_end, -0.012, 0.030, 0.020), (0.9 * s_end, -0.006, 0.027, 0.018), (s_end, 0.0, 0.024, 0.016)]
        mb.tube_ring_frame([_ring((0, y, z), ra, rb, 14) for (y, z, ra, rb) in st], M['wood'], flat=False)
        mb.box((0, butt - 0.001, -0.020), (0.040, 0.012, 0.132), M['steel'])
        for yy in bands:
            mb.cylinder((0, yy - 0.012, -0.004), (0, yy + 0.012, -0.004), 0.033, 0.033, M['steel'], segs=16, flat=False)
        mb.cylinder((0, s_end - 0.02, 0.004), (0, s_end + 0.012, 0.004), 0.028, 0.024, M['steel'], segs=16, flat=False)   # nose cap
        mb.box((0.026, swivel_y, -0.040), (0.006, 0.02, 0.020), M['steel'])
        return mb.build(col)

    def metal(M, col):
        mb = L.MeshBuilder(f'{prefix}_Barrel_Receiver')
        mb.cylinder((0, 0.075, 0.022), (0, muzzle, 0.022), 0.0125, 0.0100, M['steel'], segs=16, flat=False)
        mb.cylinder((0, muzzle - 0.021, 0.022), (0, muzzle, 0.022), 0.0128, 0.0128, M['steel'], segs=16, flat=False)
        mb.box((0, muzzle - 0.014, 0.040), (0.004, 0.008, 0.016), M['steel'])                      # foresight
        mb.cylinder((0, -0.060, 0.022), (0, 0.110, 0.022), 0.0185, 0.0170, M['steel'], segs=18, flat=False)   # receiver
        mb.box((0, -0.050, 0.002), (0.030, 0.130, 0.038), M['steel'])
        if mag == 'box':
            mb.box((0, 0.020, -0.092), (0.034, 0.150, 0.075), M['steel'])
        elif mag == 'protruding':                                                                 # en bloc clip box that hangs below the stock
            mb.box((0, 0.025, -0.080), (0.032, 0.085, 0.060), M['steel'])
            mb.box((0, 0.025, -0.118), (0.034, 0.090, 0.012), M['steel'])
        else:
            mb.box((0, 0.020, -0.062), (0.032, 0.110, 0.040), M['steel'])
        mb.box((0, 0.010, -0.100), (0.016, 0.090, 0.008), M['steel'])                              # trigger guard
        mb.box((0, 0.062, -0.082), (0.016, 0.008, 0.030), M['steel'])
        mb.box((0, -0.036, -0.082), (0.016, 0.008, 0.030), M['steel'])
        mb.box((0, 0.002, -0.058), (0.006, 0.010, 0.030), M['steel'], rot=(math.radians(12), 0, 0))
        if sight == 'aperture':                                                                    # M1917 protected receiver peep sight + wing guard
            mb.box((0, -0.080, 0.050), (0.036, 0.010, 0.030), M['steel'])
            mb.box((0, 0.200, 0.040), (0.022, 0.060, 0.014), M['steel'])
            for sx in (-0.014, 0.014):
                mb.box((sx, muzzle - 0.020, 0.040), (0.004, 0.030, 0.030), M['steel'])
        else:
            mb.box((0, 0.200, 0.040), (0.022, 0.080, 0.014), M['steel'])
            mb.box((0, 0.215, 0.056), (0.012, 0.075, 0.006), M['steel'], rot=(math.radians(-8), 0, 0))
        mb.cylinder((0, -0.150, 0.022), (0, -0.108, 0.022), 0.014, 0.016, M['steel'], segs=16, flat=False)
        return mb.build(col)

    def bolt_mesh(M, col):
        mb = L.MeshBuilder(f'{prefix}_Bolt')
        y0 = -0.070
        mb.cylinder((0, -0.128, 0.022), (0, -0.010, 0.022), 0.0105, 0.0105, M['steel'], segs=8, flat=False)
        mb.cylinder((0, -0.150, 0.022), (0, -0.128, 0.022), 0.0075, 0.0075, M['steel'], segs=6, flat=False)
        if bolt == 'bent':                         # swept-back and down handle with a ball
            mb.cylinder((0, y0, 0.022), (0.058, y0 - 0.004, 0.012), 0.0065, 0.0065, M['steel'], segs=6, flat=False)
            mb.cylinder((0.058, y0 - 0.004, 0.012), (0.066, y0 - 0.010, -0.004), 0.0062, 0.0062, M['steel'], segs=6, flat=False)
            mb.cylinder((0.066, y0 - 0.010, -0.004), (0.068, y0 - 0.012, -0.020), 0.0105, 0.0105, M['steel'], segs=8, flat=False)
        elif bolt == 'straight':                   # straight handle ending in a ball
            mb.cylinder((0, y0, 0.022), (0.060, y0 - 0.004, 0.018), 0.0065, 0.0065, M['steel'], segs=6, flat=False)
            mb.cylinder((0.060, y0 - 0.004, 0.018), (0.080, y0 - 0.006, 0.012), 0.0105, 0.0105, M['steel'], segs=8, flat=False)
        else:                                      # 'pull': Mannlicher straight-pull, ring-shaped finger piece
            mb.cylinder((0, y0, 0.022), (0.030, y0 - 0.002, 0.020), 0.0065, 0.0065, M['steel'], segs=6, flat=False)
            mb.cylinder((0.030, y0 - 0.020, 0.020), (0.030, y0 + 0.020, 0.020), 0.012, 0.012, M['steel'], segs=10, flat=False)
        return mb.build(col)

    def sling(M, col):
        mb = L.MeshBuilder(f'{prefix}_Sling')
        pts = [V(0.02, -0.018, -0.070), V(0.045, 0.01, -0.12), V(0.03, 0.15, -0.12), V(0.032, 0.30, -0.08), V(0.03, 0.42, -0.04),
               V(0.03, swivel_y + 0.40, -0.040), V(0.026, swivel_y + 0.46, -0.025)]
        for a, b in zip(pts[:-1], pts[1:]):
            d = b - a
            n = V(0, 0, 1).cross(d).normalized() * 0.014 if abs(d.z) < abs(d.length) * 0.9 else V(1, 0, 0) * 0.014
            mb.quad(a - n, a + n, b + n, b - n, M['leather'], double_sided=True)
        return mb.build(col)

    def build_all(M, col):
        return {f'{prefix}_Stock': stock(M, col), f'{prefix}_Barrel_Receiver': metal(M, col), f'{prefix}_Bolt': bolt_mesh(M, col), f'{prefix}_Sling': sling(M, col)}
    mod.build_all = build_all
    mod.length = length; mod.barrel = barrel; mod.prefix = prefix
    return mod
