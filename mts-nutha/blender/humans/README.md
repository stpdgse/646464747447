# People (crowd, riders) - built without Unreal

Free pipeline, runs headless in the cloud container: **MPFB** (Blender extension, GPL add-on) generates the bodies, the **CC0 MakeHuman asset packs** supply skins, eyes, hair and everyday clothes, and our own scripts add the rider gear and the riding poses. No MetaHuman or Unreal is needed for any of this.

## Setup (once, any machine)

```bash
python3 blender/humans/tools/fetch_mpfb.py      # downloads MPFB 2.x + the asset packs (about 600 MB), unpacks them where MPFB looks for them
```

`scripts/mpfb_boot.py` installs and enables MPFB inside `bpy` (`python3 -I` scripts call `mpfb_boot.boot()`).

## What is here

| Script | Does |
|---|---|
| `scripts/people.py` | `random_spec(seed)` picks a plausible fest visitor (gender, age band, central-European skin with a few others, build, outfit, shoes, hat, hair); `build_person(spec)` makes the rigged person (game-engine rig, bones named like the Unreal mannequin, which Unity's Humanoid maps) |
| `scripts/gear.py` | rider kit **derived from the body mesh**, so it fits every body and uses the same bone weights: jacket with accent sleeves and collar, trousers, gloves, boots, open-face helmet with peak, goggles |
| `scripts/rider_bike.py` | seats a rider on a bike (`s51`, `sr2`, `rt125`) using landmarks measured from the bike models: pelvis on the seat, torso lean, IK hands to the grips, IK feet to pegs/pedals, curled fingers |
| `scripts/export_people.py` | FBX export: posed riders (static, baked) and rigged crowd people (+ a JSON of each person's spec) |
| `scripts/lineup.py` | 12-person crowd lineup preview |

Previews: `previews/people_lineup.png`, `previews/rider_<bike>_side.png` and `_q3.png`.

Outputs (git-ignored): `export/riders/rider_<bike>_posed.fbx`, `export/people/person_<seed>.fbx` + `.json`.

## Tiers (see `research/humans-pipeline.md`)

- **Crowd (150+):** this generator. Each person is about 13k body triangles plus clothes and hair; decimate and LOD on the PC, atlas the skins, GPU-instance.
- **Mid tier (30-40):** same generator with hand-picked parameters, `high_detail=True` eyes and subdivision level 1.
- **Heroes (Eichi and about 10-15 named NPCs):** MPFB base plus a hand-sculpted face for now. MetaHuman, if you want it later, needs Unreal on the PC; nothing here depends on it.

## Limits (honest)

- The MPFB skin shaders are Blender node trees; the FBX embeds the diffuse textures but Unity needs its own materials (URP/Lit with the diffuse, normal and the skin tint).
- Faces are generic and not lip-sync ready yet (MPFB has expression targets; visemes and uLipSync still to wire up).
- The accent colour blocking on the jacket follows the polygons, so its edges are a bit ragged; boots show foot shape; hands are curled with a fixed pose, not IK on the grip.
- Riders are static meshes in one pose per bike. For leaning, throttle and foot-out animation the rig must be driven in Unity (the rigged export of the same person is in `export/people`; a rigged rider export is the next step).
- Ages 18+ only so far; children for the "Kinder bis 14" class need their own proportions pass.
