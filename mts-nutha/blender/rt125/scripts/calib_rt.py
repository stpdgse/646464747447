"""Calibration from the side-on 2ri.de photo of an RT 125 (rt_06.jpg). 'disp' = photo x3, crop offset y-60 (see grid_rt06.jpg).
Front tyre OD 500 disp px = 0.62 m (2.75-19: 19*25.4 + 2*~66 mm) -> 806 px/m. Rear hub (345,655), front hub (1322,655). Wheelbase 1.212 m (estimate)."""
from mathutils import Vector
PXM = 806.0; HUB_R = (345.0, 655.0); HUB_Z = 0.31
def D(xd, yd, y=0.0): return Vector(((xd - HUB_R[0]) / PXM, y, HUB_Z + (HUB_R[1] - yd) / PXM))
REAR = D(345, 655); FRONT = D(1322, 655)
WHEELBASE = FRONT.x - REAR.x
