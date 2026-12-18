import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
import bpy, mpfb_boot, render
bpy.ops.wm.open_mainfile(filepath="/tmp/claude-0/s/222318570627/scratchpad/mpfb/p1.blend"); mpfb_boot.boot()
render.setup(samples=32, w=900, h=1200)
render.shot("/tmp/claude-0/s/222318570627/scratchpad/mpfb/p1.png", (0.0, -3.2, 1.15), target=(0, 0, 0.9), lens=50)
