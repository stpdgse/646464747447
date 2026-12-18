import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
from lib import *; import build_s51, clipcheck, attach
ALLOW = [
    ("head_tube", "top_rail_*"), ("head_tube", "down_tube"), ("head_tube", "steer_stem"), ("head_tube", "*yoke*"), ("steer_stem", "*yoke*"), ("*yoke*", "fork_*"), ("fork_*", "fork_*"),
    ("top_rail_*", "top_rail_*"), ("top_rail_*", "seat_stay_*"), ("top_rail_*", "shock_post_*"), ("seat_stay_*", "swing_*"), ("seat_stay_*", "lower_body"), ("down_tube", "lower_body"), ("down_tube", "seat_stay_*"),
    ("lower_body", "swing_*"), ("swing_*", "swing_*"), ("swing_arm_*", "shock_*"), ("swing_brace_*", "shock_*"), ("shock_*", "shock_*"), ("shock_post_*", "shock_*"), ("shock_post_*", "swing_*"),
    ("handlebar_*", "grip_*"), ("handlebar_*", "bar_clamp"), ("handlebar_*", "perch_*"), ("handlebar_*", "*_housing"), ("handlebar_*", "mirror_*"), ("grip_*", "*_housing"), ("grip_*", "grip_end_*"), ("lever_*", "perch_*"), ("lever_*", "knob_lever_*"), ("perch_*", "perch_lug_*"), ("perch_*", "*_housing"), ("perch_*", "lever_*"), ("bar_clamp", "steer_stem"), ("bar_clamp", "*yoke*"),
    ("mirror_*", "mirror_*"), ("lamp_*", "lamp_*"), ("speedo_*", "speedo_*"), ("front_ind_*", "front_ind_*"), ("rear_ind_*", "rear_ind_*"), ("tail_*", "tail_*"),
    ("cyl_*", "cyl_*"), ("head_*", "head_*"), ("head_core", "cyl_*"), ("plug_*", "plug_*"), ("plug_*", "head_*"), ("carb_*", "carb_*"), ("intake_stub", "carb_*"), ("intake_stub", "cyl_*"), ("intake_stub", "crankcase"), ("air_hose", "carb_*"), ("fuel_*", "*"),
    ("crankcase", "*cover*"), ("crankcase", "lower_body"), ("crankcase", "cyl_*"), ("crankcase", "output_boss"), ("crankcase", "carb_*"), ("clutch_*", "clutch_*"), ("*cover*", "decal_*"),
    ("exhaust_*", "exhaust_*"), ("kick_*", "kick_*"), ("gear_*", "gear_*"), ("footrest_*", "footrest_*"), ("footrest_*", "lower_body"), ("stand_*", "stand_*"), ("stand_*", "lower_body"),
    ("sprocket_*", "*_hub_*"), ("sprocket_*", "chain_*"), ("sprocket_*", "*spacer"), ("rear_sprocket_spacer", "*_hub_*"), ("output_boss", "sprocket_*"), ("chain_guard", "chain_*"), ("chain_guard", "sprocket_*"),
    ("tank", "tank_*"), ("tank", "decal_*"), ("seat_top", "seat_*"), ("seat_pan", "seat_*"), ("seat_top", "decal_*"), ("side_cover_*", "decal_*"), ("side_cover_*", "swirl_*"), ("side_cover_*", "cover_lock_*"),
    ("rack_*", "rack_*"), ("rack_*", "top_rail_*"), ("rack_*", "seat_*"), ("*_bracket*", "*"), ("*_mount_*", "*"), ("*_stud_*", "*"), ("*_stalk_*", "*"), ("cable_*", "*"),
    ("rear_flap", "rear_fender"), ("top_rail_*", "*yoke*"), ("top_rail_*", "down_tube"), ("top_rail_*", "down_tube_*"), ("down_tube", "steer_stem"), ("bracket_*", "*"), ("crankcase", "*_shaft"), ("chain_guard", "swing_*"), ("plug_lead", "down_tube_*"), ("stand_bracket_*", "*"), ("down_tube", "*yoke*"), ("down_tube_*", "down_tube"), ("down_tube_*", "lower_body"), ("down_tube_*", "head_tube"), ("front_torque_arm", "front_hub_*"), ("front_torque_arm", "fork_*"), ("seat_top", "seat_top"), ("seat_pleat_*", "seat_*"), ("tank_bead_*", "tank"), ("cover_rim_*", "side_cover_*"), ("rack_cord_*", "*"), ("axle_plate*", "*"), ("chain_adjuster_*", "*"), ("cs_bolt_*", "*"), ("head_nut_*", "*"), ("drain_plug", "*"), ("oil_filler", "*"), ("choke_*", "*"), ("exhaust_weld_*", "exhaust_*"), ("exhaust_tip", "exhaust_*"), ("front_flap", "front_*"), ("rear_reflector", "*"), ("switch_button_*", "*_housing"), ("flap_bracket_*", "*"), ("plate_*", "plate_*"), ("plate_arm_*", "*"), ("tank_mat", "tank*"), ("tank_mat", "decal_*"), ("reflector_bracket", "*"), ("lamp_*", "speedo_*"), ("rear_flap", "tail_*"), ("front_fender", "fork_*"),
]
MUST = [("grip_*", "handlebar_*"), ("perch_*", "handlebar_*"), ("lever_*", "perch_*"), ("mirror_clamp_*", "handlebar_*"), ("throttle_housing", "handlebar_*"), ("switch_housing", "handlebar_*"),
        ("tank", "tank_mount_*"), ("seat_pan", "seat_stud_*"), ("side_cover_*", "cover_bracket_*"), ("front_fender", "ffender_bracket_*"), ("rear_fender", "rfender_bracket_*"),
        ("tail_housing", "bracket_tail_housing"), ("lamp_shell", "lamp_bracket_*"), ("speedo_housing", "speedo_bracket"), ("horn_dome", "horn_bracket"),
        ("front_tyre", "front_rim"), ("rear_tyre", "rear_rim"), ("chain_plates", "sprocket_*"), ("fuel_tap", "tank"), ("kick_lever", "kick_shaft"), ("gear_lever", "gear_shaft"),
        ("decal_tank_simson_*", "tank"), ("decal_cover_s51_*", "side_cover_*")]
if __name__ == "__main__":
    reset(); build_s51.build()
    res = clipcheck.run(tol=0.006, allow=ALLOW, max_report=60)
    clipcheck.save(res, "/tmp/claude-0/s/222318570627/scratchpad/clip_s51.json")
    loose = attach.components(touch=0.004, root='head_tube')
    bad = attach.must_touch(MUST)
    sys.exit(1 if (res or loose or bad) else 0)
