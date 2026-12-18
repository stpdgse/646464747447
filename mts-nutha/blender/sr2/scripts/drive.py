"""Final drive (chain + sprockets), pedal cranks / kick-starter, exhaust."""
import math, bmesh, bpy
from mathutils import Vector
from lib import *
from calib import *
import engine as eng

PITCH = 0.0127
CH_Y = -0.044

def sprocket(name, teeth, y, centre, col="Drive", thick=0.003):
    r = PITCH * teeth / (2 * math.pi)
    poly = gear_poly(teeth, r, 0.0055)
    rin = 0.056 if teeth > 20 else 0.010
    bm = bmesh.new()
    outer = [bm.verts.new((x, 0, z)) for x, z in poly]
    inner = [bm.verts.new((rin * math.cos(math.atan2(z, x)), 0, rin * math.sin(math.atan2(z, x)))) for x, z in poly]
    n = len(poly)
    faces = [bm.faces.new((outer[i], outer[(i + 1) % n], inner[(i + 1) % n], inner[i])) for i in range(n)]
    res = bmesh.ops.extrude_face_region(bm, geom=faces)
    for v in [e for e in res["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.y += thick
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = finish(bm, name, mat("SprocketSteel", (0.12, 0.12, 0.13), 1.0, 0.4), True, col, loc=(centre.x, y - thick / 2, centre.z))
    return ob, r

def chain(col="Drive", teeth_r=36, teeth_f=11, front=None):
    rear = REAR
    fr = front or D(834, 650)
    out = []
    sr, r1 = sprocket("sprocket_rear", teeth_r, CH_Y, rear, col)
    sf, r2 = sprocket("sprocket_front", teeth_f, CH_Y, fr, col)
    out += [sr, sf]
    out.append(cyl('output_boss', 0.016, 0.045, Vector((fr.x + 0.012, CH_Y, fr.z)), (0, math.pi / 2, 0), 20, mat('AluCast'), col))
    out.append(cyl('rear_sprocket_spacer', 0.050, 0.014, Vector((REAR.x, -0.040, REAR.z)), (math.pi / 2, 0, 0), 24, mat('SteelZinc'), col))
    C1 = Vector((rear.x, rear.z)); C2 = Vector((fr.x, fr.z))
    d = C2 - C1; L = d.length; u = d / L; p = Vector((-u.y, u.x))
    al = math.asin((r1 - r2) / L)
    nt = p * math.cos(al) + u * math.sin(al); nb = -p * math.cos(al) + u * math.sin(al)
    P1t, P2t, P1b, P2b = C1 + r1 * nt, C2 + r2 * nt, C1 + r1 * nb, C2 + r2 * nb
    def arc(c, r, n0, n1, ccw):
        a0 = math.atan2(n0.y, n0.x); a1 = math.atan2(n1.y, n1.x)
        if ccw:
            while a1 <= a0: a1 += 2 * math.pi
        else:
            while a1 >= a0: a1 -= 2 * math.pi
        steps = max(int(abs(a1 - a0) * r / 0.0015), 4)
        return [c + r * Vector((math.cos(a0 + (a1 - a0) * i / steps), math.sin(a0 + (a1 - a0) * i / steps))) for i in range(steps + 1)]
    pts = [P1t, P2t] + arc(C2, r2, nt, nb, False)[1:] + [P2b, P1b] + arc(C1, r1, nb, nt, False)[1:]
    # arc of C1 goes from bottom around the back to top
    a = arc(C1, r1, nb, nt, False)
    pts = [P1t, P2t] + arc(C2, r2, nt, nb, False)[1:-1] + [P2b, P1b] + a[1:-1]
    # resample at equal arc length
    seg = [(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
    cum = [0.0]
    for a_, b_ in seg: cum.append(cum[-1] + (b_ - a_).length)
    total = cum[-1]
    N = int(round(total / PITCH)); N += N % 2
    step = total / N
    def at(s):
        s %= total
        import bisect
        i = bisect.bisect_right(cum, s) - 1; i = min(i, len(seg) - 1)
        a_, b_ = seg[i]; t = (s - cum[i]) / max((b_ - a_).length, 1e-9)
        return a_.lerp(b_, t), (b_ - a_).normalized()
    steel = mat("ChainSteel", (0.55, 0.55, 0.56), 1.0, 0.35); rolr = mat("ChainRoller", (0.30, 0.30, 0.31), 1.0, 0.45)
    bm = bmesh.new(); bmr = bmesh.new()
    def stadium(bmx, c, t, y0, y1, length, w, seg_=8):
        # plate in XZ plane at lateral y0..y1, centred c, direction t, long axis = length
        nrm = Vector((-t.y, t.x))
        ring = []
        for k in range(seg_ * 2):
            ang = math.pi * k / seg_
            ex = (w / 2) * math.cos(ang); ez = (w / 2) * math.sin(ang)
            off = (length / 2) * (1 if k < seg_ else -1)
            q = c + t * (off + ex) + nrm * ez
            ring.append(q)
        v0 = [bmx.verts.new((q.x, y0, q.y)) for q in ring]
        v1 = [bmx.verts.new((q.x, y1, q.y)) for q in ring]
        n = len(ring)
        bmx.faces.new(v0[::-1]); bmx.faces.new(v1)
        for k in range(n): bmx.faces.new((v0[k], v0[(k + 1) % n], v1[(k + 1) % n], v1[k]))
    for i in range(N):
        pa, ta = at(i * step); pb, tb = at((i + 1) * step)
        ctr = (pa + pb) / 2; tt = (pb - pa).normalized()
        inner = (i % 2 == 0)
        pw = 0.0072 if inner else 0.0082                       # plate half-gap
        stadium(bm, ctr, tt, CH_Y - (0.0030 if inner else 0.0036) - 0.0011, CH_Y - (0.0030 if inner else 0.0036), step + 0.0052, 0.0092, 8)
        stadium(bm, ctr, tt, CH_Y + (0.0030 if inner else 0.0036), CH_Y + (0.0030 if inner else 0.0036) + 0.0011, step + 0.0052, 0.0092, 8)
        for q in (pa, pb):
            # roller (only on one of the two ends to avoid duplicates)
            pass
        # roller at pa
        bmesh.ops.create_cone(bmr, cap_ends=True, segments=10, radius1=0.0039, radius2=0.0039, depth=0.0048,
                              matrix=__import__('mathutils').Matrix.Translation((pa.x, CH_Y, pa.y)) @ __import__('mathutils').Matrix.Rotation(math.pi / 2, 4, 'X'))
    o1 = finish(bm, "chain_plates", steel, True, col)
    o2 = finish(bmr, "chain_rollers", rolr, True, col)
    out += [o1, o2]
    return out, N

def cranks(col="Drive", angle_deg=52):
    steel = mat("SteelZinc", (0.55, 0.56, 0.58), 1.0, 0.3); rubber = mat("PedalRubber", (0.03, 0.03, 0.03), 0, 0.7)
    chrome = mat("Chrome", (0.8, 0.8, 0.82), 1.0, 0.12)
    P = D(843, 612)
    out = [cyl("crank_axle", 0.0095, 0.31, P, (math.pi / 2, 0, 0), 20, steel, col)]
    for s, ang in ((-1, angle_deg), (1, angle_deg + 180)):
        y = 0.140 * s
        a = math.radians(ang); d = Vector((math.cos(a), 0, math.sin(a)))
        e = P + d * 0.125 + Vector((0, y, 0)); b = P + Vector((0, y, 0))
        # tapered flat arm
        poly = []
        perp = Vector((-d.z, 0, d.x))
        w0, w1 = 0.020, 0.012
        corners = [b + perp * w0, e + perp * w1, e - perp * w1, b - perp * w0]
        arm = extrude(f"crank_arm_{s}", [(q.x, q.z) for q in corners], y - 0.004, y + 0.004, 0.0025, 2, steel, col)
        out.append(arm)
        out.append(cyl(f"crank_boss_{s}", 0.017, 0.012, b, (math.pi / 2, 0, 0), 24, steel, col))
        out.append(cyl(f"crank_nut_{s}", 0.0085, 0.008, b + Vector((0, 0.009 * s, 0)), (math.pi / 2, 0, 0), 6, chrome, col))
        # pedal: axle + rubber block with steel plates
        pa = e + Vector((0, 0.020 * s - (0.0 if s > 0 else 0.0), 0))
        out.append(cyl(f"pedal_axle_{s}", 0.0055, 0.034, pa, (math.pi / 2, 0, 0), 12, steel, col))
        blk = box(f"pedal_block_{s}", (0.050, 0.032, 0.090), pa + Vector((0, 0.020 * s, 0)), (0, 0, 0), 0.004, 2, rubber, col)
        out.append(blk)
        for k in (-1, 1):
            out.append(box(f"pedal_plate_{s}_{k}", (0.054, 0.0035, 0.094), pa + Vector((0, 0.020 * s + k * 0.0165, 0)), (0, 0, 0), 0.0008, 1, steel, col))
    return out

def exhaust_stock(col="Exhaust"):
    """Stock-like silencer run (right side). ZT sport variant built in exhaust_zt()."""
    steel = mat("ExhaustSteel", (0.42, 0.42, 0.44), 1.0, 0.35)
    chrome = mat("Chrome")
    path = [D(1070, 548, -0.03), D(1105, 575, -0.06), D(1108, 640, -0.08), D(1075, 694, -0.085), D(1000, 712, -0.088), D(800, 716, -0.088), D(620, 714, -0.088)]
    out = [tube("exhaust_header", path, 0.0165, 20, 10, mat_=chrome, col=col)]
    muff = lathe("exhaust_muffler", [(0, 0), (0.026, 0), (0.030, 0.012), (0.031, 0.040), (0.031, 0.240), (0.030, 0.270), (0.020, 0.300), (0.010, 0.318), (0, 0.320)], 48, chrome, col,
                 loc=D(620, 714, -0.088), rot=(0, -math.pi / 2, 0))
    out.append(muff)
    return out


def exhaust_zt(col="Exhaust"):
    """ZT-Tuning sport exhaust (SR1/SR2/SR4-1 type): bent chrome header with flange nut + long tapered body, belly can, rear cone and stinger."""
    chrome = mat("Chrome")
    path = [D(1068, 548, 0.028), D(1102, 574, 0.058), D(1110, 640, 0.080), D(1078, 692, 0.088), D(1010, 712, 0.088), D(930, 714, 0.088)]
    out = [tube("zt_header", path, 0.0155, 24, 12, mat_=chrome, col=col)]
    out.append(lathe("zt_flange_nut", [(0.0165, 0), (0.0235, 0), (0.0235, 0.013), (0.0165, 0.013)], 8, mat("SteelZinc"), col, loc=D(1068, 548, 0.028) + Vector((0.0, 0.0, 0.0)), rot=(0, math.radians(20 + 90 - 90), 0)))
    x0 = D(930, 714, 0.088)
    # body along -X: local z = distance from header joint
    prof = [(0, 0), (0.0155, 0), (0.0165, 0.004), (0.0185, 0.12), (0.027, 0.38), (0.0295, 0.4), (0.0302, 0.42),     # tapered front cone
            (0.0305, 0.425), (0.0305, 0.56), (0.0295, 0.590), (0.0235, 0.640), (0.0165, 0.675), (0.0125, 0.690), (0.0125, 0.700), (0.0105, 0.703), (0, 0.703)]
    body = lathe("zt_body", prof, 56, chrome, col, loc=x0, rot=(0, -math.pi / 2, 0))
    out.append(body)
    out.append(lathe("zt_joint_ring", [(0.0300, 0.405), (0.0315, 0.405), (0.0315, 0.428), (0.0300, 0.428)], 56, chrome, col, loc=x0, rot=(0, -math.pi / 2, 0)))
    out.append(lathe("zt_tip_ring", [(0.0105, 0.684), (0.0135, 0.684), (0.0135, 0.700), (0.0105, 0.700)], 40, chrome, col, loc=x0, rot=(0, -math.pi / 2, 0)))
    # mounting clamp around the belly can + bracket to the frame
    out.append(lathe("zt_clamp", [(0.0307, 0.46), (0.0325, 0.46), (0.0325, 0.485), (0.0307, 0.485)], 40, mat("SteelZinc"), col, loc=x0, rot=(0, -math.pi / 2, 0)))
    return out


def rear_hub_details(col="Drive"):
    steel = mat("SteelZinc"); alu = mat("AluCast"); chrome = mat("Chrome"); red = mat("BrakeArmRed", (0.55, 0.06, 0.04), 0, 0.4)
    out = []
    # sprocket carrier ring (right) with bolts
    out.append(lathe("sprocket_carrier", [(0.046, -CH_Y - 0.0), (0.070, -CH_Y - 0.0), (0.070, -CH_Y + 0.004), (0.046, -CH_Y + 0.004)], 72, steel, col, loc=REAR, rot=(math.pi / 2, 0, 0)))
    for i in range(6):
        a = math.radians(i * 60 + 10)
        out.append(cyl(f"sprocket_bolt_{i}", 0.0032, 0.010, (REAR.x + 0.059 * math.cos(a), CH_Y - 0.006, REAR.z + 0.059 * math.sin(a)), (math.pi / 2, 0, 0), 6, chrome, col))
    # brake backing plate (left) with cam arm
    out.append(lathe("rear_brake_plate", [(0.0, 0.0), (0.050, 0.0), (0.052, 0.004), (0.050, 0.008), (0.0, 0.008)], 48, alu, col, loc=REAR + Vector((0, 0.058, 0)), rot=(-math.pi / 2, 0, 0)))
    out.append(tube("rear_brake_arm", [REAR + Vector((0.0, 0.070, 0.0)), REAR + Vector((-0.020, 0.072, -0.040)), REAR + Vector((-0.016, 0.072, -0.078))], 0.0055, 10, 8, mat_=red, col=col))
    # torque-arm plate (right): flat grey plate from axle to frame bolt
    a0 = REAR; a1 = D(520, 575)
    d = (a1 - a0); d.y = 0; d = d.normalized(); perp = Vector((-d.z, 0, d.x))
    pts = [a0 + perp * 0.018, a1 + perp * 0.011, a1 - perp * 0.011, a0 - perp * 0.018]
    out.append(extrude("torque_arm_plate", chaikin([(p.x, p.z) for p in pts], 2), -0.066, -0.062, 0.0012, 1, steel, col))
    out.append(cyl("torque_arm_bolt", 0.0075, 0.012, a1 + Vector((0, -0.066, 0)), (math.pi / 2, 0, 0), 6, chrome, col))
    # swing-arm pivot bolts
    for s in (-1, 1):
        out.append(cyl(f"swing_pivot_{s}", 0.011, 0.012, D(792, 604) + Vector((0, 0.072 * s, 0)), (math.pi / 2, 0, 0), 6, chrome, col))
    return out
