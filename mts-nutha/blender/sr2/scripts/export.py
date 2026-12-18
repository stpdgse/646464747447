"""Build the hero SR2 and write src.blend + FBX into ../export (git-ignored, reproducible)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *; import build_hero
trims = sys.argv[1:]
if not trims:
    import subprocess
    for t in ('race', 'stock'): subprocess.run([sys.executable, '-I', os.path.abspath(__file__), t], check=True)
    sys.exit(0)
reset(); build_hero.build(trims[0])
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "export"); os.makedirs(out, exist_ok=True)
for o in list(bpy.data.objects):
    if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"sr2_{trims[0]}.blend"))
try:
    bpy.ops.export_scene.fbx(filepath=os.path.join(out, f"sr2_{trims[0]}.fbx"), use_selection=False, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', apply_unit_scale=True, add_leaf_bones=False, mesh_smooth_type='FACE')
    print("fbx ok")
except Exception as e:
    print("fbx failed:", e)
