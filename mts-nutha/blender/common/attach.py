"""Helpers to place parts ON surfaces and connect them (no floating/poking parts)."""
import bpy, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from lib import *

def _bvh(ob):
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    e = ob.evaluated_get(deps); me = e.to_mesh(); mw = ob.matrix_world
    verts = [mw @ v.co for v in me.vertices]; polys = [tuple(p.vertices) for p in me.polygons]
    e.to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys, epsilon=1e-6)

def hit(ob, origin, direction):
    """ray from origin along direction onto ob -> (location, normal) or (None, None)"""
    t = _bvh(ob); d = Vector(direction).normalized()
    loc, nor, idx, dist = t.ray_cast(Vector(origin), d)
    return loc, nor

def nearest(ob, p):
    t = _bvh(ob); loc, nor, idx, dist = t.find_nearest(Vector(p)); return loc, nor, dist

def orient_z(obj, normal):
    obj.rotation_mode = 'QUATERNION'; obj.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(normal).normalized())

def link_tube(name, p0, target_ob, r, mat_, col, sink=0.002, via=None):
    """tube from p0 to the nearest point on target_ob (ends slightly inside it)"""
    loc, nor, dist = nearest(target_ob, p0)
    end = loc - nor * sink
    pts = [Vector(p0)] + ([Vector(v) for v in via] if via else []) + [end]
    return tube(name, pts, r, 10, 6, mat_=mat_, col=col)

def bar_path(pts, n=10):
    path = catmull(pts, n); cum = [0.0]
    for i in range(1, len(path)): cum.append(cum[-1] + (path[i] - path[i - 1]).length)
    return path, cum

def bar_at(path_cum, u):
    path, cum = path_cum; s = u * cum[-1]
    for i in range(1, len(path)):
        if cum[i] >= s:
            t = (s - cum[i - 1]) / max(cum[i] - cum[i - 1], 1e-9)
            p = path[i - 1].lerp(path[i], t); tan = (path[i] - path[i - 1]).normalized(); return p, tan
    return path[-1], (path[-1] - path[-2]).normalized()

def bar_segment(path_cum, u0, u1, k=12):
    pts = []
    for i in range(k + 1): pts.append(bar_at(path_cum, u0 + (u1 - u0) * i / k)[0])
    return pts

def components(touch=0.003, skip=("floor",), root=None, verbose=True):
    """touch graph: objects within `touch` metres (or overlapping) are connected. Returns list of components not connected to the root."""
    deps = bpy.context.evaluated_depsgraph_get()
    obs = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.name not in skip and not o.hide_render]
    data = {}
    for o in obs:
        e = o.evaluated_get(deps); me = e.to_mesh(); mw = o.matrix_world
        verts = [mw @ v.co for v in me.vertices]; polys = [tuple(p.vertices) for p in me.polygons]; e.to_mesh_clear()
        if len(polys) < 2: continue
        xs = [v.x for v in verts]; ys = [v.y for v in verts]; zs = [v.z for v in verts]
        data[o.name] = (BVHTree.FromPolygons(verts, polys, epsilon=1e-6), verts, (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs)))
    names = list(data); parent = {n: n for n in names}
    def find(a):
        while parent[a] != a: parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for i, a in enumerate(names):
        ba, va, amin, amax = data[a]
        for b in names[i + 1:]:
            bb, vb, bmin, bmax = data[b]
            if any(amax[k] < bmin[k] - touch or bmax[k] < amin[k] - touch for k in range(3)): continue
            if find(a) == find(b): continue
            ok = bool(ba.overlap(bb))
            if not ok:
                for (sv, tb) in ((va, bb), (vb, ba)):
                    step = max(1, len(sv) // 250)
                    for v in sv[::step]:
                        loc, nor, idx, dist = tb.find_nearest(v)
                        if dist is not None and dist <= touch: ok = True; break
                    if ok: break
            if ok: parent[find(a)] = find(b)
    comps = {}
    for n in names: comps.setdefault(find(n), []).append(n)
    rootc = find(root) if root and root in parent else max(comps, key=lambda k: len(comps[k]))
    loose = [sorted(v) for k, v in comps.items() if k != rootc]
    if verbose:
        print(f"FLOATCHECK: {len(names)} meshes, {len(comps)} touch-groups, {sum(len(l) for l in loose)} objects not attached to the main body")
        for l in sorted(loose, key=len, reverse=True): print("  loose:", ", ".join(l))
    return loose


def must_touch(specs, touch=0.004, verbose=True):
    """specs: [(patternA, patternB)] - every object matching A must touch (<= touch) at least one object matching B."""
    import fnmatch
    deps = bpy.context.evaluated_depsgraph_get()
    obs = {o.name: o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.hide_render}
    cache = {}
    def get(n):
        if n not in cache:
            o = obs[n]; e = o.evaluated_get(deps); me = e.to_mesh(); mw = o.matrix_world
            v = [mw @ x.co for x in me.vertices]; p = [tuple(q.vertices) for q in me.polygons]; e.to_mesh_clear()
            cache[n] = (BVHTree.FromPolygons(v, p, epsilon=1e-6), v)
        return cache[n]
    bad = []
    for pa, pb in specs:
        for na in [n for n in obs if fnmatch.fnmatch(n, pa)]:
            ba, va = get(na); ok = False
            for nb in [n for n in obs if fnmatch.fnmatch(n, pb) and n != na]:
                bb, vb = get(nb)
                if ba.overlap(bb): ok = True; break
                step = max(1, len(va) // 200)
                for v in va[::step]:
                    loc, nor, idx, dist = bb.find_nearest(v)
                    if dist is not None and dist <= touch: ok = True; break
                if ok: break
            if not ok: bad.append((na, pb))
    if verbose:
        print(f"MUSTTOUCH: {len(bad)} parts not attached where required")
        for na, pb in bad: print(f"  {na} does not touch {pb}")
    return bad
