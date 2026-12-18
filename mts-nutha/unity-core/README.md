# MtsNutha.Core - the physics core (P1)

Pure C# (netstandard2.1, C# 9), **no Unity dependency**, so it runs under plain `dotnet test` here and drops into Unity 6 unchanged. In Unity: copy `MtsNutha.Core/` into `Assets/` (the `.asmdef` is included, `noEngineReferences: true`) and call `SingleTrackBike.Step(dt, RiderInput)` from `FixedUpdate`. Units are SI; angles are radians unless a name ends in `Deg`.

```bash
cd unity-core && dotnet test MtsNutha.Core.Tests     # 69 tests, about 11 s
```

## What is in it

| Module | File | What it models |
|---|---|---|
| Engine geometry | `Engine/PistonGeometry.cs` | crank-slider travel, port opening angle and duration from port height (S51 exhaust 13.294 mm -> 148 deg), ignition advance mm -> degrees, Graham Bell tuned pipe length |
| Engine | `Engine/TwoStrokeEngine.cs`, `EngineSpec.cs` | peak torque from bmep, displacement and compression; power band that moves with port timing; tuned-pipe resonance bump; ignition and mixture factors; carb airflow limit; plug fouling; kick-start probability |
| Carburettor | `Engine/Carburettor.cs` | jets, needle clip, bore -> lambda per throttle position (idle / needle / main circuit), choke, tickler priming and flooding, NKJ without idle circuit |
| Heat and failure | `TwoStrokeEngine.UpdateThermal` | piston temperature from heat input vs airflow cooling, oil film and piston clearance set the seizure threshold, damage stages Healthy / Tight / Pinging / Scoring / Seized |
| Drivetrain | `Drivetrain/Powertrain.cs` | wet clutch with bite window, locked/slipping solution, gearbox, chain ratio, engine braking, grinding, stalling, seized engine locking the wheel |
| Tyres | `Tyres/TyreModel.cs` | magic-formula curve with friction circle, per-surface peak slip, post-peak drop, tyre pressure effect |
| Track | `Track/OvalTrack.cs` | the Muehlenring oval (same maths as the Blender build), looseness/grooves/berm, packed-sand wear that builds up where bikes ride |
| Bike | `Dynamics/SingleTrackBike.cs` | planar single-track model with roll, load transfer, slip angles, drag, rolling resistance, brakes, foot-out, wall and fall detection |
| Rider | `Sim/Autopilot.cs` | test rider (steer into the fall, pure pursuit, friction-limited speed, shifting) and the alcohol/fatigue model |
| Data | `Data/BikePresets.cs` | S51, SR2 stock, SR2 race copy, MZ RT 125/2 |

## What the tests establish (all green)

- Geometry and formulas from `research/physics-research.md` section 7: piston travel, 148 deg exhaust duration, tuned length 758 mm / ~900 mm, S51 road speeds, SR2 overall ratios 26.2 / 15.0.
- Power: S51 3.2-4.0 PS, SR2 1.2-1.9 PS, RT 5.5-7.2 PS; S51 power peak at 5200-5800 rpm; longer exhaust duration raises and moves the band; tuned pipe only helps inside its window.
- Carb: bigger main jet is monotonically richer and only changes the high-throttle range; bigger bore never reduces airflow and leans the mixture; tickler floods after 6 s.
- Heat: stock set-up never seizes in 8 laps; lean jetting with dirty fins seizes; low oil and a tight piston lower the threshold; seizure progresses monotonically; a seized engine locks the wheel unless the clutch is pulled.
- Drivetrain: clutch locked follows the wheel, pulled drives nothing, clutch-slip launch without stalling, dumping the clutch at idle stalls, grinding events, neutral.
- Bike: every preset laps the oval 4-5 times without crashing, lap times 22-48 s (the real event is 35-50 km/h on ~312 m), consistent lap to lap; tuned SR2 and the S51 beat the stock SR2; tuning moves the lap time plausibly; weight slows acceleration; over-speed or steering into the wall crashes; determinism (bitwise identical for the same seed); no NaN over long runs.

Current lap times with the test rider (5 laps, sand oval): S51 31.4 s, SR2 stock 33.7 s, SR2 race copy 31.1 s, RT 31.5 s, tuned S51 30.5 s. The lap time is dominated by corner speed, which is a grip limit, so engines matter mostly on the exits.

## Honest limits and open items

- The numbers marked [est] in `research/physics-research.md` are still estimates: SR2 port timing, S51 primary ratio and first gear, RT gearing and carb, wheelbase of SR2 and RT, surface mu presets, fatigue and alcohol multipliers beyond the published qualitative effects, heat model constants. The tests check plausibility bands, not measured truth.
- The test rider is deliberately simple: no racing line optimisation, no passing, foot-out disabled (the foot holds the lean up instead of turning the bike). Its lap times are not the best possible.
- Tyre relaxation is almost off (0.05 m): larger values make the simple autopilot unstable. A human rider with VR input will behave differently; expect to retune the hybrid lean assist (`BikeSpec.LeanAssist`, default 0) on the headset.
- Not yet in the core: gyroscopic and caster self-stability, kick-start leg animation, wheelie/pitch, dust and rut formation beyond the wear grid, other riders and collisions, cold-start sequencing with the tickler timing UI, chain/clutch/spoke wear, rain.
- Lap detection counts the first crossing as the start of timing, so a run of N laps needs N+1 crossings of the line.

## Using it from Unity (sketch)

```csharp
var spec = BikePresets.S51Stock();          // or Sr2Race(), Rt125Stock()
var track = new OvalTrack();                // same oval as the Blender build, local frame; rotate by 27 deg in the scene
var bike = new SingleTrackBike(spec, track);
bike.Place(x, y, headingRad, speed, gear);
// every FixedUpdate:
bike.Step(Time.fixedDeltaTime, new RiderInput { Throttle = t, Clutch = c, SteerCmd = barAngleRad, BodyLean = lean, BrakeFront = bf, BrakeRear = br });
transform.SetPositionAndRotation(new Vector3((float)bike.X, 0, (float)bike.Y), Quaternion.Euler(0, -(float)bike.Yaw * Mathf.Rad2Deg, 0));  // map axes as needed
```
