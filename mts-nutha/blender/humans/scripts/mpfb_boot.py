"""Enable MPFB inside a bpy session (isolated python3 -I). Usage: import mpfb_boot; mpfb_boot.boot()"""
import os, bpy
ZIP = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "refs", "mpfb.zip"))
def boot():
    if "bl_ext.user_default.mpfb" not in bpy.context.preferences.addons:
        r = bpy.ops.extensions.package_install_files(filepath=ZIP, repo="user_default", enable_on_install=True)
        assert "FINISHED" in r, r
    import importlib
    return importlib.import_module("bl_ext.user_default.mpfb")
