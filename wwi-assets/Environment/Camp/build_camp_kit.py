"""WWI rear-area camp kit: Nissen hut (enterable), bell tent, shell stack, field cooker, stretcher, signpost.
Run: /opt/venvs/wwi/bin/python -I build_camp_kit.py [--preview]   Output: export/*.fbx (1 unit = 1 m, ground z=0, +Y front)"""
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
    def m(key, rgb, rough=0.9, metal=0.0, **kw):
        return L.make_material('M_' + key, L.make_texture('t_' + key, rgb, TEXD, **kw), roughness=rough, metallic=metal)
    return {'tin': m('cp_tin', (112, 108, 96), 0.7, 0.3, pattern='metal', grime=0.9, mud=0.5, streak=0.8, wear=0.5, seed=181),
            'wood': m('cp_wood', (118, 90, 60), pattern='wood', grime=0.8, mud=0.6, seed=182),
            'plank': m('cp_plank', (130, 104, 72), pattern='plywood', grime=0.8, mud=0.5, seed=183),
            'canvas': m('cp_canvas', (138, 128, 100), pattern='canvas', grime=0.85, mud=0.6, streak=0.5, seed=184),
            'steel': m('cp_steel', (76, 76, 72), 0.6, 0.5, pattern='metal', grime=0.8, wear=0.5, seed=185),
            'brass': m('cp_brass', (146, 120, 66), 0.5, 0.6, pattern='metal', grime=0.6, seed=186),
            'green': m('cp_green', (84, 92, 70), pattern='metal', grime=0.9, mud=0.5, seed=187),
            'rope': m('cp_rope', (120, 104, 76), pattern='canvas', grime=0.8, seed=188),
            'earth': m('cp_earth', (96, 82, 64), 0.95, 0.0, pattern=None, grime=0.9, mud=0.9, seed=189)}


def finish(name, mb, cols, atts, preview, col, mods=()):
    ob = mb.build(col); objs = [ob]
    L.bake_vertex_ao(objs, samples=10, max_dist=0.8, strength=0.85)
    cb = [L.collision_box(n, c, s, col=col) for n, c, s in cols]
    ae = [L.empty(n, p, col=col) for n, p in atts]
    L.export_fbx(os.path.join(OUT, name + '.fbx'), objs + cb + ae, with_anim=False)
    print(f'{name}: TRIANGLES {L.triangle_count(objs)} colliders {len(cb)} sockets {len(ae)}')
    if preview:
        for c in cb: c.hide_render = True
        os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
        L.render_preview(os.path.join(OUT, 'previews', name + '.png'), objs, size=(700, 500), views=(('q34', (0.9, -0.8, 0.6)),), dist_mult=2.3)


def new(name):
    L.reset_scene(); return L.collection(name), mats(), L.MeshBuilder(name)


