# MTS Nutha Simulator - Master Plan (v1)

Status: planning. Research details live in `research/research-notes.md`. The Unity project will live on the user's PC (separate session). This cloud session does planning, research, and Blender modeling.

All **in-game text and speech is German** (user decision). Documentation is English.

---

## 1. Vision

A **realistic, VR-first PC simulator of the MTS Nutha sand-track race weekend** (Mühlenring Nutha, Zerbst, Sachsen-Anhalt). You are **one rider among the crowd**: you pack, arrive, register, pass inspection, tune and wrench, train, race an SR2 moped in heats and a final, celebrate at the Rennstall, sleep in a caravan, and wake up for race day. The weekend is alive: real-feeling people, a band, a bar, a schedule, weather, dust. It is a simulator, not an arcade game.

Warm and funny tone, like the real scene (banter, East German moped culture, friendship).

## 2. Locked decisions

| Area | Decision |
|---|---|
| Event | Sand-track weekend only (Fri afternoon to Sat night). Generic typical weekend (composite of 2025/2026), random weather, fictional field |
| Platform | **PC VR first** (Quest 2 over Link/Air Link/Virtual Desktop, OpenXR). Flat-screen (keyboard/mouse/gamepad) as secondary mode through the same abstract inputs |
| Engine | **Unity 6 LTS**, URP, OpenXR, Input System, XR Interaction Toolkit |
| VR target | **72 Hz** on RTX 3060; may drop lower if not too bad; GTX 1660 should run at low settings (flat-screen dev machine otherwise) |
| Dev hardware | Phase A: GTX 1660 / i5-9400F / 32 GB. Phase B (a few days later): RTX 3060 12 GB OC / Ryzen 7 5700X / 32 GB |
| Play posture | Seated on a stool (standing for paddock; support both, recenter/height setting) |
| Motion comfort | User is not motion-sick: comfort features are optional toggles (off by default); real motion/camera shake allowed |
| Player bike | Own copy of **Rennate** (ost-moped.de SR2 race build): original SR2 engine/cylinder (class rule), **NKJ carb ~14 mm** (stock is 12 mm), **ZT-Tuning sport exhaust**, tuned ignition, short gearing; free choice of start number |
| Player character | **Fixed character with a story**, warm/funny tone; visible hands + arms + procedural IK legs |
| Classes | Free choice at registration (max 2 classes per rider, per the real rules, legal bike required) |
| Progression | **Repeatable weekends**; bike wear, parts and tuning persist; cups on a shelf in the caravan |
| Time | **Compressed clock** (about 2-4 real hours for the whole weekend) with skip options for waiting; **save anywhere** |
| Gate | **Strict**: fill the entry form + liability waiver, pass technical inspection, get stamp/sticker on the bike and **a wristband** (user's design; wristband unverified in reality) before you may train or race |
| Starting the engine | **Full tactile cold start required**: every control is touchable (fuel tap, ignition switch, choke, tickler, kick pedal) |
| Foot-out cornering | **Hybrid** mode default (game helps when you lean hard and start sliding, you can override); manual and assist modes available |
| Physics | **Realistic** engine, carb, ignition, drivetrain, sand traction, heat/seizure, wear |
| Wrenching | **Real tool work in VR** (jets, sprockets, plug, points gap, timing, chain, repairs) |
| Economy | **Simple**: starting cash, parts stall, fuel, drinks, entry/protest fees, prize money |
| HUD | **None** (diegetic). Optional telemetry toggle later |
| Crashes | **Realistic consequences**: bike damage to repair, possible DNF, rider injury, no instant respawn |
| Rules | **Realistic**: false starts, flags, track limits, inspection protests (70 EUR), disqualification |
| Race format | **~8 riders per heat**, **5 laps**, heats + final. Unverified -> verify |
| Awards | Top 3: **cup + bottle + prize money** |
| AI riders | **Realistic skill spread** (good/bad starters, mistakes, breakdowns) |
| Track | **Dynamic ruts and berms** during the day |
| Weather | **Dry and dusty**, **changing day**, **dusk and night**. No rain/mud for now |
| Alcohol/fatigue | **Full effect** (drinking and late nights hurt riding the next day); no-alcohol-before-racing rule enforced |
| On-site | Bar, stage and live band, camp life (caravan), paddock wrenching, watch other classes (+ registration/inspection chain) |
| Crowd | Medium: ~150-250 visible NPCs with LOD + instancing |
| NPC dialogue | **Full dialogue trees**, built in **phased growth** (system + key conversations first) |
| Voices | German **local TTS** with different voices (ultra realistic if possible), or free clip libraries; see what works |
| Eichi cameo | **Paddock friend and rival** (number 48 on his own real bike; ours is a copy). Plays guitar before the band, comments on your starts. Private game, rights not a blocker |
| Art | **Realistic**; **all 3D models self-made in Blender, super detailed**, especially the mopeds (hero bike 150-250k tris, 4K textures) |
| Model references | Tavily image search, every angle; model wheels, frame, panels, lights, engine etc.; **pass after pass until it looks great** |
| Sounds | Free/online for everything except mopeds. **For all mopeds: the user's S51 sound pack**, pitch/crossfade-shifted per bike. Pack contents unknown until on the PC |
| Journey | Cutscene arrival (short packing choices, cutscene drive, arrival at the parking along the road) |
| Base | **Caravan** |
| Gear | Helmet, gloves, boots, clothing (checked at inspection) + camp gear |
| Multiplayer | Maybe later: keep the simulation deterministic and separable |
| Repo layout | Unity project on the user's PC; this repo holds plan, research, Blender sources and exports |
| Blender organization | Generator scripts + `.blend` sources + exported FBX, one folder per model with reference sheets |
| Tests | Automated tests wherever possible (see section 7). Local first, cloud CI later |
| Build order | **Physics first** |

## 3. The real place (facts)

- Club **MTS Nutha e.V.** (Motor-Traditions-Sport), Nuthasche Mühle, 39264 Zerbst/Anhalt. Rennstall = former MTS tractor workshop with stage and bar counter (Tresen).
- **Track (aerial measurement, approximate):** stadium-shaped sand oval, long axis ~WSW-ENE (~27 deg N of E), **~135 x 62 m** outer, **8-10 m wide**, lap **~300-320 m** (outer line), an inner strip splits the infield into two grass areas (inner loop ~200 m). Centre ~51.9609 N, 12.0194 E. Not yet known: direction of racing, chicane position, start/finish line placement, banking (looks flat).
- **Track furniture (photos):** stacked tyre walls (many painted white) with wire fence, hay bales (single bale = chicane), pennant bunting, finish gate with hanging **"ZIEL"** sign on a wire, street lamp at the gate, marshal with chequered flag, white **control trailer** "Mühlen·Ring·Nutha" (announcer/timing), spectators all around, visitor parking along the field road SE of the oval, red-brick mill behind.
- **Schedule (real):** registration Fri 16-19 and Sat 08:00-08:30; training Fri 17:30-20:00 and Sat 08:30-09:30; riders' briefing Sat 09:45; racing from 10:00; awards in the evening; party/band at the Rennstall. Max 100 riders in the rules (130+ in practice), 2 classes per rider.
- **Classes (real):** Kinder bis 14; **Simson SR 2** (original engine, cylinder, frame, wheels; carb and exhaust free); Moped bis 80 ccm (air-cooled, no membrane); Oldtimer motorcycles to 150/500 cc, BJ 61 or 89; Gespanne; Vorkrieg; Auto bis BJ 69 (**autumn only**, roll bar, winter tyres). Women's SR2 class exists. Start number 13 is never issued.
- **Start:** clutch held, engine running; flag up = release clutch, gear in. Riders kick/push start side by side on the grid.
- **Inspection (Abnahme):** brakes, steering bearing, wheel bearings, noise (dB), fire extinguisher, glass taped, fuel cap, tank mat when refuelling; protest fee 70 EUR.

## 4. Game design

### 4.1 Weekend flow
Packing choices -> cutscene drive -> arrival/parking -> caravan base -> **registration** (form + waiver, class choice, start number) -> **inspection** (stamp/sticker) -> **wristband** -> Friday training -> evening at the Rennstall (bar, band, Eichi) -> sleep in the caravan (time skip, fatigue) -> Saturday training -> briefing -> heats (5 laps, ~8 riders) -> final -> awards -> party. Repairs/tuning happen in the paddock between sessions. Save anywhere.

### 4.2 Controls (stock SR2 layout from the factory manual; Rennate may differ)
- Left grip: **clutch lever** and **twist-grip gear selector** (0 / 1 / 2). Right grip: **twist throttle** and **front brake lever** (hub brake). **Rear brake = back-pedal**. **Start = pedal kick-starter** (gear on 0, clutch pulled, pedal in position, release clutch, stomp).
- Cold start: fuel tap, ignition (centre), choke closed, tickler 5-6 s with throttle open until it overflows, throttle 1/2-3/4, kick. Warm engine: no tickler/choke.
- **VR mapping:** clutch = analog grip squeeze; gear = left-wrist twist with clutch pulled (haptic detents); throttle = right-wrist twist (trigger fallback); front brake = right trigger; kick = grab the pedal arm and stomp with the right hand; rear back-pedal brake = analog input on a controller (optional USB foot pedal); lean = head; steer = hand angle; every switch/knob physically reachable.
- **Foot-out/dabbing:** inputs `footOut L/R` + load; hybrid default. Race direction (inside foot) to be verified.
- **Push start / grid:** hold the bar, clutch pulled, thumbstick/arm-swing to run, drop clutch.
- Legs are not tracked (Quest 2): procedural IK legs on the avatar; leg actions are exposed as analog inputs so any device can drive them.

### 4.3 Systems list
Bike simulation, track deformation, weather/day-night, AI riders, race director (rules/flags/officials), registration/inspection chain, wrenching, economy, fatigue/alcohol, camp/caravan, NPC crowd + ambient, dialogue system, announcer, bar/stage/band, save/load, diegetic UI (clipboard, workbench, schedule board, results board).

## 5. Technical architecture (Unity 6 LTS)

- **Simulation core as pure C#** assemblies with no `UnityEngine` dependency: engine (2-stroke), carb (NKJ needle-jet), ignition, drivetrain (clutch + 2-speed), chassis/tyre-on-sand, thermal/wear, race rules, economy, schedule, dialogue graph. **Deterministic fixed timestep, seeded RNG** (testable, replayable, future-networkable).
- **Unity layer:** rendering, XR rig, input adapters, audio, animation/IK, particles (dust), world and scene.
- **Abstract input actions:** steer, throttle, clutch, gear, frontBrake, rearBrake, kick, choke, tickler, fuelTap, ignition, lean, footOut L/R, footLoad, pushForce. Keyboard, gamepad, VR all feed the same actions.
- **Data-driven content:** ScriptableObjects/JSON for parts (cylinders, carbs, jets, exhausts, sprockets), classes, rules, schedule, dialogue, NPCs.
- **Rendering:** URP forward, MSAA, baked lighting where possible, instanced crowd with LODs, cheap dust particles, no heavy screen-space effects. Quality tiers: **Low** (GTX 1660), **High** (RTX 3060). Hero bike very detailed, everything else budgeted.
- **XR:** OpenXR, XR Interaction Toolkit, XR Device Simulator and Meta XR Simulator for headset-less testing.
- **Audio:** S51 sample pack -> RPM-blended loops with pitch/crossfade per bike; spatial audio; crowd/PA/band from online sources; German TTS for dialogue (phased).
- **Physics approach:** custom bike model (single-track vehicle with slip, lean, sand traction) rather than relying on generic wheel colliders; Unity physics for props/rider interaction only.

## 6. Realism model (to research before coding, per rule "research when below 90% confidence")

- Two-stroke engine: port timing, crankcase compression, exhaust resonance/expansion (short stack vs ZT exhaust vs stock long pipe), torque curve from geometry.
- NKJ carb: no idle-jet system, needle-jet + main jet metering, bore effect (12 vs 14 mm), float/choke/tickler behaviour, mixture vs rpm/load.
- Ignition: 2.5 mm BTDC stock; timing effects on power/heat/knock; points gap.
- Thermal and failure: lean seizure, rich misfire, plug fouling, overheating, chain/clutch/spoke/hub wear.
- Sand traction: loose-sand friction, slip angle, ruts/berms, speed-dependent lateral grip, dust.
- Rider: weight, lean, foot-out force, fatigue and alcohol effects.

**Researched 2026-12-18 -> `research/physics-research.md`** (port timing and tuned-pipe formulas, carb jet data, seizure/thermal model, drivetrain ratios, tyre/surface mu and lean-angle physics, alcohol/fatigue, test list). Implementation order: pure C# modules `Engine2T` (ports, torque, pipe), `Carb`, `Thermal`, `Drivetrain`, `TyreModel`, `SingleTrack`, `RiderState`, each with the tests in section 7 of that file.

Seed data from the research notes: stock RH50 II 47.6 cm3 (38x42 mm, 7:1, 1.5 PS @ 5000 rpm, mix 1:25, 36T rear, 11T/12T/15T fronts), tuned examples 2.8-3.3 PS at the wheel around 8.4-9.4k rpm.

## 7. Test strategy (automated wherever possible)

- **EditMode (pure logic):** engine torque curve and monotonic sanity, carb mixture vs jets/needle/bore, ignition effects, lean-seizure/rich-misfire conditions, gearing + clutch slip, kick-start probability (cold/hot, tickler, choke, flooding), traction model, race rules (classes, grid, 5-lap heats, final, points, flags, penalties), registration/inspection state machine, schedule/clock, economy, save/load round-trip, dialogue graph validity.
- **PlayMode:** bike on greybox oval (does it complete laps, slide, crash), AI race runs, physics determinism (same seed -> same result), performance smoke (frame time).
- **Input tests:** Input System test fixtures with scripted controller poses (wrist twist angles -> throttle/gear values, lever travel, kick stroke).
- **XR:** headset-less runs with XR Device Simulator / Meta XR Simulator, stereo-camera screenshots checked by an agent.
- **Headless:** `-batchmode -runTests` locally; cloud CI later.
- **Manual (user only):** hand-feel, scale/presence, tracking edge cases.

## 8. Asset pipeline

- **Blender (bpy) generator scripts** produce models from measurements and reference images (Tavily image search; every angle: wheels, frame, panels, lights, engine). Export FBX/GLB for Unity. One folder per model: `blender/<model>/{refs,scripts,src.blend,export}`.
- **Modeling passes** (repeat until convincing): 1 blockout proportions -> 2 frame and wheels -> 3 body panels, tank, fenders -> 4 engine, carb, exhaust, chain, controls -> 5 small details (bolts, cables, levers, labels, plate 48) -> 6 materials/textures (PBR, weathering) -> 7 optimization and LODs.
- **Model backlog (priority):** Rennate-copy SR2 (hero) -> rider gear/hands -> track furniture (tyre stacks, hay bales, bunting, ZIEL sign, flag) -> control trailer -> caravan -> Rennstall + mill (exterior; interior needs reference) -> S51/Schwalbe/other mopeds -> motorcycles, sidecars, hot rods, Trabant -> paddock props and crowd kit.
- **Humans (not bpy):** use dedicated tools, see `research/humans-pipeline.md`: MetaHuman for hero faces (license for non-Unreal use to be verified in the FAQ/EULA), MPFB/CharMorph for the crowd, our own Blender models for clothing/gear. Needs user decisions (own-models rule, installing Unreal, paid tools).
- Environment is cheaper than hero bike. Photogrammetry not possible (no access to a real bike).
- This cloud container: Python 3.13, 4 CPU, 15 GB RAM, no GPU. `pip install bpy` is available (Blender as a Python module), CPU (Cycles) preview renders only.

## 9. Phases

| Phase | Goal | Exit criteria |
|---|---|---|
| P0 (now) | Research, plan, references, Blender setup | Plan v1, notes, model reference sheets started |
| P1 Physics core | Pure-C# engine/carb/ignition/drivetrain/tyre-sand + tests; greybox bike on the oval, flat-screen | **Core written and 69 tests green (`unity-core/`)**: bike laps the oval, tuning changes lap times plausibly. Still to do on the PC: Unity wrapper, human-rider input feel |
| P2 Track + cockpit + VR | Track from measured geometry, ruts, tyre walls; VR rig; twist throttle, clutch, gear, brakes, kick | Full cold-start + ride in VR (device simulator + real headset check) |
| P3 Race loop | Grid start, ~8 riders, 5 laps, AI, heats/final, flags, penalties, results | Complete race with realistic AI field, rules enforced |
| P4 Weekend + paddock | Registration, waiver, inspection, wristband, wrenching, caravan, economy, clock, save | Full weekend skeleton playable (greybox art) |
| P5 People + world | Crowd, NPCs, phased dialogue, German TTS, bar/stage/band, Eichi, weather/day-night, alcohol/fatigue | Venue feels alive; first dialogue set |
| P6 Polish + growth | Final models, audio, performance tiers, more classes/vehicles, dialogue growth, optional Quest standalone | 72 Hz on RTX 3060, low-tier path for GTX 1660 |

Blender modeling runs **in parallel** from P0 (this session). Each phase ships with its tests.

## 10. Research backlog (verify, search hard first; Claude in Chrome on the PC later)

1. Heat structure: laps per heat (5 is the user's choice), field size, points system, how heats feed the final. 
2. Race direction of the oval, start/finish position, chicane position, grandstand/fence extents.
3. Building layout and interiors (Rennstall, stage, bar, toilets, food, parking, paddock, caravan area), what the wristband/inspection really look like.
4. Rennate's real cockpit and parts (pedals, rear brake, switches), NKJ ~14 mm bore specifics, ZT exhaust dimensions.
5. Real SR2 dimensions, weights, wheel/tyre sizes, frame geometry for modeling.
6. Sounds: S51 pack contents (on the PC), crowd/PA/band/ambience from free sources; German TTS options.
7. Dyno/performance references for SR2 with ZT exhaust and 12/14 mm NKJ.
8. Hardware: whether the GTX 1660 can run VR at low settings (test on the PC).

## 11. Risks

- **Scope** (realistic physics + hero models + full dialogue trees + living crowd): mitigated by physics-first phases, data-driven content, phased dialogue.
- **GTX 1660 + VR:** marginal; develop and test flat-screen there, verify VR on the RTX 3060.
- **Quest 2 tracking:** controller dropouts near the low pedal zone; fallback inputs.
- **Unverified details:** wristband, race format, direction, building layout (flagged, researched later).
- **Likeness:** private game, no release, so low risk; keep the Eichi cameo affectionate.

## 12. Immediate next steps (tomorrow after the reset)

1. Physics research (2-stroke, NKJ, traction) -> refine section 6.
2. Install `bpy`; build the SR2 reference sheet and start modeling pass 1.
3. Ground-level footage research for track layout, buildings and cockpit (Tavily).
4. Draft the Unity project skeleton and test layout (documented for the PC session).
