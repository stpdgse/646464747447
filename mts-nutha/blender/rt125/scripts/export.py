"""Build + export both trims: export/rt125_stock.{blend,fbx} and export/rt125_race.{blend,fbx} (git-ignored, reproducible)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
from lib import *; import build_rt
trims = sys.argv[1:]
if not trims:      # one process per trim (a second reset+export in the same bpy process crashes)
    import subprocess
    for t in ("stock", "race"): subprocess.run([sys.executable, "-I", os.path.abspath(__file__), t], check=True)
    sys.exit(0)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "export"); os.makedirs(out, exist_ok=True)
for trim in trims:
    reset(); build_rt.build(trim)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"rt125_{trim}.blend"))
    try:
        bpy.ops.export_scene.fbx(filepath=os.path.join(out, f"rt125_{trim}.fbx"), axis_forward='-Z', axis_up='Y', add_leaf_bones=False, mesh_smooth_type='FACE'); print("fbx ok", trim)
    except Exception as e: print("fbx failed", trim, e)
