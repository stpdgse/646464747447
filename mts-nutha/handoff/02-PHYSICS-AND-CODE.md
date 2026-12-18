# Physics core and code handoff

Location: `unity-core/`. Pure C# (netstandard2.1, C# 9), **no UnityEngine dependency**, deterministic, SI units (angles in radians unless a name ends in Deg). 69 NUnit tests, all green (`cd unity-core && dotnet test MtsNutha.Core.Tests`, about 11 s).

## Using it in Unity

1. Copy `unity-core/MtsNutha.Core/` into `Assets/MtsNutha.Core/` (the `.asmdef` has `noEngineReferences`). Delete `bin/` and `obj/` and the `.csproj` if Unity complains.
2. Tests: either keep `dotnet test`, or create a Tests asmdef referencing `MtsNutha.Core` and `nunit.framework` and copy `MtsNutha.Core.Tests/*.cs`.
3. Drive a bike every `FixedUpdate`:

```csharp
var spec  = BikePresets.S51Stock();          // Sr2Stock(), Sr2Race(), Rt125Stock()
var track = new OvalTrack();                 // local frame: long axis = +X; rotate the scene 27 deg for the real orientation
var bike  = new SingleTrackBike(spec, track);
bike.Place(x, y, headingRad, speedMs, gear); // engine starts running; use Engine.Running=false + TryKickStart for the tactile start
bike.Step(Time.fixedDeltaTime, new RiderInput {
    Throttle = t, Clutch = c, SteerCmd = barAngleRad, BodyLean = lean, BrakeFront = bf, BrakeRear = br, FootOut = foot });
// read back: bike.X, bike.Y, bike.Yaw (radians, CCW), bike.Lean (+ = left), bike.Steer, bike.U (m/s), bike.Rpm,
//            bike.Power.Gear, bike.Engine.PistonTempC / Damage / Stage, bike.SurfF / SurfR (grip, looseness for dust and sound)
```

Axis mapping: the core is X east / Y north / Z up, yaw CCW. Unity is Y up and left-handed, so map `(X, 0, Y)` and negate yaw; pick one convention once and keep it.

Internally `Step` sub-steps at 1 ms; the autopilot ran at 100 Hz. For 50 Hz FixedUpdate this means about 20 sub-steps per bike per frame; measure it with several AI bikes before deciding the AI rate.

## Modules

