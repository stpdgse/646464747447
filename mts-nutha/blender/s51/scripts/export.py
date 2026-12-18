import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
from lib import *; import build_s51
reset(); build_s51.build()
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "export"); os.makedirs(out, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "s51_hero.blend"))
try:
    bpy.ops.export_scene.fbx(filepath=os.path.join(out, "s51_hero.fbx"), axis_forward='-Z', axis_up='Y', add_leaf_bones=False, mesh_smooth_type='FACE', path_mode='COPY', embed_textures=True); print("fbx ok")
except Exception as e: print("fbx failed", e)
