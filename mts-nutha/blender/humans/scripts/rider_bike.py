"""Seat a rider on the S51 (race trim): build person, kit, IK pose, render."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
import bpy, render, math
from mathutils import Vector, Euler
BASE = os.path.dirname(os.path.abspath(__file__)); PREV = os.path.join(BASE, "..", "previews")
import people, gear

# landmarks measured from the bike models (metres, bike faces +X, left = +Y); lean in degrees of torso pitch
V = lambda *a: Vector(a)
BIKES = {
    "s51": dict(blend=os.path.join(BASE, "..", "..", "s51", "export", "s51_race.blend"), seat=V(0.12, 0, 0.775), grip=V(0.755, 0.285, 0.953), peg=V(0.495, 0.19, 0.245), lean=34, color=dict(accent=(0.78, 0.10, 0.08), helmet_color=(0.92, 0.92, 0.90)), number="48"),
    "sr2": dict(blend=os.path.join(BASE, "..", "..", "sr2", "export", "sr2_race.blend"), seat=V(0.40, 0, 0.80), grip=V(0.84, 0.29, 0.885), peg=V(0.46, 0.18, 0.30), lean=30, color=dict(accent=(0.10, 0.30, 0.75), helmet_color=(0.9, 0.85, 0.2)), number="7"),
    "rt125": dict(blend=os.path.join(BASE, "..", "..", "rt125", "export", "rt125_race.blend"), seat=V(0.33, 0, 0.74), grip=V(0.785, 0.305, 0.875), peg=V(0.40, 0.15, 0.285), lean=28, color=dict(accent=(0.85, 0.55, 0.05), helmet_color=(0.15, 0.15, 0.17)), number="32"),
}
CFG = BIKES["s51"]
SEAT = CFG["seat"]; GRIP = {"l": CFG["grip"], "r": Vector((CFG["grip"].x, -CFG["grip"].y, CFG["grip"].z))}; PEG = {"l": CFG["peg"], "r": Vector((CFG["peg"].x, -CFG["peg"].y, CFG["peg"].z))}
def use_bike(name):
    global CFG, SEAT, GRIP, PEG
    CFG = BIKES[name]; SEAT = CFG["seat"]; GRIP = {"l": CFG["grip"], "r": Vector((CFG["grip"].x, -CFG["grip"].y, CFG["grip"].z))}; PEG = {"l": CFG["peg"], "r": Vector((CFG["peg"].x, -CFG["peg"].y, CFG["peg"].z))}

def empty(name, loc):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); e.location = loc; e.empty_display_size = 0.03; return e

def pose_on_bike(arm, lean_deg=34.0, hip_lift=0.10, knee_out=0.10):
    arm.rotation_euler = (0, 0, math.pi / 2)             # person faces -Y in its own space -> face +X
    bpy.context.view_layer.update()
    pel_local = arm.data.bones["pelvis"].head_local
    # put the pelvis joint above the seat
    arm.location = Vector((SEAT.x, SEAT.y, SEAT.z + hip_lift - pel_local.z)) - (arm.matrix_world.to_3x3() @ Vector((pel_local.x, pel_local.y, 0)))
    bpy.context.view_layer.update()
    pb = arm.pose.bones
    # torso lean forward: distribute over three spine bones, rotation about the armature X axis (lateral), + forward (-Y)
    def rot_about_armature_x(bone, ang):
        b = arm.data.bones[bone]; Rb = b.matrix_local.to_3x3(); q = (Rb.inverted() @ Euler((ang, 0, 0)).to_matrix() @ Rb).to_quaternion()
        pb[bone].rotation_mode = 'QUATERNION'; pb[bone].rotation_quaternion = q
    a = math.radians(lean_deg)
    rot_about_armature_x("pelvis", a * 0.15); rot_about_armature_x("spine_01", a * 0.30); rot_about_armature_x("spine_02", a * 0.30); rot_about_armature_x("spine_03", a * 0.25); rot_about_armature_x("neck_01", -a * 0.35); rot_about_armature_x("head", -a * 0.25)
    bpy.context.view_layer.update()
    marks = []
    for s in ("l", "r"):
        for bone, tgt, pole_off, chain in ((f"lowerarm_{s}", GRIP[s] + Vector((-0.045, 0.0, -0.02)), Vector((0.10, 0.9 * (1 if s == "l" else -1), 0.2)), 2),
                                          (f"calf_{s}", PEG[s] + Vector((-0.115, 0.0, 0.085)), Vector((0.9, 0.30 * (1 if s == "l" else -1) + 0.2 * (1 if s == "l" else -1), 0.7)), 2)):
            t = empty(f"ik_{bone}", tgt); p = empty(f"pole_{bone}", tgt + pole_off)
            c = pb[bone].constraints.new('IK'); c.target = t; c.pole_target = p; c.chain_count = chain; c.pole_angle = math.radians(-90 if "arm" in bone else -90); c.use_tail = True
            marks += [t, p]
    bpy.context.view_layer.update()
    return marks

def curl_hands(arm, ang=1.0):
    for s in ("l", "r"):
        for f in ("index", "middle", "ring", "pinky"):
            for i in (1, 2, 3):
                b = arm.pose.bones[f"{f}_{i:02d}_{s}"]; b.rotation_mode = 'XYZ'; b.rotation_euler = (ang * (0.7 if i == 1 else 1.0), 0, 0)

def build(seed=77, colors=None):
    sp = people.random_spec(seed, gender="m", age=0.5); sp.update(outfit=[], shoes=None, hat=None, hair=None, muscle=0.6, weight=0.45, height=0.5)
    arm, body = people.build_person(sp, "rider"); bpy.context.view_layer.update()
    kit = gear.race_gear(arm, body, **(colors or CFG['color']))
    marks = pose_on_bike(arm, lean_deg=CFG['lean']); curl_hands(arm)
    return arm, body, kit, marks

if __name__ == "__main__":
    which = sys.argv[-1] if sys.argv[-1] in BIKES else "s51"; use_bike(which)
    bpy.ops.wm.open_mainfile(filepath=CFG["blend"]); people.mpfb_boot.boot()
    arm, body, kit, marks = build()
    for o in bpy.data.objects:
        if o.name == "floor": bpy.data.objects.remove(o)
    render.setup(samples=32, w=1400, h=1000)
    render.shot(os.path.join(PREV, f"rider_{which}_side.png"), (0.4, -3.3, 1.0), target=(0.4, 0, 0.9), lens=40)
    render.shot(os.path.join(PREV, f"rider_{which}_q3.png"), (2.4, -2.2, 1.5), target=(0.4, 0, 0.9), lens=38)
