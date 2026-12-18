import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
import bpy, mpfb_boot
mpfb_boot.boot()
from bl_ext.user_default.mpfb.services.assetservice import AssetService
from bl_ext.user_default.mpfb.services.locationservice import LocationService
print("ROOTS", AssetService.get_asset_roots())
print("USERDATA", LocationService.get_user_data(), LocationService.get_user_home())
print("EYES", AssetService.list_mhclo_assets(asset_subdir="eyes")[:3], AssetService.find_asset_absolute_path("low-poly", asset_subdir="eyes"))
