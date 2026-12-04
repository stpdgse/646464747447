"""Modular WWI trench kit. Run: /opt/venvs/wwi/bin/python -I build_trench_kit.py [--preview]"""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import wwi_lib as L  # noqa: E402

OUT = os.path.join(HERE, 'export')
TEXD = os.path.join(OUT, 'textures')
W = 1.2           # channel width
DEPTH = 2.0
XS = [-2.0, -W / 2, W / 2, 2.0]
YS = [-2.0, -W / 2, W / 2, 2.0]


def mats():
    def m(key, rgb, **kw):
        rough = kw.pop('rough', 0.95)
        return L.make_material('M_' + key, L.make_texture('t_' + key, rgb, TEXD, **kw), roughness=rough)
    return {
        'earth': m('earth', (100, 88, 70), pattern=None, grime=0.9, mud=0.9, streak=0.2, seed=71),
        'timber': m('timber', (110, 88, 62), pattern='wood', grime=0.8, mud=0.7, seed=72),
        'duck': m('duck', (96, 78, 56), pattern='wood', grime=0.9, mud=0.9, seed=73),
        'sandbag': m('sandbag', (140, 128, 100), pattern='canvas', grime=0.85, mud=0.6, streak=0.4, seed=74),
        'iron': m('rustiron', (92, 72, 58), pattern='metal', grime=0.9, mud=0.5, seed=75, rough=0.7),
        'water': m('puddle', (70, 72, 62), pattern=None, grime=0.6, mud=0.2, seed=76, rough=0.3),
    }


