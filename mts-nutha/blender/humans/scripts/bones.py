import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
import bpy, people
bpy.ops.wm.read_factory_settings(use_empty=True); people.mpfb_boot.boot()
sp = people.random_spec(5, gender="m", age=0.5); arm, body = people.build_person(sp, "r")
print("BONES", [(b.name, b.parent.name if b.parent else None) for b in arm.data.bones][:80])
print("NBONES", len(arm.data.bones))
print("VGROUPS", [g.name for g in body.vertex_groups][:60])
bb = [tuple(round(v,3) for v in (arm.matrix_world @ arm.data.bones[n].head_local)) for n in ("pelvis","spine_01","head","hand_l","foot_l") if n in arm.data.bones]
print("POS", bb)
import os
d = os.path.expanduser("~/.config/blender/5.3/extensions/user_default/mpfb/data/poses/game_engine_fk"); print(os.listdir(d)[:10])
