# Plan and open items handoff

The master plan is `plan/PLAN.md` (locked decisions in section 2, game design in 4, architecture in 5, phases in 9, research backlog in 10, risks in 11). This file is the short version plus what changed since and what is open.

## Locked decisions (short)

Sand-track weekend only (Friday afternoon to Saturday night), generic composite weekend, random weather. PC VR first (Quest 2 via Link/Virtual Desktop, OpenXR), flat screen through the same abstract inputs. Unity 6 LTS, URP. 72 Hz target on RTX 3060, GTX 1660 at low settings. Seated on a stool, hands and arms visible, procedural IK legs. Player bike: copy of **Rennate** (ost-moped.de SR2 race build: original SR2 engine, NKJ about 14 mm, ZT sport exhaust, short gearing), free start number. Strict gate: entry form, waiver, technical inspection, stamp, wristband. Full tactile cold start. Hybrid foot-out assist by default. Realistic physics (engine, carb, ignition, drivetrain, sand, heat/seizure, wear). Real wrenching in VR. Simple economy. No HUD (diegetic). Realistic crashes and rules. About 8 riders per heat, 5 laps, heats then final (unverified). Top 3 get cup, bottle and prize money. Dynamic ruts and berms. Dry, dusty, changing day, dusk and night. Alcohol and fatigue matter. Medium crowd (150-250 visible), full dialogue trees built in phases, German local TTS. Eichi cameo as paddock friend and rival (number 48). Everything self-made in Blender (people: free tools only). Sounds free/online except your S51 sound pack for all mopeds. Caravan as base. Save anywhere. Maybe multiplayer later (hence deterministic core).

## Phase status

| Phase | Goal | Status |
|---|---|---|
| P0 Research, plan, references, Blender | done |
| P1 Physics core | pure C# + tests; greybox bike laps the oval | **core done and tested**; greybox Unity scene and human input feel are on the PC |
| P2 Track, cockpit, VR | track from measured geometry, VR rig, twist throttle, clutch, gear, brakes, kick | models and layout done; Unity work and VR to do |
| P3 Race loop | grid start, about 8 riders, 5 laps, AI, heats, flags, penalties | not started |
| P4 Weekend and paddock | registration, waiver, inspection, wristband, wrenching, caravan, economy, clock, save | not started (buildings and props exist) |
| P5 People and world | crowd, NPCs, dialogue, German TTS, bar, stage, band, Eichi, weather, alcohol | crowd generator and riders exist; everything else open |
| P6 Polish and growth | final models, audio, performance tiers, more classes | not started |

## Recommended next steps (order)

1. Unity project, import bikes and the track, greybox lap with the physics core (flat screen, keyboard/gamepad). **Exit:** the S51 laps the real-size oval in Unity at a plausible pace.
2. Surface-driven dust and tyre sound; S51 sample pack mapped to rpm and load.
3. VR rig and the bike cockpit: clutch grip squeeze, wrist-twist gear selector, throttle twist, brakes, kick lever, every switch reachable. Then tactile cold start on top of the engine's `TryKickStart` and tickler/choke state.
4. AI riders using the same `SingleTrackBike` with the autopilot as a starting point, race director (rules, flags, heats, results).
5. Registration/inspection chain, paddock wrenching, caravan, clock, save.
6. Populate the site from `layout.json` plus the crowd and riders; dialogue, TTS, Eichi.

## Open questions / decisions still yours

- Race direction of the oval (counter-clockwise is assumed), start/finish line, chicane position, grandstand extents, real building layout (the Rennstall, mill and parking are placed from aerial photos, not a survey).
- Heat structure (laps per heat, field size, points, how heats feed the final).
- Mid-tier people (30-40): MetaHuman variants or MPFB (open since the humans research).
- Eichi: stylised-realistic vs caricature; MetaHuman needs Unreal on the PC; likeness only from the two photos.
- What the S51 sound pack contains; licence of that pack and of any downloaded clips/voices (private project, licence checks were dropped, revisit if the game is ever shared).
- Real race numbers and class rules for kids ("Kinder bis 14") machines; West-moped models seen at Nutha.
- Wristband and some inspection details are your design, not verified reality.

## Research backlog (from the plan, still open)

Heat structure; direction and start/finish; building layout and interiors; Rennate's real cockpit and parts (pedals, rear brake, switches) and NKJ 14 mm specifics, ZT exhaust dimensions; real SR2 dimensions and weights; S51 pack contents; dyno references for SR2 with ZT and 12/14 mm NKJ; whether the GTX 1660 can run VR at low settings. Physics estimates are listed in `02-PHYSICS-AND-CODE.md`. Sources are in `research/research-notes.md`, `research/physics-research.md`, `research/rt125-notes.md`, and the scraped texts in `media/sources/`.

## Risks (from the plan, still true)

Scope (realistic physics plus hero models plus dialogue plus living crowd) is mitigated by physics-first and data-driven content. GTX 1660 plus VR is marginal: develop flat-screen, verify VR on the RTX 3060. Quest 2 controller tracking drops near low pedal zones: keep fallback inputs. Likeness of real people: private use, keep the Eichi cameo affectionate. The hand-built people are generic; faces and lip-sync are real work.

## Licences

`ASSETS-LICENSES.md` is the tracker: our own models and textures are ours; MPFB is a GPL add-on and the MakeHuman asset packs used here are CC0; MetaHuman (not used so far), Mixamo, the S51 sound pack and TTS voices are open. Reference photos, satellite imagery, club PDFs, transcripts and Eichi photos are reference only and never ship.

## Working conventions

Cloud session: planning, research, Blender and the physics core. PC session: Unity, rendering, baking, audio, VR. Commit trailer and PR conventions are in the git history of branch `claude/eager-feynman-4ux4ej` (draft PR 25 on `stpdgse/646464747447`). Persona and language preferences: English with the user, tsundere tone is welcome, German only inside the game.
