"""German Type UC II minelaying submarine (UC-65..73 batch dimensions). +Y bow, +X starboard, Z up, waterline z=0, origin amidships.
Run: python -I build_uc_ii.py [--preview]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
import wwi_lib as L  # noqa: E402
OUT = os.path.join(HERE, 'export'); TEXD = os.path.join(OUT, 'textures'); RAD = math.radians
LOA, BEAM, DRAFT = 53.15, 5.22, 3.64


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


def main(preview=False):
    L.reset_scene(); os.makedirs(TEXD, exist_ok=True)
    col = L.collection('UCII')
    mk = lambda n, rgb, r=0.8, met=0.0, **k: L.make_material('M_' + n, L.make_texture('t_' + n, rgb, TEXD, **k), roughness=r, metallic=met)
    M = {'hull': mk('uc_hull', (58, 64, 66), pattern='metal', grime=0.9, mud=0.2, wear=0.7, seed=151),
         'deck': mk('uc_deck', (96, 80, 58), pattern='wood', grime=0.8, seed=152),
         'steel': mk('uc_steel', (84, 86, 84), r=0.5, met=0.5, pattern='metal', grime=0.7, wear=0.6, seed=153),
         'black': mk('uc_black', (30, 30, 30), pattern='metal', grime=0.8, seed=154),
         'brass': mk('uc_brass', (150, 120, 60), r=0.5, met=0.5, pattern='metal', grime=0.6, wear=0.5, seed=155),
         'red': mk('uc_red', (110, 40, 34), pattern='metal', grime=0.9, seed=156)}
    parts = {}
    def part(name, bone, fn):
        mb = L.MeshBuilder(name); fn(mb); parts[name] = (mb.build(col), bone)
    h = LOA / 2
    # stations: y, rx, zc, rz   (bottom = zc-rz, top = zc+rz). max beam 5.22 -> rx 2.61, keel at -3.64
    ST = [(h, 0.10, 0.60, 0.25), (h - 0.8, 0.70, 0.50, 0.90), (h - 2.5, 1.40, 0.25, 1.90), (h - 6, 2.05, -0.55, 2.55), (h - 11, 2.50, -1.10, 2.50),
          (h - 16, 2.61, -1.20, 2.44), (4, 2.61, -1.20, 2.44), (-8, 2.61, -1.20, 2.44), (-14, 2.55, -1.15, 2.40), (-19, 2.20, -1.00, 2.20),
          (-23, 1.50, -0.85, 1.70), (-25.5, 0.70, -0.75, 1.10), (-h, 0.25, -0.75, 0.55)]
    def hull(mb):
        rings = []
        for y, rx, zc, rz in ST:
            rings.append([V(rx * math.cos(RAD(a)), y, zc + rz * math.sin(RAD(a))) for a in range(0, 360, 20)])
        mb.tube_ring_frame(rings, M['hull'], flat=False)
        for y0, y1 in ((15, 23.5), (-20, -26)):
            pass
        mb.box((0, -23.0, -3.05), (0.10, 6.0, 1.2), M['black'])                          # keel fin / skeg
        for sx in (-1, 1):
            mb.box((sx * 2.2, -3.0, -1.0), (0.12, 40.0, 0.12), M['steel'])              # saddle-tank rub strake
    part('Hull', 'Root', hull)
    def casing(mb):
        mb.box((0, -1.0, 1.28), (1.9, 36.0, 0.08), M['deck'])                           # wooden casing deck
        mb.box((0, 18.8, 1.72), (2.6, 9.4, 0.08), M['deck'])                            # raised foredeck over the mine shafts
        for sx in (-1, 1):
            mb.box((sx * 1.30, 18.8, 1.50), (0.06, 9.4, 0.45), M['hull'])               # foredeck sides
            mb.box((sx * 0.98, -1.0, 1.55), (0.04, 36.0, 0.5), M['hull'])               # casing fairing sides
        mb.box((0, 13.8, 1.50), (2.6, 0.08, 0.45), M['hull'])                           # foredeck rear wall
        for k in range(6):                                                              # 6 inclined mine-shaft hatches, 3 abreast
            x = (-0.8, 0.0, 0.8)[k % 3]; y = 16.0 if k < 3 else 21.0
            mb.cylinder(V(x, y, 1.76), V(x, y, 1.82), 0.34, 0.34, M['steel'], 12)
            mb.cylinder(V(x, y, 1.82), V(x, y, 1.84), 0.06, 0.06, M['brass'], 6)
        for sx in (-1, 1):
            mb.box((sx * 0.55, 25.6, 1.80), (0.18, 0.40, 0.14), M['black'])             # external bow torpedo tube muzzles
            mb.box((sx * 0.55, 24.8, 1.45), (0.12, 2.0, 0.20), M['black'])
        mb.cylinder(V(0, -h + 1.0, -0.05), V(0, -h + 0.2, -0.05), 0.20, 0.16, M['steel'], 10)   # stern tube cap
        mb.box((0, -22.0, 1.50), (0.10, 0.06, 1.0), M['black'])                         # jumping-wire / net-cutter stub stanchion
    part('Casing_Foredeck', 'Root', casing)
    def tower(mb):
        mb.cylinder(V(0, 0.0, 1.25), V(0, 0.0, 3.10), 1.00, 0.90, M['hull'], 18, flat=False)   # conning tower shell
        mb.cylinder(V(0, 0.0, 3.10), V(0, 0.0, 3.16), 0.92, 0.92, M['steel'], 18)
        mb.box((0, 0.95, 3.28), (1.6, 0.06, 0.34), M['hull'])                           # bridge screen (fore)
        for sx in (-1, 1):
            mb.box((sx * 0.80, 0.30, 3.28), (0.06, 1.3, 0.34), M['hull'])
        mb.cylinder(V(0, 0.0, 3.14), V(0, 0.0, 3.30), 0.38, 0.38, M['steel'], 14)      # hatch coaming
        mb.cylinder(V(0.55, 0.9, 3.05), V(0.55, 0.9, 3.55), 0.05, 0.05, M['black'], 6)  # voice-pipe / compass stand
    part('Conning_Tower', 'Root', tower)
    def periscope(mb):
        mb.cylinder(V(0.35, -0.5, 1.2), V(0.35, -0.5, 4.6), 0.055, 0.045, M['steel'], 8)
        mb.box((0.35, -0.42, 4.55), (0.09, 0.22, 0.10), M['black'])
    part('Periscope', 'Periscope', periscope)
    def gun(mb):                                                                         # 8.8 cm SK L/30 on pedestal, bore along +Y at z=2.55
        mb.cylinder(V(0, 8.0, 1.30), V(0, 8.0, 2.25), 0.20, 0.17, M['black'], 10)
        mb.box((0, 8.0, 2.35), (0.50, 0.55, 0.16), M['steel'])
        mb.cylinder(V(0, 8.05, 2.55), V(0, 10.75, 2.55), 0.075, 0.05, M['steel'], 10)  # 3.5 in barrel
        mb.box((0, 8.10, 2.52), (0.16, 0.55, 0.20), M['steel'])                          # breech
        mb.box((0, 9.0, 2.70), (0.30, 0.02, 0.20), M['steel'])                           # shield
        mb.box((0, 7.9, 2.62), (0.03, 0.30, 0.03), M['black'])
    part('Deck_Gun_8_8cm', 'Gun', gun)
    def planes(mb, y, span, name):
        for sx in (-1, 1):
            mb.box((sx * (2.6 + span / 2), y, -1.0), (span, 1.2, 0.07), M['hull'])
            mb.box((sx * 2.6, y, -1.0), (0.30, 0.30, 0.40), M['steel'])
    for nm, y, bone in (('Hydroplane_Fore', 12.0, 'Plane_Fore'), ('Hydroplane_Aft', -21.5, 'Plane_Aft')):
        def f(mb, y=y): planes(mb, y, 0.9 if y > 0 else 1.1, nm)
        part(nm, bone, f)
    def rudder(mb):
        mb.box((0, -h + 0.40, -1.35), (0.10, 1.0, 3.2), M['hull'])
        mb.box((0, -h + 0.90, -1.35), (0.14, 0.12, 3.2), M['steel'])
    part('Rudder', 'Rudder', rudder)
    for sx, nm in ((-1, 'Propeller_L'), (1, 'Propeller_R')):
        def prop(mb, sx=sx):
            c = V(sx * 1.25, -h - 0.10, -2.40)
            mb.cylinder(c + V(0, 0.25, 0), c + V(0, -0.25, 0), 0.14, 0.06, M['brass'], 8)
            for k in range(3):
                a = RAD(120 * k + 20)
                mb.cylinder(c, c + V(0.85 * math.cos(a), 0, 0.85 * math.sin(a)), 0.06, 0.03, M['brass'], 6)
            for k in range(3):
                a = RAD(120 * k + 20); m = c + V(0.55 * math.cos(a), 0, 0.55 * math.sin(a))
                mb.box((m.x, m.y, m.z), (0.30, 0.05, 0.22), M['brass'], rot=(0, -a, 0))
        part(nm, nm, prop)
        part('Propshaft_Bracket_' + ('L' if sx < 0 else 'R'), 'Root', lambda mb, sx=sx: mb.cylinder(V(sx * 1.25, -h + 3.0, -2.2), V(sx * 1.25, -h - 0.1, -2.4), 0.09, 0.09, M['steel'], 8))

    ad = bpy.data.armatures.new('UCII_Rig'); arm = bpy.data.objects.new('UCII_Rig', ad)
    col.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    def bone(n, hd, tl, p=None):
        b = ad.edit_bones.new(n); b.head = hd; b.tail = tl
        if p: b.parent = ad.edit_bones[p]
    bone('Root', (0, 0, 0), (0, 2, 0))
    bone('Gun', (0, 8.0, 2.4), (0, 9.0, 2.4), 'Root')
    bone('Periscope', (0.35, -0.5, 1.2), (0.35, -0.2, 1.2), 'Root')
    bone('Plane_Fore', (0, 12.0, -1.0), (0, 12.5, -1.0), 'Root')
    bone('Plane_Aft', (0, -21.5, -1.0), (0, -21.0, -1.0), 'Root')
    bone('Rudder', (0, -h + 0.9, -1.35), (0, -h + 1.4, -1.35), 'Root')
    bone('Propeller_L', (-1.25, -h - 0.10, -2.40), (-1.25, -h + 0.15, -2.40), 'Root')
    bone('Propeller_R', (1.25, -h - 0.10, -2.40), (1.25, -h + 0.15, -2.40), 'Root')
    bpy.ops.object.mode_set(mode='OBJECT')
    meshes = []
    for name, (o, bn) in parts.items():
        o.vertex_groups.new(name=bn).add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = arm; o.parent = arm; meshes.append(o)
    att = [L.empty(n, p, parent=arm, col=col) for n, p in (('ATT_Bridge_Lookout', (0, 0.3, 3.3)), ('ATT_Gun_Crew', (0, 7.0, 1.4)), ('ATT_Muzzle', (0, 10.75, 2.55)),
          ('ATT_Torpedo_Bow_L', (-0.55, 25.8, 1.8)), ('ATT_Torpedo_Bow_R', (0.55, 25.8, 1.8)), ('ATT_Torpedo_Stern', (0, -h, -0.05)),
          ('ATT_Mine_Chutes', (0, 18.5, 1.8)), ('ATT_Wake_Stern', (0, -h - 0.5, 0)), ('ATT_Bow_Wave', (0, h, 0.2)), ('ATT_Tow_Bow', (0, h - 0.5, 1.2)))]
    colb = L.collision_box('COL_Hull', (0, 0, -0.6), (BEAM, LOA, 4.6), parent=arm, col=col)
    bpy.context.view_layer.update()
    L.bake_vertex_ao(meshes, samples=8, max_dist=1.5, strength=0.8)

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
        keyb('Propeller_L', f, rot=(0, f * 45, 0)); keyb('Propeller_R', f, rot=(0, -f * 45, 0))
    for nm, a in (('Rudder_Left', 35), ('Rudder_Right', -35)):
        new_action(nm, 20); rest(0)
        for f, v in ((0, 0), (10, a), (20, 0)): keyb('Rudder', f, rot=(0, 0, v))
    for nm, a in (('Planes_Dive', 20), ('Planes_Rise', -20)):
        new_action(nm, 20); rest(0)
        for f, v in ((0, 0), (10, a), (20, 0)): keyb('Plane_Fore', f, rot=(v, 0, 0)); keyb('Plane_Aft', f, rot=(v, 0, 0))
    new_action('Periscope_Raise', 30); rest(0)
    for f, z in ((0, -1.8), (30, 0)): keyb('Periscope', f, loc=(0, 0, z))
    for nm, a in (('Gun_Traverse_Left', 90), ('Gun_Traverse_Right', -90)):
        new_action(nm, 40); rest(0)
        for f, v in ((0, 0), (20, a), (40, 0)): keyb('Gun', f, rot=(0, 0, v))
    new_action('Gun_Elevate', 30); rest(0)
    for f, v in ((0, 0), (15, -25), (30, 0)): keyb('Gun', f, rot=(v, 0, 0))
    new_action('Gun_Recoil', 8); rest(0)
    for f, y in ((0, 0), (1, -0.25), (8, 0)): keyb('Gun', f, loc=(0, y, 0))
    arm.animation_data.action = None
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    L.export_fbx(os.path.join(OUT, 'UC_II.fbx'), [arm] + meshes + att + [colb], with_anim=True)
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print('TRIANGLES', L.triangle_count(meshes), 'BOUNDS', tuple(round(v, 3) for v in (mx - mn)), 'zmin/zmax', round(mn.z, 2), round(mx.z, 2), 'y', round(mn.y, 2), round(mx.y, 2))
    if preview:
        colb.hide_render = True
        L.render_preview(os.path.join(OUT, 'previews', 'uc_ii.png'), meshes, size=(1100, 420),
                         views=(('side', (1, 0.0, 0.08)), ('front3q', (-0.6, 1, 0.5)), ('rear3q', (0.7, -1, 0.4))), dist_mult=1.5)


if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
    main('--preview' in sys.argv)
