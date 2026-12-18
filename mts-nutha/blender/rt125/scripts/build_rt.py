import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
from lib import *
import render
from calib_rt import *
import rt_wheels, rt_body
def build(trim=None):
    trim = trim or os.environ.get('RT_TRIM', 'stock')
    rt_wheels.build(); rt_body.build()
    for mod in ("rt_frame", "rt_front", "rt_engine", "rt_drive", "rt_details", "rt_attach"):
        try:
            m = __import__(mod); m.build()
        except ModuleNotFoundError as e:
            if e.name != mod: raise
    if trim == "race":
        import rt_race; rt_race.apply()
    print("tris", tris(), trim)
if __name__ == "__main__":
    reset(); build()
    render.setup(samples=16)
    bpy.data.objects['floor'].hide_render = True
    sc = bpy.context.scene; sc.render.film_transparent = True; sc.render.resolution_x = 1620; sc.render.resolution_y = 1215
    render.shot('/tmp/claude-0/s/222318570627/scratchpad/rt_side.png', (0.6, -6, 0.40), target=(0.6, 0, 0.40), ortho=1620 / 806.0, lens=50)
