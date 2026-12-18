import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
import bpy, people
bpy.ops.wm.read_factory_settings(use_empty=True); people.mpfb_boot.boot()
sp = people.random_spec(77, gender="m", age=0.5); arm, body = people.build_person(sp, "rider")
names = [g.name for g in body.vertex_groups]; bones = [b.name for b in arm.data.bones]
print("MATCH", [n for n in names if n in bones][:10], len(names), "mods", [m.type for m in body.modifiers], "has armature mod obj", [m.object for m in body.modifiers if m.type=='ARMATURE'])
print("NONHELPER", [n for n in names if not n.startswith(("joint","helper"))][:80])
v = body.data.vertices[3000]; print([ (body.vertex_groups[g.group].name, round(g.weight,2)) for g in v.groups])
print("SCALE", tuple(arm.scale), tuple(body.scale), tuple(body.dimensions), arm.data.bones["pelvis"].head_local.z, body.matrix_world.to_scale())
