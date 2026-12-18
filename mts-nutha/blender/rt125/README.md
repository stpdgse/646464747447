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

## Clip detector
`common/clipcheck.py` finds meshes that interpenetrate (evaluated meshes, world space, BVH overlap + deepest vertex-inside depth).
`python3 rt125/scripts/clip_rt.py` runs it on the RT (exit code 1 if any pair clips more than 6 mm; intended joints are whitelisted in `ALLOW`).
`python3 sr2/scripts/clip_sr2.py` does the same for the SR2 (not yet cleaned up, see the report it prints).
Current RT result: 198 meshes, 0 clipping pairs. Tank and saddle are lofted superellipse bodies (`lib.loft`).

## Attachment checks (added after the "floating parts" review)
`common/attach.py` places parts ON surfaces (ray cast / nearest point), builds grips and levers along the bar path, and provides
`components()` (touch graph: every part must be connected to the frame) and `must_touch()` (e.g. grip->handlebar, tail lamp->fender).
`clip_rt.py` runs clip + float + must-touch checks; the RT currently passes all three (0 clips, 0 loose parts, 0 missing attachments).

## Trims
`build_rt.build(trim)` / env `RT_TRIM=stock|race`. **race** (Nutha): no headlamp/speedo, mirror, tail lamp, tool boxes, centre stand; oval number plates (both fender sides + front, number in `rt_race.NUMBER`, free choice at registration),
rubber tank mat (inspection item), lamp wiring omitted. `python3 scripts/export.py` writes both trims. `RT_TRIM=race python3 scripts/clip_rt.py` checks the race trim (0 clips, 0 loose parts).
