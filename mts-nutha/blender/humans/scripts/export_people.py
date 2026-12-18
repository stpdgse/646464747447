"""Export rigged crowd people (game-engine rig, Unity humanoid friendly names) and posed riders as FBX.
python3 -I export_people.py crowd [count]   |   python3 -I export_people.py rider <s51|sr2|rt125>   |   python3 -I export_people.py all"""
import sys, os, json, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
HERE = os.path.dirname(os.path.abspath(__file__)); EXP = os.path.join(HERE, "..", "export"); os.makedirs(EXP, exist_ok=True)

def fbx(path, objs, armature=True):
    import bpy
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, path_mode='COPY', embed_textures=True,
                             add_leaf_bones=False, use_armature_deform_only=True, object_types={'ARMATURE', 'MESH'}, mesh_smooth_type='FACE', armature_nodetype='NULL')

def crowd_one(seed):
    import bpy, people
    bpy.ops.wm.read_factory_settings(use_empty=True); people.mpfb_boot.boot()
    sp = people.random_spec(seed); arm, body = people.build_person(sp, f"person_{seed}"); bpy.context.view_layer.update()
    objs = [arm] + people.parts(arm)
    out = os.path.join(EXP, "people"); os.makedirs(out, exist_ok=True)
    fbx(os.path.join(out, f"person_{seed}.fbx"), objs)
    json.dump(sp, open(os.path.join(out, f"person_{seed}.json"), "w"), indent=1)
    print("EXPORTED", seed, sum(len(o.data.vertices) for o in objs if o.type == 'MESH'))

def rider_one(which):
    import bpy, rider_bike, people
    rider_bike.use_bike(which); bpy.ops.wm.open_mainfile(filepath=rider_bike.CFG["blend"]); people.mpfb_boot.boot()
    arm, body, kit, marks = rider_bike.build()
    deps = bpy.context.evaluated_depsgraph_get(); baked = []
    for o in [body] + people.parts(arm) + kit:
        if o.type != 'MESH' or o.hide_render: continue
        ev = o.evaluated_get(deps); me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=deps)
        n = bpy.data.objects.new("rider_" + o.name, me); bpy.context.scene.collection.objects.link(n); n.matrix_world = o.matrix_world.copy()
        n.parent = None
        for m in o.data.materials: n.data.materials.append(m)
        baked.append(n)
    # mesh coordinates are already in world space after evaluation -> clear the object transform
    for n in baked:
        mw = n.matrix_world.copy(); n.data.transform(mw); n.matrix_world = type(mw)()
    out = os.path.join(EXP, "riders"); os.makedirs(out, exist_ok=True)
    fbx(os.path.join(out, f"rider_{which}_posed.fbx"), baked, armature=False)
    print("EXPORTED rider", which, len(baked))

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "all":
        for w in ("s51", "sr2", "rt125"): subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "rider", w], check=True)
        subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "crowd", "24"], check=True)
    elif a[0] == "rider": rider_one(a[1])
    elif a[0] == "crowd":
        if len(a) > 2: crowd_one(int(a[2]))
        else:
            for i in range(int(a[1]) if len(a) > 1 else 24): subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "crowd", "x", str(1000 + i)], check=True)
