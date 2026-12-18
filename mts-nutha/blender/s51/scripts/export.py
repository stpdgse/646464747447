import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
from lib import *; import build_s51
trims = sys.argv[1:]
if not trims:
    import subprocess
    for t in ("stock", "race"): subprocess.run([sys.executable, "-I", os.path.abspath(__file__), t], check=True)
    sys.exit(0)
reset(); build_s51.build(trims[0])
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "export"); os.makedirs(out, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"s51_{trims[0]}.blend"))
try:
    bpy.ops.export_scene.fbx(filepath=os.path.join(out, f"s51_{trims[0]}.fbx"), axis_forward='-Z', axis_up='Y', add_leaf_bones=False, mesh_smooth_type='FACE', path_mode='COPY', embed_textures=True); print("fbx ok")
except Exception as e: print("fbx failed", e)
