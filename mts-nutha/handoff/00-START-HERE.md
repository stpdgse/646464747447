# MTS Nutha Simulator - handoff (read this first)

Everything made in the cloud sessions (planning, research, Blender models, track, people, physics core) is in this folder tree. This note says what exists, what to do first on your PC, and what is still open. Details are in the other handoff files:

| File | Content |
|---|---|
| `01-ART-PIPELINE.md` | every Blender asset, how to regenerate it, how to bring it into Unity, what the PC must redo (materials, LOD, bake) |
| `02-PHYSICS-AND-CODE.md` | the C# physics core, its API, tests, how to wire it into Unity, tuning knobs, estimates to verify |
| `03-PLAN-AND-OPEN-ITEMS.md` | locked design decisions, roadmap from here, open questions, research backlog, risks |
| `04-ZIP-CONTENTS-AND-SETUP.md` | what is in each zip, exact setup commands, re-download of the big optional packs |

## One-minute summary

- **Game:** realistic, VR-first PC simulator of the MTS Nutha sand-track weekend (Muehlenring Nutha, Zerbst). Unity 6 LTS, URP, OpenXR. German in-game text and speech. Private project.
- **Done in the cloud:**
  - Plan and research (event, rules, track geometry, SR2/S51/RT data, physics, humans pipeline, Eichi cameo notes).
  - Three detailed mopeds in Blender with stock and race trims: **Simson SR2** (Rennate-style hero), **MZ RT 125/2**, **Simson S51**.
  - The whole fest kit: tyre walls, fences, bales, flags, ZIEL gate, marshal post, Rennstall with stage and bar, control trailer, tents, caravans, vans, camp gear, food stands, toilets, signs, tractor, ambulance and more.
  - The **Muehlenring oval** built to measured size (135 x 62 m, about 312 m lap, 27 degrees north of east) with berms, ruts and a loose-sand vertex colour, plus a full site layout (`blender/track/layout.json`).
  - **People:** an MPFB-based crowd generator, rider gear, and riders posed on the three bikes.
  - A **pure C# physics core** (`unity-core/`): two-stroke engine, carburettor, heat and seizure, clutch and gearbox, sand tyres, single-track bike, oval track, test rider. **69 tests, all green.**
- **Not done (needs your PC):** the Unity project itself, materials/textures/baking/LODs, VR rig and cockpit interactions, audio (your S51 sound pack), dialogue and TTS, race loop and AI, weekend loop, Eichi's hero face, everything that needs a GPU or Unreal.

## Do this first on the PC (suggested order)

1. Unzip `mts-nutha-core.zip` (project, scripts, research, media) and the `mts-nutha-exports-*.zip` files (FBX/blend exports) into one folder `mts-nutha/` (see `04-...`). Keep the folder structure.
2. Create a Unity 6 LTS URP project. Copy `unity-core/MtsNutha.Core/` into `Assets/` (it has an `.asmdef`, no engine references). Copy `unity-core/MtsNutha.Core.Tests/*.cs` into a Tests assembly or just run `dotnet test` once to see all green.
3. Import the FBX assets from `blender/*/export/` (bikes first). Rebuild materials in URP/Lit (the Blender procedural materials do not transfer; decal PNGs are in `blender/s51/textures/`).
4. Build a greybox scene from `blender/track/layout.json` (centreline, placements). Rotate the whole site by 27 degrees about the vertical axis. Put one S51 on the track driven by `SingleTrackBike` and a keyboard/gamepad input adapter (flat screen) - this is phase P1's exit test.
5. Then P2 (VR rig, cockpit, interactions), see `03-...`.

## Things I could not verify (be careful)

- Race direction of the oval, exact start/finish and chicane positions, building positions (all marked assumptions).
- Several numbers are estimates: SR2 port timing, S51 primary ratio and first gear, RT gearing/carb, SR2 and RT wheelbase and wheel radius, surface grip presets, heat model constants, alcohol/fatigue multipliers. They are listed in `02-...`.
- Nothing has been run in Unity or on a headset. The physics core was tested with a simple autopilot only, not a human rider.

## Rules the project follows (from your preferences)

- English in chat and docs, German in the game. Never skimp or leave placeholders; install the real tool. Research when unsure (below roughly 90 percent confidence).
- The repository `stpdgse/646464747447` is **public**: copyrighted media (photos, PDFs, satellite, transcripts, logos, textures) and generated exports are git-ignored on purpose and only travel in the zips. Do not commit them.
- The Tavily API key was never stored in any file.
