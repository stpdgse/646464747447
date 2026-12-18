import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from lib import *; import wheels, render, importlib
reset()
w1 = wheels.make_wheel("rear", False, (0, 0, 0.2925))
w2 = wheels.make_wheel("front", True, (1.15, 0, 0.2925))
print("tris", tris())
render.setup(samples=24)
out = "/tmp/claude-0/s/222318570627/scratchpad/wheel_"
render.shot(out + "side.png", (0.575, -6, 0.3), target=(0.575, 0, 0.3), ortho=1.9, lens=50)