def sandbag_row(mb, mat, p0, p1, z, rng, rows=1, thick=0.40):
    """Stack of sandbags along p0->p1 (stretchers), alternating offsets."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    length = d.length
    ang = math.atan2(d.y, d.x)
    n = max(1, int(length / 0.42))
    for r in range(rows):
        off = 0.21 if r % 2 else 0.0
        for i in range(n):
            t = (i + 0.5) / n
            c = p0 + d * t
            c = Vector((c.x, c.y, z + 0.075 + r * 0.14))
            jitter = (rng.uniform(-0.03, 0.03), rng.uniform(-0.02, 0.02))
            mb.box((c.x + jitter[0], c.y + jitter[1], c.z), (length / n * 0.98, thick, 0.14), mat,
                   rot=(0, rng.uniform(-0.05, 0.05), ang + rng.uniform(-0.04, 0.04)), flat=False)


def finish(name, mb, cols, snaps, preview, col):
    ob = mb.build(col)
    L.bake_vertex_ao([ob], samples=10, max_dist=0.8, strength=0.85)
    colliders = [L.collision_box(n, c, s, col=col) for n, c, s in cols]
    atts = [L.empty(n, p, col=col) for n, p in snaps]
    tris = L.triangle_count([ob])
    L.export_fbx(os.path.join(OUT, name + '.fbx'), [ob] + colliders + atts, with_anim=False)
    print(f'{name}: TRIANGLES {tris} colliders {len(colliders)} sockets {len(atts)}')
    if preview:
        for c in colliders:
            c.hide_render = True
        os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
        L.render_preview(os.path.join(OUT, 'previews', name + '.png'), [ob], size=(700, 500), views=(('q34', (0.9, -0.8, 0.8)),), dist_mult=2.4)


def trench_tile(name, channel_cells, preview):
    """channel_cells: set of (i, j) in 3x3 grid (i = x cell, j = y cell). Centre cell (1,1) is the junction."""
    L.reset_scene()
    col = L.collection(name)
    M = mats()
    rng = random.Random(hash(name) & 0xffff)
    mb = L.MeshBuilder(name)
    cols = []
    for i in range(3):
        for j in range(3):
            x0, x1, y0, y1 = XS[i], XS[i + 1], YS[j], YS[j + 1]
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            sx, sy = x1 - x0, y1 - y0
            if (i, j) in channel_cells:
                mb.box((cx, cy, -DEPTH + 0.03), (sx, sy, 0.06), M['earth'])             # floor (mud)
                # duckboards: two runners + cross slats
                span_axis_x = (i != 1) or ((i == 1) and ((0, 1) in channel_cells or (2, 1) in channel_cells) and not ((1, 0) in channel_cells or (1, 2) in channel_cells))
                lx, ly = (sx, sy) if span_axis_x else (sx, sy)
                if span_axis_x:
                    for off in (-0.40, 0.40):
                        mb.box((cx, cy + off, -DEPTH + 0.09), (sx, 0.07, 0.06), M['duck'])
                    for k in range(int(sx / 0.13)):
                        mb.box((x0 + 0.065 + k * 0.13 + 0.0, cy, -DEPTH + 0.13), (0.10, 0.95, 0.025), M['duck'])
                else:
                    for off in (-0.40, 0.40):
                        mb.box((cx + off, cy, -DEPTH + 0.09), (0.07, sy, 0.06), M['duck'])
                    for k in range(int(sy / 0.13)):
                        mb.box((cx, y0 + 0.065 + k * 0.13, -DEPTH + 0.13), (0.95, 0.10, 0.025), M['duck'])
                cols.append((f'COL_Floor_{i}{j}', (cx, cy, -DEPTH + 0.05), (sx, sy, 0.1)))
            else:
                mb.box((cx, cy, -DEPTH / 2), (sx, sy, DEPTH), M['earth'])               # earth block (top face at z = 0)
                mb.box((cx, cy, 0.03), (sx * 0.9, sy * 0.9, 0.06), M['earth'])          # slight mound on top for variation
                cols.append((f'COL_Ground_{i}{j}', (cx, cy, -DEPTH / 2), (sx, sy, DEPTH)))
    # revetment + parapet along every channel/ground boundary
    dirs = {(1, 0): ('E', (1, 0)), (-1, 0): ('W', (-1, 0)), (0, 1): ('N', (0, 1)), (0, -1): ('S', (0, -1))}
    for (i, j) in channel_cells:
        x0, x1, y0, y1 = XS[i], XS[i + 1], YS[j], YS[j + 1]
        for (di, dj), (tag, (nx, ny)) in dirs.items():
            ni, nj = i + di, j + dj
            if not (0 <= ni < 3 and 0 <= nj < 3) or (ni, nj) in channel_cells:
                continue
            # wall line
            if nx != 0:
                wx = x1 if nx > 0 else x0
                p0, p1 = Vector((wx, y0, 0)), Vector((wx, y1, 0))
            else:
                wy = y1 if ny > 0 else y0
                p0, p1 = Vector((x0, wy, 0)), Vector((x1, wy, 0))
            along = (p1 - p0)
            length = along.length
            mid = (p0 + p1) / 2
            nrm = Vector((nx, ny, 0))
            inward = -nrm
            # planking: vertical boards 0.18 wide, posts every ~1 m, two wales
            nb = int(length / 0.19)
            for b in range(nb):
                t = (b + 0.5) / nb
                c = p0 + along * t + inward * 0.03
                mb.box((c.x, c.y, -DEPTH / 2 + 0.05), ((0.17 if ny != 0 else 0.04), (0.17 if nx != 0 else 0.04), DEPTH - 0.15), M['timber'])
            for pz in (-1.65, -0.70):
                c = mid + inward * 0.07
                mb.box((c.x, c.y, pz), ((length if ny != 0 else 0.06), (length if nx != 0 else 0.06), 0.10), M['timber'])
            for t in (0.0, 0.5, 1.0):
                c = p0 + along * t + inward * 0.08
                mb.box((c.x, c.y, -DEPTH / 2), (0.10, 0.10, DEPTH), M['timber'])
            # fire step on +Y / +X (enemy facing) walls
            if (ny > 0 or nx > 0):
                c = mid + inward * 0.25
                mb.box((c.x, c.y, -DEPTH + 0.30), ((length if ny != 0 else 0.42), (length if nx != 0 else 0.42), 0.50), M['timber'])
                mb.box((c.x, c.y, -DEPTH + 0.56), ((length if ny != 0 else 0.44), (length if nx != 0 else 0.44), 0.04), M['duck'])
            # sandbag parapet (3 bags at the enemy side, 2 at the parados)
            rows = 3 if (ny > 0 or nx > 0) else 2
            sb0 = p0 + nrm * 0.22
            sb1 = p1 + nrm * 0.22
            sandbag_row(mb, M['sandbag'], sb0, sb1, 0.04, rng, rows=rows)
    sockets = []
    for (i, j) in channel_cells:
        if i == 0:
            sockets.append(('ATT_Snap_W', (-2.0, 0, -DEPTH)))
        if i == 2:
            sockets.append(('ATT_Snap_E', (2.0, 0, -DEPTH)))
        if j == 0:
            sockets.append(('ATT_Snap_S', (0, -2.0, -DEPTH)))
        if j == 2:
            sockets.append(('ATT_Snap_N', (0, 2.0, -DEPTH)))
    # an unused-arm tile edge is closed with an earth face automatically (ground cells)
    finish(name, mb, cols, sorted(set(sockets)), preview, col)


def sandbag_wall(name, corner, preview):
    L.reset_scene()
    col = L.collection(name)
    M = mats()
    rng = random.Random(7)
    mb = L.MeshBuilder(name)
    sandbag_row(mb, M['sandbag'], (-2, 0, 0), (2, 0, 0), 0, rng, rows=6, thick=0.42)
    if corner:
        sandbag_row(mb, M['sandbag'], (2, 0, 0), (2, 2.0, 0), 0, rng, rows=6, thick=0.42)
    cols = [('COL_Wall', (0, 0, 0.42), (4.0, 0.45, 0.84))]
    if corner:
        cols.append(('COL_Wall2', (2.0, 1.0, 0.42), (0.45, 2.0, 0.84)))
    finish(name, mb, cols, [('ATT_Snap_W', (-2, 0, 0))] + ([('ATT_Snap_N', (2, 2, 0))] if corner else [('ATT_Snap_E', (2, 0, 0))]), preview, col)


def wire(name, preview):
    L.reset_scene()
    col = L.collection(name)
    M = mats()
    mb = L.MeshBuilder(name)
    rng = random.Random(11)
    # screw-picket posts (corkscrew iron) on a 1 m grid, three tiers of barbed wire strands between, concertina coil on the ground
    for px in range(-2, 3):
        for py in (-0.6, 0.6):
            mb.cylinder((px * 1.0, py, 0.0), (px * 1.0, py, 1.10), 0.018, 0.018, M['iron'], segs=6, flat=False)
            for k in range(5):
                a = k * 0.9
                mb.box((px * 1.0 + 0.04 * math.cos(a), py + 0.04 * math.sin(a), 0.15 + k * 0.05), (0.07, 0.015, 0.015), M['iron'])
    for py in (-0.6, 0.6):
        for z in (0.35, 0.75, 1.05):
            mb.cylinder((-2.0, py, z), (2.0, py, z), 0.006, 0.006, M['iron'], segs=4, flat=False)
            for b in range(16):                                         # barbs
                bx = -2.0 + b * 0.25 + rng.uniform(-0.03, 0.03)
                mb.box((bx, py, z), (0.02, 0.05, 0.012), M['iron'], rot=(0, 0, rng.uniform(0, 3.14)))
    for px in range(-2, 2):                                              # diagonal strands
        for z in (0.35, 0.75):
            mb.cylinder((px * 1.0, -0.6, z), (px * 1.0 + 1.0, 0.6, z + 0.30), 0.005, 0.005, M['iron'], segs=4, flat=False)
    for k in range(10):                                                  # concertina rings
        x = -1.8 + k * 0.4
        n = 10
        pts = [Vector((x, 0.45 * math.cos(2 * math.pi * q / n), 0.45 + 0.45 * math.sin(2 * math.pi * q / n))) for q in range(n)]
        for a, b in zip(pts, pts[1:] + pts[:1]):
            mb.cylinder(a, b, 0.006, 0.006, M['iron'], segs=4, flat=False)
    finish(name, mb, [('COL_Wire', (0, 0, 0.55), (4.0, 1.4, 1.1))], [('ATT_Snap_W', (-2, 0, 0)), ('ATT_Snap_E', (2, 0, 0))], preview, col)


def crater(name, preview):
    L.reset_scene()
    col = L.collection(name)
    M = mats()
    mb = L.MeshBuilder(name)
    rng = random.Random(13)
    rings = []
    segs = 16
    prof = [(3.2, 0.0), (2.6, 0.10), (2.1, 0.32), (1.6, -0.15), (1.0, -0.70), (0.45, -1.05), (0.0, -1.15)]
    for r, z in prof[:-1]:
        rings.append([Vector((r * (1 + rng.uniform(-0.08, 0.08)) * math.cos(2 * math.pi * k / segs),
                              r * (1 + rng.uniform(-0.08, 0.08)) * math.sin(2 * math.pi * k / segs), z + rng.uniform(-0.05, 0.05))) for k in range(segs)])
    mb.tube_ring_frame(rings, M['earth'], flat=False, close_ends=False)
    cap = [Vector((0.45 * math.cos(2 * math.pi * k / segs), 0.45 * math.sin(2 * math.pi * k / segs), -1.05)) for k in range(segs)]
    mb.polygon_prism([(v.x, v.y) for v in cap], -1.10, -1.05, M['water'], plane='XY')   # muddy water at the bottom
    for k in range(10):                                                    # lumps of thrown earth + shrapnel stakes
        a = rng.uniform(0, 6.28)
        r = rng.uniform(2.3, 3.0)
        mb.box((r * math.cos(a), r * math.sin(a), 0.2), (0.4, 0.3, 0.25), M['earth'], rot=(0, 0, a))
    finish(name, mb, [('COL_Crater', (0, 0, -0.5), (6.0, 6.0, 1.2))], [('ATT_Center', (0, 0, -1.1))], preview, col)


def ladder(name, preview):
    L.reset_scene()
    col = L.collection(name)
    M = mats()
    mb = L.MeshBuilder(name)
    for sx in (-0.22, 0.22):
        mb.box((sx, -0.35, 1.05), (0.06, 0.06, 2.4), M['timber'], rot=(math.radians(-8), 0, 0))
    for k in range(9):
        z = 0.2 + k * 0.25
        mb.box((0, -0.35 + 0.0 - (z - 1.05) * math.tan(math.radians(8)) * -1, z), (0.44, 0.05, 0.04), M['timber'])
    finish(name, mb, [('COL_Ladder', (0, -0.35, 1.05), (0.5, 0.1, 2.4))], [('ATT_Base', (0, -0.35, 0)), ('ATT_Top', (0, -0.65, 2.2))], preview, col)


def crates(name, preview):
    L.reset_scene()
    col = L.collection(name)
    M = mats()
    mb = L.MeshBuilder(name)
    for (x, y, z, sx, sy, sz, rz) in ((0, 0, 0.15, 0.80, 0.40, 0.30, 0), (0.05, 0.0, 0.45, 0.80, 0.40, 0.30, 3), (-0.9, 0.1, 0.20, 0.60, 0.40, 0.40, -8), (0.9, 0.05, 0.12, 0.50, 0.30, 0.24, 12)):
        mb.box((x, y, z), (sx, sy, sz), M['timber'], rot=(0, 0, math.radians(rz)))
        for e in (-1, 1):
            mb.box((x + e * sx * 0.45, y, z), (0.04, sy + 0.02, sz + 0.02), M['iron'], rot=(0, 0, math.radians(rz)))
    finish(name, mb, [('COL_Crates', (0, 0, 0.3), (2.4, 0.6, 0.6))], [('ATT_Snap', (0, 0, 0))], preview, col)


if __name__ == '__main__':
    os.makedirs(TEXD, exist_ok=True)
    pv = '--preview' in sys.argv
    trench_tile('trench_straight', {(0, 1), (1, 1), (2, 1)}, pv)
    trench_tile('trench_corner', {(0, 1), (1, 1), (1, 0)}, pv)
    trench_tile('trench_t', {(0, 1), (1, 1), (2, 1), (1, 0)}, pv)
    trench_tile('trench_cross', {(0, 1), (1, 1), (2, 1), (1, 0), (1, 2)}, pv)
    trench_tile('trench_end', {(0, 1), (1, 1)}, pv)
    sandbag_wall('sandbag_wall_straight', False, pv)
    sandbag_wall('sandbag_wall_corner', True, pv)
    wire('wire_entanglement', pv)
    crater('shell_crater', pv)
    ladder('ladder', pv)
    crates('crate_stack', pv)
