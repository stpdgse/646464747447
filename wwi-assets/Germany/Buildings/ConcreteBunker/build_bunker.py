"""German reinforced-concrete Mannschaftsunterstand / MG pillbox (1916-17 Hindenburg-line style), enterable with a 1:1 interior.
Run: python -I build_bunker.py [--preview]. Front (firing side) = +Y, entrance on the rear (-Y) side behind a short stair-trench. All dimensions are DESIGN values (see SPEC.md)."""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
import wwi_lib as L  # noqa: E402
OUT = os.path.join(HERE, 'export'); TEXD = os.path.join(OUT, 'textures'); RAD = math.radians
rnd = random.Random(11)
# inner room 5.0 x 3.0 x 2.2 m; walls 0.9 m (front/sides), roof 1.0 m; floor level z=0
IX, IY, IZ = 5.0, 3.0, 2.2
WT, RT = 0.9, 1.0


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


def main(preview=False):
    L.reset_scene(); os.makedirs(TEXD, exist_ok=True)
    col = L.collection('Bunker')
    mk = lambda n, rgb, r=0.9, met=0.0, **k: L.make_material('M_' + n, L.make_texture('t_' + n, rgb, TEXD, **k), roughness=r, metallic=met)
    M = {'conc': mk('bk_concrete', (118, 116, 108), pattern='stone', grime=0.95, mud=0.4, wear=0.7, seed=211),
         'conc2': mk('bk_concrete2', (104, 102, 94), pattern=None, grime=0.95, mud=0.2, wear=0.5, seed=212),
         'steel': mk('bk_steel', (70, 72, 68), r=0.5, met=0.5, pattern='metal', grime=0.9, wear=0.6, seed=213),
         'wood': mk('bk_wood', (104, 80, 52), pattern='wood', grime=0.85, seed=214),
         'dark': mk('bk_dark', (56, 46, 36), pattern='wood', grime=0.9, seed=215),
         'earth': mk('bk_earth', (96, 82, 64), pattern=None, grime=0.95, mud=0.9, seed=216),
         'cloth': mk('bk_cloth', (112, 104, 84), pattern='canvas', grime=0.9, seed=217),
         'brass': mk('bk_brass', (150, 120, 60), r=0.5, met=0.5, pattern='metal', grime=0.6, wear=0.4, seed=218)}
    parts, colliders = {}, []

    def part(name, bone, fn):
        mb = L.MeshBuilder(name); fn(mb); parts[name] = (mb.build(col), bone)

    def solid(mb, ctr, size, mat, coll=True, **kw):
        mb.box(ctr, size, mat, **kw)
        if coll: colliders.append((ctr, size))

    x0, x1 = -IX / 2, IX / 2
    y0, y1 = -IY / 2, IY / 2
    DOORW, DOORH = 0.9, 1.85
    LOOP_Y = (1.35, 1.80)                  # firing loophole in the front wall: slot 0.9 m wide x 0.28 m high at z 1.25
    def shell(mb):
        solid(mb, (0, 0, -0.25), (IX + 2 * WT + 0.4, IY + 2 * WT + 0.4, 0.5), M['conc2'])                         # foundation slab
        # roof
        solid(mb, (0, 0, IZ + RT / 2), (IX + 2 * WT, IY + 2 * WT, RT), M['conc'], uvscale=0.6)
        # side walls (x)
        for sx in (-1, 1):
            solid(mb, (sx * (IX / 2 + WT / 2), 0, IZ / 2), (WT, IY + 2 * WT, IZ), M['conc'], uvscale=0.6)
        # back wall (-Y) with entrance opening, front wall (+Y) with loophole
        bw_x = (IX - DOORW) / 2
        solid(mb, (-(DOORW / 2 + bw_x / 2), y0 - WT / 2, IZ / 2), (bw_x, WT, IZ), M['conc'])
        solid(mb, ((DOORW / 2 + bw_x / 2), y0 - WT / 2, IZ / 2), (bw_x, WT, IZ), M['conc'])
        solid(mb, (0, y0 - WT / 2, DOORH + (IZ - DOORH) / 2), (DOORW, WT, IZ - DOORH), M['conc'])                  # lintel
        slot_w, slot_h, slot_z = 0.9, 0.28, 1.25
        fx = (IX - slot_w) / 2
        solid(mb, (-(slot_w / 2 + fx / 2), y1 + WT / 2, IZ / 2), (fx, WT, IZ), M['conc'])
        solid(mb, ((slot_w / 2 + fx / 2), y1 + WT / 2, IZ / 2), (fx, WT, IZ), M['conc'])
        solid(mb, (0, y1 + WT / 2, slot_z / 2), (slot_w, WT, slot_z), M['conc'])
        solid(mb, (0, y1 + WT / 2, slot_z + slot_h + (IZ - slot_z - slot_h) / 2), (slot_w, WT, IZ - slot_z - slot_h), M['conc'])
        # splayed loophole liners (steel frame)
        for sx in (-1, 1):
            mb.box((sx * (slot_w / 2 + 0.03), y1 + WT / 2, slot_z + slot_h / 2), (0.06, WT, slot_h + 0.12), M['steel'])
        mb.box((0, y1 + WT / 2, slot_z - 0.04), (slot_w, WT, 0.08), M['steel']); mb.box((0, y1 + WT / 2, slot_z + slot_h + 0.04), (slot_w, WT, 0.08), M['steel'])
        # shuttering joints + rebar stubs on the shell
        for k in range(8):
            mb.box((rnd.uniform(-3, 3), y1 + WT + 0.01, rnd.uniform(0.3, 2.1)), (rnd.uniform(0.6, 1.4), 0.02, 0.05), M['conc2'])
        for sx in (-1, 1):
            for k in range(4):
                mb.cylinder(V(sx * (IX / 2 + WT), y0 - WT + 0.2 + k * 0.9, IZ + RT), V(sx * (IX / 2 + WT), y0 - WT + 0.2 + k * 0.9, IZ + RT + 0.35), 0.012, 0.012, M['steel'], 5)
        # entrance stair into the sunken passage (4 steps down toward the door from -Y) is outside; here an earth bank on the roof
    part('Concrete_Shell', 'Root', shell)

    def mound(mb):                                                                       # earth cover on the roof and the sides (camouflage berm)
        for k in range(22):
            s = rnd.uniform(1.2, 2.4)
            x = rnd.uniform(-IX / 2 - WT, IX / 2 + WT); y = rnd.uniform(-1.5, IY / 2 + WT + 1.5)
            mb.box((x, y, IZ + RT + s * 0.12 + rnd.uniform(0, 0.15)), (s, s, s * 0.35), M['earth'], rot=(rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), rnd.uniform(0, 3)))
        for sx in (-1, 1):
            for k in range(6):
                mb.box((sx * (IX / 2 + WT + 0.9 + rnd.uniform(0, 0.6)), -1.4 + k * 0.8, 0.7 + rnd.uniform(-0.1, 0.2)), (1.6, 1.0, 1.4), M['earth'], rot=(0, 0, rnd.uniform(0, 3)))
        colliders.append(((IX / 2 + WT + 1.0, 0, 0.9), (2.0, IY + 2 * WT, 1.8))); colliders.append(((-IX / 2 - WT - 1.0, 0, 0.9), (2.0, IY + 2 * WT, 1.8)))
    part('Earth_Berm', 'Root', mound)

    def stair(mb):                                                                        # sunken entrance: 5 steps down from ground z=+0.9 (outer ground level) to the floor
        for k in range(5):
            y = y0 - WT - 0.3 - k * 0.5
            mb.box((0, y, 0.18 * (4 - k) + 0.02), (1.2, 0.5, 0.06), M['wood'])
            colliders.append(((0, y, 0.18 * (4 - k) - 0.1), (1.2, 0.5, 0.2)))
        for sx in (-1, 1):
            solid(mb, (sx * 0.8, y0 - WT - 1.8, 0.45), (0.45, 3.4, 0.9 + 0.0), M['conc2'])    # revetment walls of the entrance passage
        solid(mb, (0, 0, -0.01), (IX, IY, 0.03), M['wood'], coll=False)                    # duckboard floor inside
        mb.box((0, 0, 0.015), (IX, IY, 0.03), M['wood'])
        colliders.append(((0, 0, -0.05), (IX + 1.4, IY + 1.4, 0.1)))
    part('Entrance_Stair', 'Root', stair)

    def door(mb):                                                                         # armoured steel door on the back wall, hinge at -x side
        mb.box((DOORW / 2, y0 - 0.12, DOORH / 2), (DOORW - 0.04, 0.07, DOORH - 0.04), M['steel'])
        for k in range(3):
            mb.box((DOORW / 2, y0 - 0.17, 0.4 + k * 0.6), (DOORW - 0.12, 0.03, 0.08), M['dark'])
        mb.box((DOORW - 0.1, y0 - 0.19, 1.0), (0.05, 0.05, 0.05), M['brass'])
    part('Armoured_Door', 'Door', door)

    def shutter(mb):                                                                      # steel loophole shutter (hinged at the top)
        mb.box((0, y1 + WT - 0.04, 1.39), (0.98, 0.05, 0.40), M['steel'])
        mb.box((0, y1 + WT - 0.09, 1.39), (0.50, 0.03, 0.08), M['dark'])
    part('Loophole_Shutter', 'Shutter', shutter)

    def interior(mb):
        # MG firing platform / shelf at the loophole, ammunition boxes, bunks, table, stove, bench, lamp hook, map board
        mb.box((0, y1 - 0.30, 0.50), (1.4, 0.55, 1.0), M['conc2'])                         # concrete MG shelf under the slot
        mb.box((0, y1 - 0.30, 1.01), (1.5, 0.6, 0.06), M['wood'])
        mb.box((0.0, y1 - 0.38, 1.12), (0.30, 0.25, 0.10), M['steel'])                      # MG mount plate
        for k in range(4):
            mb.box((-1.9 + (k % 2) * 0.62, y1 - 0.5, 0.15 + (k // 2) * 0.3), (0.55, 0.30, 0.28), M['dark'])    # ammo boxes
        for lvl in (0.55, 1.35):                                                            # two-tier bunks along the west wall
            mb.box((x0 + 0.5, 0.0, lvl), (0.9, 2.0, 0.07), M['wood'])
            mb.box((x0 + 0.5, 0.0, lvl + 0.10), (0.85, 1.9, 0.12), M['cloth'])
        for dy in (-0.95, 0.95):
            for dz in (0.0, 1.6):
                mb.box((x0 + 0.12, dy, 0.8), (0.07, 0.07, 1.6), M['wood'])
                mb.box((x0 + 0.88, dy, 0.8), (0.07, 0.07, 1.6), M['wood'])
        mb.box((1.2, -0.3, 0.74), (1.1, 0.7, 0.05), M['wood'])                              # table
        for dx in (-0.5, 0.5):
            for dy in (-0.3, 0.3):
                mb.box((1.2 + dx, -0.3 + dy, 0.36), (0.06, 0.06, 0.72), M['wood'])
        mb.box((1.2, -1.05, 0.25), (1.1, 0.30, 0.50), M['wood'])                            # bench
        mb.box((2.05, 0.9, 0.5), (0.5, 0.5, 1.0), M['steel'])                                # stove
        mb.cylinder(V(2.05, 0.9, 1.0), V(2.05, 0.9, 2.2), 0.07, 0.07, M['steel'], 8)        # flue through roof
        mb.box((x1 - 0.2, -1.0, 1.3), (0.05, 0.9, 0.6), M['wood'])                          # map board
        mb.cylinder(V(0.4, 0.0, 2.2), V(0.4, 0.0, 1.85), 0.01, 0.01, M['steel'], 4)         # lamp hook
        mb.cylinder(V(0.4, 0.0, 1.85), V(0.4, 0.0, 1.65), 0.11, 0.09, M['brass'], 8)        # hanging lantern
        for k in range(3):
            mb.box((-1.6 + k * 0.08, y0 + 0.4, 1.0 + k * 0.05), (0.04, 0.04, 0.5), M['steel'])     # rifles in a rack
        mb.box((-1.6, y0 + 0.3, 0.9), (0.4, 0.12, 0.05), M['wood'])
    part('Interior_Furniture', 'Root', interior)

    ad = bpy.data.armatures.new('Bunker_Rig'); arm = bpy.data.objects.new('Bunker_Rig', ad)
    col.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    def bone(n, h, t, p='Root'):
        b = ad.edit_bones.new(n); b.head = h; b.tail = t
        if p: b.parent = ad.edit_bones[p]
    bone('Root', (0, 0, 0), (0, 0.5, 0), None)
    bone('Door', (0.0, y0 - 0.12, 0.0), (0.0, y0 + 0.4, 0.0)); bone('Shutter', (0, y1 + WT - 0.04, 1.58), (0, y1 + WT + 0.4, 1.58))
    bpy.ops.object.mode_set(mode='OBJECT')
    meshes = []
    for name, (o, bn) in parts.items():
        o.vertex_groups.new(name=bn).add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = arm; o.parent = arm; meshes.append(o)
    att = [L.empty(n, p, parent=arm, col=col) for n, p in (('ATT_MG_Mount', (0, y1 - 0.38, 1.17)), ('ATT_Muzzle', (0, y1 + WT + 0.2, 1.39)), ('ATT_Spawn_Entrance', (0, y0 - 3.4, 0.9)),
          ('ATT_Interior_Light', (0.4, 0, 1.65)), ('ATT_Smoke_Flue', (2.05, 0.9, IZ + RT + 0.05)), ('ATT_Bunk_Sleep', (x0 + 0.5, 0, 0.7)), ('ATT_Cover_Roof', (0, 0, IZ + RT + 0.3)), ('ATT_Radio_Table', (1.2, -0.3, 0.8)))]
    colb = [L.collision_box(f'COL_{i:02d}', c, s, parent=arm, col=col) for i, (c, s) in enumerate(colliders)]
    bpy.context.view_layer.update()
    L.bake_vertex_ao(meshes, samples=10, max_dist=0.8, strength=0.85)
    arm.animation_data_create()
    def new_action(name, end):
        a = bpy.data.actions.new(name); arm.animation_data.action = a; a.frame_start, a.frame_end = 0, end
        for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    def keyb(n, f, rot=(0, 0, 0)):
        pb = arm.pose.bones[n]; pb.rotation_quaternion = Euler((RAD(rot[0]), RAD(rot[1]), RAD(rot[2]))).to_quaternion(); pb.location = (0, 0, 0)
        pb.keyframe_insert('rotation_quaternion', frame=f); pb.keyframe_insert('location', frame=f)
    def rest(f):
        for pb in arm.pose.bones: keyb(pb.name, f)
    new_action('Door_Open', 30); rest(0)
    for f, v in ((0, 0), (15, -100), (30, 0)): keyb('Door', f, rot=(0, 0, v))
    new_action('Loophole_Open', 20); rest(0)
    for f, v in ((0, 0), (10, -75), (20, 0)): keyb('Shutter', f, rot=(v, 0, 0))
    arm.animation_data.action = None
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    L.export_fbx(os.path.join(OUT, 'Concrete_Bunker.fbx'), [arm] + meshes + att + colb, with_anim=True)
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print('TRIANGLES', L.triangle_count(meshes), 'COLLIDERS', len(colb), 'BOUNDS', tuple(round(v, 2) for v in (mx - mn)))
    if preview:
        for c in colb: c.hide_render = True
        L.render_preview(os.path.join(OUT, 'previews', 'bunker.png'), meshes, size=(900, 600), views=(('front3q', (-0.8, 1, 0.6)), ('rear3q', (0.8, -1, 0.5))), dist_mult=2.0)


if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
    main('--preview' in sys.argv)
