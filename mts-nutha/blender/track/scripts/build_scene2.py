"""Composed fest-ground preview: Rennstall, control trailer, registration + inspection tents, with the track kit."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
from lib import *; import render, tk_mats, tk_tyre, tk_props, tk_build, random
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "previews")
def build():
    reset(); rng = random.Random(7)
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -0.002)); g = bpy.context.object; g.name = "grass"; g.data.materials.append(tk_mats.grass())
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 14, 0)); t = bpy.context.object; t.name = "track"; t.scale = (90, 8, 1); t.data.materials.append(tk_mats.sand())
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -14, 0)); p = bpy.context.object; p.name = "paddock"; p.scale = (60, 22, 1); p.data.materials.append(tk_mats.sand(tint=(0.36, 0.28, 0.17)))
    tk_build.rennstall("rennstall", (4, -24, 0))
    tk_build.control_trailer("trailer", (-18, -9, 0)); bpy.data.objects["trailer"].rotation_euler = (0, 0, 0)
    tk_build.registration_tent("reg", (-9, -10, 0), rng=rng); tk_build.inspection_tent("insp", (-3, -10, 0), rng=rng)
    # fence + tyre wall along track edge
    x = -16.0
    for k in range(6):
        ws = tk_tyre.wall_segment(f"wall{k}", 2.4, 3, rng, 0.5, lod=1)
        for o in ws: o.location.x += x; o.location.y += 9.6
        x += 2.4
    fe = tk_props.fence("fence", 16.0, rng=rng)
    for o in fe:
        if o.parent is None: o.location.x += -16.0; o.location.y += 8.2
    tk_props.ziel_gate("gate", 9.0, (14, 14, 0)); bpy.data.objects["gate"].rotation_euler = (0, 0, -math.pi / 2)
if __name__ == "__main__":
    build(); print("tris", tris())
    render.setup(samples=32); sc = bpy.context.scene; sc.render.resolution_x = 1600; sc.render.resolution_y = 900
    bpy.data.objects.remove(bpy.data.objects["floor"]); os.makedirs(OUT, exist_ok=True)
    render.shot(os.path.join(OUT, "fest_overview.png"), (-26, -30, 9), target=(-2, -8, 1.5), lens=30)
    render.shot(os.path.join(OUT, "fest_track_side.png"), (-22, 2, 2.4), target=(-6, -8, 1.8), lens=30)
