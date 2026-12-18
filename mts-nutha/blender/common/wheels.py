"""Wheels: 36-spoke 19" steel rim, 2.25x19 tyre with tread, drum-brake hubs."""
import math, bmesh, bpy
from mathutils import Vector
from lib import *

RIM_R_SEAT = 0.4826 / 2          # 19" bead seat radius
TYRE_R_OUT = 0.585 / 2           # 23" nominal OD
TYRE_W = 0.057                   # 2.25"
RIM_W = 0.032                    # 1.2" rim

def tyre_mesh(name, tread="M3", col="Wheels", nu=360, nv=28):
    """Tyre built as a displaced grid so tread blocks are real geometry. Local axis = Z."""
    bm = bmesh.new()
    rc = RIM_R_SEAT                       # bead radius
    h = TYRE_R_OUT - rc                   # section height
    # profile: bead -> sidewall -> shoulder -> crown (v from -1..1 across)
    PTS = [(-RIM_W / TYRE_W, 0.0), (-0.86, 0.10), (-0.99, 0.30), (-0.97, 0.55), (-0.80, 0.80), (-0.46, 0.94), (0.0, 1.0),
           (0.46, 0.94), (0.80, 0.80), (0.97, 0.55), (0.99, 0.30), (0.86, 0.10), (RIM_W / TYRE_W, 0.0)]
    import mathutils
    _curve = catmull([(x, 0.0, r) for x, r in PTS], 12)
    def prof(v):
        t = (max(-1.0, min(1.0, v)) + 1) / 2 * (len(_curve) - 1)
        i0 = int(min(t, len(_curve) - 2)); f = t - i0
        p = _curve[i0].lerp(_curve[i0 + 1], f)
        return rc + 0.001 + (h - 0.001) * max(p.z, 0.0), (TYRE_W / 2) * p.x
    verts = []
    for iu in range(nu):
        th = 2 * math.pi * iu / nu
        row = []
        for iv in range(nv + 1):
            v = -1 + 2 * iv / nv
            r, ax = prof(v)
            # tread relief only on the crown (|v|<0.8)
            depth = 0.0
            if abs(v) < 0.82:
                pitch = 2 * math.pi / 36           # 36 block pairs around
                ph = (th % pitch) / pitch
                # herringbone-like M3: blocks angled across the crown, centre rib continuous
                sh = (abs(v) * 0.5)               # shift grows to the shoulder (chevron)
                ph2 = (ph + (sh if v > 0 else sh)) % 1.0
                groove = 1.0 if (0.62 < ph2 < 0.86) else 0.0
                rib = 1.0 if abs(v) < 0.10 else 0.0
                depth = 0.0030 * groove * (1 - rib)
            r -= depth
            row.append(bm.verts.new((r * math.cos(th), r * math.sin(th), ax)))
        verts.append(row)
    for iu in range(nu):
        a = verts[iu]; b = verts[(iu + 1) % nu]
        for iv in range(nv):
            bm.faces.new((a[iv], b[iv], b[iv + 1], a[iv + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(bm, name, mat("Rubber", (0.015, 0.015, 0.015), 0, 0.85), True, col)

def rim_mesh(name, col="Wheels"):
    r0 = RIM_R_SEAT - 0.0005
    hw = RIM_W / 2
    prof = [(r0 - 0.014, -hw * 0.55), (r0 - 0.014, hw * 0.55),            # well floor (inner)
            (r0 - 0.002, hw * 0.80), (r0 + 0.006, hw * 0.98), (r0 + 0.010, hw), (r0 + 0.012, hw * 0.92),  # lip
            (r0 + 0.0075, hw * 0.78), (r0 - 0.0035, hw * 0.52), (r0 - 0.0035, -hw * 0.52),
            (r0 + 0.0075, -hw * 0.78), (r0 + 0.012, -hw * 0.92), (r0 + 0.010, -hw), (r0 + 0.006, -hw * 0.98), (r0 - 0.002, -hw * 0.80),
            (r0 - 0.014, -hw * 0.55)]
    return lathe(name, prof, 120, mat("Chrome", (0.8, 0.8, 0.82), 1.0, 0.12), col, smooth=True)

def hub(name, front, col="Wheels"):
    """Drum-brake hub (local axis Z). front=True: small front hub with cover plate; False: rear hub + sprocket seat."""
    parts = []
    alu = mat("AluCast", (0.50, 0.50, 0.52), 0.85, 0.52)
    steel = mat("SteelZinc", (0.55, 0.56, 0.58), 1.0, 0.3)
    if front:
        drum = [(0.012, -0.040), (0.018, -0.040), (0.026, -0.036), (0.034, -0.034), (0.040, -0.030), (0.042, -0.022), (0.043, -0.016), (0.0455, -0.012),
                (0.0455, 0.012), (0.043, 0.016), (0.042, 0.022), (0.040, 0.030), (0.034, 0.034), (0.026, 0.036), (0.018, 0.040), (0.012, 0.040)]
        parts.append(lathe(name + "_drum", drum, 64, alu, col))
        # spoke flanges (discs with hole ring)
        for s in (-1, 1):
            fl = lathe(f"{name}_flange{s}", [(0.034, s * 0.0275), (0.0395, s * 0.0275), (0.0405, s * 0.0305), (0.0395, s * 0.0335), (0.034, s * 0.0335)], 72, alu, col)
            parts.append(fl)
        # brake cover plate (non-driven side) with torque arm boss
        parts.append(lathe(name + "_cover", [(0.0, 0.0455), (0.030, 0.0455), (0.036, 0.0485), (0.038, 0.0505), (0.0, 0.0505)][::-1], 48, alu, col))
    else:
        drum = [(0.012, -0.048), (0.020, -0.046), (0.030, -0.042), (0.040, -0.036), (0.044, -0.026), (0.046, -0.014), (0.047, 0.0), (0.046, 0.014),
                (0.044, 0.026), (0.040, 0.036), (0.030, 0.042), (0.020, 0.046), (0.012, 0.048)]
        parts.append(lathe(name + "_drum", drum, 64, alu, col))
        for s in (-1, 1):
            parts.append(lathe(f"{name}_flange{s}", [(0.036, s * 0.030), (0.0415, s * 0.030), (0.0425, s * 0.033), (0.0415, s * 0.036), (0.036, s * 0.036)], 72, alu, col))
    # axle + nuts
    parts.append(cyl(name + "_axle", 0.0055, 0.22 if front else 0.20, seg=16, mat_=steel, col=col))
    for s in (-1, 1):
        n = cyl(f"{name}_nut{s}", 0.0095, 0.012, (0, 0, s * (0.082 if front else 0.074)), seg=6, mat_=steel, col=col)
        parts.append(n)
        parts.append(cyl(f"{name}_washer{s}", 0.014, 0.003, (0, 0, s * (0.074 if front else 0.066)), seg=24, mat_=steel, col=col))
    return parts

def spokes(name, front, col="Wheels", rf=None, fz=None, n_per_side=18, cross_deg=60):
    """36 spokes, 3-cross, laced between hub flanges and rim holes. Local axis Z."""
    bm = bmesh.new()
    rf = rf or (0.0405 if front else 0.0415)
    fz = fz or (0.032 if front else 0.0335)
    rr = RIM_R_SEAT - 0.012
    rim_z = 0.010
    sp = []
    for side in (1, -1):
        for j in range(n_per_side):
            ha = math.radians(j * (360 / n_per_side) + (0 if side > 0 else 180 / n_per_side))
            direction = 1 if j % 2 == 0 else -1
            if side < 0: direction = -direction
            ra = ha + direction * math.radians(cross_deg)
            # rim hole alternates in z by side, hub flange is on 'side'
            p0 = Vector((rf * math.cos(ha), rf * math.sin(ha), side * fz))
            p1 = Vector((rr * math.cos(ra), rr * math.sin(ra), side * rim_z))
            # slight spoke curve at the flange (elbow): short stub parallel to axis
            elbow = p0 + Vector((0, 0, side * 0.004))
            sweep(bm, [elbow, p0, p1], 0.00105, 6, 1.0, True)
            # nipple
            d = (p1 - p0).normalized()
            sweep(bm, [p1 - d * 0.009, p1 + d * 0.001], 0.0021, 6, 1.0, True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(bm, name, mat("SpokeSteel", (0.75, 0.76, 0.78), 1.0, 0.25), True, col)

def valve(name, col="Wheels"):
    steel = mat("Chrome")
    a = math.radians(95)
    r0 = RIM_R_SEAT - 0.013
    p0 = Vector((r0 * math.cos(a), r0 * math.sin(a), 0.0))
    d = Vector((math.cos(a), math.sin(a), 0))
    return tube(name, [p0 - d * 0.012, p0 + d * 0.018], 0.0032, 10, 2, mat_=steel, col=col, spline=False)

def make_wheel(name, front, loc, hubfn=None, rf=None, fz=None):
    parts = [valve(name + "_valve"), tyre_mesh(name + "_tyre"), rim_mesh(name + "_rim"), spokes(name + "_spokes", front, rf=rf, fz=fz)] + (hubfn or hub)(name + "_hub", front)
    for p in parts:
        p.rotation_euler = (math.pi / 2, 0, 0)
        p.location = loc
    return parts
