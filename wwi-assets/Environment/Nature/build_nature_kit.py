"""Western-Front nature kit: trees (living, shattered, dead), logs, hedge, fence, boulders and a cratered ground tile.
Each piece exports as its own FBX (like the trench kit). Run: python -I build_nature_kit.py [--preview]
Dimensions are design values from typical northern-French/Flemish vegetation (see SPEC.md); 1 unit = 1 m, pieces stand on z=0."""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import wwi_lib as L  # noqa: E402
OUT = os.path.join(HERE, 'export'); TEXD = os.path.join(OUT, 'textures'); RAD = math.radians


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


def mats():
    def m(key, rgb, **kw):
        rough = kw.pop('rough', 0.95)
        return L.make_material('M_' + key, L.make_texture('t_' + key, rgb, TEXD, **kw), roughness=rough)
    return {'bark': m('bark', (78, 64, 50), pattern='wood', grime=0.9, mud=0.2, seed=201),
            'deadbark': m('deadbark', (96, 88, 78), pattern='wood', grime=0.9, mud=0.1, seed=202),
            'wood': m('rawwood', (150, 124, 86), pattern='wood', grime=0.6, seed=203),
            'leaf': m('leaf', (76, 88, 52), pattern='canvas', grime=0.9, seed=204),
            'leaf2': m('leafautumn', (112, 92, 48), pattern='canvas', grime=0.9, seed=205),
            'rock': m('rock', (110, 106, 98), pattern='stone', grime=0.95, mud=0.3, seed=206),
            'earth': m('mudground', (96, 82, 64), pattern=None, grime=0.95, mud=0.95, streak=0.1, seed=207),
            'iron': m('wire', (80, 66, 56), pattern='metal', grime=0.9, seed=208),
            'hedge': m('hedge', (62, 76, 46), pattern='canvas', grime=0.95, seed=209)}


