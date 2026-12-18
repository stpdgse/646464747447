"""Composed fest entrance / parking / utilities preview (step 4)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
from lib import *; import render, tk_mats, tk_props, tk_camp, tk_misc, random
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "previews")
def build():
    reset(); rng = random.Random(21)
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -0.002)); g = bpy.context.object; g.name = "grass"; g.data.materials.append(tk_mats.grass())
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 4, 0)); p = bpy.context.object; p.name = "road"; p.scale = (60, 6, 1); p.data.materials.append(tk_mats.sand(tint=(0.33, 0.27, 0.19)))
    tk_misc.entrance_gate("ent", (-2.2, 4, 0))
    tk_misc.road_sign("s1", "FAHRERLAGER", (-8, 0.5, 0), (1.3, 0.45), rot=0.0); tk_misc.road_sign("s2", "PARKEN", (6, 0.5, 0), (1.0, 0.45), (0.1, 0.4, 0.2)); tk_misc.speed_sign("sp", (-12, 0.5, 0), "10")
    tk_misc.crowd_barrier("cb1", (-8, 8.5, 0), 5); tk_misc.crowd_barrier("cb2", (4, 8.5, 0), 4)
    # parking field behind: rows of vans and caravans on grass, rope poles
    cols = [(0.78, 0.74, 0.62), (0.15, 0.25, 0.55), (0.65, 0.1, 0.08), (0.9, 0.9, 0.88), (0.2, 0.4, 0.25)]
    for r_ in range(2):
        for i in range(6):
            tk_camp.van(f"pv{r_}{i}", (-14 + i * 5.2, -7 - r_ * 6.5, 0), cols[(i + r_) % 5]); bpy.data.objects[f"pv{r_}{i}"].rotation_euler = (0, 0, math.pi / 2 + rng.uniform(-0.05, 0.05))
    tk_misc.toilet_row("wc", (14, 12, 0), 5); tk_misc.info_board("ib", (11, 7.5, 0), rot=0.0)
    tk_misc.tractor("tr", (-18, 11, 0)); tk_misc.ambulance("amb", (-13, 12, 0)); tk_misc.bike_trailer("bt", (-8, 12.5, 0)); tk_misc.generator("gen", (-4, 12.5, 0)); tk_misc.light_mast("lm", (-1, 12.5, 0))
    for i in range(4): tk_misc.waste_bin(f"bin{i}", (2 + i * 1.2, 12.5, 0)); 
    tk_misc.parasol("pa", (9, 12, 0))
if __name__ == "__main__":
    build(); print("tris", tris())
    render.setup(samples=32); sc = bpy.context.scene; sc.render.resolution_x = 1600; sc.render.resolution_y = 900
    bpy.data.objects.remove(bpy.data.objects["floor"]); os.makedirs(OUT, exist_ok=True)
    render.shot(os.path.join(OUT, "entrance_overview.png"), (-20, -16, 9), target=(0, 6, 1.2), lens=28)
    render.shot(os.path.join(OUT, "entrance_close.png"), (-3, -4, 2.5), target=(-2, 8, 1.5), lens=30)
