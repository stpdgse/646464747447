import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.append(os.path.join(HERE, "..", "..", "common"))
from lib import *; import build_hero, clipcheck, attach
ALLOW = [
    ("head_tube", "spine"), ("head_tube", "steer_stem"), ("head_tube", "upper_crown"), ("head_tube", "down_tube"), ("steer_stem", "upper_crown"), ("upper_crown", "fork_blade_*"),
    ("spine", "down_tube"), ("spine", "seat_tower*"), ("seat_tower*", "seat_*"), ("seat_post", "seat_*"), ("seat_rail_*", "seat_*"), ("seat_strut_*", "seat_*"),
    ("swing_arm_*", "swing_*"), ("swing_arm_*", "rear_stay_*"), ("lower_box_*", "swing_arm_*"), ("lower_box_*", "lower_box_*"),
    ("fork_blade_*", "fork_link_*"), ("fork_link_*", "link_pivot_*"), ("fork_blade_*", "link_pivot_*"), ("handlebar_*", "grip*"), ("handlebar_*", "bar_clamp"), ("handlebar_*", "perch_*"),
    ("handlebar_*", "shift_band"), ("grip_*", "shift_band"), ("grip_sleeve_*", "shift_band"), ("grip_*", "grip_*"), ("lever_*", "perch_*"), ("lever_*", "lever_*"), ("perch_*", "cable_*"), ("bar_clamp", "steer_stem"),
    ("carb_*", "carb_*"), ("float_bowl*", "carb_*"), ("tickler*", "carb_*"), ("intake_stub", "*"), ("cylinder_*", "cylinder_*"), ("plug_*", "plug_*"), ("plug_*", "cylinder_head"),
    ("clutch_cover", "crankcase"), ("magneto_*", "crankcase"), ("cover_*", "crankcase"), ("exhaust_*", "zt_*"), ("zt_*", "zt_*"), ("lamp_*", "lamp_*"), ("ignition_*", "lamp_*"),
    ("fork_cap_*", "fork_*"), ("tank", "tank_*"), ("tank_neck", "tank_cap"), ("crank_*", "crank_*"), ("pedal_*", "pedal_*"), ("pedal_*", "crank_*"),
    ("sprocket_*", "*_hub_*"), ("sprocket_*", "chain_*"), ("rear_*", "rear_*"), ("front_*", "front_*"), ("tail_*", "tail_*"), ("seat_spring", "*"), ("seat_front_spring", "*"),
    ("engine_shield_*", "shield_boss_*"), ("fuel_*", "*"), ("cable_*", "*"), ("saddle_top", "seat_*"), ("crankcase", "lower_box_*"), ("crankcase", "cylinder_*"), ("crankcase", "float_bowl"), ("perch_*", "perch_*"), ("grip_*", "grip_end_*"), ("tank_mount_*", "*"), ("plate_bracket*", "*"), ("lower_box_bolt*", "*"), ("tower_rivet*", "*"), ("seat_spring*", "*"), ("tail_*", "rear_fender"), ("tail_housing", "tail_lens"),
]
MUST = [("grip_*", "handlebar_*"), ("perch_[-1]*", "handlebar_*"), ("lever_*", "perch_*"), ("tank", "tank_mount_*"), ("tail_housing", "rear_fender"), ("plate_rear_*", "plate_bracket_*"), ("plate_front", "plate_bracket_front"),
        ("front_tyre", "front_rim"), ("rear_tyre", "rear_rim"), ("saddle_top", "seat_*"), ("lamp_shell", "*"), ("front_*_sleeve", "front_*"), ("kick_*", "kick_*")]
if __name__ == "__main__":
    reset(); build_hero.build()
    res = clipcheck.run(tol=0.006, allow=ALLOW, max_report=60)
    loose = attach.components(touch=0.004, root='head_tube')
    bad = attach.must_touch(MUST)
    sys.exit(1 if (res or loose or bad) else 0)
