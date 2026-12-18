# Simson S51 (1980-87 type, 4-speed, 12 V) - Blender / bpy

Same pipeline as the SR2/RT: photo calibration (`scripts/calib_s51.py`, near-orthographic side photo `refs/s51_03.jpg`, 904 px/m, wheelbase 1.209 m from the blueprint/datasheet; 2.75-16 wheels),
part-by-part scripts, silhouette overlay (`scripts/cmp.sh out.jpg`), and the three checks (`scripts/clip_s51.py`: clipping, loose parts, must-touch).

| Script | Part |
|---|---|
| `s51_wheels.py` | 2.75-16 wheels, drum hubs |
| `s51_body.py` | fenders, "Koffer" tank (lofted), bench seat, side covers, rack, tail/rear indicator lights |
| `s51_frame.py` | tubular frame (rails, split down tube, seat stays), pressed lower body, long swing arm, rear shocks |
| `s51_front.py` | telescopic fork with rubber gaiters, bars, grips/levers/switches, mirrors, headlamp, speedo, indicators, horn |
| `s51_engine.py` | M5xx-type engine: crankcase, covers, finned cylinder + head, plug, BVF carb, air hose |
| `s51_drive.py` | chain (links) + sprockets + guard (left), exhaust (right), kick/shift levers, footrests, stand |
| `s51_decals.py` | logos draped on the surfaces: tank "simson" lettering, side-cover "S 51 12 VOLT" decal, embossed swirl, IFA diamond, cover lettering |
| `s51_attach.py` | everything that must hang on something: rubber mounts, brackets, cables, fuel tap/line |

Textures (`textures/`, git-ignored): `python3 tools/fetch_logos.py && python3 tools/process_decals.py` (shop decal pictures -> transparent PNGs; IFA diamond and cover lettering are generated).
Build/export: `python3 scripts/export.py`; previews: `python3 scripts/run_shots.py <dir> q3 q3b cockpit3 engine3`.
Status: pass 2 (189k tris): revision details (pleated seat, tank + cover rim beads, rack cords, axle plates, engine screws and head nuts, exhaust welds and tip, mud flaps, reflector); red tail light and orange indicators fixed. All checks green.

## Trims
`build_s51.build(trim)` / env `S51_TRIM=stock|race`. **race**: no lamps/indicators/mirrors/speedo/horn/rack/stand, oval number plates (fender sides + front), tank mat (`s51_race.py`, helpers in `common/plates.py`). `python3 scripts/export.py` writes both.
