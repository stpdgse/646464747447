import _path, math, bmesh, bpy
from mathutils import Vector
from lib import *
from calib_s51 import *
from s51_body import FRAMEBLACK, CHROME, RUBBER
import s51_engine as eng, s51_front

PITCH = 0.0127; CH_Y = 0.088

def sprocket(name, teeth, y, centre, col, rin, thick=0.003):
    r = PITCH * teeth / (2 * math.pi); poly = gear_poly(teeth, r, 0.0055)
    bm = bmesh.new()
    outer = [bm.verts.new((x, 0, z)) for x, z in poly]
    inner = [bm.verts.new((rin * math.cos(math.atan2(z, x)), 0, rin * math.sin(math.atan2(z, x)))) for x, z in poly]
    n = len(poly)
    faces = [bm.faces.new((outer[i], outer[(i + 1) % n], inner[(i + 1) % n], inner[i])) for i in range(n)]
    res = bmesh.ops.extrude_face_region(bm, geom=faces)
    for v in [e for e in res["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.y += thick
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(bm, name, mat("SprocketSteel", (0.12, 0.12, 0.13), 1.0, 0.4), True, col, loc=(centre.x, y - thick / 2, centre.z)), r

def chain(col, front):
    out = []; rear = REAR
    sr, r1 = sprocket("sprocket_rear", 36, CH_Y, rear, col, 0.056); sf, r2 = sprocket("sprocket_front", 15, CH_Y, front, col, 0.012)
    out += [sr, sf]
    C1 = Vector((rear.x, rear.z)); C2 = Vector((front.x, front.z)); d = C2 - C1; L = d.length; u = d / L; p = Vector((-u.y, u.x))
    al = math.asin((r1 - r2) / L)
    nt = p * math.cos(al) + u * math.sin(al); nb = -p * math.cos(al) + u * math.sin(al)
    P1t, P2t, P1b, P2b = C1 + r1 * nt, C2 + r2 * nt, C1 + r1 * nb, C2 + r2 * nb
    def arc(c, r, n0, n1):
        a0 = math.atan2(n0.y, n0.x); a1 = math.atan2(n1.y, n1.x)
        while a1 >= a0: a1 -= 2 * math.pi
        steps = max(int(abs(a1 - a0) * r / 0.0015), 4)
        return [c + r * Vector((math.cos(a0 + (a1 - a0) * i / steps), math.sin(a0 + (a1 - a0) * i / steps))) for i in range(steps + 1)]
    pts = [P1t, P2t] + arc(C2, r2, nt, nb)[1:-1] + [P2b, P1b] + arc(C1, r1, nb, nt)[1:-1]
    seg = [(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
    cum = [0.0]
    for a_, b_ in seg: cum.append(cum[-1] + (b_ - a_).length)
    total = cum[-1]; N = int(round(total / PITCH)); N += N % 2; step = total / N
    import bisect
    def at(s):
        s %= total; i = min(bisect.bisect_right(cum, s) - 1, len(seg) - 1); a_, b_ = seg[i]; t = (s - cum[i]) / max((b_ - a_).length, 1e-9); return a_.lerp(b_, t)
    bm = bmesh.new(); bmr = bmesh.new()
    def stadium(bmx, c, t, y0, y1, length, w, k=8):
        nrm = Vector((-t.y, t.x)); ring = []
        for j in range(k * 2):
            ang = math.pi * j / k; off = (length / 2) * (1 if j < k else -1)
            ring.append(c + t * (off + (w / 2) * math.cos(ang)) + nrm * ((w / 2) * math.sin(ang)))
        v0 = [bmx.verts.new((q.x, y0, q.y)) for q in ring]; v1 = [bmx.verts.new((q.x, y1, q.y)) for q in ring]; n_ = len(ring)
        bmx.faces.new(v0[::-1]); bmx.faces.new(v1)
        for j in range(n_): bmx.faces.new((v0[j], v0[(j + 1) % n_], v1[(j + 1) % n_], v1[j]))
    from mathutils import Matrix
    for i in range(N):
        pa = at(i * step); pb = at((i + 1) * step); ctr = (pa + pb) / 2; tt = (pb - pa).normalized(); inner = (i % 2 == 0)
        g = 0.0030 if inner else 0.0036
        stadium(bm, ctr, tt, CH_Y - g - 0.0011, CH_Y - g, step + 0.0052, 0.0092); stadium(bm, ctr, tt, CH_Y + g, CH_Y + g + 0.0011, step + 0.0052, 0.0092)
        bmesh.ops.create_cone(bmr, cap_ends=True, segments=10, radius1=0.0039, radius2=0.0039, depth=0.0048, matrix=Matrix.Translation((pa.x, CH_Y, pa.y)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    out += [finish(bm, "chain_plates", mat("ChainSteel", (0.55, 0.55, 0.56), 1.0, 0.35), True, col), finish(bmr, "chain_rollers", mat("ChainRoller", (0.30, 0.30, 0.31), 1.0, 0.45), True, col)]
    return out

def build(col="Drive"):
    ch = CHROME(); fb = FRAMEBLACK(); rub = RUBBER(); out = []
    steel = mat("SteelZinc", (0.55, 0.56, 0.58), 1.0, 0.3); alu = mat("AluCast", (0.50, 0.50, 0.52), 0.85, 0.52); eb = eng.EBLACK()
    front = D(930, 982)
    out += chain(col, front)
    out.append(cyl("output_boss", 0.016, 0.030, Vector((front.x + 0.012, CH_Y, front.z)), (0, math.pi / 2, 0), 20, eb, col))
    out.append(cyl("rear_sprocket_spacer", 0.050, 0.040, Vector((REAR.x, 0.064, REAR.z)), (math.pi / 2, 0, 0), 24, steel, col))
    # chain guard over the upper run (black pressed cover on the left)
    cgp = [(D(930, 972).x, D(930, 972).z + 0.026), (D(700, 946).x, D(700, 946).z + 0.034), (D(440, 933).x, D(440, 933).z + 0.088), (D(440, 933).x, D(440, 933).z + 0.060), (D(700, 946).x, D(700, 946).z + 0.016), (D(930, 972).x, D(930, 972).z + 0.002)]
    out.append(extrude("chain_guard", chaikin(cgp, 2), CH_Y + 0.010, CH_Y + 0.022, 0.004, 2, fb, col))
    # exhaust: header from the cylinder, long round silencer with a conical front section (right side)
    hs = D(1080, 884) + Vector((0.086, -0.030, 0.034))
    path = [hs, hs + Vector((0.020, -0.020, -0.030)), D(1158, 930, -0.085), D(1150, 985, -0.098), D(1118, 1022, -0.102), D(1060, 1032, -0.102), D(980, 1034, -0.102)]
    out.append(tube("exhaust_header", path, 0.0190, 24, 12, mat_=ch, col=col))
    out.append(lathe("exhaust_flange", [(0.0190, 0), (0.027, 0), (0.027, 0.012), (0.0190, 0.012)], 8, steel, col, loc=hs, rot=(0, math.radians(35), 0)))
    x0 = D(980, 1034, -0.102)
    prof = [(0, 0), (0.0190, 0), (0.0200, 0.10), (0.0215, 0.20), (0.0300, 0.30), (0.0370, 0.36), (0.0375, 0.40), (0.0375, 0.84), (0.0360, 0.87), (0.0300, 0.885), (0, 0.885)]
    out.append(lathe("exhaust_muffler", prof, 64, ch, col, loc=x0, rot=(0, -math.pi / 2, 0)))
    out.append(lathe("exhaust_band", [(0.0373, 0.46), (0.0395, 0.46), (0.0395, 0.475), (0.0373, 0.475)], 40, steel, col, loc=x0, rot=(0, -math.pi / 2, 0)))
    out.append(lathe("exhaust_clamp", [(0.0372, 0.60), (0.0395, 0.60), (0.0395, 0.625), (0.0372, 0.625)], 40, steel, col, loc=x0, rot=(0, -math.pi / 2, 0)))
    # kick-starter (right) and gear shift lever (left)
    ks = D(1010, 1004)
    out.append(tube("kick_shaft", [Vector((ks.x, -0.060, ks.z)), Vector((ks.x, -0.130, ks.z))], 0.0080, 12, 2, mat_=ch, col=col, spline=False))
    out.append(tube("kick_lever", [Vector((ks.x, -0.130, ks.z)), Vector((ks.x - 0.040, -0.136, ks.z - 0.012)), Vector((ks.x - 0.085, -0.138, ks.z + 0.010)), Vector((ks.x - 0.100, -0.140, ks.z + 0.016))], 0.0090, 12, 8, mat_=ch, col=col))
    out.append(tube("kick_pad", [Vector((ks.x - 0.100, -0.136, ks.z + 0.016)), Vector((ks.x - 0.100, -0.185, ks.z + 0.016))], 0.0170, 16, 2, mat_=rub, col=col, spline=False))
    gs = D(1040, 1010)
    out.append(tube("gear_shaft", [Vector((gs.x, 0.060, gs.z)), Vector((gs.x, 0.140, gs.z))], 0.0080, 12, 2, mat_=ch, col=col, spline=False))
    out.append(tube("gear_lever", [Vector((gs.x, 0.140, gs.z)), Vector((gs.x + 0.060, 0.146, gs.z - 0.010)), Vector((gs.x + 0.120, 0.150, gs.z + 0.006))], 0.0085, 12, 8, mat_=ch, col=col))
    out.append(tube("gear_pad", [Vector((gs.x + 0.120, 0.146, gs.z + 0.006)), Vector((gs.x + 0.120, 0.190, gs.z + 0.006))], 0.0160, 16, 2, mat_=rub, col=col, spline=False))
    # footrests (rider) and centre stand (folded)
    for s in (-1, 1):
        out.append(tube(f"footrest_{s}", [D(880, 975, 0.066 * s), D(880, 977, 0.130 * s), D(880, 978, 0.205 * s)], 0.0095, 10, 8, mat_=ch, col=col))
        out.append(tube(f"footrest_rubber_{s}", [D(880, 978, 0.150 * s), D(880, 979, 0.215 * s)], 0.0165, 16, 2, mat_=rub, col=col, spline=False))
        out.append(tube(f"stand_leg_{s}", [D(850, 1088, 0.165 * s), D(836, 1118, 0.168 * s), D(790, 1150, 0.168 * s)], 0.0100, 10, 8, mat_=ch, col=col))
    out.append(tube("stand_cross", [D(850, 1088, -0.165), D(850, 1088, 0.165)], 0.0105, 10, 2, mat_=ch, col=col, spline=False))
    return out
