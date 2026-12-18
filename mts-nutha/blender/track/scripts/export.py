"""Export each track-kit asset to blend + FBX (git-ignored export/). One process per asset (bpy reset+export twice in one process crashes)."""
import sys, os, subprocess, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
from lib import *
HERE = os.path.dirname(os.path.abspath(__file__)); EXP = os.path.join(HERE, "..", "export")
ASSETS = ["tyre_stack_black", "tyre_stack_white", "tyre_wall_2m4", "fence_6m", "bale_square", "bale_round", "flag_chequer", "flag_rack", "ziel_gate", "marshal_post", "control_trailer", "registration_tent", "inspection_tent", "rennstall", "caravan", "van", "dome_tent", "camp_set", "kettle_grill", "beer_crates", "food_stand", "toilet_row", "crowd_barrier", "road_signs", "entrance_gate", "tractor", "ambulance", "bike_trailer", "generator", "light_mast", "info_board", "bin_parasol"]
def build(a):
    import random, tk_tyre, tk_props, tk_build, tk_camp, tk_misc
    reset(); rng = random.Random(5)
    if a == "tyre_stack_black": tk_tyre.stack("tyres", 3, rng, painted=False, lod=0)
    elif a == "tyre_stack_white": tk_tyre.stack("tyres", 3, rng, painted=True, lod=0)
    elif a == "tyre_wall_2m4": tk_tyre.wall_segment("wall", 2.4, 3, rng, 0.5, lod=1)
    elif a == "fence_6m": tk_props.fence("fence", 6.0, rng=rng)
    elif a == "bale_square": tk_props.square_bale("bale", rng, loc=(0, 0, 0.18))
    elif a == "bale_round": tk_props.round_bale("bale", rng, loc=(0, 0, 0.62), rot=(math.pi / 2, 0, 0))
    elif a == "flag_chequer": tk_props.flag("flag", "chequer", stick=2.4, size=(0.9, 0.65))
    elif a == "flag_rack": tk_props.flag_stand("rack")
    elif a == "ziel_gate": tk_props.ziel_gate("gate", 8.4)
    elif a == "marshal_post": tk_props.marshal_post("post")
    elif a == "control_trailer": tk_build.control_trailer("trailer")
    elif a == "registration_tent": tk_build.registration_tent("reg", rng=rng)
    elif a == "inspection_tent": tk_build.inspection_tent("insp", rng=rng)
    elif a == "caravan": tk_camp.caravan("caravan")
    elif a == "van": tk_camp.van("van")
    elif a == "dome_tent": tk_camp.dome_tent("dome")
    elif a == "camp_set": tk_camp.camp_set("campset", (0, 0, 0), 0.0, rng=rng); tk_camp.cooler("cooler", (-1.6, -1.0, 0)); tk_camp.camp_chair("chair", (1.0, -1.1, 0))
    elif a == "kettle_grill": tk_camp.kettle_grill("grill", (0, 0, 0)); tk_camp.fire_bowl("fire", (1.0, 0, 0)); tk_camp.gas_bottle("gas", (-0.8, 0, 0))
    elif a == "beer_crates": tk_camp.beer_crates("crates", (0, 0, 0), 3, rng=rng)
    elif a == "food_stand": tk_camp.food_stand("foodstand", rng=rng)
    elif a == "toilet_row": tk_misc.toilet_row("toilets", n=5)
    elif a == "crowd_barrier": tk_misc.crowd_barrier("barrier", n=4)
    elif a == "road_signs": tk_misc.road_sign("fahrerlager", "FAHRERLAGER", (0, 0, 0), (1.3, 0.45)); tk_misc.road_sign("parken", "PARKEN", (1.5, 0, 0), (1.0, 0.45), (0.1, 0.4, 0.2)); tk_misc.speed_sign("speed", (3.0, 0, 0), "10")
    elif a == "entrance_gate": tk_misc.entrance_gate("entrance")
    elif a == "tractor": tk_misc.tractor("tractor")
    elif a == "ambulance": tk_misc.ambulance("ambulance")
    elif a == "bike_trailer": tk_misc.bike_trailer("biketrailer")
    elif a == "generator": tk_misc.generator("generator")
    elif a == "light_mast": tk_misc.light_mast("lightmast")
    elif a == "info_board": tk_misc.info_board("infoboard")
    elif a == "bin_parasol": tk_misc.waste_bin("bin"); tk_misc.parasol("parasol", (1.5, 0, 0))
    elif a == "rennstall": tk_build.rennstall("rennstall", rng=rng)

def make(a):
    build(a)
    os.makedirs(EXP, exist_ok=True); p = os.path.join(EXP, a)
    bpy.ops.wm.save_as_mainfile(filepath=p + ".blend")
    bpy.ops.export_scene.fbx(filepath=p + ".fbx", use_selection=False, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, path_mode='COPY', embed_textures=False)
    print(a, "tris", tris())
if __name__ == "__main__":
    if len(sys.argv) > 1: make(sys.argv[1])
    else:
        for a in ASSETS: subprocess.run([sys.executable, "-I", os.path.abspath(__file__), a], check=True)
