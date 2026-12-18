"""Composed paddock/camp preview (step 3)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
from lib import *; import render, tk_mats, tk_tyre, tk_props, tk_build, tk_camp, random
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "previews")
def build():
    reset(); rng = random.Random(11)
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -0.002)); g = bpy.context.object; g.name = "grass"; g.data.materials.append(tk_mats.grass())
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); p = bpy.context.object; p.name = "paddock"; p.scale = (46, 30, 1); p.data.materials.append(tk_mats.sand(tint=(0.38, 0.29, 0.17)))
    cols = [((0.88, 0.86, 0.78), (0.75, 0.35, 0.1)), ((0.9, 0.9, 0.9), (0.15, 0.4, 0.2)), ((0.85, 0.8, 0.6), (0.2, 0.3, 0.6)), ((0.92, 0.9, 0.85), (0.6, 0.1, 0.1))]
    vans = [(0.78, 0.74, 0.62), (0.15, 0.25, 0.55), (0.65, 0.1, 0.08), (0.9, 0.9, 0.88)]
    for i in range(4):   # caravan row with awnings, a van in front of each
        x = -15 + i * 9.0
        tk_camp.caravan(f"cv{i}", (x, 9.5, 0), cols[i][0], cols[i][1], awning=(i % 2 == 0)); bpy.data.objects[f"cv{i}"].rotation_euler = (0, 0, rng.uniform(-0.06, 0.06))
        tk_camp.van(f"van{i}", (x + 5.2, 3.2, 0), vans[i]); bpy.data.objects[f"van{i}"].rotation_euler = (0, 0, math.pi + rng.uniform(-0.05, 0.05)); bpy.data.objects[f"van{i}"].location.x = x + 1.5
    for i in range(4):
        x = -14 + i * 9.0
        tk_camp.camp_set(f"set{i}", (x, -1.5, 0), rng.uniform(-0.2, 0.2), rng=rng)
        tk_camp.kettle_grill(f"gr{i}", (x + 2.0, -2.6, 0)); tk_camp.cooler(f"co{i}", (x - 1.6, -2.4, 0), rng.uniform(0, 3))
        tk_camp.dome_tent(f"dt{i}", (x + 3.2, -5.5, 0), [(0.2, 0.45, 0.75), (0.8, 0.5, 0.1), (0.2, 0.55, 0.25), (0.7, 0.15, 0.15)][i], rot=rng.uniform(0, 6))
        tk_camp.fire_bowl(f"fb{i}", (x + 0.8, -3.6, 0)); tk_camp.camp_chair(f"cc{i}", (x + 1.4, -3.1, 0), 2.0); tk_camp.beer_crates(f"cr{i}", (x - 2.4, -3.3, 0), 2 + i % 2, rng=rng)
    tk_camp.food_stand("food", (-2, -13, 0)); tk_camp.food_stand("food2", (3, -13, 0), text="POMMES", rng=random.Random(9))
    for o in tk_camp.gas_bottle("gb", (6, -12.5, 0)): pass
if __name__ == "__main__":
    build(); print("tris", tris())
    render.setup(samples=32); sc = bpy.context.scene; sc.render.resolution_x = 1600; sc.render.resolution_y = 900
    bpy.data.objects.remove(bpy.data.objects["floor"]); os.makedirs(OUT, exist_ok=True)
    render.shot(os.path.join(OUT, "camp_overview.png"), (-24, -22, 8), target=(-4, 2, 1.2), lens=28)
    render.shot(os.path.join(OUT, "camp_close.png"), (-9, -9, 2.0), target=(-9, 3, 1.3), lens=32)
