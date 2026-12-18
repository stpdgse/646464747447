"""Floating-part check for every kit asset: parts must touch the ground plane or the main body (touch graph)."""
import sys, os, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
from lib import *; import export, attach
def one(a):
    reset(); export.build(a)
    box("gnd", (80, 80, 0.004), (0, 0, -0.0015))
    bpy.context.view_layer.update()
    print("ASSET", a); attach.components(touch=0.012, skip=(), root="gnd")
if __name__ == "__main__":
    if len(sys.argv) > 1: one(sys.argv[1])
    else:
        for a in export.ASSETS: subprocess.run([sys.executable, "-I", os.path.abspath(__file__), a])
