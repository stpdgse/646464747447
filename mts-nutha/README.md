# MTS Nutha Simulator - project folder

**Handing over to the PC? Start with `handoff/00-START-HERE.md`.**

Everything for the game in one place. Unity project itself lives on the user's PC (separate session).

| Path | What |
|---|---|
| `plan/PLAN.md` | **Master plan v1**: locked decisions, design, architecture, tests, phases, research backlog |
| `research/research-notes.md` | All research notes in order: event, track geometry, rules, SR2 data, Eichi cameo, controls, VR, decisions |
| `ASSETS-LICENSES.md` | License tracking for everything that ships in the game |
| `research/image-catalog.md` | What every photo shows |
| `research/humans-pipeline.md` | How to build realistic humans (MetaHuman, MPFB, CharMorph, FaceBuilder...), recommended hybrid pipeline |
| `research/eichi-speech-style.md` | How Eichi talks: phrases, quotes, NPC style guide, TTS notes |
| `reference/track-schematic.svg` | Own schematic of the oval (measured, approximate) |
| `tools/fetch_assets.py` | One command to re-download all media (images, PDFs, satellite, optional source texts) |
| `tools/*.json` | Manifests: image URLs, documents, source URLs, saved index |
| `media/images/eichi-reference/` (git-ignored) | Two reference photos of Eichi + appearance notes (private) |
| `media/` (git-ignored) | **Photos, satellite images, PDFs (entry form, waiver, SR2 manual), source texts, video transcripts** |

## Media inventory (media/)
- `images/photos/` 28 pictures of the event, the track, vehicles, atmosphere
- `images/satellite/` Esri aerial views of the Mühlenring (z17/z18/z19) + mask analysis
- `documents/` club entry form, liability waiver, **original SR2 factory manual (PDF + extracted text)**
- `sources/` text of the club website, Wikipedia pages, Volksstimme articles, tuning/technical pages
- `transcripts/` full transcripts + descriptions of the ost-moped and other race videos

## Quick start on the PC
```
python tools/fetch_assets.py              # images, PDFs, satellite
TAVILY_API_KEY=<key> python tools/fetch_assets.py --sources   # + texts and transcripts
```
(Or unpack the zip bundle delivered in the chat.)

## Notes
- Repo is public: media is git-ignored on purpose (copyright). Do not commit it.
- The Tavily key is never stored in any file here.

- `research/physics-research.md` - physics research (engine, carb, thermal, drivetrain, tyres/surface, rider) with sources, numbers, assumptions and the test list.
- `research/rt125-notes.md` - MZ RT 125 data. `plan/MOPED-ROSTER.md` - which bikes we model. `blender/` - SR2, RT 125 and S51 models (scripts, checks, previews).
| `unity-core/` | Pure C# physics core (engine, carb, heat/seizure, clutch, tyres on sand, single-track bike, oval track) with 69 NUnit tests, see its README |
