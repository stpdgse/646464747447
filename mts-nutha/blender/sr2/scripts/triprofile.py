import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *; import build_hero
reset(); build_hero.build()
deps = bpy.context.evaluated_depsgraph_get()
rows = []
for o in bpy.context.scene.objects:
    if o.type != 'MESH': continue
    e = o.evaluated_get(deps); me = e.to_mesh()
    rows.append((sum(len(p.vertices) - 2 for p in me.polygons), o.name)); e.to_mesh_clear()
rows.sort(reverse=True)
print(sum(r[0] for r in rows))
for n, nm in rows[:25]: print(n, nm)
