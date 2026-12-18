"""Photo calibration: Dresden museum SR2 side view (ref11.jpg, 'disp' = 1.5x upscaled grid image coords).
Scale: front tyre OD = 560 disp px = 0.585 m  ->  957 px/m. Rear hub at disp (385,600); front hub (1515,595)."""
from mathutils import Vector
PXM = 957.0
HUB_R = (385.0, 600.0)
HUB_Z = 0.2925
WHEELBASE = (1515.0 - 385.0) / PXM          # 1.181 m
def D(xd, yd, y=0.0):
    return Vector(((xd - HUB_R[0]) / PXM, y, HUB_Z + (HUB_R[1] - yd) / PXM))
def DL(pts, y=0.0):
    return [D(a, b, y) for a, b in pts]
REAR = D(385, 600); FRONT = D(1515, 595)
