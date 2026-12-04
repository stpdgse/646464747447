"""HMS Dreadnought (1906, as completed, c.1915). +Y bow, +X starboard, Z up, waterline z=0, origin amidships.
Run: python -I build_dreadnought.py [--preview]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
import wwi_lib as L  # noqa: E402
OUT = os.path.join(HERE, 'export'); TEXD = os.path.join(OUT, 'textures'); RAD = math.radians
LOA, BEAM, DRAFT = 160.6, 25.0, 9.0
ZD = 5.5                                     # main deck height above the waterline (estimate)


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


def main(preview=False):
    L.reset_scene(); os.makedirs(TEXD, exist_ok=True)
    col = L.collection('Dreadnought')
    mk = lambda n, rgb, r=0.8, met=0.0, **k: L.make_material('M_' + n, L.make_texture('t_' + n, rgb, TEXD, **k), roughness=r, metallic=met)
    M = {'grey': mk('dn_grey', (100, 106, 108), pattern='metal', grime=0.9, mud=0.05, wear=0.7, seed=191),
         'dark': mk('dn_dark', (60, 64, 66), pattern='metal', grime=0.9, wear=0.6, seed=192),
         'red': mk('dn_red', (96, 40, 36), pattern='metal', grime=0.9, seed=193),
         'deck': mk('dn_deck', (116, 96, 66), pattern='wood', grime=0.8, seed=194),
         'steel': mk('dn_steel', (84, 86, 84), r=0.5, met=0.5, pattern='metal', grime=0.7, wear=0.6, seed=195),
         'black': mk('dn_black', (28, 28, 28), pattern='metal', grime=0.8, seed=196),
         'brass': mk('dn_brass', (150, 120, 60), r=0.5, met=0.5, pattern='metal', grime=0.6, wear=0.5, seed=197),
         'buff': mk('dn_buff', (150, 134, 96), pattern='metal', grime=0.9, seed=198),
         'wood': mk('dn_wood', (110, 82, 52), pattern='wood', grime=0.8, seed=199)}
    parts = {}
    def part(name, bone, fn):
        mb = L.MeshBuilder(name); fn(mb); parts[name] = (mb.build(col), bone)
    h = LOA / 2
    ST = [(h, 0.30, -1.5, 8.0), (h - 3, 2.5, -4.0, 7.6), (h - 9, 6.0, -7.0, 6.6), (h - 20, 10.0, -8.7, 6.0), (h - 35, 12.2, -9.0, 5.7),
          (h - 55, 12.5, -9.0, 5.5), (0, 12.5, -9.0, 5.5), (-25, 12.5, -9.0, 5.5), (-45, 12.2, -8.8, 5.5), (-60, 10.8, -8.2, 5.5), (-72, 7.0, -6.5, 5.5), (-h, 3.2, -4.5, 5.5)]
    def hull(mb):
        rings = []
        zc = -2.0
        for y, rx, zb, zd in ST:
            rz = zc - zb; pts = []
            for a in range(180, 361, 20):
                pts.append(V(rx * math.cos(RAD(a)), y, zc + rz * math.sin(RAD(a))))
            for t in (0.5, 1.0):
                pts.append(V(rx * (1 + 0.02 * t), y, zc + t * (zd - zc)))
            for t in (1.0, 0.5):
                pts.append(V(-rx * (1 + 0.02 * t), y, zc + t * (zd - zc)))
            rings.append(pts)
        mb.tube_ring_frame(rings, M['grey'], flat=False)
        mb.box((0, 0, -8.7), (0.3, 100.0, 0.6), M['dark'])
        for sx in (-1, 1):
            mb.box((sx * 11.0, -5.0, -7.0), (0.25, 80.0, 1.2), M['dark'])                # bilge keels
        mb.box((0, 0, 1.2), (25.2, 120.0, 0.4), M['black'])                               # boot-topping band
    part('Hull', 'Root', hull)
    def deck(mb):
        mb.box((0, 0, ZD + 0.02), (24.4, 156.0, 0.10), M['deck'])
        for sx in (-1, 1):
            mb.box((sx * 12.3, 0, ZD + 0.6), (0.12, 150.0, 1.1), M['grey'])               # bulwark
            for k in range(60):
                mb.box((sx * 12.25, -74 + k * 2.5, ZD + 0.6), (0.10, 0.10, 1.1), M['dark'])
        for sy in (60.0, 36.0):
            mb.cylinder(V(0, sy - 12 if sy > 40 else sy + 18, ZD), V(0, sy - 12 if sy > 40 else sy + 18, ZD + 1.0), 1.0, 0.9, M['dark'], 10)   # capstans/windlass
        for sx in (-1, 1):
            mb.cylinder(V(sx * 4.0, h - 8, ZD), V(sx * 4.0, h - 8, ZD + 1.6), 0.7, 0.55, M['steel'], 10)      # hawse/anchor davits
    part('Deck', 'Root', deck)
    FY, AY = 18.0, -10.0                                                                   # funnel centres (estimate: two funnels)
    def bridge(mb):
        mb.box((0, 45.0, ZD + 2.2), (11.0, 13.0, 4.4), M['grey'])                          # forward superstructure
        mb.box((0, 45.5, ZD + 5.0), (9.0, 8.0, 1.5), M['grey'])
        mb.box((0, 46.0, ZD + 6.9), (6.0, 5.0, 2.3), M['grey'])                            # chart house / bridge
        mb.cylinder(V(0, 50.0, ZD + 4.0), V(0, 50.0, ZD + 7.0), 2.0, 1.7, M['steel'], 14)  # armoured conning tower (11 in wall)
        mb.box((0, 49.5, ZD + 8.2), (9.0, 0.3, 1.3), M['grey'])                            # bridge screen
        for sx in (-1, 1):
            mb.box((sx * 5.5, 47.0, ZD + 5.9), (3.0, 7.0, 0.2), M['deck'])                 # bridge wings
            mb.box((sx * 4.8, 22.0, ZD + 3.0), (2.8, 10.0, 3.0), M['grey'])                # waist boat shelters
        mb.box((0, 2.0, ZD + 3.0), (12.0, 20.0, 6.0), M['grey'])                           # boiler/engine casing between funnels
        mb.box((0, -28.0, ZD + 2.0), (8.0, 12.0, 4.0), M['grey'])                          # after superstructure
        for sx in (-1, 1):
            for yy in (42.0, 48.0):
                for k in range(3):
                    mb.box((sx * 5.55, yy + k * 1.5, ZD + 2.5), (0.05, 0.8, 1.0), M['black'])
    part('Superstructure', 'Root', bridge)
    def funnels(mb):
        for fy in (FY, AY):
            mb.cylinder(V(0, fy, ZD + 4.0), V(0, fy, ZD + 20.0), 3.0, 2.7, M['buff'], 20, scale_xz=(0.85, 1.0))
            mb.cylinder(V(0, fy, ZD + 19.4), V(0, fy, ZD + 20.4), 2.75, 2.75, M['black'], 20, scale_xz=(0.85, 1.0))
            for sx in (-1, 1):
                mb.box((sx * 2.0, fy, ZD + 12.0), (0.08, 0.08, 14.0), M['steel'])
    part('Funnels', 'Root', funnels)
    def masts(mb):                                                                         # tripod foremast behind the forward funnel (unverified), pole mainmast aft
        base = V(0, FY - 8.0, ZD + 6.0)
        top = V(0, FY - 7.0, ZD + 33.0)
        mb.cylinder(base + V(0, 0, 0), top, 0.45, 0.25, M['dark'], 10)
        for (dx, dy) in ((-5.5, -3.0), (5.5, -3.0), (0, 5.5)):
            mb.cylinder(V(dx, FY - 8.0 + dy, ZD + 0.5), top - V(0, 0, 8), 0.28, 0.20, M['dark'], 8)
        mb.box((0, FY - 7.5, ZD + 20.0), (6.0, 3.0, 0.3), M['dark'])                       # fore top (platform)
        mb.box((0, FY - 7.5, ZD + 27.0), (4.5, 2.5, 0.3), M['dark'])                       # spotting top
        mb.box((0, FY - 7.5, ZD + 31.5), (8.0, 0.2, 0.25), M['wood'])                      # yard
        mb.cylinder(top, top + V(0, 0, 5.0), 0.12, 0.05, M['wood'], 6)
        mb.cylinder(V(0, -34.0, ZD + 4.0), V(0, -34.0, ZD + 36.0), 0.40, 0.18, M['wood'], 10)      # mainmast
        mb.box((0, -34.0, ZD + 24.0), (9.0, 0.25, 0.25), M['wood'])
        mb.box((0, -34.0, ZD + 16.0), (5.0, 3.0, 0.3), M['dark'])
        mb.box((0, FY - 8.0, ZD + 36.0), (0.05, 3.0, 1.8), M['red'])                       # ensign
    part('Masts', 'Root', masts)
    def fittings(mb):
        for sx in (-1, 1):                                                                 # 12-pdr 18 cwt secondary guns (27 total, layout estimated): on deck edges, turret roofs omitted
            for k, yy in enumerate((66, 56, 46, 40, 34, 28, 22, 14, 6, -2, -10, -18, -26, -36, -46, -56, -64)):
                if k % 2 == 0 or yy > 20 or yy < -30:
                    mb.cylinder(V(sx * 11.2, yy, ZD + 0.6), V(sx * 11.2, yy, ZD + 1.2), 0.6, 0.5, M['dark'], 8)
                    mb.cylinder(V(sx * 11.2, yy, ZD + 1.25), V(sx * 11.2, yy + 2.2, ZD + 1.25), 0.07, 0.05, M['steel'], 6)
        for sy in (-12.0, 6.0):
            for sx in (-1, 1):
                mb.box((sx * 8.0, sy, ZD + 2.2), (3.5, 8.0, 0.5), M['wood'])               # boats stowed on skids
                mb.box((sx * 8.0, sy, ZD + 1.2), (0.3, 8.2, 1.5), M['dark'])
        for yy in (30.0, -2.0):
            mb.cylinder(V(0, yy, ZD + 9.0), V(0, yy, ZD + 10.2), 0.5, 0.5, M['steel'], 10)  # searchlights
    part('Fittings', 'Root', fittings)
    # --- main armament: 5 twin 12-in Mark X (45 cal ~13.7 m), turrets A (fwd centreline), P/Q (wings abreast of the forward superstructure), X, Y (aft centreline)
    TUR = {'A': (0, 57.0), 'P': (-8.8, 30.0), 'Q': (8.8, 30.0), 'X': (0, -26.0), 'Y': (0, -54.0)}
    for k, (tx, ty) in TUR.items():
        def base(mb, tx=tx, ty=ty):
            mb.cylinder(V(tx, ty, ZD), V(tx, ty, ZD + 1.2), 4.4, 4.4, M['dark'], 18)       # barbette
        part('Barbette_' + k, 'Root', base)
        def house(mb, tx=tx, ty=ty):
            mb.box((tx, ty - 0.4, ZD + 2.3), (7.6, 7.4, 2.4), M['grey'], taper=(0.92, 1.0))   # gun house (12 in front plate)
            mb.box((tx, ty + 3.4, ZD + 2.4), (6.4, 0.5, 2.0), M['dark'])                       # front plate
            mb.box((tx, ty - 3.2, ZD + 3.7), (7.0, 6.2, 0.18), M['grey'])                      # roof
            mb.cylinder(V(tx, ty - 2.0, ZD + 3.95), V(tx, ty - 2.0, ZD + 4.6), 0.7, 0.6, M['steel'], 8)   # rangefinder hood / sighting hood
        part('Turret_' + k, 'Turret_' + k, house)
        def barrels(mb, tx=tx, ty=ty):
            for sx in (-1, 1):
                mb.cylinder(V(tx + sx * 1.35, ty + 3.4, ZD + 2.5), V(tx + sx * 1.35, ty + 3.4 + 12.3, ZD + 2.5), 0.40, 0.31, M['steel'], 12)   # barrel (45 cal x 0.305 m = 13.7 m incl. breech)
                mb.cylinder(V(tx + sx * 1.35, ty + 3.4 + 12.3, ZD + 2.5), V(tx + sx * 1.35, ty + 3.4 + 12.8, ZD + 2.5), 0.33, 0.30, M['dark'], 12)  # muzzle swell
                mb.cylinder(V(tx + sx * 1.35, ty + 3.4, ZD + 2.5), V(tx + sx * 1.35, ty + 3.4 + 2.2, ZD + 2.5), 0.52, 0.45, M['dark'], 12)  # trunnion sleeve
        part('Barrels_' + k, 'Barrels_' + k, barrels)
    def rudder(mb):
        mb.box((0, -h + 1.5, -5.0), (0.5, 4.0, 8.0), M['dark'])
    part('Rudder', 'Rudder', rudder)
    PROPS = {'Propeller_OL': (-6.5, -h + 28), 'Propeller_IL': (-2.5, -h + 28), 'Propeller_IR': (2.5, -h + 28), 'Propeller_OR': (6.5, -h + 28)}
    for nm, (px, py) in PROPS.items():
        def prop(mb, px=px, py=py):
            c = V(px, py, -6.2)
            mb.cylinder(c + V(0, 0.8, 0), c + V(0, -0.8, 0), 0.5, 0.2, M['brass'], 10)     # boss
            for k in range(3):                                                             # 2.7 m dia 3-blade (cited 8 ft 10 in)
                a = RAD(120 * k + 10); m = c + V(0.9 * math.cos(a), 0, 0.9 * math.sin(a))
                mb.cylinder(c, c + V(1.2 * math.cos(a), 0, 1.2 * math.sin(a)), 0.18, 0.1, M['brass'], 6)
                mb.box((m.x, m.y, m.z), (0.8, 0.14, 0.6), M['brass'], rot=(0, -a, 0))
        part(nm, nm, prop)
    ad = bpy.data.armatures.new('Dreadnought_Rig'); arm = bpy.data.objects.new('Dreadnought_Rig', ad)
    col.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    def bone(n, hd, tl, p='Root'):
        b = ad.edit_bones.new(n); b.head = hd; b.tail = tl
        if p: b.parent = ad.edit_bones[p]
    bone('Root', (0, 0, 0), (0, 4, 0), None)
    for k, (tx, ty) in TUR.items():
        bone('Turret_' + k, (tx, ty, ZD + 1.2), (tx, ty + 1.0, ZD + 1.2))
        bone('Barrels_' + k, (tx, ty + 3.4, ZD + 2.5), (tx, ty + 4.4, ZD + 2.5), 'Turret_' + k)
    bone('Rudder', (0, -h + 3.0, -5.0), (0, -h + 4.0, -5.0))
    for nm, (px, py) in PROPS.items():
        bone(nm, (px, py, -6.2), (px, py + 1.0, -6.2))
    bpy.ops.object.mode_set(mode='OBJECT')
    meshes = []
    for name, (o, bn) in parts.items():
        o.vertex_groups.new(name=bn).add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = arm; o.parent = arm; meshes.append(o)
    att = [L.empty(n, p, parent=arm, col=col) for n, p in (
        [('ATT_Muzzle_' + k, (TUR[k][0] + 1.35, TUR[k][1] + 16.2, ZD + 2.5)) for k in TUR] +
        [('ATT_Bridge', (0, 46.0, ZD + 8.0)), ('ATT_Foretop_Lookout', (0, FY - 7.5, ZD + 21.0)), ('ATT_Spotting_Top', (0, FY - 7.5, ZD + 28.0)),
         ('ATT_Funnel_Smoke_Fore', (0, FY, ZD + 20.4)), ('ATT_Funnel_Smoke_Aft', (0, AY, ZD + 20.4)), ('ATT_Wake_Stern', (0, -h - 1, 0)), ('ATT_Bow_Wave', (0, h, 0.5)),
         ('ATT_Torpedo_Bow_P', (-4.0, h - 12, -1.5)), ('ATT_Torpedo_Bow_S', (4.0, h - 12, -1.5)), ('ATT_Torpedo_Stern', (0, -h + 2, -1.0)), ('ATT_Boat_Davit_P', (-8.0, 6.0, ZD + 2.5)),
         ('ATT_Boat_Davit_S', (8.0, 6.0, ZD + 2.5)), ('ATT_Anchor_P', (-4.0, h - 8, ZD)), ('ATT_Anchor_S', (4.0, h - 8, ZD)), ('ATT_Gangway', (12.5, 0, ZD))])]
    colb = L.collision_box('COL_Hull', (0, 0, -1.5), (BEAM, LOA, 15.0), parent=arm, col=col)
    bpy.context.view_layer.update()
    L.bake_vertex_ao(meshes, samples=4, max_dist=4.0, strength=0.8)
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
    for f in range(0, 9, 2):
        for i, nm in enumerate(PROPS): keyb(nm, f, rot=(0, f * 45 * (1 if i < 2 else -1), 0))
    for nm, a in (('Rudder_Left', 35), ('Rudder_Right', -35)):
        new_action(nm, 20); rest(0)
        for f, v in ((0, 0), (10, a), (20, 0)): keyb('Rudder', f, rot=(0, 0, v))
    for nm, a in (('Turrets_Traverse_Left', 100), ('Turrets_Traverse_Right', -100)):
        new_action(nm, 60); rest(0)
        for f, v in ((0, 0), (30, a), (60, 0)):
            for k in TUR: keyb('Turret_' + k, f, rot=(0, 0, v))
    new_action('Guns_Elevate', 40); rest(0)
    for f, v in ((0, 0), (20, -13.5), (40, 0)):
        for k in TUR: keyb('Barrels_' + k, f, rot=(v, 0, 0))
    new_action('Salvo_Recoil', 14); rest(0)
    for f, y in ((0, 0), (1, -1.2), (14, 0)):
        for k in TUR: keyb('Barrels_' + k, f, loc=(0, y, 0))
    arm.animation_data.action = None
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    L.export_fbx(os.path.join(OUT, 'HMS_Dreadnought.fbx'), [arm] + meshes + att + [colb], with_anim=True)
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print('TRIANGLES', L.triangle_count(meshes), 'BOUNDS', tuple(round(v, 2) for v in (mx - mn)), 'z', round(mn.z, 2), round(mx.z, 2), 'y', round(mn.y, 2), round(mx.y, 2))
    if preview:
        colb.hide_render = True
        L.render_preview(os.path.join(OUT, 'previews', 'dreadnought.png'), meshes, size=(1100, 460),
                         views=(('side', (1, 0.0, 0.1)), ('front3q', (-0.6, 1, 0.45)), ('rear3q', (0.7, -1, 0.4))), dist_mult=2.1)


if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
    main('--preview' in sys.argv)
