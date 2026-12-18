import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
from lib import *; import build_rt, clipcheck, attach
ALLOW = [
    ("head_tube", "top_tube"), ("head_tube", "down_tube"), ("head_tube", "steer_stem"), ("head_tube", "*yoke*"), ("steer_stem", "*yoke*"), ("*yoke*", "fork_*"),
    ("fork_*", "fork_*"), ("fork_*", "lamp_bracket_*"), ("lamp_*", "lamp_*"), ("handlebar_*", "grip_*"), ("handlebar_*", "bar_clamp"), ("handlebar_*", "perch_*"),
    ("lever_*", "perch_*"), ("lever_*", "lever_ball_*"), ("perch_*", "cable_*"), ("bar_clamp", "*yoke*"), ("bar_clamp", "steer_stem"),
    ("top_tube", "down_tube"), ("top_tube", "tank_rail"), ("down_tube", "tank_rail"), ("seat_*", "seat_*"), ("seat_tube_*", "saddle*"), ("swing_*", "swing_*"),
    ("damper_*", "damper_*"), ("damper_*", "rear_cross_tube"), ("seat_stay_*", "rear_cross_tube"), ("footpeg_*", "footpeg_*"), ("kick_*", "kick_*"), ("gear_*", "gear_*"),
    ("stand_*", "stand_*"), ("carb_*", "carb_*"), ("intake_stub", "carb_*"), ("plug_*", "plug_*"), ("cyl_*", "cyl_*"), ("head_core", "cyl_*"), ("head_*", "head_*"),
    ("exhaust_*", "exhaust_*"), ("tank", "tank_*"), ("tank", "knee_pad_*"), ("tank", "fuel_tap"), ("saddle_*", "saddle_*"), ("*_hub_*", "*_hub_*"),
    ("rear_hub_*", "rear_*"), ("front_hub_*", "front_*"), ("fuel_tap*", "fuel_*"), ("fuel_line", "carb_*"), ("fuel_line", "fuel_tap"),
    ("damper_rod_*", "damper_boot_*"), ("grip_*", "grip_end_*"), ("damper_top_*", "seat_stay_*"), ("plug_body", "head_*"), ("lever_*", "knob_lever_*"), ("handlebar_*", "mirror_*"), ("handlebar_*", "throttle_housing"), ("perch_*", "perch_lug_*"), ("tank_mount_*", "*"), ("*_bracket_*", "*"), ("air_*", "*"), ("fuel_*", "*"), ("tail_*", "rear_fender"), ("tail_housing", "tail_lens"), ("tank_trim_*", "tank"), ("tank_badge_*", "tank*"), ("knee_pad_*", "tank*"), ("footpeg_*", "cradle_*"), ("exhaust_header", "cyl_*"), ("exhaust_hanger", "cradle_*"), ("down_tube", "cradle_*"), ("cradle_*", "cradle_*"), ("stand_*", "cradle_*"), ("seat_stay_*", "rear_fender"), ("crankcase", "cover_*"), ("crankcase", "carb_*"), ("tickler", "carb_*"), ("tickler", "intake_stub"), ("intake_stub", "cyl_*"), ("cable_*", "fork_*"), ("cable_*", "*yoke*"), ("cable_*", "grip_*"), ("mirror_*", "mirror_*"), ("rear_fender", "damper_*"), ("swing_arm_*", "rear_*"), ("cable_*", "lamp_shell"), ("cable_*", "lamp_ring"),
]
if __name__ == "__main__":
    reset(); build_rt.build()
    res = clipcheck.run(tol=0.006, allow=ALLOW, max_report=80)
    clipcheck.save(res, "/tmp/claude-0/s/222318570627/scratchpad/clip_rt.json")
    loose = attach.components(touch=0.004, root='head_tube')
    bad = attach.must_touch([('grip_*','handlebar_*'),('perch_*','handlebar_*'),('lever_*','perch_*'),('mirror_clamp','handlebar_*'),('throttle_housing','handlebar_*'),('tank','tank_mount_*'),('saddle_pan','seat_tube_*'),('tail_housing','rear_fender'),('damper_top_*','seat_stay_*'),('toolbox_lid_*','lid_bracket_*'),('knee_pad_*','tank'),('tank_trim_*','tank'),('fuel_tap','tank'),('front_tyre','front_rim'),('rear_tyre','rear_rim'),('chain_case','rear_*drum*'),('kick_lever','kick_shaft'),('gear_lever','gear_shaft')])
    loose = loose + bad
    sys.exit(1 if (res or loose) else 0)
