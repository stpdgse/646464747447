"""Composed preview of the track kit: sand track, tyre wall, fence + bunting, bale chicane, ZIEL gate, marshal post, flags."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
from lib import *; import render, tk_mats, tk_tyre, tk_props, random
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "previews")
def build():
    reset(); rng = random.Random(42)
    # ground: grass field with a sand strip (track, 7 m wide) along X
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.002)); g = bpy.context.object; g.name = "grass"; g.data.materials.append(tk_mats.grass())
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); t = bpy.context.object; t.name = "track"; t.scale = (80, 7.5, 1); t.data.materials.append(tk_mats.sand())
    # tyre wall along the outside (y=-4.6), 14 m
    x = -10.0
    for k in range(6):
        ws = tk_tyre.wall_segment(f"wall{k}", 2.4, 3, rng, 0.5, lod=1)
        for o in ws: o.location.x += x; o.location.y += -4.6
        x += 2.4
    # fence behind the wall
    fe = tk_props.fence("fence", 18.0, rng=rng, post_gap=2.0)
    for o in fe:
        if o.parent is None: o.location.x += -10.0; o.location.y += -6.2
    # bale chicane (inside the track)
    for i in range(3):
        tk_props.square_bale(f"bale{i}", rng, loc=(-2.0 + i * 0.92, 3.4, 0.18), rot=(0, 0, rng.uniform(-0.05, 0.05)))
    tk_props.square_bale("bale3", rng, loc=(-1.55, 3.4, 0.54)); tk_props.square_bale("bale4", rng, loc=(-0.65, 3.4, 0.54), rot=(0, 0, 0.04))
    tk_props.round_bale("rbale", rng, loc=(3.0, 4.6, 0.62), rot=(math.pi / 2, 0, 0.6))
    tk_props.round_bale("rbale2", rng, loc=(5.0, 4.9, 0.62), rot=(math.pi / 2, 0, -0.3))
    # finish gate across the track at x=8
    tk_props.ziel_gate("gate", 8.4, (8.0, 0, 0)).__class__
    gate = bpy.data.objects["gate"]; gate.rotation_euler = (0, 0, -math.pi / 2)
    # marshal post + flags
    tk_props.marshal_post("mp", (-12.0, -3.6, 0), rng=rng)
    tk_props.flag("flag1", "chequer", (7.0, -3.9, 0), (0, 0, 0.4), size=(0.9, 0.65), stick=2.4, wave=0.08)
    tk_props.flag("flag2", "yellow", (4.0, -3.9, 0), (0, 0, 0.2), size=(0.9, 0.65), stick=2.2, wave=0.08)
    # spare tyres loose
    for i, p in enumerate(((-6.5, -3.3), (-6.0, -3.5), (1.5, -3.6))):
        tk_tyre.stack(f"loose{i}", 1 + i % 2, rng, painted=(i == 1), lod=1, base=(p[0], p[1], 0))
if __name__ == "__main__":
    build(); print("tris", tris())
    render.setup(samples=32); sc = bpy.context.scene; sc.render.resolution_x = 1600; sc.render.resolution_y = 900
    fl = bpy.data.objects["floor"]; bpy.data.objects.remove(fl)
    os.makedirs(OUT, exist_ok=True)
    render.shot(os.path.join(OUT, "kit_overview.png"), (-13.0, -12.0, 3.8), target=(0.0, -1.0, 0.8), lens=30)
    render.shot(os.path.join(OUT, "kit_gate.png"), (2.0, -9.5, 2.2), target=(8.0, 0.0, 2.2), lens=30)
    render.shot(os.path.join(OUT, "kit_wall.png"), (-9.0, -7.5, 1.3), target=(-5.0, -4.6, 0.7), lens=40)
