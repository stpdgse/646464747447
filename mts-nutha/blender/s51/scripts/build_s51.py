import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
from lib import *
import render
from calib_s51 import *
import s51_wheels, s51_body
MODS = ("s51_frame", "s51_front", "s51_engine", "s51_drive", "s51_decals", "s51_attach", "s51_details", "s51_attach2")
def build(trim=None):
    trim = trim or os.environ.get('S51_TRIM', 'stock')
    s51_wheels.build(); s51_body.build()
    for mod in MODS:
        try:
            m = __import__(mod); m.build()
        except ModuleNotFoundError as e:
            if e.name != mod: raise
    if trim == "race":
        import s51_race; s51_race.apply()
    print("tris", tris(), trim)
if __name__ == "__main__":
    reset(); build()
    render.setup(samples=16)
    bpy.data.objects['floor'].hide_render = True
    sc = bpy.context.scene; sc.render.film_transparent = True; sc.render.resolution_x = 1890; sc.render.resolution_y = 1260
    render.shot('/tmp/claude-0/s/222318570627/scratchpad/s51_side.png', (0.7, -6, 0.5), target=(0.7, 0, 0.5), ortho=1890 / 904.0, lens=50)
