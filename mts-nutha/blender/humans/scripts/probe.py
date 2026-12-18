import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
import bpy, json, mpfb_boot
mpfb_boot.boot()
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.assetservice import AssetService
bpy.ops.wm.read_factory_settings(use_empty=True)
mpfb_boot.boot()
h = HumanService.create_human(mask_helpers=True, detailed_helpers=False, extra_vertex_groups=True, feet_on_ground=True, scale=1.0)
s = HumanService.serialize_to_json_string(h); print(s[:900])
print([n for n in dir(AssetService) if not n.startswith('_')])
print(HumanService.get_default_deserialization_settings())
