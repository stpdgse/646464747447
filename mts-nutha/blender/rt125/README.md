# MZ RT 125 (classic, RT 125/2-3 type) - Blender / bpy

Built with the shared helpers in `../common/` (lib, shell, wheels, render, shots, overlay). Same pipeline as the SR2: photo-calibrated
(`scripts/calib_rt.py`, from the side-on 2ri.de photo `refs/rt_06.jpg`: 806 px/m, wheelbase 1.212 m = estimate), part-by-part scripts, silhouette overlay (`scripts/cmp.sh out.jpg`).

| Script | Part |
|---|---|
| `rt_wheels.py` | 2.75-19 wheels, 125x20 finned drum hubs |
| `rt_body.py` | valanced fenders, tank (+trim, badge, knee pads), solo saddle, tail lamp |
| `rt_frame.py` | single-tube frame, swing arm, telescopic dampers, cradle, pegs, stand |
| `rt_front.py` | telescopic fork with exposed springs, yokes, headlamp, bars, levers, mirror |
| `rt_engine.py` | crankcase + covers, finned cylinder, plug, carb, air-filter box, dynamo cap, kick/shift levers |
| `rt_drive.py` | exhaust (right), rubber chain case, rear drum cover/arm |
| `rt_details.py` | cables, fuel tap/line, tool-box lids |

Build/export: `python3 scripts/export.py`; previews: `python3 scripts/run_shots.py <dir> q3 q3b engine front top`.
Status: pass 1 (146k tris). Next: comparison pass 2, Nutha race trim (number plates, stripped), then the S51.
