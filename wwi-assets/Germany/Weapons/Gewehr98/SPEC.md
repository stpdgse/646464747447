# Gewehr 98 (Germany, 1898–1918)

| Item | Value | Source |
|---|---|---|
| Overall length | 1,250 mm | https://en.wikipedia.org/wiki/Gewehr_98 |
| Barrel length | 740 mm | same |
| Mass (unloaded) | 4.09 kg | same |
| Cartridge | 7.92×57 mm Mauser (S-Patrone from 1903), 5-round stripper clip, internal box magazine | same |
| Action | Mauser M98 turn-bolt, controlled-feed claw extractor, three locking lugs | same |
| Sights | tangent rear sight, hooded front blade | same |

Model notes: walnut one-piece stock with upper band, lower band and nose cap, bayonet lug under the nose cap,
cleaning rod below the barrel, side sling slot and bottom sling swivel, bent bolt handle with ball knob, wing safety.
Modelled in metres, local origin at the trigger-grip, +Y = muzzle, +Z = up; butt at y = -0.375, muzzle at y = +0.875
(total 1.250 m). The detail layout is built from the published dimensions above; sub-component placement is approximate
(no measured drawings were available in the authoring environment), so treat it as dimensionally exact overall,
approximate in fine detail.

## Files
* `gewehr98.py` shared geometry (also used by the rifleman rig)
* `build_gewehr98.py` standalone build: FBX `export/Gewehr98.fbx`, textures, previews
* Rig: `Rifle` root bone with child `Rifle_Bolt`; clips `Bolt_Cycle` (lift, pull, push, lower), `Fire_Recoil` (30 fps)
* Sockets: `ATT_Muzzle`, `ATT_Grip_R`, `ATT_Grip_L`, `ATT_Butt`, `ATT_Sling_Front`, `ATT_Eject`
* Collision: `COL_Rifle` box
