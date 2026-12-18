# Zip contents and setup

Delivered files (all in the same folder as this note when you download them):

| Zip | Size (about) | Content |
|---|---|---|
| `mts-nutha-core.zip` | about 100 MB | the whole `mts-nutha/` project **without** the big Blender exports: plan, research, handoff, unity-core (source and tests), all Blender scripts, previews, refs and textures, `blender/track/layout.json`, **all media** (photos, satellite, PDFs, sources, transcripts, **Eichi reference photos**) |
| `mts-nutha-exports.zip` | about 450 MB | every `blender/*/export/` folder: bike FBX and .blend (SR2, RT 125, S51, stock and race), the fest kit FBX and .blend, `track_surface.fbx`, rider FBX, 24 crowd person FBX with JSON |
| `mts-nutha-bundle-earlier.zip` | 11 MB | the first research bundle delivered earlier (media, sources, notes at that time); everything in it is also in the core zip, kept for completeness |

## Setup

```
mkdir mts-nutha-pc && cd mts-nutha-pc
unzip ../mts-nutha-core.zip          # creates mts-nutha/
unzip ../mts-nutha-exports.zip       # adds mts-nutha/blender/*/export/ (answer yes to merge)
cd mts-nutha
git init   # optional: you can also clone the public repo stpdgse/646464747447 and copy the media and exports over it (they are git-ignored there)
```

The GitHub branch with all committed work is `claude/eager-feynman-4ux4ej` of `stpdgse/646464747447` (draft PR 25). The zips add what the repo deliberately does not hold: media, exports, refs, textures.

### Optional: re-create things

- **Media** (photos, PDFs, satellite): `python tools/fetch_assets.py` (the zip already has them; `--sources` needs a Tavily key, never stored).
- **People assets** (about 600 MB, not in the zips): `python3 blender/humans/tools/fetch_mpfb.py`. The MPFB add-on zip itself is in `blender/humans/refs/mpfb.zip`.
- **Blender models:** install Blender 5.x or `pip install bpy` (5.3.1 used here) plus on Linux the libs `libegl1 libgl1 libxkbcommon0 libxi6 libxxf86vm1 libxfixes3 libxrender1 libsm6 libgomp1`. Then see `01-ART-PIPELINE.md`.
- **Physics tests:** install the .NET 8 SDK, `cd unity-core && dotnet test MtsNutha.Core.Tests` (NUnit, restored from NuGet).

## Where the important things are

| You want | Path |
|---|---|
| master plan | `plan/PLAN.md` |
| all research | `research/*.md`, scraped sources in `media/sources/`, video transcripts in `media/transcripts/` |
| club forms and SR2 factory manual | `media/documents/*.pdf` (+ extracted text) |
| Eichi reference photos and notes | `media/images/eichi-reference/` |
| event photos and satellite | `media/images/photos/`, `media/images/satellite/` |
| bike models | `blender/{sr2,rt125,s51}/export/*.fbx` (+ README per folder) |
| fest kit and track | `blender/track/export/*.fbx`, `blender/track/layout.json`, previews in `blender/track/previews/` |
| people | `blender/humans/export/{riders,people}/`, `blender/humans/README.md` |
| physics core | `unity-core/MtsNutha.Core/` |
| licences | `ASSETS-LICENSES.md` |
