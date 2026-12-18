"""Clip detector: finds mesh objects that interpenetrate (evaluated meshes, world space).
usage inside a build script:  import clipcheck; rep = clipcheck.run(tol=0.004, allow=ALLOW)  -> prints a table, returns list of dicts.
Severity: max_depth_mm = deepest vertex of one object inside the other (closed meshes), tri_pairs = number of crossing triangle pairs.
A pair is reported when max depth > tol  OR  (no vertex inside but >= min_pairs crossing triangle pairs, i.e. thin shells passing through each other)."""
import bpy, fnmatch, itertools, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

DEFAULT_ALLOW = [
    # (pattern A, pattern B)  - intended contacts / joints
    ("*screw*", "*"), ("*bolt*", "*"), ("*rivet*", "*"), ("*nut*", "*"), ("*washer*", "*"), ("*boss*", "*"),
    ("*bead*", "*"), ("*badge*", "*"), ("*nameplate*", "*"), ("*_slot_*", "*"), ("*_rib*", "*"), ("*seam*", "*"),
    ("*_spokes", "*_rim"), ("*_spokes", "*_hub*"), ("*_tyre", "*_rim"), ("*_valve", "*_rim"), ("*_valve", "*_tyre"),
    ("*_flange*", "*_drum"), ("*_cover*", "*_drum"), ("*_axle*", "*"), ("*_drum", "*_axle"),
]

def _world_bvh(ob, deps):
    e = ob.evaluated_get(deps); me = e.to_mesh()
    mw = ob.matrix_world
    verts = [mw @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]
    e.to_mesh_clear()
    if len(polys) < 2: return None
    return BVHTree.FromPolygons(verts, polys, epsilon=1e-6), verts

def _aabb(verts):
    xs = [v.x for v in verts]; ys = [v.y for v in verts]; zs = [v.z for v in verts]
    return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))

def _inside(bvh, p):
    """parity ray test along +Y, +Z and a diagonal (majority vote) - needs closed meshes"""
    votes = 0
    for d in (Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((0.577, 0.577, 0.577))):
        o = p.copy(); n = 0
        for _ in range(24):
            loc, nor, idx, dist = bvh.ray_cast(o, d)
            if loc is None: break
            n += 1; o = loc + d * 1e-5
        votes += n % 2
    return votes >= 2

def _allowed(a, b, allow):
    for pa, pb in allow:
        if (fnmatch.fnmatch(a, pa) and fnmatch.fnmatch(b, pb)) or (fnmatch.fnmatch(a, pb) and fnmatch.fnmatch(b, pa)): return True
    return False

def run(tol=0.004, min_pairs=24, allow=None, objects=None, max_report=60, verbose=True, skip=("floor",)):
    allow = (allow or []) + DEFAULT_ALLOW
    deps = bpy.context.evaluated_depsgraph_get()
    obs = [o for o in (objects or bpy.context.scene.objects) if o.type == 'MESH' and o.name not in skip and not o.hide_render]
    data = {}
    for o in obs:
        r = _world_bvh(o, deps)
        if r: data[o.name] = (o, r[0], r[1], _aabb(r[1]))
    names = list(data)
    res = []
    for i in range(len(names)):
        na = names[i]; oa, ba, va, (amin, amax) = data[na]
        for j in range(i + 1, len(names)):
            nb = names[j]
            ob_, bb, vb, (bmin, bmax) = data[nb]
            if any(amax[k] < bmin[k] - 1e-4 or bmax[k] < amin[k] - 1e-4 for k in range(3)): continue
            if _allowed(na, nb, allow): continue
            if ob_.parent == oa or oa.parent == ob_: continue
            pairs = ba.overlap(bb)
            if not pairs: continue
            # deepest penetration: vertices of one inside the other
            depth = 0.0; where = None
            for (src, sv, dst_bvh) in ((na, va, bb), (nb, vb, ba)):
                dmin = data[nb if src == na else na][3]
                step = max(1, len(sv) // 400)
                for v in sv[::step]:
                    if all(dmin[0][k] - 0.002 <= v[k] <= dmin[1][k] + 0.002 for k in range(3)):
                        if _inside(dst_bvh, v):
                            loc, nor, idx, dist = dst_bvh.find_nearest(v)
                            if dist is not None and dist > depth: depth = dist; where = tuple(round(c, 3) for c in v)
            if depth > tol or (depth == 0.0 and len(pairs) >= min_pairs):
                res.append({"a": na, "b": nb, "depth_mm": round(depth * 1000, 1), "tri_pairs": len(pairs), "at": where})
    res.sort(key=lambda r: (-r["depth_mm"], -r["tri_pairs"]))
    if verbose:
        print(f"CLIPCHECK: {len(names)} meshes, {len(res)} clipping pairs (tol {tol*1000:.0f} mm)")
        for r in res[:max_report]: print(f"  {r['depth_mm']:6.1f} mm  {r['tri_pairs']:5d} tri  {r['a']}  x  {r['b']}  @ {r['at']}")
    return res

def save(res, path):
    json.dump(res, open(path, "w"), indent=1)
