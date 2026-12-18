import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *; import wheels, bodywork, frame, fork, engine, drive, controls, render
from calib import *
def build(trim=None):
    trim = trim or os.environ.get('SR2_TRIM', 'race')
    if trim == 'stock':
        bodywork.WORN = False; bodywork.COLOR = os.environ.get('SR2_COLOR', 'red')
    wheels.make_wheel("rear", False, REAR)
    wheels.make_wheel("front", True, FRONT)
    bodywork.front_fender(); bodywork.rear_fender(); bodywork.tank(); bodywork.saddle()
    frame.frame()
    fork.fork(); fork.headlamp(); fork.mudflap()
    engine.engine(); engine.carb()
    drive.chain(); drive.cranks(); drive.exhaust_zt(); drive.rear_hub_details()
    if trim != 'stock':
        import race; race.plates()
    controls.controls(); controls.seat_support(); controls.taillamp()
    import attach_sr2; attach_sr2.build()
    print('tris', tris(), trim)

if __name__ == '__main__':
    reset(); build()
    OUT = '/tmp/claude-0/s/222318570627/scratchpad/hero_'
    render.setup(samples=24)
    bpy.data.objects['floor'].hide_render = True
    bpy.context.scene.render.film_transparent = True
    bpy.context.scene.render.resolution_x = 1280; bpy.context.scene.render.resolution_y = 720
    render.shot(OUT + 'side.png', (0.575, -6, 0.42), target=(0.575, 0, 0.42), ortho=1280 / 638.0, lens=50)
