# Physics research (2026-12-18) - what the simulation core needs

Sources are linked inline; values marked **[est]** are my estimates/assumptions, everything else is quoted from a source. Tavily was used for the searches (key never stored).

## 1. Two-stroke engine core

### 1.1 Port timing (crank degrees)
| Engine | Inlet (piston-controlled) | Transfer | Exhaust | Source |
|---|---|---|---|---|
| Simson S51 stock (M531/M541, 38x44, 9.5:1 geometric / 7.5:1 effective) | 120-125 deg duration | 117-120 deg duration | 147-150 deg duration | [zweitaktertuning.de Richtwerte](https://www.zweitaktertuning.de/cgi-bin/2tloader.pl?reqsite=Richtwerte) (WHB MZA); a forum thread quotes "Einlass 135 / Ueberstroemer 112 / Auslass 145" for an original DDR barrel ([simson-moped-forum](https://simson-moped-forum.de/ddr-zylinder-vversaut-t26802.html)) |
| Hercules MK 50 / Sachs 50/3 | 118-122 | 114-118 | 144-148 | same table |
| Yamaha DT 50 | 140 (reed) | 122 | 160 | same table |
| Sport 50 cc (Simson tuning) | - | - | 175-190 | [Schmitt steuerzeiten rechner](https://schmitt-tuning.de/simson-steuerzeiten-rechner.html) |
| **SR2 RH50 II (38x42, 7:1)** | **[est]** 120 | **[est]** 115 | **[est]** 145 | no published data found; assume the same family as the MK50/S51, lower compression. To verify on the PC (WHB / Betriebsanleitung / forum). |

Geometry (Schmitt): piston travel `s(a) = r(1-cos a) + l(1 - sqrt(1 - (r/l sin a)^2))`, r = stroke/2, l = rod length (S51: 85 mm). Exhaust/transfer open after TDC and close symmetrically: opening angle `a` from `y = r + l - s`, `a = acos((r^2 + y^2 - l^2)/(2 r y))`, duration = 360 - 2a. Blowdown = transfer opening angle - exhaust opening angle (stock S51 ~ 15 deg; 25 deg example in [Marty's Garage](https://martysgarage.info/reference/two-stroke-port-duration)).
Rules of thumb used by the sim: piston-port inlet ~120 deg for a 6000 rpm peak ([Marty](https://martysgarage.info/reference/two-stroke-port-duration)); transfer duration 120 deg ~ 6000 rpm, +2 deg per +1000 rpm; more crankcase compression ratio = faster transfer = better high rpm, worse low rpm; exhaust duration 160-175 deg = torque, 175-190 = sport/race.

### 1.2 Tuned exhaust (resonance) - model for pipe sound and power band
- Tuned length from the piston face to the middle of the baffle cone: **L[mm] = ED x 42545 / n** (Graham Bell; ED = exhaust duration deg, n = rpm of peak power); handbook variant `Lt[in] = 1700 x ED / n` ([encalc.net](https://encalc.net/exhaust)). Wave speed in hot exhaust gas ~450-550 m/s.
- Pulse frequency = rpm/60 Hz; "pipe only works in a narrow band": returning pulse arrives too early below the design rpm (port still open) and too late above it ([encalc](https://encalc.net/exhaust), [Prestwich](https://www.prestwich.ndirect.co.uk/tunedpipetheory.htm)). A well tuned pipe lets a 125 draw ~180 cc of mixture instead of 125 cc (Prestwich).
- Proportions: belly ~2.5 x port diameter, stinger ~0.58-0.62 x port diameter, header taper 1.15-1.5 deg, diffuser ~7 deg, baffle 1.5-2 x diffuser angle (encalc). Too small a stinger = pressure/EGT rise, power loss, seizure risk.
- Our bikes: the SR2/RT/S51 pipes are **not** expansion chambers (straight/conical silencers); the SR2 ZT sport pipe is a megaphone-style stuffed pipe -> only a mild resonance bump (model as +5..10 % torque in a ~1500 rpm window, not a real chamber).
- Game use: engine torque curve `T(n) = T_peak x shape((n - n_peak)/width)` + resonance bump from pipe length vs port duration; stock bikes peak low (S51 ~5500 rpm, 3.7 PS; SR2 1.5 PS @ 5000 rpm per data sheet).

### 1.3 Compression, ignition, mixture, oil (S51 numbers; SR2 from the factory manual already in the plan)
- Compression S51: geometric 9.5:1, effective 7.5:1; cranking compression 9-11 bar (min 8 bar) ([zweitaktertuning](https://www.zweitaktertuning.de/cgi-bin/2tloader.pl?reqsite=Richtwerte)). SR2: 7:1, ignition 2.5 mm BTDC (manual).
- Ignition S51: 1.8 mm BTDC = 15 deg stock; lightly tuned 2.0-2.5 mm = 16-18 deg; Hercules 14-16 deg; KTM race 18 deg (same table). Too much advance -> detonation/pinging, too little -> heat, power loss.
- Mixture: S51 factory 1:33 (3 % oil), today's oil 1:50, running-in 1:25 (same table). SR2 manual: 1:25 branded oil. Less oil = more heat and bearing wear risk.
- Gear oil S51: 500 ml GL4 SAE80. Tyre pressure: front 1.5 bar, rear 2.0 bar (solo) for 16" mokicks; knobbly cross tyres 0.8-1.0 bar (same table) - sand/grass tuning lever.

Check of the geometry formulas (Python, S51: stroke 44 mm, rod 85 mm): an exhaust port top 13.294 mm above the piston crown at BDC (value measured on an original-type barrel in the [simson-moped-forum thread](https://simson-moped-forum.de/originaler-ddr-zylinder-kopf-t33513.html)) means the port opens when the piston is 30.7 mm below TDC = **106 deg ATDC = 148 deg duration**, which matches the 147-150 deg handbook value. (The thread's transfer height 24.7 mm uses another reference and gives nonsense - do not use it.)

## 2. Carburettor, mixture, seizure, heat

### 2.1 Carburettors (jet data)
- **BVF 16N1-11 (S51/S70)**: main jet 72 (0.72 mm), needle jet 215, part-load needle 10 (tuned shops use 09), idle jet 35, starter (choke) jet 50, bore 16 mm, adjustable idle mixture screw ([ost-moped.de](https://www.ost-moped.de/vergaser-bvf-16n1-11-simson-s51-s70.html), [LangTuning](https://www.langtuning.de/Vergaser-16N1-11-LT-voreingestellt)). KR51/2: 16N1-12, needle 08, clip position 3, main jet 0.67 ([Simson Wiki Vergasertabelle](https://www.schwalbennest.de/simson/wiki/index.php?title=Vergasertabelle)). Plug: original insulator ZM 14-260, modern equivalent NGK B8HS / Bosch W3AC (hot plug in a tuned engine -> glow ignition and seizure); gap 0.4 mm (points/electronic), thread M14x1.25 short ([zweitakt-check.com](https://zweitakt-check.com/werkzeug/umbauten)).
- **BVF NKJ 122-4 (SR2)**: bore 12 mm, main jet 55, needle jet 210/212, needle 04 clip 3, slide 15 mm, **no idle-jet system** (needle jet + main jet cover everything); our Rennate copy runs a 14 mm NKJ (see research-notes). Source: ddrmoped.de NKJ explainer (media/sources).
- Circuit-to-throttle mapping (general slide-carb rule, standard knowledge, not separately sourced): idle jet + mixture screw 0-1/8, needle jet/needle clip 1/8-3/4, main jet 3/4-full. For the NKJ without idle jet the needle alone covers 0-3/4. Group K / advrider guides agree that a lean high-speed circuit also makes mid-range lazy.
- Game model: `mixture = fuel_flow(throttle, rpm, jets, needle pos, float level, choke) / air_flow(bore, throttle, rpm, altitude, filter)` -> lambda-like value; bigger bore (12 -> 14 mm) = more air at wide open throttle (power up) but weaker signal at low rpm (poor idle/pick-up unless needle jet/needle lifted); tickler floods the bowl (cold start, 5-6 s per factory manual).

### 2.2 Failure / thermal model
- **Lean seizure**: heavy scoring across the exhaust-port side of the piston, light on the opposite side; hot gas burns off the oil film as the port closes ([Group K](https://groupk.com/index.php/piston-seizures), [ThumperTalk](https://www.thumpertalk.com/articles/2-stroke-piston-seizures-r352)). The *slightly lean* condition is the most dangerous - the engine still runs well so the rider stays on the throttle (advrider jetting guide); very lean runs badly and warns the rider. Air leaks (crankcase seals, intake flange) cause the same effect (Group K). A too small/blocked stinger or too narrow pipe raises exhaust temperature ([Facebook/rztpower, encalc](https://encalc.net/exhaust)).
- Other causes: too little oil, hot plug (glow ignition), piston-to-bore clearance too small. **Piston clearance for a Simson barrel: 0.03-0.04 mm** (too small -> seizure/clamping, too large -> rattle/"piston slap"); ring end gap 0.2 mm, scrap at 0.8 mm; run-in 500 km at 1:33, no full throttle, < 5000 rpm, no passenger ([ETHS Zylinder/Kolben](https://www.zweiradteile-shop.de/simson-zylinder-und-kolben)). Typical barrel life 20,000-25,000 km (same source).
- Model: `T_piston` integrates heat input (fuel mass x lambda-dependent flame temp x load) minus cooling (fin area x h(airspeed) x (T - T_air)); h(v) ~ h0 + h1*sqrt(v). Seizure probability rises sharply when `T_piston - clearance_margin > threshold` and the oil film index (mixture ratio, throttle history) is low; first stages are *audible/feelable* (power loss "tightening", pinging), only then a lock-up (clutch pulled = survive). Air-cooled fin heat transfer depends mainly on fin pitch and airspeed (CFD/fin papers: [IJETT](https://ijettjournal.org/assets/volume-19/number-5/IJETT-V19P249.pdf), [combustion-engines.eu](https://www.combustion-engines.eu/pdf-195440-116096?filename=Improvingheattransfer.pdf)); a sand-track bike at 40-60 km/h with a dusty fin pack and idling in the paddock overheats more than on the road.
- Oil/mix: 1:33 (3 %) DDR factory, 1:50 modern oil, 1:25 running-in/SR2 manual. Less oil -> faster wear, more seizure risk; more oil -> smoke, plug fouling.

## 3. Drivetrain

### S51 (M531/M541, 4-speed foot shift, Simson 4-gang)
- Gear pairs (loose gear / fixed gear teeth, [ETHS](https://www.zweiradteile-shop.de/uebersetzung-der-getriebe-bei-motor-m531-m541-m741)): 2nd 40/16 = **2.50**, 3rd 36/19 = **1.895**, 4th 34/22 = **1.545**; 1st uses the 44T loose gear with an integral pinion (not listed) - commonly quoted **3.385** (44/13) **[verify]**. 3-speed engine: 38/17, 34/22. Primary ratio ~3.47 **[verify]**, standard sprockets 15T front / 34T rear (final 2.27) **[verify]**.
- Computed road speeds (wheel OD 0.531 m, primary 3.47, final 2.27): 4th gear 33 km/h @4000, 45 @5500, 58 @7000 rpm; 1st 15 / 21 / 26 km/h. Factory top speed 60 km/h (legal limit) is reached around 7000 rpm in 4th, consistent with the data.
- Dimensions/data: bore x stroke 38 x 44 mm (49.8 cm3), 3.3-3.7 PS @ 5500, torque ~5 Nm @ 4800, 8.7 l tank (0.8 l reserve), tyres 2.75-16, front travel 130 mm, GVW 260 kg, rack 10 kg ([Betriebsanleitung S51/S70](http://simsonmuzeum.cz/wp-content/uploads/2017/09/Betriebsanleitung_S51_S70.pdf), [CarThrottle](https://www.carthrottle.com/post/a2xrve4)).
- Gear oil 500 ml GL4 SAE 80; chain 1/2"x3/16" (see SR2 manual for the same pitch).
### SR2 (RH50 II, 2-speed hand shift)
- Already in the plan: 47.6 cm3, 7:1, 1.5 PS @ 5000, gearbox 1:3.307 primary, 1st 1:3.5, 2nd 1:2, chain 15T/34T, overall 1:26.2 (1st) / 1:15 (2nd) - top speed 45 km/h. Rennate copy: 11T front, 36T rear (final 3.27) -> higher acceleration, lower top speed.
### MZ RT 125 (classic): 3-speed foot shift, 123 cc, 6.3 PS @ 5200, 88 km/h (see rt125-notes.md).
### Clutch/kick-start model (all bikes)
- Wet multi-plate clutch: `T_clutch = mu * F_spring * n_plates * r_mean * engagement(lever)`; engage bite window 15-25 % of lever travel. Clutch start (flag up = go) needs ~50-70 % of peak torque at the clutch plus controlled engagement; stalling when rpm < idle + load. Kick-start: piston must pass compression; success probability from fuel (tickler/choke), spark, rpm achieved by the kick (leg speed), compression (S51 stock 9-11 bar cranking, min 8 bar).

## 4. Tyres, surface, single-track dynamics

### 4.1 Friction numbers
- Dry asphalt motorcycle tyre: peak friction ~1.2, locked-wheel 0.7-0.9 ([Lambourn, SAE 2010-01-0054](https://saemobilus.sae.org/downloads/papers/2010-01-0054/Full%20Text%20PDF), quoted in [Held, lean validation](https://www.jsheld.com/uploads/Validation-of-Equations-for-Motorcycle-and-Rider-Lean-on-a-Curve.pdf)). Limit lean: **tan(phi_max) = mu** -> mu 0.4: 22 deg, 0.6: 31 deg, 0.8: 39 deg, 1.2: 50 deg.
- Loose surfaces: lateral grip peaks earlier and falls off faster than on tarmac (standard "BCDE" preset note in [NWH WheelController](https://nwhcoding.com/WheelController3D/api/NWH.Common.Vehicles.FrictionPreset.html)); dry sand tractive coefficient 0.30, loose earth 0.60 for tracks ([hengwangm](https://hengwangm.com/news/bulldozer-drawbar-pull-the-complete-engineering-guide-to-tractive-performance), vehicle-class dependent).
- Rolling resistance (car tyres, Wong/EngineeringToolbox): rolled gravel 0.02, unpaved 0.05, solid sand/loose worn gravel 0.04-0.08, **loose sand 0.2-0.4**, field 0.10-0.35 ([EngineeringToolbox](https://engineeringtoolbox.com/rolling-friction-resistance-d_1303.html), [hpwizard/Wong](https://hpwizard.com/tire-friction-coefficient.html)); dry-asphalt tyre c = 0.005 + (1/p)(0.01 + 0.0095 (v/100)^2) with p in bar. A motorcycle tyre is narrow, so sinkage is lower than a car tyre but it behaves like the "solid sand/dirt" row on a groomed track.
- Tyre pressure: 1.5/2.0 bar road mokick; knobbly cross tyres 0.8-1.0 bar (zweitaktertuning table) -> pressure is a lever for grip vs rolling resistance on sand.
- **Our surface presets [est, tune with playtests]** (peak mu / rolling resistance): groomed packed sand track 0.75 / 0.045; compacted rut line 0.85 / 0.04; loose top layer 0.45 / 0.12; berm (loaded, compacted) 0.9 / 0.05; grass infield 0.6 / 0.07; deep dust patch 0.35 / 0.18. Grip falls with speed in dust and recovers when the line is raked in over a heat (rut/berm simulation), and with tyre temperature/wear.

### 4.2 Tyre model
- Pacejka "magic formula" `Fy = D sin(C atan(B a - E (B a - atan(B a))))`, D = mu*Fz peak factor, C 1.3-1.9, BCD = cornering stiffness at zero slip ([Edy's Pacejka guide](https://www.edy.es/dev/docs/pacejka-94-parameters-explained-a-comprehensive-guide), [Skill-Lync](https://skill-lync.com/tools/tyre-model-calculator)). Loose-surface preset: lower D, higher E (sharper post-peak drop), peak at larger slip angle; combined slip with a friction circle (traction + lateral). Camber thrust ~ gamma coefficient; tyre pressure scales BCD.
- Sliding: speedway/flat-track riders corner in a controlled rear-wheel slide; model the rear tyre with high slip angle on the post-peak plateau (about 0.8 x peak) so throttle can steer; front tyre must stay near peak.

### 4.3 Single-track dynamics (bicycle/motorcycle)
- Benchmark: linearized Whipple-Carvallo model (two wheels, rear frame + rider, front assembly) with weave, capsize and caster eigenmodes; stability depends on speed and geometry (trail, rake, wheelbase) ([Edgepedia](https://www.edgepedia.org/bicycle-and-motorcycle-dynamics), [BicycleParameters docs](https://bicycleparameters.readthedocs.io/stable/gallery/examples/plot_benchmark.html)). For a *game* use a reduced model: states = roll (lean), steer, yaw rate, speed, slip angles; rider inputs = steering torque (countersteer), body lean (head position), foot position.
- Steady cornering: `tan(phi) = v^2 / (g R)` (e.g. 80 km/h on R=100 m -> 27 deg); on a 25 m sand-oval bend at mu 0.6 the friction-limited speed is 44 km/h (36 km/h at mu 0.4) - which matches the real event, where 50 cc mopeds lap the ~300 m oval at 35-50 km/h (verify with timing from videos).
- Countersteer: push the bar toward the *outside* to initiate lean; trail/rake self-stabilises ([Physics Forums](https://www.physicsforums.com/threads/do-you-have-to-countersteer-to-turn-a-motorcycle.396828), [Smart Motorcycling](https://smartmotorcyclingguide.com/tag/counter-steering-explained)).
- Foot-out/dabbing: the leg lowers the combined centre of mass inward, adds a third contact point on loose ground that catches slides, and costs drag; keep the hybrid assist from the plan (foot load, push-off force, extra yaw damping) - **[est]** parameters: leg mass ~12 kg at 0.4-0.6 m radius, foot friction mu 0.5-0.7 on sand.
- VR scale: speeds are low (< 60 km/h) so head-in-wind and vibration cues matter more than G forces; no motion sickness expected per user preference.

## 5. Rider: fatigue, weight, alcohol
- Rider+bike mass for the sim: SR2 ~55 kg (dry), S51 78 kg dry/84 kg wet, RT 90 kg + rider; rider fixed character ~100+ kg is *not* known - keep a rider mass parameter (affects acceleration strongly on a 1.5-3.7 PS bike: power-to-mass ~ 0.012-0.025 PS/kg).
- Alcohol (simulator study with 34 riders at BAC 0.00/0.02/0.05 - [Nguyen et al. 2020, Transportation Research Part F](https://smarter-usa.org/wp-content/uploads/2024/07/2020-Investigating-The-Effect-of-Blood-Alcohol-Concentration-on-Motorcyclists-Riding-Performance.pdf)): effects at 0.02 % are statistically insignificant; at 0.05 % *all* measures worsen: higher speed, smaller lateral passing distance, longer brake reaction time, harder accelerate/brake, more lane changes; novices are affected more and ride faster than experienced riders at the same BAC. Another study found 0.08 % worst on all tasks. Model: confidence/risk-taking up, reaction time multiplier **[est]** 1.0 (<0.02), 1.15 (0.05), 1.3 (0.08), steering noise up, depth/peripheral vision tasks worse; metabolism ~0.15 per mille/h; "feels fine" subjective rating is lower than real impairment.
- Fatigue **[est]**: reaction-time lapses and rising tremor after long sessions/low sleep: add a fatigue scalar (0-1) from hours awake + exertion (wrenching, riding, partying) that scales steering noise and grip strength (grip on the twist grip/lever); caravans give sleep recovery.

## 6. Engine torque curve and sound (for the sim core)
- Base: `T(n) = T_peak * f((n - n_peak)/w)` (asymmetric bell: fast drop above the pipe-tuned rpm, softer below). Stock S51: peak torque 5 Nm @ 4800, peak power 3.7 PS @ 5500; SR2: 1.5 PS @ 5000. Tuned SR2 examples 2.8-3.3 PS @ 8.4-9.4k rpm.
- Pipe resonance bump at `n_res = ED * 42545 / L_tuned` (Graham Bell; ED=148 deg and an S51 pipe of 900 mm -> ~7000 rpm; with the ZT megaphone give a mild peak near the engine's own peak), width ~ +-12 %.
- Port-time-area: more exhaust/transfer duration shifts power up and widens the lean-seizure danger zone.
- Audio (user's S51 sound pack): map rpm -> pitch/crossfade loops (idle, low, mid, high, overrun, backfire on lean/closing throttle); engine load changes the mix; sound pack contents to inspect on the PC.

## 7. Automated tests this research enables (EditMode, pure C# core)
1. `PistonTravel`: s(a) formula vs hand values; `PortDuration(13.294 mm above BDC, stroke 44, rod 85) == 148 +- 1 deg`.
2. `TunedLength(196 deg, 11000 rpm) == 758 +- 1 mm`; `TunedLength(148, 7000) ~ 900 mm`.
3. `GearSpeeds`: S51 4th @ 5500 rpm = 45.3 km/h; 1st/2nd/3rd/4th ratios 3.385/2.5/1.895/1.545 (after the 1st-gear check).
4. `LeanAngle(80 km/h, R=100 m) == 26.7 deg`; `MaxLean(mu) = atan(mu)`; friction-limited speed `v = sqrt(mu g R)`.
5. Carb: lean/rich classification monotonic in main jet size; bigger bore never reduces WOT airflow; tickler flood state toggles after the right duration.
6. Thermal/seizure: with lean mixture + full throttle for N s the seizure stage progresses monotonically; with correct jetting and cooling it never seizes in a 5-lap heat (regression test).
7. Alcohol/fatigue: reaction-time multiplier monotonic in BAC; no effect below 0.02.
8. Determinism: same seed + inputs -> identical states (replay test).

## 8. Open items (verify on the PC, Claude in Chrome)
- SR2 RH50 port timing and 2-speed gearbox details; S51 primary ratio and 1st-gear tooth count; NKJ 14 mm needle/jet pairing for our build.
- Real heat times/lap speeds at Nutha (video timing), typical foot-out speeds, practical surface grip (rake/groom cycle).
- Numerical rider fatigue/alcohol multipliers beyond the published qualitative effects (use ranges above, tune by playtest).
