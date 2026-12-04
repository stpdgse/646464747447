"""SMS Emden (1908 Dresden-class light cruiser, Germany). +Y bow, +X starboard, Z up, waterline z=0, origin amidships.
Run: python -I build_emden.py [--preview]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
import wwi_lib as L  # noqa: E402
OUT = os.path.join(HERE, 'export'); TEXD = os.path.join(OUT, 'textures'); RAD = math.radians
LOA, BEAM = 118.3, 13.5


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


def main(preview=False):
    L.reset_scene(); os.makedirs(TEXD, exist_ok=True)
    col = L.collection('Emden')
    mk = lambda n, rgb, r=0.8, met=0.0, **k: L.make_material('M_' + n, L.make_texture('t_' + n, rgb, TEXD, **k), roughness=r, metallic=met)
    M = {'grey': mk('em_grey', (120, 124, 126), pattern='metal', grime=0.9, mud=0.1, wear=0.7, seed=161),
         'dark': mk('em_dark', (62, 66, 68), pattern='metal', grime=0.9, wear=0.6, seed=162),
         'deck': mk('em_deck', (112, 92, 64), pattern='wood', grime=0.8, seed=163),
         'steel': mk('em_steel', (84, 86, 84), r=0.5, met=0.5, pattern='metal', grime=0.7, wear=0.6, seed=164),
         'black': mk('em_black', (30, 30, 30), pattern='metal', grime=0.8, seed=165),
         'brass': mk('em_brass', (150, 120, 60), r=0.5, met=0.5, pattern='metal', grime=0.6, wear=0.5, seed=166),
         'red': mk('em_red', (112, 42, 36), pattern='metal', grime=0.9, seed=167),
         'wood': mk('em_wood', (110, 82, 52), pattern='wood', grime=0.8, seed=168)}
    parts = {}
    def part(name, bone, fn):
        mb = L.MeshBuilder(name); fn(mb); parts[name] = (mb.build(col), bone)
    h = LOA / 2
    S = h / 47.55
    ST0 = [(47.55, 0.15, -0.60, 3.7), (46.05, 1.00, -1.60, 3.6), (43.55, 2.00, -2.50, 3.4), (37.55, 3.40, -3.30, 3.2), (29.55, 4.20, -3.60, 3.0),
           (17.55, 4.50, -3.60, 2.8), (0, 4.50, -3.60, 2.7), (-20, 4.50, -3.60, 2.6), (-34, 4.25, -3.50, 2.55), (-42, 3.20, -2.90, 2.5), (-46.05, 2.40, -2.20, 2.5), (-47.55, 1.80, -1.90, 2.5)]
    ST = [(y * S, rx * 1.41, zb * 1.5, zd * 1.25) for y, rx, zb, zd in ST0]
    def hull(mb):
        rings = []
        for y, rx, zb, zd in ST:
            zc = -0.7; rz = zc - zb; pts = []
            for a in range(180, 361, 20):                                            # keel half, port->starboard along the bottom
                pts.append(V(rx * math.cos(RAD(a)), y, zc + rz * math.sin(RAD(a))))
            for t in (0.5, 1.0):                                                     # flared starboard side up to the deck edge
                pts.append(V(rx * (1 + 0.05 * t), y, zc + t * (zd - zc)))
            for t in (1.0, 0.5):
                pts.append(V(-rx * (1 + 0.05 * t), y, zc + t * (zd - zc)))
            rings.append(pts[:-0] if False else pts)
        # reorder: bottom port->starboard, starboard up, then port down => close ring (pts is already in loop order if port side is appended top->mid)
        mb.tube_ring_frame(rings, M['grey'], flat=False)
        mb.box((0, -0.5, -4.7), (0.12, 80.0, 1.2), M['dark'])                        # keel / bilge keels
        for sx in (-1, 1):
            mb.box((sx * 6.3, -8.0, -4.0), (0.08, 44.0, 0.5), M['dark'])
    part('Hull', 'Root', hull)
    DZ = 3.4
    def deck(mb):
        mb.box((0, 0.0, DZ), (11.6, 112.0, 0.08), M['deck'])
        for sx in (-1, 1):
            mb.box((sx * 6.4, 0.0, DZ + 0.5), (0.07, 108.0, 1.0), M['grey'])
            for k in range(48): mb.box((sx * 6.37, -52 + k * 2.2, DZ + 0.5), (0.06, 0.06, 1.0), M['dark'])
        mb.cylinder(V(0, 54.0, DZ), V(0, 54.0, DZ + 0.5), 0.6, 0.5, M['dark'], 10)
        for sx in (-1, 1):
            mb.cylinder(V(sx * 1.0, 50.0, DZ), V(sx * 1.0, 50.0, DZ + 0.5), 0.25, 0.22, M['steel'], 8)
        for k in range(8):
            mb.cylinder(V(0, 30.0 - k * 3.0, DZ + 0.2), V(0, 30.0 - k * 3.0, DZ + 0.6), 0.18, 0.18, M['steel'], 6)
    part('Deck', 'Root', deck)
    def bridge(mb):
        mb.box((0, 34.0, DZ + 1.6), (7.0, 9.0, 3.2), M['grey'])
        mb.box((0, 34.2, DZ + 3.4), (8.0, 7.0, 0.4), M['grey'])
        mb.box((0, 37.5, DZ + 4.0), (7.0, 0.12, 1.2), M['grey'])
        mb.box((0, 34.0, DZ + 4.4), (5.0, 4.0, 1.6), M['grey'])                              # chart house
        mb.cylinder(V(0, 31.0, DZ + 4.6), V(0, 31.0, DZ + 5.4), 0.7, 0.6, M['dark'], 12)    # conning tower/director
        for sx in (-1, 1):
            mb.box((sx * 4.3, 34.0, DZ + 3.7), (1.8, 4.0, 0.08), M['deck'])
            for k in range(4): mb.box((sx * 3.52, 31.0 + k * 2.2, DZ + 1.7), (0.02, 1.1, 0.8), M['black'])
        mb.box((0, -13.0, DZ + 1.3), (5.5, 7.0, 2.6), M['grey'])                              # after deckhouse
        mb.box((0, -30.0, DZ + 0.9), (6.0, 6.0, 1.8), M['grey'])
    part('Bridge', 'Root', bridge)
    def mast(mb):
        mb.cylinder(V(0, 28.0, DZ + 4.0), V(0, 28.0, 31.0), 0.30, 0.15, M['wood'], 8)       # fore pole mast
        mb.box((0, 28.0, 22.0), (3.0, 0.12, 0.12), M['wood']); mb.box((0, 28.0, 17.0), (1.6, 0.12, 0.12), M['wood'])
        mb.cylinder(V(0, 28.0, 31.0), V(0, 28.0, 34.0), 0.06, 0.03, M['steel'], 5)
        mb.box((0, 28.0, 14.0), (1.8, 1.8, 0.8), M['grey'])                                  # fighting top
        mb.cylinder(V(0, -33.0, DZ + 1.8), V(0, -33.0, 24.0), 0.25, 0.12, M['wood'], 8)     # main pole mast
        mb.box((0, -33.0, 18.0), (2.6, 0.12, 0.12), M['wood'])
        for k in range(2): mb.cylinder(V(0, 28.0, 30.0), V((-1) ** k * 2.5, 22.0, DZ + 5.0), 0.03, 0.03, M['steel'], 4)
    part('Masts', 'Root', mast)
    def funnels(mb):
        for yy, hh in ((20.0, 11.5), (3.0, 11.5), (-14.0, 11.0)):                            # three funnels (cited)
            mb.cylinder(V(0, yy, DZ), V(0, yy, DZ + hh), 2.5, 2.2, M['dark'], 20, scale_xz=(1.0, 1.05))
            mb.cylinder(V(0, yy, DZ + hh - 0.8), V(0, yy, DZ + hh + 0.1), 2.25, 2.25, M['black'], 20)
            for sx in (-1, 1): mb.box((sx * 2.3, yy, DZ + 5.0), (0.06, 0.06, 5.0), M['steel'])
        mb.box((0, 11.0, DZ + 1.0), (7.0, 10.0, 2.0), M['grey'])                              # boiler casing
        for yy in (-3.0, -23.0):
            for sx in (-1, 1): mb.box((sx * 5.0, yy, DZ + 1.7), (1.7, 5.0, 0.9), M['wood'])   # boats
    part('Funnels', 'Root', funnels)
    # 10 x 10.5 cm SK L/40 single mounts: 2 forecastle, 3 + 3 broadside, 2 aft (cited layout)
    GUNS = {'F1': (-1.8, 43.0, DZ), 'F2': (1.8, 43.0, DZ), 'P1': (-5.3, 24.0, DZ), 'P2': (-5.3, 8.0, DZ), 'P3': (-5.3, -8.0, DZ),
            'S1': (5.3, 24.0, DZ), 'S2': (5.3, 8.0, DZ), 'S3': (5.3, -8.0, DZ), 'A1': (-1.8, -45.0, DZ), 'A2': (1.8, -45.0, DZ)}
    for k, (cx, cy, cz) in GUNS.items():
        def base(mb, cx=cx, cy=cy, cz=cz): mb.cylinder(V(cx, cy, cz), V(cx, cy, cz + 0.25), 0.55, 0.55, M['dark'], 12)
        part('Gun_Base_' + k, 'Root', base)
        yaw = 0.0 if k[0] in 'FA' else (-1.0 if k[0] == 'P' else 1.0)
        def turn(mb, cx=cx, cy=cy, cz=cz):
            mb.box((cx, cy, cz + 0.65), (1.1, 0.9, 0.80), M['grey']); mb.box((cx, cy + 0.45, cz + 0.85), (1.15, 0.06, 0.80), M['grey'])
        part('Gun_Mount_' + k, 'Turn_' + k, turn)
        def barrel(mb, cx=cx, cy=cy, cz=cz):
            mb.cylinder(V(cx, cy - 0.2, cz + 0.85), V(cx, cy + 3.8, cz + 0.85), 0.07, 0.05, M['steel'], 10)     # 10.5 cm L/40 = 4.2 m total length with breech
            mb.box((cx, cy - 0.1, cz + 0.85), (0.22, 0.4, 0.24), M['steel'])
        part('Gun_Barrel_' + k, 'Barrel_' + k, barrel)
    def small(mb):                                                                       # 8 x 5.2 cm SK L/55 single mounts (positions estimated)
        for sx in (-1, 1):
            for yy in (36.0, 16.0, -4.0, -22.0):
                mb.cylinder(V(sx * 5.5, yy, DZ + 0.6), V(sx * 5.5, yy, DZ + 0.95), 0.25, 0.22, M['dark'], 8)
                mb.cylinder(V(sx * 5.5, yy, DZ + 1.0), V(sx * 5.5, yy + 1.6, DZ + 1.0), 0.03, 0.025, M['steel'], 6)
    part('Secondary_52cm', 'Root', small)
    def ports(mb):                                                                       # submerged 45 cm torpedo tube ports
        for sx in (-1, 1): mb.cylinder(V(sx * 6.5, 28.0, -2.2), V(sx * 6.7, 28.0, -2.2), 0.3, 0.3, M['black'], 10)
    part('Torpedo_Ports', 'Root', ports)
    def rudder(mb): mb.box((0, -h + 0.6, -2.6), (0.18, 3.0, 4.2), M['dark'])
    part('Rudder', 'Rudder', rudder)
    for sx, nm in ((-1, 'Propeller_L'), (1, 'Propeller_R')):
        def prop(mb, sx=sx):
            c = V(sx * 3.0, -h + 4.5, -3.6)
            mb.cylinder(c + V(0, 0.5, 0), c + V(0, -0.5, 0), 0.30, 0.14, M['brass'], 8)
            for k in range(3):
                a = RAD(120 * k + 20)
                mb.cylinder(c, c + V(2.0 * math.cos(a), 0, 2.0 * math.sin(a)), 0.10, 0.05, M['brass'], 6)
                mb.box((c.x + 1.5 * math.cos(a), c.y, c.z + 1.5 * math.sin(a)), (0.9, 0.08, 0.6), M['brass'], rot=(0, -a, 0))
        part(nm, nm, prop)
        part('Shaft_Bracket_' + ('L' if sx < 0 else 'R'), 'Root', lambda mb, sx=sx: mb.cylinder(V(sx * 3.0, -h + 12.0, -3.2), V(sx * 3.0, -h + 5.0, -3.6), 0.18, 0.18, M['steel'], 8))

    ad = bpy.data.armatures.new('Emden_Rig'); arm = bpy.data.objects.new('Emden_Rig', ad)
    col.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    def bone(n, hd, tl, p='Root'):
        b = ad.edit_bones.new(n); b.head = hd; b.tail = tl
        if p: b.parent = ad.edit_bones[p]
    bone('Root', (0, 0, 0), (0, 2, 0), None)
    for k, (cx, cy, cz) in GUNS.items():
        bone('Turn_' + k, (cx, cy, cz), (cx, cy + 0.5, cz)); bone('Barrel_' + k, (cx, cy, cz + 0.85), (cx, cy + 0.5, cz + 0.85), 'Turn_' + k)
    bone('Rudder', (0, -h + 1.2, -2.6), (0, -h + 1.7, -2.6))
    bone('Propeller_L', (-3.0, -h + 4.5, -3.6), (-3.0, -h + 5.0, -3.6)); bone('Propeller_R', (3.0, -h + 4.5, -3.6), (3.0, -h + 5.0, -3.6))
    bpy.ops.object.mode_set(mode='OBJECT')
    meshes = []
    for name, (o, bn) in parts.items():
        o.vertex_groups.new(name=bn).add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = arm; o.parent = arm; meshes.append(o)
    att = [L.empty(n, p, parent=arm, col=col) for n, p in (('ATT_Muzzle_F1', (-1.8, 46.8, DZ + 0.85)), ('ATT_Muzzle_F2', (1.8, 46.8, DZ + 0.85)), ('ATT_Muzzle_A1', (-1.8, -41.2, DZ + 0.85)), ('ATT_Muzzle_A2', (1.8, -41.2, DZ + 0.85)),
          ('ATT_Bridge_Crew', (0, 34.0, DZ + 5.0)), ('ATT_Lookout', (0, 28.0, 14.0)), ('ATT_Torpedo_Fire_P', (-6.7, 28.0, -2.2)), ('ATT_Torpedo_Fire_S', (6.7, 28.0, -2.2)),
          ('ATT_Wake_Stern', (0, -h - 0.5, 0)), ('ATT_Bow_Wave', (0, h, 0.3)), ('ATT_Funnel_Smoke_1', (0, 20.0, DZ + 11.6)), ('ATT_Funnel_Smoke_2', (0, 3.0, DZ + 11.6)), ('ATT_Funnel_Smoke_3', (0, -14.0, DZ + 11.1)),
          ('ATT_Boat_Davit_P', (-5.0, -3.0, DZ + 1.8)), ('ATT_Boat_Davit_S', (5.0, -3.0, DZ + 1.8)), ('ATT_Anchor', (0, 54.0, DZ + 0.5)))]
    colb = L.collision_box('COL_Hull', (0, 0, -0.3), (BEAM, LOA, 8.5), parent=arm, col=col)
    bpy.context.view_layer.update()
    L.bake_vertex_ao(meshes, samples=6, max_dist=2.5, strength=0.8)
    arm.animation_data_create()
    def new_action(name, end):
        a = bpy.data.actions.new(name); arm.animation_data.action = a; a.frame_start, a.frame_end = 0, end
        for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    def keyb(n, f, rot=(0, 0, 0), loc=(0, 0, 0)):
        pb = arm.pose.bones[n]; pb.rotation_quaternion = Euler((RAD(rot[0]), RAD(rot[1]), RAD(rot[2]))).to_quaternion(); pb.location = loc
        pb.keyframe_insert('rotation_quaternion', frame=f); pb.keyframe_insert('location', frame=f)
    def rest(f):
        for pb in arm.pose.bones: keyb(pb.name, f)
    new_action('Prop_Spin', 8); rest(0)
    for f in range(0, 9, 2): keyb('Propeller_L', f, rot=(0, f * 45, 0)); keyb('Propeller_R', f, rot=(0, -f * 45, 0))
    for nm, a in (('Rudder_Left', 35), ('Rudder_Right', -35)):
        new_action(nm, 20); rest(0)
        for f, v in ((0, 0), (10, a), (20, 0)): keyb('Rudder', f, rot=(0, 0, v))
    for nm, a in (('Guns_Traverse_Left', 60), ('Guns_Traverse_Right', -60)):
        new_action(nm, 40); rest(0)
        for f, v in ((0, 0), (20, a), (40, 0)):
            for k in GUNS: keyb('Turn_' + k, f, rot=(0, 0, v))
    new_action('Guns_Elevate', 30); rest(0)
    for f, v in ((0, 0), (15, -25), (30, 0)):
        for k in GUNS: keyb('Barrel_' + k, f, rot=(v, 0, 0))
    new_action('Guns_Recoil', 10); rest(0)
    for f, y in ((0, 0), (1, -0.25), (10, 0)):
        for k in GUNS: keyb('Barrel_' + k, f, loc=(0, y, 0))
    arm.animation_data.action = None
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    L.export_fbx(os.path.join(OUT, 'SMS_Emden.fbx'), [arm] + meshes + att + [colb], with_anim=True)
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print('TRIANGLES', L.triangle_count(meshes), 'BOUNDS', tuple(round(v, 3) for v in (mx - mn)), 'z', round(mn.z, 2), round(mx.z, 2))
    if preview:
        colb.hide_render = True
        L.render_preview(os.path.join(OUT, 'previews', 'emden.png'), meshes, size=(1100, 420), views=(('side', (1, 0.0, 0.08)), ('front3q', (-0.6, 1, 0.45))), dist_mult=2.0)


if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
    main('--preview' in sys.argv)
