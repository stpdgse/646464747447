"""WWI sidearms: Luger P08 (toggle-lock) and Webley Mk VI (top-break revolver). Axes: +Y muzzle, +X right, Z up, origin at the breech centre."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
import wwi_lib as L  # noqa: E402
RAD = math.radians


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


class Gun:
    def __init__(self, out, fbx, seed):
        L.reset_scene(); self.out = out; self.fbx = fbx
        self.tex = os.path.join(out, 'textures'); os.makedirs(self.tex, exist_ok=True)
        os.makedirs(os.path.join(out, 'previews'), exist_ok=True)
        self.col = L.collection(fbx)
        mk = lambda n, rgb, r=0.6, met=0.5, **k: L.make_material('M_' + n, L.make_texture('t_' + n, rgb, self.tex, **k), roughness=r, metallic=met)
        self.M = {'blue': mk('pi_blue', (56, 58, 60), pattern='metal', grime=0.7, wear=0.7, seed=seed),
                  'steel': mk('pi_steel', (92, 94, 92), pattern='metal', grime=0.6, wear=0.6, seed=seed + 1),
                  'wood': mk('pi_wood', (92, 62, 40), r=0.8, met=0.0, pattern='wood', grime=0.7, seed=seed + 2),
                  'brass': mk('pi_brass', (150, 120, 60), pattern='metal', grime=0.5, wear=0.5, seed=seed + 3),
                  'dark': mk('pi_dark', (36, 36, 34), pattern='metal', grime=0.8, seed=seed + 4)}
        self.parts = {}

    def part(self, name, bone, fn):
        mb = L.MeshBuilder(name); fn(mb); self.parts[name] = (mb.build(self.col), bone)

    def finish(self, bones, att, colbox, anims, preview, label):
        ad = bpy.data.armatures.new(self.fbx + '_Rig'); arm = bpy.data.objects.new(self.fbx + '_Rig', ad)
        self.col.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
        for n, h, t, p in bones:
            b = ad.edit_bones.new(n); b.head = h; b.tail = t
            if p: b.parent = ad.edit_bones[p]
        bpy.ops.object.mode_set(mode='OBJECT')
        meshes = []
        for name, (o, bn) in self.parts.items():
            o.vertex_groups.new(name=bn).add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
            mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = arm; o.parent = arm; meshes.append(o)
        ats = [L.empty(n, p, parent=arm, col=self.col) for n, p in att]
        colb = L.collision_box('COL_' + label, colbox[0], colbox[1], parent=arm, col=self.col)
        bpy.context.view_layer.update()
        L.bake_vertex_ao(meshes, samples=20, max_dist=0.03, strength=0.8)
        arm.animation_data_create()
        def new_action(name, end):
            a = bpy.data.actions.new(name); arm.animation_data.action = a; a.frame_start, a.frame_end = 0, end
            for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
        def keyb(n, f, rot=(0, 0, 0), loc=(0, 0, 0)):
            pb = arm.pose.bones[n]; pb.rotation_quaternion = Euler((RAD(rot[0]), RAD(rot[1]), RAD(rot[2]))).to_quaternion(); pb.location = loc
            pb.keyframe_insert('rotation_quaternion', frame=f); pb.keyframe_insert('location', frame=f)
        def rest(f):
            for pb in arm.pose.bones: keyb(pb.name, f)
        for name, end, keys in anims:               # keys: list of (frame, bone, rot, loc)
            new_action(name, end); rest(0)
            for f, bn, rot, loc in keys: keyb(bn, f, rot, loc)
        arm.animation_data.action = None
        for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
        L.export_fbx(os.path.join(self.out, self.fbx + '.fbx'), [arm] + meshes + ats + [colb], with_anim=True)
        mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
        for o in meshes:
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
        print(self.fbx, 'TRIANGLES', L.triangle_count(meshes), 'BOUNDS (x,y,z mm)', tuple(round(v * 1000) for v in (mx - mn)))
        if preview:
            colb.hide_render = True
            L.render_preview(os.path.join(self.out, 'previews', label.lower() + '.png'), meshes, size=(900, 600), views=(('side', (1, 0.0, 0.1)), ('q34', (0.9, -0.8, 0.5))), dist_mult=2.6)


def luger(out, preview=False):
    g = Gun(out, 'Luger_P08', 301); M = g.M
    def frame(mb):                                                       # grip frame with trigger guard (grip raked ~ 15 deg)
        gr = RAD(18)
        mb.box((0, -0.050, -0.058), (0.026, 0.034, 0.098), M['blue'], rot=(gr, 0, 0))
        mb.box((0.0, -0.030, -0.008), (0.026, 0.080, 0.030), M['blue'])                    # frame body under the receiver
        mb.box((0.0, -0.002, -0.026), (0.026, 0.050, 0.014), M['blue'])                    # trigger guard floor
        mb.box((0.0, 0.020, -0.019), (0.012, 0.010, 0.028), M['blue'])                     # guard front
        for sx in (-1, 1):
            mb.box((sx * 0.0145, -0.052, -0.060), (0.003, 0.030, 0.088), M['wood'], rot=(gr, 0, 0))     # walnut grip panels
        mb.box((0.0, -0.066, -0.108), (0.020, 0.028, 0.006), M['blue'])                     # butt plate
        mb.box((0.0, -0.075, -0.005), (0.006, 0.014, 0.012), M['steel'])                    # safety / lanyard loop
    g.part('Luger_Frame', 'Root', frame)
    def receiver(mb):                                                    # barrel + receiver assembly: recoils with the toggle
        mb.cylinder(V(0, 0.015, 0.016), V(0, 0.105, 0.016), 0.0050, 0.0048, M['blue'], 10)        # barrel (100 mm visible muzzle at y=0.105)
        mb.box((0, 0.005, 0.016), (0.022, 0.050, 0.020), M['blue'])                               # barrel extension / receiver front
        mb.box((0, -0.050, 0.020), (0.022, 0.085, 0.024), M['blue'])                              # receiver body
        mb.box((0, 0.100, 0.026), (0.003, 0.006, 0.007), M['steel'])                              # front sight
        mb.box((0, -0.095, 0.034), (0.006, 0.014, 0.006), M['steel'])                             # rear sight
    g.part('Luger_Barrel_Receiver', 'Receiver', receiver)
    def toggle(mb):
        mb.box((0, -0.068, 0.020), (0.010, 0.030, 0.012), M['steel'])                             # front link
        mb.box((0, -0.098, 0.022), (0.010, 0.028, 0.012), M['steel'])                             # rear link
        for sx in (-1, 1):
            mb.cylinder(V(sx * 0.005, -0.083, 0.022), V(sx * 0.0105, -0.083, 0.022), 0.0075, 0.0075, M['steel'], 10)  # knurled toggle knobs
    g.part('Luger_Toggle', 'Toggle', toggle)
    def mag(mb):
        gr = RAD(18)
        mb.box((0, -0.0515, -0.072), (0.020, 0.028, 0.080), M['steel'], rot=(gr, 0, 0))
    g.part('Luger_Magazine', 'Mag', mag)
    def trig(mb): mb.box((0, 0.0, -0.018), (0.006, 0.008, 0.024), M['steel'], rot=(RAD(-12), 0, 0))
    g.part('Luger_Trigger', 'Trigger', trig)
    bones = [('Root', (0, 0, 0), (0, 0.05, 0), None), ('Receiver', (0, 0, 0.02), (0, 0.05, 0.02), 'Root'), ('Toggle', (0, -0.083, 0.022), (0, -0.07, 0.022), 'Receiver'),
             ('Mag', (0, -0.05, -0.03), (0, -0.05, -0.1), 'Root'), ('Trigger', (0, 0.0, -0.005), (0, 0.0, -0.03), 'Root')]
    anims = [('Fire_Cycle', 4, [(1, 'Receiver', (0, 0, 0), (0, -0.012, 0)), (1, 'Toggle', (45, 0, 0), (0, 0, 0)), (2, 'Receiver', (0, 0, 0), (0, -0.012, 0)), (4, 'Receiver', (0, 0, 0), (0, 0, 0)), (4, 'Toggle', (0, 0, 0), (0, 0, 0))]),
             ('Trigger_Pull', 8, [(4, 'Trigger', (-18, 0, 0), (0, 0, 0)), (8, 'Trigger', (0, 0, 0), (0, 0, 0))]),
             ('Mag_Eject', 20, [(8, 'Mag', (0, 0, 0), (0, 0, 0)), (20, 'Mag', (0, 0, 0), (0, 0, -0.10))]),
             ('Toggle_Pull_Back', 20, [(10, 'Toggle', (70, 0, 0), (0, 0, 0)), (10, 'Receiver', (0, 0, 0), (0, -0.02, 0)), (20, 'Toggle', (0, 0, 0), (0, 0, 0)), (20, 'Receiver', (0, 0, 0), (0, 0, 0))])]
    g.finish(bones, (('ATT_Muzzle', (0, 0.105, 0.016)), ('ATT_Eject', (0.012, -0.05, 0.026)), ('ATT_Grip_Hand', (0, -0.055, -0.05)), ('ATT_Holster', (0, -0.04, -0.06))), ((0, 0.0, -0.02), (0.04, 0.22, 0.16)), anims, preview, 'Luger')


def webley(out, preview=False):
    g = Gun(out, 'Webley_Mk_VI', 311); M = g.M
    def frame(mb):                                                       # solid frame, bird's-head butt, top strap with rear sight, trigger guard
        mb.box((0.0, -0.030, -0.005), (0.026, 0.100, 0.052), M['blue'])
        mb.box((0.0, -0.045, 0.026), (0.020, 0.075, 0.010), M['blue'])                     # top strap
        mb.box((0.0, -0.080, 0.034), (0.010, 0.012, 0.008), M['steel'])                    # rear sight notch block
        gr = RAD(32)
        mb.box((0, -0.092, -0.050), (0.030, 0.040, 0.090), M['blue'], rot=(gr, 0, 0))       # grip frame (strap)
        for sx in (-1, 1):
            mb.box((sx * 0.0165, -0.097, -0.052), (0.004, 0.036, 0.082), M['wood'], rot=(gr, 0, 0))   # chequered grip panels
        mb.box((0.0, -0.126, -0.088), (0.024, 0.016, 0.014), M['blue'])                     # butt cap with lanyard ring
        mb.cylinder(V(-0.0105, -0.129, -0.090), V(0.0105, -0.129, -0.090), 0.005, 0.005, M['steel'], 6)
        mb.box((0.0, -0.002, -0.036), (0.012, 0.060, 0.008), M['blue'])                    # trigger guard floor
        mb.box((0.0, 0.026, -0.026), (0.008, 0.008, 0.020), M['blue'])
        mb.cylinder(V(-0.014, 0.020, -0.012), V(0.014, 0.020, -0.012), 0.005, 0.005, M['steel'], 8)  # barrel hinge pin
        mb.box((0.0, 0.002, -0.014), (0.016, 0.040, 0.020), M['blue'])                     # frame lug under the barrel
    g.part('Webley_Frame', 'Root', frame)
    def cyl(mb):
        for k in range(6):                                              # 6 chambers around the cylinder axis (cylinder axis along +Y)
            a = RAD(60 * k)
            mb.cylinder(V(0.0145 * math.cos(a), -0.050, 0.0145 * math.sin(a)), V(0.0145 * math.cos(a), 0.012, 0.0145 * math.sin(a)), 0.0058, 0.0058, M['brass'], 8)
        mb.cylinder(V(0, -0.052, 0), V(0, 0.014, 0), 0.0215, 0.0215, M['blue'], 14)
        mb.cylinder(V(0, -0.056, 0), V(0, -0.052, 0), 0.010, 0.010, M['steel'], 8)                       # ratchet/star end
    g.part('Webley_Cylinder', 'Cylinder', cyl)
    def barrel(mb):                                                      # barrel assembly + upper frame hinged at the front-bottom (top-break)
        mb.cylinder(V(0, 0.018, 0.0), V(0, 0.152, 0.0), 0.0085, 0.0075, M['blue'], 10)                   # 6 in barrel (muzzle y=0.152)
        mb.box((0, 0.020, 0.0), (0.024, 0.040, 0.034), M['blue'])
        mb.box((0, 0.150, 0.011), (0.004, 0.008, 0.008), M['steel'])                                     # front sight
        mb.box((0, 0.065, -0.012), (0.012, 0.100, 0.006), M['blue'])                                     # barrel rib to the lug
        mb.cylinder(V(0, 0.100, -0.008), V(0, 0.152, -0.008), 0.0035, 0.0035, M['steel'], 6)             # ejector rod
    g.part('Webley_Barrel', 'Barrel', barrel)
    def hammer(mb): mb.box((0.0, -0.088, 0.032), (0.006, 0.014, 0.022), M['steel'], rot=(RAD(20), 0, 0))
    g.part('Webley_Hammer', 'Hammer', hammer)
    def trig(mb): mb.box((0.0, 0.0, -0.022), (0.005, 0.008, 0.022), M['steel'], rot=(RAD(-12), 0, 0))
    g.part('Webley_Trigger', 'Trigger', trig)
    bones = [('Root', (0, 0, 0), (0, 0.05, 0), None), ('Barrel', (0, 0.02, -0.012), (0, 0.06, -0.012), 'Root'), ('Cylinder', (0, -0.020, 0), (0, 0.0, 0), 'Root'),
             ('Hammer', (0, -0.088, 0.028), (0, -0.07, 0.028), 'Root'), ('Trigger', (0, 0.0, -0.01), (0, 0.0, -0.03), 'Root')]
    anims = [('Break_Open', 24, [(12, 'Barrel', (-38, 0, 0), (0, 0, 0)), (24, 'Barrel', (0, 0, 0), (0, 0, 0))]),
             ('Cylinder_Rotate', 12, [(12, 'Cylinder', (0, 60, 0), (0, 0, 0))]),
             ('Hammer_Cock', 10, [(5, 'Hammer', (-45, 0, 0), (0, 0, 0)), (10, 'Hammer', (0, 0, 0), (0, 0, 0))]),
             ('Trigger_Pull', 8, [(4, 'Trigger', (-18, 0, 0), (0, 0, 0)), (8, 'Trigger', (0, 0, 0), (0, 0, 0))]),
             ('Fire', 6, [(1, 'Trigger', (-18, 0, 0), (0, 0, 0)), (1, 'Hammer', (-45, 0, 0), (0, 0, 0)), (2, 'Hammer', (0, 0, 0), (0, 0, 0)), (2, 'Cylinder', (0, 60, 0), (0, 0, 0)), (6, 'Trigger', (0, 0, 0), (0, 0, 0)), (6, 'Cylinder', (0, 60, 0), (0, 0, 0))])]
    g.finish(bones, (('ATT_Muzzle', (0, 0.152, 0.0)), ('ATT_Grip_Hand', (0, -0.095, -0.05)), ('ATT_Lanyard', (0, -0.134, -0.09)), ('ATT_Holster', (0, -0.05, -0.05))), ((0, 0.01, -0.02), (0.05, 0.30, 0.18)), anims, preview, 'Webley')
