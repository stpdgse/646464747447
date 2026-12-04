# Handley Page O/400 (Britain, 1918)

`build_hp_o400.py` (imports wing/strut helpers from the Fokker D.VII build) -> `export/HP_O400.fbx`. +Y front, +X right, Z up, 1 unit = 1 m.

## Cited (https://warhistory.org/2020/06/21/handley-page-type-o/ ; https://all-aero.com/2025/01/13/handley-page-o-400 ; https://www.westernfrontassociation.com/world-war-i-articles/the-most-successful-british-bomber-aircraft-of-the-first-world-war)
Span 30.48 m (100 ft) - model 30.48; length 19.16 m (62 ft 10.25 in; sources 18.93-19.16) - model 19.25; height ~6.71 m (22 ft) - model 6.73; two Rolls-Royce Eagle VIII engines; empty ~3,8 t, MTOW ~6.0-6.4 t (sources disagree); bomb load figures disagree between sources (e.g. 8 x 112 lb internal modelled).

## ESTIMATES / NOT VERIFIED
Lower-wing span 26.8 m, chord 3.35 m, gap 4.0 m, stagger 0 (ignored), strut layout (4 bays, nacelle strut stations), nacelle shape/position (x = +/-3.65 m), prop diameter 4.1 m (2 crossed 2-blades), fuselage section shapes, twin fin/rudder layout of the tail and its geometry, tail-plane biplane dimensions, twin-wheel undercarriage geometry, crew positions (nose gunner, pilot cockpit, dorsal-rear Scarff ring), RAF roundel size/positions (wing top + fuselage; no underside/serials). Interior is not modelled (only cockpit coamings). Folding wings not modelled.

## Stats / rig
7,898 tris (below target given size - flagged), ~45 parts, bones: Body, Prop_L/R, Aileron_L/R, Elevator_L/R, Rudder_L/R, Wheel_L/R, Tail_Skid, BombDoor_L/R, Bomb_0-7; 13 ATT_*, 6 COL_*.
Clips (vertex-tracking verified on re-import): Props_Spin, Roll_Left/Right, Pitch_Up/Down, Yaw_Left/Right, Wheels_Spin, BombDoors_Open/Close, Bombs_Drop, Pose_Parked. Not tested in Unity.