def trunk(mb, mat, base, top, r0, r1, segs=8, flare=0.35, rng=None, wobble=0.0):
    rings = []
    d = top - base
    n = 6
    for i in range(n + 1):
        t = i / n
        c = base + d * t
        if rng and wobble:
            c = c + V(rng.uniform(-wobble, wobble), rng.uniform(-wobble, wobble), 0) * (0 if i in (0, n) else 1)
        r = r0 + (r1 - r0) * t
        if i == 0: r *= (1 + flare)
        if i == 1: r *= (1 + flare * 0.3)
        rings.append([c + V(r * math.cos(RAD(a)), r * math.sin(RAD(a)), 0) for a in range(0, 360, 360 // segs)])
    mb.tube_ring_frame(rings, mat, flat=False)


def branch(mb, mat, p, direction, length, r, depth, rng, leaf=None, leafmat=None):
    q = p + direction * length
    mb.cylinder(p, q, r, r * 0.7, mat, 6)
    if depth > 0:
        for k in range(rng.randint(2, 3)):
            nd = (direction + V(rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7), rng.uniform(0.0, 0.5))).normalized()
            branch(mb, mat, q, nd, length * rng.uniform(0.55, 0.75), r * 0.65, depth - 1, rng, leaf, leafmat)
    elif leaf is not None:
        s = rng.uniform(0.9, 1.5)
        mb.box(q, (s, s, s * 0.8), leafmat, rot=(rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3)))


def piece(name, fn, M, col, ao_dist=0.6, size=None):
    mb = L.MeshBuilder(name)
    fn(mb)
    ob = mb.build(col)
    L.bake_vertex_ao([ob], samples=10, max_dist=ao_dist, strength=0.8)
    ex = Vector((1e9,) * 3); ey = Vector((-1e9,) * 3)
    for c in ob.bound_box:
        ex = Vector(map(min, ex, c)); ey = Vector(map(max, ey, c))
    cx, cy, cz = L.collision_box('COL_' + name, ((ex.x + ey.x) / 2, (ex.y + ey.y) / 2, (ex.z + ey.z) / 2), (ey.x - ex.x, ey.y - ex.y, ey.z - ex.z) if size is None else size, col=col), None, None
    L.export_fbx(os.path.join(OUT, name + '.fbx'), [ob, cx], with_anim=False)
    tris = L.triangle_count([ob])
    print(f'{name}: tris {tris} bounds {tuple(round(ey[i]-ex[i],2) for i in range(3))}')
    return ob, cx, tris


def main(preview=False):
    L.reset_scene(); os.makedirs(TEXD, exist_ok=True)
    col = L.collection('Nature'); M = mats()
    results = []

    def poplar(mb):                                                    # columnar poplar ~22 m, lombardy-style
        rng = random.Random(1)
        trunk(mb, M['bark'], V(0, 0, 0), V(0, 0, 6.0), 0.32, 0.22, rng=rng, wobble=0.04)
        for i in range(9):
            z = 4.0 + i * 2.1
            r = 2.0 * math.sin(math.pi * (i + 1) / 11) + 0.4
            mb.cylinder(V(rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1), z), V(0, 0, z + 2.6), r, r * 0.55, M['leaf'], 9, scale_xz=(1.0, 1.0))
            for k in range(3):
                a = rng.uniform(0, 6.28)
                mb.box((math.cos(a) * r * 0.7, math.sin(a) * r * 0.7, z + 1.2), (r * 0.7, r * 0.7, 1.5), M['leaf2' if rng.random() < 0.3 else 'leaf'], rot=(0, 0, a))
        mb.cylinder(V(0, 0, 21.0), V(0, 0, 22.4), 0.3, 0.05, M['leaf'], 6)
    results.append(piece('Poplar_22m', poplar, M, col, 1.0))

    def oak(mb):                                                       # broad hardwood (pollard-style), ~12 m
        rng = random.Random(3)
        trunk(mb, M['bark'], V(0, 0, 0), V(0, 0, 3.5), 0.55, 0.42, 10, rng=rng, wobble=0.08)
        for k in range(5):
            a = RAD(72 * k + rng.uniform(-12, 12))
            branch(mb, M['bark'], V(0, 0, 3.3), V(math.cos(a) * 0.8, math.sin(a) * 0.8, 0.9).normalized(), 3.6, 0.22, 2, rng, True, M['leaf'])
    results.append(piece('Oak_12m', oak, M, col, 1.0))

    for idx, (hgt, lean, seed) in enumerate(((7.0, 0.0, 11), (4.5, 0.18, 12), (2.4, 0.0, 13))):
        def shattered(mb, hgt=hgt, lean=lean, seed=seed):               # artillery-shattered trunk with splintered crown
            rng = random.Random(seed)
            top = V(lean * hgt, 0, hgt)
            trunk(mb, M['deadbark'], V(0, 0, 0), top, 0.38, 0.26, 10, rng=rng, wobble=0.03)
            for k in range(7):                                         # splinters at the break
                a = rng.uniform(0, 6.28); L1 = rng.uniform(0.5, 1.8) * (1 + (hgt < 4) * 0.4)
                p = top + V(math.cos(a) * 0.12, math.sin(a) * 0.12, -0.15)
                q = p + V(math.cos(a) * 0.12 * rng.uniform(0.5, 1.5), math.sin(a) * 0.12, L1)
                mb.cylinder(p, q, 0.07, 0.01, M['wood'], 5)
            for k in range(2 if hgt > 4 else 1):                        # stripped branch stubs
                a = rng.uniform(0, 6.28); z = rng.uniform(0.35, 0.7) * hgt
                p = V(lean * z, 0, z)
                mb.cylinder(p, p + V(math.cos(a), math.sin(a), 0.3) * rng.uniform(0.6, 1.4), 0.09, 0.05, M['deadbark'], 5)
        results.append(piece(f'Shattered_Tree_{"ABC"[idx]}', shattered, M, col, 0.8))

    def dead(mb):
        rng = random.Random(21)
        trunk(mb, M['deadbark'], V(0, 0, 0), V(0, 0, 4.5), 0.35, 0.18, 9, rng=rng, wobble=0.05)
        for k in range(6):
            a = RAD(60 * k + rng.uniform(-15, 15))
            branch(mb, M['deadbark'], V(0, 0, rng.uniform(2.8, 4.3)), V(math.cos(a) * 0.9, math.sin(a) * 0.9, 0.7).normalized(), 1.8, 0.09, 2, rng)
    results.append(piece('Dead_Tree', dead, M, col, 0.8))

    def log(mb):
        rng = random.Random(5)
        mb.cylinder(V(-2.2, 0, 0.40), V(2.2, 0, 0.36), 0.40, 0.36, M['bark'], 10)
        mb.cylinder(V(2.2, 0, 0.36), V(2.25, 0, 0.36), 0.33, 0.33, M['wood'], 10)
        for k in range(3):
            mb.cylinder(V(rng.uniform(-1.5, 1.5), 0.3, 0.55), V(rng.uniform(-1.5, 1.5), rng.uniform(0.8, 1.4), rng.uniform(0.4, 0.9)), 0.06, 0.03, M['bark'], 5)
    results.append(piece('Fallen_Log', log, M, col, 0.5))

    def hedge(mb):                                                     # 4 m hedgerow segment 1.6 m high, 1.0 m wide with trunks at the base
        rng = random.Random(7)
        for k in range(5):
            x = -1.8 + k * 0.9
            mb.cylinder(V(x, 0, 0), V(x, 0, 0.9), 0.06, 0.05, M['bark'], 5)
            mb.box((x, 0, 1.0), (1.05, 1.0, 1.2 + rng.uniform(-0.15, 0.2)), M['hedge'], rot=(0, 0, rng.uniform(-0.3, 0.3)), uvscale=1.5)
        for k in range(8):
            mb.box((rng.uniform(-1.8, 1.8), rng.uniform(-0.45, 0.45), 1.5 + rng.uniform(0, 0.25)), (0.4, 0.4, 0.3), M['leaf'], rot=(0, 0, rng.uniform(0, 3)))
    results.append(piece('Hedge_4m', hedge, M, col, 0.5))

    def fence(mb):                                                     # farm post-and-rail section (3 m, posts 1.3 m)
        for x in (-1.5, 0.0, 1.5):
            mb.box((x, 0, 0.65), (0.12, 0.12, 1.3), M['wood'])
        for z in (0.45, 0.85, 1.15):
            mb.box((0, 0.08, z), (3.1, 0.05, 0.10), M['wood'])
        mb.box((0.0, 0.0, 1.32), (0.2, 0.2, 0.04), M['deadbark'])
    results.append(piece('Fence_Section_3m', fence, M, col, 0.3))

    for nm, sz, seed in (('Boulder_Small', 0.6, 31), ('Boulder_Large', 1.4, 32)):
        def boulder(mb, sz=sz, seed=seed):
            rng = random.Random(seed)
            for k in range(7):
                s = sz * rng.uniform(0.5, 0.9)
                mb.box((rng.uniform(-sz, sz) * 0.4, rng.uniform(-sz, sz) * 0.4, s * 0.35 + k * sz * 0.03), (s * 1.2, s, s * 0.8), M['rock'], rot=(rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), rng.uniform(0, 3)), uvscale=1.4)
        results.append(piece(nm, boulder, M, col, 0.4))

    # cratered ground tile, 16 x 16 m, 0.5 m cells; edges are flat (height 0) so tiles join
    def terrain(mb):
        rng = random.Random(40)
        N, S = 32, 0.5
        craters = [(-3.5, 2.0, 3.2, 1.3), (3.0, -3.5, 2.4, 0.9), (4.5, 4.0, 1.6, 0.55), (-4.5, -4.5, 1.8, 0.6), (0.0, -0.5, 1.2, 0.45)]
        def h(x, y):
            e = 1.0
            ex = min(8 - abs(x), 1.5) / 1.5; ey = min(8 - abs(y), 1.5) / 1.5
            e = max(0.0, min(ex, ey))
            v = 0.12 * math.sin(x * 0.9 + 1) * math.cos(y * 0.7) + 0.07 * math.sin(x * 2.1 + y * 1.7)
            for cx, cy, r, d in craters:
                dd = math.hypot(x - cx, y - cy) / r
                if dd < 1.0: v -= d * (1 - dd * dd) ** 1.2
                elif dd < 1.5: v += 0.22 * d * math.sin((dd - 1.0) * math.pi / 0.5 * 1.0) ** 2   # raised lip
            return v * e
        for i in range(N):
            for j in range(N):
                x0, y0 = -8 + i * S, -8 + j * S
                pts = [V(x0, y0, h(x0, y0)), V(x0 + S, y0, h(x0 + S, y0)), V(x0 + S, y0 + S, h(x0 + S, y0 + S)), V(x0, y0 + S, h(x0, y0 + S))]
                mb.quad(*pts, M['earth'], uvscale=0.5, flat=False)
        for cx, cy, r, d in craters[:3]:                               # flooded crater: dark water disc just below the lip
            mb.cylinder(V(cx, cy, -d * 0.8), V(cx, cy, -d * 0.8 + 0.02), r * 0.55, r * 0.55, M['earth'], 14)
    results.append(piece('Terrain_Cratered_16m', terrain, M, col, 0.8, size=(16, 16, 1.0)))

    if preview:
        os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
        for c in bpy.data.objects:
            if c.name.startswith('COL_'): c.hide_render = True
        L.render_preview(os.path.join(OUT, 'previews', 'nature.png'), [r[0] for r in results if r[0].type == 'MESH' and r[0].name in ('Terrain_Cratered_16m',)], size=(900, 600),
                         views=(('terrain', (0.7, -1, 0.8)),), dist_mult=1.5)
    print('TOTAL TRIS', sum(r[2] for r in results))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    main('--preview' in sys.argv)
