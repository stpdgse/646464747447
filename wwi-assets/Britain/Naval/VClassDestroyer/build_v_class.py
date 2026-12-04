"""Royal Navy Admiralty V-class (leader) destroyer, HMS Vampire-style. +Y bow, +X starboard, Z up, waterline z=0, origin amidships.
Run: python -I build_v_class.py [--preview]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
import wwi_lib as L  # noqa: E402
OUT = os.path.join(HERE, 'export'); TEXD = os.path.join(OUT, 'textures'); RAD = math.radians
LOA, BEAM = 95.1, 9.0


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


def main(preview=False):
    L.reset_scene(); os.makedirs(TEXD, exist_ok=True)
    col = L.collection('VClass')
    mk = lambda n, rgb, r=0.8, met=0.0, **k: L.make_material('M_' + n, L.make_texture('t_' + n, rgb, TEXD, **k), roughness=r, metallic=met)
    M = {'grey': mk('vc_grey', (104, 110, 112), pattern='metal', grime=0.9, mud=0.1, wear=0.7, seed=161),
         'dark': mk('vc_dark', (62, 66, 68), pattern='metal', grime=0.9, wear=0.6, seed=162),
         'deck': mk('vc_deck', (112, 92, 64), pattern='wood', grime=0.8, seed=163),
         'steel': mk('vc_steel', (84, 86, 84), r=0.5, met=0.5, pattern='metal', grime=0.7, wear=0.6, seed=164),
         'black': mk('vc_black', (30, 30, 30), pattern='metal', grime=0.8, seed=165),
         'brass': mk('vc_brass', (150, 120, 60), r=0.5, met=0.5, pattern='metal', grime=0.6, wear=0.5, seed=166),
         'red': mk('vc_red', (112, 42, 36), pattern='metal', grime=0.9, seed=167),
         'wood': mk('vc_wood', (110, 82, 52), pattern='wood', grime=0.8, seed=168)}
    parts = {}
    def part(name, bone, fn):
        mb = L.MeshBuilder(name); fn(mb); parts[name] = (mb.build(col), bone)
    h = LOA / 2
    # y, half-beam, z_bottom, z_deck ; lower half-ellipse about zc then near-vertical flared sides up to deck
    ST = [(h, 0.15, -0.60, 3.7), (h - 1.5, 1.00, -1.60, 3.6), (h - 4, 2.00, -2.50, 3.4), (h - 10, 3.40, -3.30, 3.2), (h - 18, 4.20, -3.60, 3.0),
          (h - 30, 4.50, -3.60, 2.8), (0, 4.50, -3.60, 2.7), (-20, 4.50, -3.60, 2.6), (-34, 4.25, -3.50, 2.55), (-42, 3.20, -2.90, 2.5), (-h + 1.5, 2.40, -2.20, 2.5), (-h, 1.80, -1.90, 2.5)]
    def hull(mb):
        rings = []
        for y, rx, zb, zd in ST:
            zc = -0.5; rz = zc - zb; pts = []
            for a in range(180, 361, 20):                                            # keel half, port->starboard along the bottom
                pts.append(V(rx * math.cos(RAD(a)), y, zc + rz * math.sin(RAD(a))))
            for t in (0.5, 1.0):                                                     # flared starboard side up to the deck edge
                pts.append(V(rx * (1 + 0.05 * t), y, zc + t * (zd - zc)))
            for t in (1.0, 0.5):
                pts.append(V(-rx * (1 + 0.05 * t), y, zc + t * (zd - zc)))
            rings.append(pts[:-0] if False else pts)
        # reorder: bottom port->starboard, starboard up, then port down => close ring (pts is already in loop order if port side is appended top->mid)
        mb.tube_ring_frame(rings, M['grey'], flat=False)
        mb.box((0, -0.5, -3.15), (0.10, 60.0, 0.9), M['dark'])                        # keel / bilge keels
        for sx in (-1, 1):
            mb.box((sx * 4.2, -8.0, -2.7), (0.08, 36.0, 0.4), M['dark'])
    part('Hull', 'Root', hull)
    def deck(mb):
        mb.box((0, 0.0, 2.72), (8.6, 92.0, 0.06), M['deck'])
        for sx in (-1, 1):
            mb.box((sx * 4.55, 0.0, 3.15), (0.06, 88.0, 0.85), M['grey'])             # bulwark
            for k in range(40):
                mb.box((sx * 4.52, -42 + k * 2.2, 3.15), (0.05, 0.05, 0.85), M['dark'])  # stanchions-ish ribs
        mb.box((0, 34.0, 3.00), (6.5, 24.0, 0.06), M['deck'])                          # forecastle deck panel
        mb.cylinder(V(0, 44.0, 2.76), V(0, 44.0, 3.20), 0.55, 0.45, M['dark'], 10)      # capstan
        for sx in (-1, 1):
            mb.cylinder(V(sx * 0.8, 40.0, 3.0), V(sx * 0.8, 40.0, 3.45), 0.22, 0.2, M['steel'], 8)  # fairleads/bollards
    part('Deck', 'Root', deck)
    def bridge(mb):
        mb.box((0, 22.0, 3.9), (4.6, 7.0, 2.4), M['grey'])                             # forebridge structure
        mb.box((0, 22.2, 5.35), (5.4, 5.2, 0.5), M['grey'])                            # bridge deck
        mb.box((0, 23.9, 6.0), (4.6, 0.12, 1.1), M['grey'])                            # bridge front screen
        for sx in (-1, 1):
            mb.box((sx * 3.0, 21.6, 5.55), (1.8, 3.0, 0.08), M['deck'])                # bridge wings
            mb.box((sx * 3.5, 21.6, 6.05), (0.06, 3.0, 1.0), M['grey'])
        mb.box((0, 24.45, 6.4), (2.2, 0.3, 0.10), M['dark'])                            # compass platform
        mb.cylinder(V(0, 20.0, 5.6), V(0, 20.0, 7.1), 0.55, 0.5, M['steel'], 10)        # compass/director
        for sx in (-1, 1):
            for k in range(3):
                mb.box((sx * 2.32, 20.4 + k * 1.7, 3.95), (0.02, 0.9, 0.7), M['black']) # windows / scuttles
    part('Bridge', 'Root', bridge)
    def mast(mb):
        mb.cylinder(V(0, 19.0, 5.6), V(0, 19.0, 17.5), 0.20, 0.12, M['wood'], 8)       # tall foremast
        for sx in (-1, 1):
            mb.cylinder(V(sx * 2.2, 18.0, 5.6), V(0, 19.0, 13.0), 0.10, 0.07, M['wood'], 6)
        mb.box((0, 19.0, 14.2), (1.4, 0.10, 0.10), M['wood'])                           # yard
        mb.cylinder(V(0, 19.0, 17.5), V(0, 19.0, 19.0), 0.04, 0.02, M['steel'], 5)
        mb.cylinder(V(0, -25.0, 2.7), V(0, -25.0, 12.0), 0.17, 0.10, M['wood'], 8)     # mainmast
        mb.box((0, -25.0, 10.0), (1.2, 0.08, 0.08), M['wood'])
        mb.box((0, 20.0, 15.5), (0.05, 0.6, 0.30), M['red'])                            # ensign (static)
    part('Masts', 'Root', mast)
    def funnels(mb):
        mb.cylinder(V(0, 8.0, 2.7), V(0, 8.0, 9.6), 1.35, 1.10, M['dark'], 18, scale_xz=(0.75, 1.0))    # fore funnel, tall and narrow
        mb.cylinder(V(0, 8.0, 9.2), V(0, 8.0, 9.9), 1.12, 1.12, M['black'], 18, scale_xz=(0.75, 1.0))
        mb.cylinder(V(0, -9.0, 2.7), V(0, -9.0, 8.0), 1.9, 1.7, M['dark'], 18, scale_xz=(1.0, 1.0))      # after funnel, shorter and wider
        mb.cylinder(V(0, -9.0, 7.6), V(0, -9.0, 8.3), 1.72, 1.72, M['black'], 18)
        for yy in (8.0, -9.0):
            for sx in (-1, 1):
                mb.box((sx * 1.2, yy, 5.0), (0.05, 0.05, 4.0), M['steel'])              # funnel stays (stylised)
        mb.box((0, 0.0, 3.4), (3.0, 4.0, 1.4), M['grey'])                                 # boiler-room casing between funnels
        mb.box((0, 0.0, 4.2), (1.2, 2.4, 0.2), M['grey'])
    part('Funnels', 'Root', funnels)
    def searchlight(mb):
        mb.cylinder(V(0, 8.0, 11.0), V(0, 8.0, 11.0), 0.01, 0.01, M['steel'], 3)
    # boats and details
    def details(mb):
        for sx in (-1, 1):
            for yy in (-5.0, -13.0):
                mb.box((sx * 3.0, yy, 3.6), (1.6, 4.5, 0.9), M['wood'])                  # whalers / dinghy on skids
                mb.box((sx * 3.0, yy, 3.15), (0.15, 4.6, 0.20), M['dark'])
            mb.box((sx * 2.8, 14.0, 3.20), (0.9, 0.9, 0.9), M['steel'])                    # ammunition lockers
        mb.cylinder(V(0, 15.2, 5.0), V(0, 15.2, 5.0), 0.01, 0.01, M['steel'], 3)
        mb.box((0, -16.0, 3.3), (1.8, 1.4, 1.2), M['dark'])                               # after deckhouse
        mb.box((0, -33.0, 3.0), (2.2, 3.0, 0.9), M['dark'])
    part('Deck_Fittings', 'Root', details)
    # --- gun mounts: 4 x QF 4 in Mk V single, positions A B X Y
    GUNS = {'A': (0, 38.5, 3.55), 'B': (0, 31.0, 3.55 + 1.0), 'X': (0, -29.0, 2.75 + 1.05), 'Y': (0, -37.0, 2.75)}
    for k, (cx, cy, cz) in GUNS.items():
        def base(mb, cx=cx, cy=cy, cz=cz, k=k):
            if k in ('B', 'X'):                                                          # superfiring platforms
                mb.box((cx, cy, cz - 0.55), (1.8, 1.8, 0.9), M['dark'])
            mb.cylinder(V(cx, cy, cz - 0.15), V(cx, cy, cz + 0.05), 0.65, 0.65, M['dark'], 12)
        part('Gun_Base_' + k, 'Root', base)
        def turn(mb, cx=cx, cy=cy, cz=cz):
            mb.box((cx, cy, cz + 0.35), (1.1, 0.9, 0.55), M['grey'])                    # shield / cradle housing
            mb.box((cx, cy + 0.45, cz + 0.45), (1.15, 0.06, 0.75), M['grey'])           # gun shield front
            mb.box((cx - 0.55, cy, cz + 0.30), (0.06, 0.9, 0.45), M['grey'])
            mb.box((cx + 0.55, cy, cz + 0.30), (0.06, 0.9, 0.45), M['grey'])
        part('Gun_Mount_' + k, 'Turn_' + k, turn)
        def barrel(mb, cx=cx, cy=cy, cz=cz):
            mb.cylinder(V(cx, cy - 0.3, cz + 0.5), V(cx, cy + 4.6, cz + 0.5), 0.085, 0.060, M['steel'], 10)   # L/45 barrel (4 in x 45 = 4.6 m)
            mb.cylinder(V(cx, cy + 0.8, cz + 0.5), V(cx, cy + 1.3, cz + 0.5), 0.14, 0.14, M['dark'], 10)        # recoil jacket
            mb.box((cx, cy - 0.15, cz + 0.55), (0.28, 0.5, 0.30), M['steel'])                                    # breech
        part('Gun_Barrel_' + k, 'Barrel_' + k, barrel)
    # --- AA gun (QF 3 in 20 cwt) amidships, searchlight platform, torpedo tubes
    def aa(mb):
        mb.cylinder(V(0, 0.0, 4.2), V(0, 0.0, 5.2), 0.30, 0.25, M['dark'], 10)
        mb.cylinder(V(0, 0.0, 5.1), V(0, 3.3, 6.6), 0.055, 0.040, M['steel'], 8)
        mb.box((0, -0.2, 5.15), (0.35, 0.5, 0.35), M['steel'])
    part('AA_Gun_3in', 'AA', aa)
    for k, y in (('1', -17.5), ('2', -22.5)):
        def tubes(mb, y=y):
            for sx in (-1, 1):
                mb.cylinder(V(sx * 0.35, y - 1.6, 3.4), V(sx * 0.35, y + 1.6, 3.4), 0.30, 0.30, M['dark'], 12)    # 21 in tube (0.533 m)
                mb.cylinder(V(sx * 0.35, y + 1.6, 3.4), V(sx * 0.35, y + 1.68, 3.4), 0.20, 0.20, M['steel'], 10)
            mb.box((0, y, 2.85), (1.0, 2.4, 0.5), M['dark'])
        part('Torpedo_Tubes_' + k, 'Tubes_' + k, tubes)
    def rudder(mb):
        mb.box((0, -h + 0.5, -1.6), (0.14, 2.2, 2.9), M['dark'])
    part('Rudder', 'Rudder', rudder)
    for sx, nm in ((-1, 'Propeller_L'), (1, 'Propeller_R')):
        def prop(mb, sx=sx):
            c = V(sx * 2.0, -h + 3.0, -2.4)
            mb.cylinder(c + V(0, 0.4, 0), c + V(0, -0.4, 0), 0.22, 0.10, M['brass'], 8)
            for k in range(3):
                a = RAD(120 * k + 20); m = c + V(1.0 * math.cos(a), 0, 1.0 * math.sin(a))
                mb.cylinder(c, c + V(1.35 * math.cos(a), 0, 1.35 * math.sin(a)), 0.08, 0.04, M['brass'], 6)
                mb.box((m.x + 0.2 * math.cos(a), m.y, m.z + 0.2 * math.sin(a)), (0.55, 0.06, 0.40), M['brass'], rot=(0, -a, 0))
        part(nm, nm, prop)
        part('Shaft_Bracket_' + ('L' if sx < 0 else 'R'), 'Root', lambda mb, sx=sx: mb.cylinder(V(sx * 2.0, -h + 9.0, -2.0), V(sx * 2.0, -h + 3.4, -2.4), 0.12, 0.12, M['steel'], 8))

    ad = bpy.data.armatures.new('VClass_Rig'); arm = bpy.data.objects.new('VClass_Rig', ad)
    col.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    def bone(n, hd, tl, p='Root'):
        b = ad.edit_bones.new(n); b.head = hd; b.tail = tl
        if p: b.parent = ad.edit_bones[p]
    bone('Root', (0, 0, 0), (0, 2, 0), None)
    for k, (cx, cy, cz) in GUNS.items():
        bone('Turn_' + k, (cx, cy, cz), (cx, cy + 0.5, cz))
        bone('Barrel_' + k, (cx, cy, cz + 0.5), (cx, cy + 0.5, cz + 0.5), 'Turn_' + k)
    bone('AA', (0, 0, 4.2), (0, 0.5, 4.2))
    bone('Tubes_1', (0, -17.5, 3.4), (0, -17.0, 3.4)); bone('Tubes_2', (0, -22.5, 3.4), (0, -22.0, 3.4))
    bone('Rudder', (0, -h + 1.2, -1.6), (0, -h + 1.7, -1.6))
    bone('Propeller_L', (-2.0, -h + 3.0, -2.4), (-2.0, -h + 3.5, -2.4)); bone('Propeller_R', (2.0, -h + 3.0, -2.4), (2.0, -h + 3.5, -2.4))
    bpy.ops.object.mode_set(mode='OBJECT')
    meshes = []
    for name, (o, bn) in parts.items():
        o.vertex_groups.new(name=bn).add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = arm; o.parent = arm; meshes.append(o)
    att = [L.empty(n, p, parent=arm, col=col) for n, p in (('ATT_Muzzle_A', (0, 43.2, 4.05)), ('ATT_Muzzle_B', (0, 35.8, 5.05)), ('ATT_Muzzle_X', (0, -24.2, 4.3)), ('ATT_Muzzle_Y', (0, -32.4, 3.25)),
          ('ATT_Bridge_Crew', (0, 22.0, 5.8)), ('ATT_Lookout', (0, 19.0, 14.0)), ('ATT_Torpedo_Fire_P', (-0.35, -17.5, 3.4)), ('ATT_Torpedo_Fire_S', (0.35, -17.5, 3.4)),
          ('ATT_Wake_Stern', (0, -h - 0.5, 0)), ('ATT_Bow_Wave', (0, h, 0.3)), ('ATT_Funnel_Smoke_Fore', (0, 8.0, 9.9)), ('ATT_Funnel_Smoke_Aft', (0, -9.0, 8.3)),
          ('ATT_Boat_Davit_P', (-3.0, -5.0, 3.6)), ('ATT_Boat_Davit_S', (3.0, -5.0, 3.6)), ('ATT_Anchor', (0, 44.0, 3.2)))]
    colb = L.collision_box('COL_Hull', (0, 0, 0), (BEAM, LOA, 6.5), parent=arm, col=col)
    bpy.context.view_layer.update()
    L.bake_vertex_ao(meshes, samples=6, max_dist=2.0, strength=0.8)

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
    for nm, a in (('Guns_Traverse_Left', 80), ('Guns_Traverse_Right', -80)):
        new_action(nm, 40); rest(0)
        for f, v in ((0, 0), (20, a), (40, 0)):
            for k in GUNS: keyb('Turn_' + k, f, rot=(0, 0, v))
    new_action('Guns_Elevate', 30); rest(0)
    for f, v in ((0, 0), (15, -30), (30, 0)):
        for k in GUNS: keyb('Barrel_' + k, f, rot=(v, 0, 0))
    new_action('Guns_Recoil', 10); rest(0)
    for f, y in ((0, 0), (1, -0.35), (10, 0)):
        for k in GUNS: keyb('Barrel_' + k, f, loc=(0, y, 0))
    new_action('AA_Traverse', 40); rest(0)
    for f, v in ((0, 0), (20, 120), (40, 0)): keyb('AA', f, rot=(0, 0, v))
    new_action('Torpedo_Train_Out', 40); rest(0)
    for f, v in ((0, 0), (20, 90), (40, 0)): keyb('Tubes_1', f, rot=(0, 0, v)); keyb('Tubes_2', f, rot=(0, 0, v))
    arm.animation_data.action = None
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    L.export_fbx(os.path.join(OUT, 'V_Class_Destroyer.fbx'), [arm] + meshes + att + [colb], with_anim=True)
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print('TRIANGLES', L.triangle_count(meshes), 'BOUNDS', tuple(round(v, 3) for v in (mx - mn)), 'z', round(mn.z, 2), round(mx.z, 2), 'y', round(mn.y, 2), round(mx.y, 2))
    if preview:
        colb.hide_render = True
        L.render_preview(os.path.join(OUT, 'previews', 'v_class.png'), meshes, size=(1100, 420),
                         views=(('side', (1, 0.0, 0.08)), ('front3q', (-0.6, 1, 0.45)), ('rear3q', (0.7, -1, 0.4))), dist_mult=2.0)


if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
    main('--preview' in sys.argv)
