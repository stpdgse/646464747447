import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
import bpy, render, people, math
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "previews")
bpy.ops.wm.read_factory_settings(use_empty=True); people.mpfb_boot.boot()
N = 12; specs = []
for i in range(N):
    sp = people.random_spec(1000 + i); arm, body = people.build_person(sp); arm.location = ((i % 6) * 1.7 - 4.25, (i // 6) * 1.8, 0); specs.append(sp)
    print(i, sp["gender"], round(sp["age"], 2), sp["skin"], sp["outfit"], sp["shoes"], sp["hat"], sp["hair"])
render.setup(samples=24, w=1800, h=900)
os.makedirs(OUT, exist_ok=True)
render.shot(os.path.join(OUT, "people_lineup.png"), (0.0, -11.0, 1.3), target=(0, 0.9, 0.95), lens=55)
