"""Shell-damaged two-storey French farmhouse, enterable, 1:1 interior (kitchen, living room, stairs, upper floor partly collapsed).
Run: python -I build_farmhouse.py [--preview]. +Y = back, front door on y=-3.5 wall. 1 unit = 1 m, floor at z=0.
All dimensions are DESIGN values (typical rural northern-French masonry house), not copied from one surveyed building — see SPEC.md."""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
import wwi_lib as L  # noqa: E402
OUT = os.path.join(HERE, 'export'); TEXD = os.path.join(OUT, 'textures'); RAD = math.radians
rnd = random.Random(7)
X0, X1, Y0, Y1 = -5.0, 5.0, -3.5, 3.5
T = 0.5                  # outer wall thickness
ZC = 2.6                 # ground-floor ceiling height
ZS = 2.85                # top of first-floor slab
ZE = 5.45                # eaves / upper wall height


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


def main(preview=False):
    L.reset_scene(); os.makedirs(TEXD, exist_ok=True)
    col = L.collection('Farmhouse')
    mk = lambda n, rgb, r=0.9, met=0.0, **k: L.make_material('M_' + n, L.make_texture('t_' + n, rgb, TEXD, **k), roughness=r, metallic=met)
    M = {'brick': mk('fh_brick', (128, 88, 68), pattern='brick', grime=0.9, mud=0.35, wear=0.5, seed=171),
         'stone': mk('fh_stone', (118, 112, 98), pattern='stone', grime=0.9, mud=0.2, wear=0.5, seed=172),
         'plaster': mk('fh_plaster', (150, 140, 118), pattern='canvas', grime=0.85, mud=0.1, seed=173),
         'wood': mk('fh_wood', (104, 78, 50), pattern='wood', grime=0.8, seed=174),
         'darkwood': mk('fh_darkwood', (62, 46, 32), pattern='wood', grime=0.9, seed=175),
         'tile': mk('fh_tile', (130, 70, 52), pattern='brick', grime=0.9, wear=0.6, seed=176),
         'iron': mk('fh_iron', (48, 48, 46), r=0.6, met=0.4, pattern='metal', grime=0.9, wear=0.6, seed=177),
         'glass': mk('fh_glass', (100, 106, 100), r=0.3, pattern='metal', grime=0.9, seed=178),
         'cloth': mk('fh_cloth', (126, 112, 92), pattern='canvas', grime=0.9, seed=179),
         'rubble': mk('fh_rubble', (112, 98, 84), pattern='stone', grime=1.0, mud=0.4, seed=180)}
    parts = {}
    colliders = []

    def part(name, bone, fn):
        mb = L.MeshBuilder(name); fn(mb); parts[name] = (mb.build(col), bone)

    def wall(mb, mat, axis, c, a0, a1, z0, z1, t, opens=(), coll=None, prefix='COL_Wall'):
        """Wall along axis ('x' or 'y') at fixed other-coordinate c, spanning a0..a1, with openings [(u0,u1,v0,v1)] in absolute coords."""
        us = sorted({a0, a1, *[o[0] for o in opens], *[o[1] for o in opens]})
        for ua, ub in zip(us[:-1], us[1:]):
            if ub - ua < 1e-4:
                continue
            cuts = sorted([(o[2], o[3]) for o in opens if o[0] <= ua + 1e-6 and o[1] >= ub - 1e-6])
            segs, cur = [], z0
            for v0, v1 in cuts:
                if v0 > cur + 1e-4: segs.append((cur, v0))
                cur = max(cur, v1)
            if z1 > cur + 1e-4: segs.append((cur, z1))
            for sa, sb in segs:
                u, zc2 = (ua + ub) / 2, (sa + sb) / 2
                size = (ub - ua, t, sb - sa) if axis == 'x' else (t, ub - ua, sb - sa)
                ctr = (u, c, zc2) if axis == 'x' else (c, u, zc2)
                mb.box(ctr, size, mat, uvscale=0.8)
                if coll is not None: coll.append((ctr, size))

    def crown(mb, mat, axis, c, a0, a1, zbase, t, hmax=1.0, step=0.5, seed=0):
        """Ragged broken top of a wall: columns of random height above zbase."""
        r = random.Random(seed); u = a0
        while u < a1 - 1e-3:
            w = min(step * r.uniform(0.7, 1.5), a1 - u); hgt = r.uniform(0.0, hmax) ** 1.2 * hmax
            if hgt > 0.08:
                ctr = (u + w / 2, c, zbase + hgt / 2) if axis == 'x' else (c, u + w / 2, zbase + hgt / 2)
                size = (w, t, hgt) if axis == 'x' else (t, w, hgt)
                mb.box(ctr, size, mat, rot=(0, r.uniform(-0.05, 0.05), 0), uvscale=0.8)
            u += w

    # openings: (u0,u1,v0,v1)
    DOORH = 2.05
    F_open = [(-1.975, -1.025, 0.0, DOORH), (1.5, 2.4, 0.9, 2.2), (-4.0, -3.1, 0.9, 2.2)]     # front wall y=Y0: front door at x=-1.5 + 2 windows
    B_open = [(2.0, 2.95, 0.0, DOORH), (-1.2, -0.3, 0.9, 2.2)]                                  # back wall y=Y1: back door at x=2.5
    W_open = [(-1.8, -0.9, 0.9, 2.2)]                                                           # west wall x=X0 (windows)
    E_open = [(-1.6, -0.7, 0.9, 2.2), (0.9, 1.8, 0.9, 2.2)]                                      # east wall x=X1
    UF = [(1.5, 2.4, ZS + 0.9, ZS + 2.2), (-4.0, -3.1, ZS + 0.9, ZS + 2.2), (-0.4, 0.5, ZS + 0.9, ZS + 2.2)]
    UB = [(-3.4, -2.5, ZS + 0.9, ZS + 2.2), (1.2, 2.1, ZS + 0.9, ZS + 2.2)]
    UW = [(-1.0, 0.0, ZS + 0.9, ZS + 2.2)]

    def ground_walls(mb):
        wall(mb, M['stone'], 'x', Y0 + T / 2, X0, X1, 0, ZC, T, F_open, colliders, 'COL_Wall_Front')
        wall(mb, M['stone'], 'x', Y1 - T / 2, X0, X1, 0, ZC, T, B_open, colliders, 'COL_Wall_Back')
        wall(mb, M['stone'], 'y', X0 + T / 2, Y0 + T, Y1 - T, 0, ZC, T, [(o[0], o[1], o[2], o[3]) for o in W_open], colliders, 'COL_Wall_West')
        wall(mb, M['stone'], 'y', X1 - T / 2, Y0 + T, Y1 - T, 0, ZC, T, E_open, colliders, 'COL_Wall_East')
        wall(mb, M['brick'], 'y', 0.0, Y0 + T, Y1 - T, 0, ZC, 0.30, [(0.1, 1.05, 0.0, DOORH)], colliders, 'COL_Wall_Partition')
        for (cx, cy) in ((X0 + 0.25, Y0 + 0.25), (X1 - 0.25, Y0 + 0.25), (X0 + 0.25, Y1 - 0.25), (X1 - 0.25, Y1 - 0.25)):
            mb.box((cx, cy, ZC / 2), (0.62, 0.62, ZC), M['stone'])                                    # corner quoins
        mb.box((0, 0, -0.10), (X1 - X0 + 0.2, Y1 - Y0 + 0.2, 0.20), M['stone'])                      # foundation plinth / sill
        for (nm, ctr, sz) in ((f'COL_Floor', (0, 0, -0.1), (X1 - X0, Y1 - Y0, 0.2)),):
            colliders.append((ctr, sz))
    part('Walls_Ground', 'Root', ground_walls)

    def upper_walls(mb):
        # first-floor walls: front/back/west mostly standing, east wall mostly collapsed
        for (ax, c, a0, a1, op, nm) in (('x', Y0 + T / 2, X0, X1, UF, 'Front'), ('x', Y1 - T / 2, X0, X1, UB, 'Back')):
            wall(mb, M['brick'], ax, c, a0, a1 if nm == 'Front' else X1 - 3.2, ZS, ZE - 0.9, T, op, colliders, 'COL_UWall_' + nm)
        wall(mb, M['brick'], 'x', Y1 - T / 2, X1 - 3.2, X1, ZS, ZS + 0.7, T, [], colliders, 'COL_UWall_BackLow')   # back wall broken away over the NE corner
        wall(mb, M['brick'], 'y', X0 + T / 2, Y0 + T, Y1 - T, ZS, ZE - 0.9, T, UW, colliders, 'COL_UWall_West')
        wall(mb, M['brick'], 'y', X1 - T / 2, Y0 + T, Y1 - T - 2.2, ZS, ZS + 1.1, T, [], colliders, 'COL_UWall_East')  # east wall collapsed to a stub
        crown(mb, M['brick'], 'x', Y0 + T / 2, X0, X1, ZE - 0.9, T, 1.0, seed=1)
        crown(mb, M['brick'], 'x', Y1 - T / 2, X0, X1 - 3.2, ZE - 0.9, T, 1.0, seed=2)
        crown(mb, M['brick'], 'y', X0 + T / 2, Y0 + T, Y1 - T, ZE - 0.9, T, 1.3, seed=3)
        crown(mb, M['brick'], 'y', X1 - T / 2, Y0 + T, Y1 - T - 2.2, ZS + 1.1, T, 0.6, seed=4)
        crown(mb, M['brick'], 'x', Y1 - T / 2, X1 - 3.2, X1, ZS + 0.7, T, 0.6, seed=5)
        for k in range(3):                                                                          # exposed scorched lintel beams over upper windows
            pass
        mb.box((2.05, Y0 + T / 2, ZS + 2.25), (1.1, 0.5, 0.12), M['darkwood'])
        mb.box((-3.55, Y0 + T / 2, ZS + 2.25), (1.1, 0.5, 0.12), M['darkwood'])
        # chimney stack on the west gable, rising above the broken wall
        mb.box((X0 + 0.5, 0.0, ZS + 3.2), (0.9, 1.3, 1.6), M['brick'])
        mb.box((X0 + 0.5, 0.0, ZS + 4.2), (0.7, 1.0, 0.7), M['brick'])
        colliders.append(((X0 + 0.5, 0.0, ZS + 2.6), (0.9, 1.3, 3.0)))
    part('Walls_Upper', 'Root', upper_walls)

    def floors(mb):
        # first-floor slab over the west room (x -4.75..-0.15) with a stairwell hole x -4.7..-3.75, y 0.9..3.25
        def slab(x0, x1, y0, y1):
            mb.box(((x0 + x1) / 2, (y0 + y1) / 2, ZS - 0.04), (x1 - x0, y1 - y0, 0.08), M['wood'])
            colliders.append((((x0 + x1) / 2, (y0 + y1) / 2, ZS - 0.12), (x1 - x0, y1 - y0, 0.25)))
        slab(-4.75, -0.15, Y0 + T, 0.9)
        slab(-3.75, -0.15, 0.9, Y1 - T)
        slab(-4.75, -4.70, 0.9, Y1 - T)
        for k in range(8):                                                                          # ceiling joists under the slab, snapped ends to the east
            x = -4.5 + k * 0.62
            mb.box((x, 0.0, ZC + 0.10), (0.14, Y1 - Y0 - 2 * T, 0.22), M['darkwood'])
        for k in range(4):                                                                          # dangling broken joist stubs on the east side
            mb.box((0.4 + k * 0.62, -2.6 + k * 0.5, ZC + 0.10), (0.14, 1.2 + k * 0.3, 0.22), M['darkwood'], rot=(0, 0, RAD(rnd.uniform(-6, 6))))
        mb.box((-2.4, 0.0, ZC - 0.05), (0.26, 6.3, 0.30), M['darkwood'])                             # main beam (summer beam)
        # ground floor: plank floor west room, tiled east room
        mb.box((-2.5, 0, 0.02), (4.7, 6.0, 0.04), M['wood'])
        mb.box((2.5, 0, 0.02), (4.7, 6.0, 0.04), M['tile'])
    part('Floors', 'Root', floors)

    def stairs(mb):
        n = 15; rise = ZS / n; run = 0.165
        for k in range(n):
            y = 0.9 + k * run
            mb.box((-4.22, y + run / 2, rise * (k + 1) - 0.04), (0.95, run, 0.08), M['wood'])
            mb.box((-4.22, y, rise * k + rise / 2 - 0.02), (0.95, 0.03, rise), M['darkwood'])           # riser
        for sx in (-4.72, -3.74):
            mb.box((sx, 2.05, ZS / 2 + 0.25), (0.06, 2.5, 0.12), M['darkwood'], rot=(math.atan2(ZS, n * run), 0, 0))  # stringers
        for k in range(0, n, 3):
            y = 0.9 + k * run
            mb.cylinder(V(-3.78, y, rise * k + 0.1), V(-3.78, y, rise * k + 1.0), 0.03, 0.03, M['darkwood'], 5)  # balusters
        mb.box((-3.78, 2.05, ZS / 2 + 0.55), (0.06, 2.5, 0.06), M['darkwood'], rot=(math.atan2(ZS, n * run), 0, 0))
        colliders.append(((-4.22, 2.05, ZS / 2), (0.95, 2.5, ZS)))
    part('Stairs', 'Root', stairs)

    def roof(mb):
        # remaining rafters over the west bay, a few broken tile areas
        pitch = math.atan2(7.5 - ZE, Y1 + 0.3)
        for k in range(6):
            x = -4.7 + k * 0.9
            for sy in (-1, 1):
                ln = (Y1 + 0.3) / math.cos(pitch)
                broken = (k > 3) and sy == 1
                use = ln * (0.55 if broken else 1.0)
                cz = ZE - 0.9 + (use / 2) * math.sin(pitch)
                cy = sy * ((Y1 + 0.3) - (use / 2) * math.cos(pitch))
                mb.box((x, cy, cz + 0.7), (0.12, use * 0.0 + 0.12, use), M['darkwood'], rot=(-sy * (math.pi / 2 - pitch) * -1 if False else sy * (math.pi / 2 - pitch), 0, 0))
        mb.box((-2.3, 0.0, 7.45), (4.8, 0.16, 0.16), M['darkwood'])                                  # ridge beam
        for k in range(5):                                                                          # purlins
            mb.box((-2.3, -2.0 + k * 1.0, 5.9 + (2.0 - abs(-2.0 + k * 1.0)) * 0.1), (4.8, 0.10, 0.10), M['darkwood'])
        for gy in (-1, 1):
            for k in range(6):                                                                      # tile patches on remaining rafters
                if rnd.random() < 0.55:
                    mb.box((-4.0 + k * 0.7, gy * 2.3, 6.1 + rnd.uniform(-0.1, 0.1)), (0.6, 0.9, 0.04), M['tile'], rot=(gy * 0.3, 0, rnd.uniform(-0.1, 0.1)))
    part('Roof_Remnants', 'Root', roof)

    # --- furniture and interior detail
    def ground_furniture(mb):
        # west room: kitchen — table, chairs, hearth range
        mb.box((-2.4, -1.0, 0.75), (1.5, 0.9, 0.06), M['wood'])
        for dx in (-0.65, 0.65):
            for dy in (-0.35, 0.35):
                mb.box((-2.4 + dx, -1.0 + dy, 0.37), (0.07, 0.07, 0.74), M['wood'])
        for (cx, cy, rot) in ((-3.2, -1.0, 90), (-1.6, -1.0, -90), (-2.4, -1.9, 0), (-2.4, -0.1, 180)):
            mb.box((cx, cy, 0.45), (0.42, 0.42, 0.05), M['wood'])
            for dx in (-0.17, 0.17):
                for dy in (-0.17, 0.17):
                    mb.box((cx + dx, cy + dy, 0.22), (0.04, 0.04, 0.44), M['wood'])
            bx = cx + (0.2 if rot == 90 else -0.2 if rot == -90 else 0); by = cy + (0.2 if rot == 0 else -0.2 if rot == 180 else 0)
            mb.box((bx, by, 0.72), (0.42 if rot in (0, 180) else 0.04, 0.04 if rot in (0, 180) else 0.42, 0.50), M['wood'])
        mb.box((X0 + 0.9, 0.0, 0.55), (0.9, 1.4, 1.1), M['iron'])                                    # cast-iron range
        mb.box((X0 + 0.9, 0.0, 1.14), (0.95, 1.45, 0.06), M['iron'])
        mb.cylinder(V(X0 + 0.9, 0.5, 1.17), V(X0 + 0.9, 0.5, 1.30), 0.14, 0.12, M['iron'], 10)      # stew pot
        mb.cylinder(V(X0 + 0.9, 0.0, 1.17), V(X0 + 0.9, 0.0, 2.55), 0.10, 0.10, M['iron'], 8)        # stovepipe into the chimney
        mb.box((-4.2, -2.6, 0.55), (1.3, 0.55, 1.1), M['darkwood'])                                  # dresser
        mb.box((-4.2, -2.6, 1.14), (1.35, 0.6, 0.05), M['wood'])
        for k in range(3):
            mb.cylinder(V(-4.6 + k * 0.4, -2.65, 1.17), V(-4.6 + k * 0.4, -2.65, 1.25), 0.11, 0.11, M['iron'], 8)   # crockery stack
        mb.box((-1.0, 3.0, 0.45), (0.9, 0.5, 0.9), M['darkwood'])                                    # water-barrel stand
        mb.cylinder(V(-1.0, 3.0, 0.9), V(-1.0, 3.0, 1.35), 0.26, 0.26, M['darkwood'], 12)
        # east room: living/bedroom — bed, wardrobe, rug, broken chair
        mb.box((3.8, 2.2, 0.35), (1.9, 1.0, 0.1), M['darkwood'])                                      # bed frame
        mb.box((3.8, 2.2, 0.55), (1.8, 0.9, 0.22), M['cloth'])                                       # mattress
        mb.box((4.55, 2.2, 0.85), (0.08, 1.0, 0.9), M['darkwood'])                                    # headboard
        mb.box((3.25, 2.2, 0.72), (0.5, 0.8, 0.12), M['plaster'])                                    # pillow
        mb.box((4.55, -1.0, 1.0), (0.8, 1.4, 2.0), M['darkwood'])                                     # wardrobe
        mb.box((4.14, -1.0, 1.0), (0.04, 0.02, 1.8), M['iron'])
        mb.box((2.2, 0.0, 0.05), (2.4, 1.6, 0.03), M['cloth'])                                       # rug
        mb.box((1.2, -2.7, 0.4), (0.9, 0.9, 0.8), M['wood'], rot=(0, 0, RAD(25)))                    # toppled crate
        mb.box((1.9, -1.2, 0.12), (0.45, 0.45, 0.04), M['wood'], rot=(0, RAD(70), RAD(30)))          # overturned chair seat
        for dx, dy in ((-0.15, -0.15), (0.15, 0.15)):
            mb.box((1.9 + dx, -1.2 + dy, 0.22), (0.04, 0.04, 0.35), M['wood'], rot=(0, RAD(70), 0))
        # fireplace hearth cut into the stone wall surface
        mb.box((X0 + 0.58, -2.0, 0.8), (0.2, 0.5, 1.6), M['stone'])
    part('Furniture', 'Root', ground_furniture)

    def upper_furniture(mb):
        mb.box((-2.2, -2.2, ZS + 0.25), (1.9, 0.95, 0.12), M['darkwood'])                           # iron-framed bed on the upper floor
        mb.box((-2.2, -2.2, ZS + 0.42), (1.8, 0.85, 0.2), M['cloth'])
        mb.box((-3.8, -2.4, ZS + 0.5), (0.8, 0.9, 1.0), M['wood'])                                   # trunk
        mb.box((-1.0, 2.6, ZS + 0.35), (1.0, 0.6, 0.7), M['darkwood'])                               # chest
    part('Furniture_Upper', 'Root', upper_furniture)

    def rubble(mb):
        for (cx, cy, r, n) in ((3.6, 1.2, 1.6, 18), (4.1, -0.6, 1.2, 14), (3.0, 2.6, 1.1, 10), (-1.0, 4.4, 1.0, 8), (-5.6, -0.5, 0.9, 7), (0.0, -4.4, 1.2, 9)):
            for _ in range(n):
                a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(0, r)
                s = rnd.uniform(0.12, 0.55)
                mb.box((cx + d * math.cos(a), cy + d * math.sin(a), s * 0.4 + max(0, r - d) * 0.18), (s, s * rnd.uniform(0.7, 1.3), s * 0.8), M['rubble'] if rnd.random() < 0.6 else M['brick'],
                       rot=(rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), rnd.uniform(0, 3)))
        for k in range(5):                                                                          # fallen timbers and loose tiles inside
            mb.box((2.2 + rnd.uniform(-1.6, 1.6), 0.6 + rnd.uniform(-1.8, 1.8), 0.2 + 0.2 * k * 0.1), (rnd.uniform(1.2, 2.2), 0.12, 0.12), M['darkwood'],
                   rot=(rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(0, 3.1)))
        for k in range(10):
            mb.box((3.0 + rnd.uniform(-1.6, 1.4), 0.4 + rnd.uniform(-2.6, 2.4), 0.30), (0.34, 0.24, 0.03), M['tile'], rot=(rnd.uniform(-0.3, 0.3), 0, rnd.uniform(0, 3)))
    part('Rubble', 'Root', rubble)

    # --- doors and shutters (separate animated parts)
    def door(name, bone, hx, hy, w, thick, axis_w):
        def f(mb):
            if axis_w == 'x':
                mb.box((hx + w / 2, hy, DOORH / 2), (w - 0.04, thick, DOORH - 0.04), M['wood'])
                for k in range(3): mb.box((hx + w / 2, hy - thick * 0.8, 0.45 + k * 0.6), (w - 0.1, 0.03, 0.10), M['darkwood'])    # cross-battens
                mb.box((hx + w - 0.12, hy - thick, 1.0), (0.04, 0.06, 0.04), M['iron'])
            else:
                mb.box((hx, hy + w / 2, DOORH / 2), (thick, w - 0.04, DOORH - 0.04), M['wood'])
                for k in range(3): mb.box((hx - thick * 0.8, hy + w / 2, 0.45 + k * 0.6), (0.03, w - 0.1, 0.10), M['darkwood'])
        part(name, bone, f)
    door('Door_Front', 'Door_Front', -1.975, Y0 + 0.15, 0.95, 0.07, 'x')
    door('Door_Back', 'Door_Back', 2.0, Y1 - 0.15, 0.95, 0.07, 'x')
    door('Door_Inner', 'Door_Inner', 0.0, 0.1, 0.95, 0.06, 'y')

    def shutter(name, bone, hx, hy, w, side):
        def f(mb):
            mb.box((hx + side * w / 2, hy, 1.55), (w, 0.05, 1.3), M['wood'])
            for k in range(4): mb.box((hx + side * w / 2, hy - 0.04, 0.95 + k * 0.33), (w - 0.02, 0.02, 0.05), M['darkwood'])
        part(name, bone, f)
    shutter('Shutter_Front_L', 'Shutter_Front_L', 1.5, Y0 - 0.02, 0.45, 1); shutter('Shutter_Front_R', 'Shutter_Front_R', 2.4, Y0 - 0.02, 0.45, -1)

    ad = bpy.data.armatures.new('Farmhouse_Rig'); arm = bpy.data.objects.new('Farmhouse_Rig', ad)
    col.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    def bone(n, h, t, p='Root'):
        b = ad.edit_bones.new(n); b.head = h; b.tail = t
        if p: b.parent = ad.edit_bones[p]
    bone('Root', (0, 0, 0), (0, 0.5, 0), None)
    bone('Door_Front', (-1.975, Y0 + 0.15, 0), (-1.975, Y0 + 0.65, 0)); bone('Door_Back', (2.0, Y1 - 0.15, 0), (2.0, Y1 + 0.35, 0))
    bone('Door_Inner', (0.0, 0.1, 0), (0.0, 0.6, 0))
    bone('Shutter_Front_L', (1.5, Y0 - 0.02, 0), (1.5, Y0 + 0.4, 0)); bone('Shutter_Front_R', (2.4, Y0 - 0.02, 0), (2.4, Y0 + 0.4, 0))
    bpy.ops.object.mode_set(mode='OBJECT')
    meshes = []
    for name, (o, bn) in parts.items():
        o.vertex_groups.new(name=bn).add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = arm; o.parent = arm; meshes.append(o)
    att = [L.empty(n, p, parent=arm, col=col) for n, p in (('ATT_Spawn_Front_Door', (-1.5, -4.2, 0.0)), ('ATT_Spawn_Back_Door', (2.5, 4.2, 0.0)), ('ATT_Cover_Window_Front', (1.95, Y0 + 0.4, 1.0)),
          ('ATT_Sniper_Upper_Window', (1.95, Y0 + 0.4, ZS + 1.0)), ('ATT_Cover_Rubble_E', (3.6, 1.2, 0.5)), ('ATT_Interior_Light_Kitchen', (-2.5, 0.0, 2.2)), ('ATT_Interior_Light_Living', (2.5, 0.0, 2.2)),
          ('ATT_Smoke_Chimney', (X0 + 0.5, 0.0, ZS + 4.7)), ('ATT_Loot_Dresser', (-4.2, -2.6, 1.3)), ('ATT_Loot_Wardrobe', (4.4, -1.0, 1.0)))]
    colb = []
    for i, (ctr, sz) in enumerate(colliders):
        colb.append(L.collision_box(f'COL_{i:02d}', ctr, sz, parent=arm, col=col))
    bpy.context.view_layer.update()
    L.bake_vertex_ao(meshes, samples=10, max_dist=0.9, strength=0.85)

    arm.animation_data_create()
    def new_action(name, end):
        a = bpy.data.actions.new(name); arm.animation_data.action = a; a.frame_start, a.frame_end = 0, end
        for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    def keyb(n, f, rot=(0, 0, 0)):
        pb = arm.pose.bones[n]; pb.rotation_quaternion = Euler((RAD(rot[0]), RAD(rot[1]), RAD(rot[2]))).to_quaternion()
        pb.keyframe_insert('rotation_quaternion', frame=f); pb.location = (0, 0, 0); pb.keyframe_insert('location', frame=f)
    def rest(f):
        for pb in arm.pose.bones: keyb(pb.name, f)
    for nm, bn, a in (('Door_Front_Open', 'Door_Front', 100), ('Door_Back_Open', 'Door_Back', -100), ('Door_Inner_Open', 'Door_Inner', 100)):
        new_action(nm, 24); rest(0)
        for f, v in ((0, 0), (12, a), (24, 0)): keyb(bn, f, rot=(0, 0, v))
    new_action('Shutters_Open', 24); rest(0)
    for f, v in ((0, 0), (24, 100)): keyb('Shutter_Front_L', f, rot=(0, 0, v)); keyb('Shutter_Front_R', f, rot=(0, 0, -v))
    arm.animation_data.action = None
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    L.export_fbx(os.path.join(OUT, 'Ruined_Farmhouse.fbx'), [arm] + meshes + att + colb, with_anim=True)
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print('TRIANGLES', L.triangle_count(meshes), 'COLLIDERS', len(colb), 'BOUNDS', tuple(round(v, 3) for v in (mx - mn)), 'z', round(mn.z, 2), round(mx.z, 2))
    if preview:
        for c in colb: c.hide_render = True
        L.render_preview(os.path.join(OUT, 'previews', 'farmhouse.png'), meshes, size=(1000, 640),
                         views=(('front3q', (-0.8, -1, 0.7)), ('rear3q', (0.9, 1, 0.8)), ('top', (0.01, -0.2, 1.6))), dist_mult=2.0)


if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
    main('--preview' in sys.argv)
