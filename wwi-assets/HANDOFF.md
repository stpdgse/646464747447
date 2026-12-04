# HANDOFF — read this, then WAIT. Do not start any work until Tom tells you to.

## Who / what
Tom Pearl is building a PS1-style but realistic, very detailed World War I game in **Unity (URP)** at home. The cloud chat (Claude Code on the web) was used ONLY to generate **3D models + animation procedurally with Blender Python (`bpy`)**. The game itself is not built there and nothing here has been opened in Unity yet.

## Where the models are
- Repo: `stpdgse/646464747447`, branch `claude/epic-cray-1s62i1` (draft PR #23), folder `wwi-assets/`.
- Layout: `<Faction>/<Type>/<Asset>/` containing `build_*.py` (generator), `SPEC.md` (cited sources + which numbers are estimates), `export/<Asset>.fbx`, `export/textures/`, `export/previews/`.
- Factions: Germany, Britain (and Empire), USA, Italy, Russia, France, Austria-Hungary. Types: Aircraft, Soldiers, Tanks, Vehicles, Weapons, Artillery, Naval, Buildings, Environment (Trench, Airfield, Nature, Camp).
- `wwi-assets/README.md` lists every asset; `tools/` has the shared Python library (`wwi_lib.py`) and generators.

## Technical conventions
- FBX, 1 unit = 1 m. Export axes: forward -Z, up Y (Blender +Y front, Z up). Unverified in Unity — check scale/orientation first.
- 256x256 point-filtered textures, muted palette, grime; baked AO in both texture and a vertex colour attribute named "AO".
- Rigs: armatures with +Y-aligned bones; aircraft use bone-parented rigid parts, others rigid-skinned. Soldiers use a Humanoid-style rig. Animation clips are baked into the FBX (e.g. Track_Drive, Props_Spin, Fire_Recoil).
- Empties: `COL_*` = simple colliders, `ATT_*` = attachment/socket points (muzzles, seats, smoke, etc.). Damage-ready split parts on many assets.
- Triangle counts are often below the 8k-20k hero target (flagged per SPEC). Several assets are approximations (e.g. Albatros D.V is a D.VII-derived stand-in; Russian 76 mm gun dimensions are all estimates) — see each SPEC.md.

## What is NOT built yet
Sopwith Triplane, Gotha, Vickers Vimy, Mark V/Schneider tanks, horse-drawn transport, Italian/German trucks, Zeppelins, role-specific soldier variants.

## When Tom says go (not before)
1. Pull the branch. 2. Import FBXs into Unity URP, verify scale/axes/materials/clips. 3. Report problems to Tom before changing anything. Suggested later steps: prefabs with the COL_/ATT_ empties, Humanoid avatar setup for soldiers, test scene.
