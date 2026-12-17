# Realistic humans - pipeline research (2026-12-17)

User: scripting humans with bpy is bad, MakeHuman is old. Agreed: `bpy` stays for props, vehicles and environment; humans use dedicated character tools.

## Options researched
| Tool | What it is | Realism | Cost / license (as far as verified) | Fit |
|---|---|---|---|---|
| **MetaHuman** (Epic; Creator, Mesh to MetaHuman, Animator in Unreal Engine 5.6+) | Photorealistic rigged humans with hair, clothing, full facial rig; Mesh to MetaHuman turns a scan/mesh into a MetaHuman; Animator drives face from video/audio | Best | Included in the standard UE license, free for hobbyists/under the revenue threshold. **Epic's own page (metahuman.com/ai-info) says characters are NOT limited to Unreal and can be used in other engines** (details in the MetaHuman FAQ). Characters can only be *created* inside Unreal Engine. One blog (StraySpark, Apr 2026) claims the opposite; Epic's own page and Digital Production (Jun 2025) say Unity/Godot use is allowed -> **read the actual FAQ/EULA before relying on it** (not yet read). Web app sunsets 5 Nov 2026; creation moves into the UE editor | Hero faces (Eichi, key NPCs) |
| **MPFB** (Blender extension, MakeHuman base, maintained) | Free Blender-native generator: body, face, skin, eyes, hair, clothes, rig, weights; Rigify / Mixamo-style rigs, expressions | Decent realistic | GPL add-on, asset packs **CC0 / CC-BY** (commercial OK) | **Crowd base**, free, stays in Blender |
| **CharMorph** (MB-Lab successor) | Free Blender creator with face rig and clothing fitting | Realistic | MB-Lab repo archived Jul 2024; MB-Lab's old assets had a "publish the source" licence issue for commercial games -> prefer MPFB/CharMorph and check licences | Alternative to MPFB |
| **Human Generator** (BlenderMarket, paid) | Very capable Blender add-on: outfits, hair, expressions | Good-high | Add-on GPL, but **digital assets have a separate licence that, per its FAQ, restricts some uses incl. games** -> verify before buying | Only if licence allows games |
| **Character Creator 4/5** (Reallusion, ~299 USD) | All-in-one with Headshot, Unity export | Good-high | Paid | Fallback if MetaHuman is not OK |
| **FaceBuilder** (KeenTools, Blender add-on, paid) | Builds a 3D head from a few photos | Likeness | Paid | **Eichi likeness**: photos -> head -> (optionally) Mesh to MetaHuman |
| **Avaturn / Ready Player Me / AI 3D (Meshy etc.)** | Selfie-to-avatar, AI image-to-3D | Medium / stylized | various; quality for faces is limited | Background fillers only, not hero |

## Recommended pipeline (hybrid)
1. **Heroes** (Eichi, player's hands/head/avatar, ~10-15 recurring NPCs with dialogue): MetaHuman in Unreal Editor -> export mesh/rig -> Blender (clean, retarget to our VR rig, decimate for VR, bake) -> Unity. Likeness for Eichi: photos -> FaceBuilder (or other scan) -> Mesh to MetaHuman -> stylized-realistic tweak. Needs Unreal Engine installed on the PC (very large install) and a check that Unity use fits the EULA/FAQ.
2. **Crowd** (150-250 visible NPCs): MPFB (or CharMorph) bases with randomized body/face/skin/hair, modular clothes (hoodies, leathers, caps, beanies, helmets), baked to few LODs; GPU-instanced skinned meshes or baked vertex-animation textures; shared atlases.
3. **Clothing/gear (helmets, boots, gloves, jackets, beanies, straw hat):** modeled by us in Blender (not procedural humans; clothing and gear are fine to script/model) so they match the moped detail level.
4. **Animation:** riding poses and gestures keyframed in Blender on the shared rig; paddock walk/idle loops from free libraries (e.g. Mixamo, license permitting) retargeted; VR player body = hands + arms + procedural IK legs (no full mocap needed).
5. **Faces/dialogue:** German TTS -> viseme/lip-sync (Unity: open-source uLipSync/SALSA, or MetaHuman Animator audio-driven facial animation on hero faces) - to verify.
6. **Performance:** heroes are heavy; for VR on RTX 3060 use LODs, hair cards, texture budgets, and keep hero count low in view.

## Decisions needed from the user
- Is using **MetaHuman/MPFB bases** acceptable given the earlier rule "we only make our own Blender models"? (Moped, props, environment, gear stay fully our own.)
- Willing to **install Unreal Engine** on the PC just for MetaHuman authoring?
- Paid tools (FaceBuilder, Character Creator) allowed, or free-only (MPFB/CharMorph + manual sculpting in Blender)?
- Eichi: stylized realistic vs caricature (still open).

## Sources
- https://www.metahuman.com/ai-info (Epic: use in other engines)
- https://digitalproduction.com/2025/06/05/metahumans-graduate-ready-for-unity-godot-and-the-fab-cash-register
- https://www.strayspark.studio/blog/metahuman-2026-web-app-shutdown-migration-guide (conflicting claim; web app shutdown date)
- https://extensions.blender.org/add-ons/mpfb
- https://www.meshy.ai/blog/makehuman-alternatives (tool comparison; the vendor sells one of the tools)
- https://addons.cgdive.com/tools/mb-lab (MB-Lab archived)
- https://humgen3d.com/docs/faq/license-faq
- https://medium.com/keentools/facebuilder-for-blender-and-character-creator-4-integration-guide-22838eef83a7

---
# Decision (user): FREE TOOLS ONLY - no paid software
- **Allowed (free):** Blender, **MPFB**, **CharMorph**, **MetaHuman** (included with Unreal Engine, free under the revenue threshold; license for use in Unity still to be read in the FAQ/EULA), Unreal Engine, Mixamo (free Adobe account, licence to check), open-source lip-sync (uLipSync/SALSA-style, verify), Blender sculpting/texturing.
- **Dropped (paid):** FaceBuilder, Character Creator, Human Generator, Marvelous Designer.
- **Eichi likeness without FaceBuilder:** start from a MetaHuman or MPFB base, match the face with the creator sliders using the reference photos, then hand-sculpt and texture in Blender (stylized-realistic, not a scan). No photogrammetry for him (only two photos). Free research tools (e.g. FLAME/DECA-type) are usually non-commercial or unverified: not planned.
- **Fallback if MetaHuman's Unity licence is not OK:** MPFB/CharMorph for everyone, extra sculpting/texture passes for the hero faces.

---
# Decision (user): private project -> license checks dropped
- No license verification needed for MetaHuman/MPFB/Mixamo etc. while the game stays private and undistributed. **Revisit only if the game is ever shared or released.**
- Tiers: heroes = MetaHuman (~10-15); mid-tier (~30-40) = MetaHuman variants or MPFB (open: user to choose); crowd (~150+) = MPFB/CharMorph, LODs + instancing. Measure MetaHuman cost in VR on the RTX 3060 first.
