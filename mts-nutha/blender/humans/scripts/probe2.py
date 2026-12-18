import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
import bpy, json, mpfb_boot
mpfb_boot.boot()
bpy.ops.wm.read_factory_settings(use_empty=True); mpfb_boot.boot()
from bl_ext.user_default.mpfb.services.humanservice import HumanService
d = {"clothes": ["male_casualsuit01/male_casualsuit01.mhclo", "shoes03/shoes03.mhclo"], "color_adjustments": {}, "expressions": [], "eyebrows": "eyebrow001/eyebrow001.mhclo", "eyelashes": "eyelashes01/eyelashes01.mhclo", "eyes": "low-poly/low-poly.mhclo", "eyes_material_settings": {}, "eyes_material_type": "MAKESKIN",
     "hair": "short02/short02.mhclo", "makeup": [], "phenotype": {"age": 0.5, "cupsize": 0.5, "firmness": 0.5, "gender": 1.0, "height": 0.6, "muscle": 0.5, "proportions": 0.5, "race": {"african": 0.1, "asian": 0.1, "caucasian": 0.8}, "weight": 0.5},
     "proxy": "", "rig": "default", "skin_material_settings": {}, "skin_material_type": "MAKESKIN", "skin_mhmat": "young_caucasian_male/young_caucasian_male.mhmat", "targets": [], "teeth": "teeth_base/teeth_base.mhclo", "tongue": "tongue01/tongue01.mhclo", "name": "p1"}
s = HumanService.get_default_deserialization_settings(); s["scale"] = 0.1; s["override_rig"] = "PRESET"
h = HumanService.deserialize_from_dict(d, s)
print("HUMAN", h, [o.name for o in bpy.data.objects])
bpy.ops.wm.save_as_mainfile(filepath="/tmp/claude-0/s/222318570627/scratchpad/mpfb/p1.blend")
