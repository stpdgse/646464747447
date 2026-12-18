"""Car tyres (lying/standing), stacks and wall pieces for the sand-track barriers."""
import _path, math, random, bmesh, bpy
from mathutils import Vector, Matrix
from lib import *
import tk_mats

def tyre_mesh(name, od=0.62, width=0.19, rim_d=0.38, nu=56, tread=True, mat_=None, col="Tyres", lod=0):
    """Tyre with its axis along local Z. Hole = rim opening. Tread = chevron blocks cut as real geometry (lod 0)."""
    R = od / 2; ri = rim_d / 2; w = width / 2
    # profile (radius, half-width): bead -> flat-ish sidewall -> hard shoulder -> flat crown (mirrored below)
    key = [(ri + 0.002, w * 0.42), (ri + 0.010, w * 0.50), (ri + 0.020, w * 0.54), (ri + 0.034, w * 0.70), (ri + (R - ri) * 0.26, w * 0.86), (ri + (R - ri) * 0.30, w * 0.90), (ri + (R - ri) * 0.34, w * 0.88),
           (ri + (R - ri) * 0.62, w * 0.96), (ri + (R - ri) * 0.70, w * 0.985), (ri + (R - ri) * 0.74, w * 0.96), (R - 0.040, w * 0.97), (R - 0.016, w * 0.93), (R - 0.006, w * 0.84), (R, w * 0.74), (R, w * 0.60), (R, w * 0.46), (R, w * 0.32), (R, w * 0.20), (R, w * 0.08), (R, 0.0)]
    pts = [(r, z) for r, z in key] + [(r, -z) for r, z in reversed(key[:-1])]
    prof = []
    for k in range(len(pts) - 1):
        a = Vector((pts[k][0], 0.0, pts[k][1])); b = Vector((pts[k + 1][0], 0.0, pts[k + 1][1]))
        segs = 3 if lod == 0 else 1
        for t in range(segs): prof.append(a.lerp(b, t / segs))
    prof.append(Vector((pts[-1][0], 0.0, pts[-1][1])))
    bm = bmesh.new(); rows = []
    pitch = 2 * math.pi / 42
    for iu in range(nu):
        th = 2 * math.pi * iu / nu; row = []
        for p in prof:
            r, z = p.x, p.z; depth = 0.0
            if tread and r > R - 0.002 and abs(z) < w * 0.76:
                ph = ((th + (abs(z) / w) * 0.9 * pitch) % pitch) / pitch
                depth = 0.010 if 0.52 < ph < 0.80 and abs(z) > w * 0.09 else 0.0
            rr = r - depth
            row.append(bm.verts.new((rr * math.cos(th), rr * math.sin(th), z)))
        rows.append(row)
    nv = len(prof)
    for iu in range(nu):
        a = rows[iu]; b = rows[(iu + 1) % nu]
        for j in range(nv - 1): bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(bm, name, mat_ or tk_mats.rubber(), True, col)

SIZES = [(0.54, 0.145, 0.33), (0.58, 0.165, 0.35), (0.62, 0.175, 0.38), (0.63, 0.195, 0.38), (0.66, 0.205, 0.41), (0.70, 0.225, 0.43), (0.74, 0.245, 0.45)]
def pick_size(rng): return rng.choice(SIZES)

def stack(name, n=3, rng=None, painted=False, jitter=0.035, lod=1, col="Tyres", base=(0, 0, 0)):
    """vertical stack of n flat tyres, each touching the one below (slightly squashed), random yaw/offset"""
    rng = rng or random.Random(1)
    z = 0.0; objs = []
    mats = [tk_mats.rubber("TyreDirtyA", 0.45), tk_mats.rubber("TyreDirtyB", 0.25), tk_mats.rubber("TyreWhiteA", 0.4, white=0.75), tk_mats.rubber("TyreWhiteB", 0.5, white=0.55)]
    for i in range(n):
        od, w, rim = pick_size(rng)
        m = mats[rng.choice((2, 3)) if rng.random() < (0.9 if painted else 0.12) else rng.choice((0, 1))]
        t = tyre_mesh(f"{name}_t{i}", od, w, rim, nu=(96 if lod == 0 else 36), tread=(lod == 0), mat_=m, col=col, lod=lod)
        t.location = Vector(base) + Vector((rng.uniform(-jitter, jitter), rng.uniform(-jitter, jitter), z + w / 2 * 0.97))
        t.rotation_euler = (0, 0, rng.uniform(0, 6.28))
        z += w * 0.93; objs.append(t)
    return objs

def wall_segment(name, length=2.4, height=3, rng=None, white_frac=0.45, lod=1):
    """straight wall piece: stacks of `height` tyres side by side along +X"""
    rng = rng or random.Random(3); x = 0.0; out = []
    k = 0
    while x < length:
        od = rng.choice(SIZES)[0]
        n = height + rng.choice((0, 0, -1))
        out += stack(f"{name}_s{k}", max(n, 2), rng, painted=(rng.random() < white_frac), lod=lod, base=(x + od / 2, 0, 0))
        x += od * 0.96; k += 1
    return out