def nissen(preview):
    col, M, mb = new('nissen_hut')
    SPAN, LEN, RX, RZ, CZ = 4.88, 11.13, 2.44, 1.95, 0.55          # 16 ft span, 6 bays (36 ft 6.5 in); RZ/CZ est.
    arc = [math.radians(a) for a in range(-15, 196, 15)]
    def ring(y, k=1.0):
        return [V(k * RX * math.cos(a), y, CZ + k * RZ * math.sin(a)) for a in arc]
    ys = [-LEN / 2 + i * LEN / 6 for i in range(7)]
    mb.tube_ring_frame([ring(y) for y in ys], M['tin'], flat=False, closed_ring=False, double_sided=True)
    for y in ys:                                                                  # arched ribs (corrugation emphasised per bay)
        for a in arc[::1]:
            mb.box((RX * 1.01 * math.cos(a), y, CZ + RZ * 1.01 * math.sin(a)), (0.05, 0.06, 0.05), M['steel'], rot=(0, -a + math.pi / 2, 0))
    mb.box((0, 0, 0.04), (SPAN, LEN, 0.08), M['plank'])                             # timber floor
    for y, sg in ((-LEN / 2, -1), (LEN / 2, 1)):                                    # gable ends: boarded, with door/window
        for k in range(10):
            x = -RX + 0.24 + k * 0.48
            h = CZ + RZ * math.sqrt(max(0.0, 1 - (x / RX) ** 2))
            if h > 0.1: mb.box((x, y, h / 2), (0.46, 0.05, h), M['plank'])
    mb.box((0.0, LEN / 2 + 0.03, 1.0), (0.95, 0.04, 2.0), M['wood'])                # front door
    mb.box((0.0, LEN / 2 + 0.06, 1.0), (0.80, 0.02, 1.8), M['green'])
    mb.box((0.35, LEN / 2 + 0.09, 1.0), (0.07, 0.03, 0.07), M['brass'])
    for sx in (-1, 1): mb.box((sx * 1.4, LEN / 2 + 0.04, 1.4), (0.55, 0.04, 0.55), M['steel'])      # gable windows (dark)
    mb.cylinder(V(1.4, -LEN / 2 - 0.2, 0.2), V(1.4, -LEN / 2 - 0.2, 3.0), 0.09, 0.08, M['steel'], 8)  # stove flue at rear
    for sx in (-1, 1):
        for y in (-3.6, 0.0, 3.6): mb.box((sx * 1.45, y, 0.65), (0.04, 0.9, 0.55), M['canvas'])      # (dark) side window panels inside? decorative
    finish('nissen_hut', mb, [('COL_Hut', (0, 0, 1.35), (SPAN, LEN, 2.7))], [('ATT_Door', (0, LEN / 2 + 0.5, 0.0)), ('ATT_Interior_Light', (0, 0, 2.3))], preview, col)


def bell_tent(preview):
    col, M, mb = new('bell_tent')
    R, H = 2.35, 3.2                                                                    # estimates
    N = 16
    rings = []
    for z, r in ((0.0, R), (0.5, R * 0.97), (1.2, R * 0.78), (2.2, R * 0.38), (H, 0.05)):
        rings.append([V(r * math.cos(2 * math.pi * i / N), r * math.sin(2 * math.pi * i / N), z) for i in range(N)])
    mb.tube_ring_frame(rings, M['canvas'], flat=False)
    mb.cylinder(V(0, 0, 0), V(0, 0, H + 0.45), 0.05, 0.04, M['wood'], 8)               # centre pole through apex
    mb.cylinder(V(0, 0, H), V(0, 0, H + 0.12), 0.09, 0.02, M['brass'], 8)
    for i in range(N):
        a = 2 * math.pi * i / N
        mb.cylinder(V((R + 0.3) * math.cos(a), (R + 0.3) * math.sin(a), 0.0), V((R + 0.9) * math.cos(a), (R + 0.9) * math.sin(a), 0.0), 0.012, 0.012, M['rope'], 4)
        mb.cylinder(V((R + 0.9) * math.cos(a), (R + 0.9) * math.sin(a), 0.0), V((R + 0.9) * math.cos(a), (R + 0.9) * math.sin(a), 0.3), 0.025, 0.02, M['wood'], 5)  # pegs
    mb.box((0, -R * 0.97, 0.9), (0.9, 0.04, 1.8), M['green'])
    finish('bell_tent', mb, [('COL_Tent', (0, 0, 1.4), (4.7, 4.7, 2.8))], [('ATT_Door', (0, -R - 0.3, 0.0))], preview, col)