| Module | Files | Notes |
|---|---|---|
| Engine geometry | `Engine/PistonGeometry.cs` | piston travel, port opening angle and duration, ignition mm to degrees, tuned pipe length (Graham Bell) |
| Engine | `Engine/TwoStrokeEngine.cs`, `EngineSpec.cs` | torque from bmep and compression; power band moves with port timing (`PortRpmShift`); tuned-pipe bump; ignition and mixture factors; carb airflow limit; plug fouling; kick-start probability (`TryKickStart(energy, u)`) |
| Carburettor | `Engine/Carburettor.cs` | jets, needle clip, bore -> lambda per throttle; choke; tickler priming (after 1.5 s) and flooding (after 6 s); NKJ has no idle circuit |
| Heat and failure | `TwoStrokeEngine.UpdateThermal` | piston temperature from heat input vs airflow cooling; seizure threshold depends on oil index and piston clearance; stages Healthy, Tight, Pinging, Scoring, Seized; a seized engine locks the wheel unless the clutch is pulled |
| Drivetrain | `Drivetrain/Powertrain.cs` | wet clutch with bite window, locked/slipping solution, gearbox (hand shift or foot shift is the input layer's job), chain ratio, engine braking, grinding events, stalling |
| Tyres | `Tyres/TyreModel.cs` | magic-formula curve with friction circle; surface presets; pressure effect |
| Track | `Track/OvalTrack.cs` | analytic stadium: projection, turn weight, half width, looseness (same maths as the Blender vertex colour), `TrackWear` (sand packs along ridden lines) |
| Bike | `Dynamics/SingleTrackBike.cs`, `BikeSpec.cs` | planar single-track model with roll, load transfer, slip angles with small relaxation, drag, rolling resistance, brakes, foot-out, wall and fall detection |
| Rider/test | `Sim/Autopilot.cs`, `Simulation.cs`, `Rng.cs` | test rider, lap runner, deterministic xorshift RNG, alcohol/fatigue model (`RiderModel`) |
| Data | `Data/BikePresets.cs` | S51, SR2 stock, SR2 race copy, RT 125/2 |

## Results with the test rider (5 laps, sand oval)

S51 31.4 s, SR2 stock 33.7 s, SR2 race copy 31.1 s, RT 125 31.5 s, tuned S51 30.5 s. Real event pace is 35-50 km/h on about 312 m (so 22-48 s), the tests assert this band. Lap time is mostly set by the grip-limited corner speed; engines matter on exits. Weight, jetting, ports and pipe move the lap time in the right direction.

## What the tests cover (all in `MtsNutha.Core.Tests`)

Geometry formulas from the research (148 degree exhaust duration etc.), power and torque peaks against the data sheets, tuning effects, carb jetting and bore, tickler flooding, ignition, heat and seizure (lean jetting with dirty fins seizes, correct set-up never does, damage monotone), clutch/gearbox/stall/grind, launch from standstill, kick-start probabilities, alcohol/fatigue multipliers, tyre curves and friction circle, track maths and wear, every preset laps without crash, determinism (bitwise), no NaN over long runs, wall and fall.

## Tuning knobs (where to change things)

- `BikePresets.cs`: all bike data. `EngineSpec` (ports, compression, ignition, pipe, oil, clearance), `CarbSpec` (jets, needle clip, bore), `DrivetrainSpec` (ratios, sprockets), `TyreSpec` (pressure, grip scale), `BikeSpec` (masses, CG, brakes, `LeanAssist`).
- `Tyres/TyreModel.cs` `SurfacePresets`: mu, rolling resistance, peak slip, post-peak drop per surface. These are estimates, the main thing to tune by playtest.
- `SingleTrackBike.RelaxationLength` (keep small), `RiderLeanTorqueMax`, foot-out strength inside `Sub`.
- `OvalTrack.LooseBase` and `SurfaceAt` for how grooves, berms and wear change grip.

## Estimates to verify (marked [est] in `research/physics-research.md`)

SR2 port timing (assumed like the MK50/S51 family), S51 primary ratio 3.47 and first gear 3.385, RT 125 gear ratios and carb, SR2 and RT wheelbase and wheel radius, surface mu and rolling-resistance presets, heat-model constants (`MaxHeatW`, cooling curve, seizure threshold), alcohol and fatigue multipliers beyond the published qualitative effects, rider and bike masses.

## Known limits and next code to write

- The autopilot is deliberately simple (no racing-line optimisation, no passing, foot-out off because the foot holds the lean up instead of turning the bike). A human VR rider will feel different; expect to retune `LeanAssist`, steering lag and the foot-out model on the headset.
- Not in the core yet: gyroscopic/caster self-stability, wheelie and pitch dynamics, dust/rut formation beyond the wear grid, other riders and collisions, tactile start sequencing (UI/interaction layer), chain/clutch/spoke wear, rain, race rules and director (flags, penalties, heats), economy, schedule, dialogue graph.
- Unity layer to write: input adapters (keyboard, gamepad, XR) feeding `RiderInput`; bike renderer that places the Blender model from `bike.X/Y/Yaw/Lean/Steer` and animates wheels from `OmegaF/OmegaR`; surface-driven dust and audio; the S51 sample pack mapped to `Rpm` and load (`Engine.LastTorque`, `Throttle`).
- Suggested test additions on the PC: PlayMode lap test of the Unity bike (compare to `Simulation.RunLaps`), frame-time smoke test with 8 AI bikes, input-fixture tests (wrist twist to throttle).

## How the repo folder relates

The core is also described in `unity-core/README.md`. Research behind every number: `research/physics-research.md`. The design that decides the interaction layer: `plan/PLAN.md` sections 4 and 5.
