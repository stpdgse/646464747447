"""Calibration from the near-orthographic right-side photo of an S51 (refs/s51_03.jpg, crop origin (300,200) orig px, scale 0.6 -> 'disp').
Front tyre OD 480 disp px = 0.531 m (2.75-16: 16*25.4 + 2*~62 mm) -> 904 px/m. Wheelbase 1.209 m (blueprint: 1209 mm, datasheet 1210).
Rear hub (432,955), front hub (1525,955), ground at y=1195."""
from mathutils import Vector
PXM = 904.0; HUB_R = (432.0, 955.0); HUB_Z = 0.2655
def D(xd, yd, y=0.0): return Vector(((xd - HUB_R[0]) / PXM, y, HUB_Z + (HUB_R[1] - yd) / PXM))
REAR = D(432, 955); FRONT = D(1525, 955)