def shell_stack(preview):
    col, M, mb = new('shell_stack')
    mb.box((0, 0, 0.06), (1.4, 1.0, 0.12), M['wood'])                                   # pallet/dunnage
    for row, n in enumerate((6, 5, 4, 3, 2)):                                           # pyramid of 18-pdr rounds (84 mm dia, ~0.4 m long)
        for k in range(n):
            x = (k - (n - 1) / 2) * 0.095
            for y in (-0.22, 0.22):
                mb.cylinder(V(x, y - 0.20, 0.12 + 0.045 + row * 0.082), V(x, y + 0.20, 0.12 + 0.045 + row * 0.082), 0.042, 0.042, M['brass'], 8)
                mb.cylinder(V(x, y + 0.20, 0.12 + 0.045 + row * 0.082), V(x, y + 0.26, 0.12 + 0.045 + row * 0.082), 0.042, 0.025, M['green'], 8)
    mb.box((0.0, 0.0, 0.62), (0.9, 0.05, 0.02), M['wood'])
    finish('shell_stack', mb, [('COL_Stack', (0, 0, 0.35), (1.4, 1.0, 0.7))], [], preview, col)


def field_cooker(preview):
    col, M, mb = new('field_cooker')
    mb.box((0, 0, 0.95), (0.85, 1.5, 0.75), M['green'])                                 # boiler box
    mb.cylinder(V(0, 0.2, 1.3), V(0, 0.2, 2.3), 0.12, 0.10, M['steel'], 10)             # chimney
    mb.box((0, -0.15, 1.35), (0.85, 0.9, 0.06), M['steel'])                             # lid
    mb.cylinder(V(0, -0.15, 1.38), V(0, -0.15, 1.46), 0.12, 0.12, M['brass'], 10)
    for sx in (-1, 1):
        mb.cylinder(V(sx * 0.50, 0, 0.40), V(sx * 0.58, 0, 0.40), 0.40, 0.40, M['wood'], 16)
        mb.cylinder(V(sx * 0.50, 0, 0.40), V(sx * 0.58, 0, 0.40), 0.43, 0.43, M['steel'], 16)
    mb.cylinder(V(-0.5, 0, 0.40), V(0.5, 0, 0.40), 0.03, 0.03, M['steel'], 6)
    mb.cylinder(V(0, 0.75, 0.6), V(0, 1.9, 0.5), 0.04, 0.04, M['steel'], 6)             # drawbar
    mb.box((0, -0.8, 0.7), (0.5, 0.3, 0.3), M['green'])                                 # fire-door box
    finish('field_cooker', mb, [('COL_Cooker', (0, 0.2, 1.1), (1.2, 2.8, 2.3))], [('ATT_Smoke', (0, 0.2, 2.3)), ('ATT_Tow', (0, 1.9, 0.5))], preview, col)


def stretcher(preview):
    col, M, mb = new('stretcher')
    for sx in (-1, 1): mb.box((sx * 0.28, 0, 0.17), (0.04, 2.2, 0.04), M['wood'])      # poles
    mb.box((0, 0, 0.16), (0.52, 1.9, 0.015), M['canvas'])
    for sx in (-1, 1):
        for y in (-0.95, 0.95):
            mb.box((sx * 0.28, y, 0.09), (0.04, 0.04, 0.18), M['wood'])
    for y in (-1.15, 1.15): mb.box((0, y, 0.17), (0.64, 0.05, 0.03), M['wood'])
    finish('stretcher', mb, [('COL_S', (0, 0, 0.15), (0.7, 2.3, 0.3))], [], preview, col)


def signpost(preview):
    col, M, mb = new('signpost')
    mb.box((0, 0, 1.2), (0.10, 0.10, 2.4), M['wood'])
    for z, ang, w in ((2.1, 8, 0.9), (1.75, -6, 0.75), (1.45, 3, 0.65)):
        mb.box((w / 2 - 0.05, -0.07, z), (w, 0.03, 0.18), M['plank'], rot=(0, 0, 0))
        mb.box((w - 0.05, -0.07, z), (0.1, 0.03, 0.18), M['plank'], rot=(0, RAD(ang), 0))
    finish('signpost', mb, [('COL_Post', (0, 0, 1.2), (0.2, 0.2, 2.4))], [], preview, col)


if __name__ == '__main__':
    os.makedirs(TEXD, exist_ok=True)
    pv = '--preview' in sys.argv
    for fn in (nissen, bell_tent, shell_stack, field_cooker, stretcher, signpost): fn(pv)
