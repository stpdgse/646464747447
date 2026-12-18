# Moped / vehicle roster for MTS Nutha Simulator

**Decision (user): MZ RT 125 and Simson S51 are the two must-have bikes after the SR2; everything else comes in later updates. Build order: RT 125 first, then S51.**

Evidence: class list on the real entry form (SR2 / Moped bis 80 ccm ohne Membran / Oldtimer bis 150 ccm / Oldtimer bis 500 ccm / Gespanne / Vorkrieg / Autos in autumn / Kinder), Nutha videos (SR2, S51, Schwalbe, "Kampfschwalbe", MZ ES/TS 125/150), other moped race fields (Allgaeu 3LMM entry list: Hercules MK/K50, Kreidler Florett RS, SR4-4 Habicht, SR2, Yamaha DT50, Honda CB50).

Production rule: **one shared Simson kit** (wheels/tyres/hubs/levers/cables/chain/pedals/plates builder in `blender/common/`), then per model only the frame, bodywork, engine casting and details. Every moped uses the S51 sound pack (pitch/crossfade) - so engine models differ visually, not acoustically.

| Prio | Vehicle | Why we need it | Variants to model |
|---|---|---|---|
| 0 | **SR2** (done, hero) | player class "SR2 Maenner/Frauen" | Rennate copy (done), stock restored (red/beige/maroon/blue + rack + chain case), SR1 (older tank/fork) |
| 1 | **Simson S51** (B1/N/E) | the staple of "Moped bis 80 ccm", fun classes, S51 sound pack | stock, Enduro (high fender), race build (no lights, plates, open chain), S50 (older round lamp) |
| 2 | **Simson KR51 Schwalbe** | seen on the Nutha track; "Kampfschwalbe" joke class | stock, stripped race Schwalbe, Kampfschwalbe (armour/tools) |
| 3 | **Simson SR4-x** (Spatz SR4-1, Star SR4-2, Sperber SR4-3, Habicht SR4-4) | SR-family field filler; class rules allow SR frames | one frame family, 4 body kits |
| 4 | **West mopeds** (Hercules K50/MK, Kreidler Florett RS, Zuendapp, NSU Quickly, Puch) | other moped fields, Allgaeu-style events | 3 generic frames first (Hercules, Kreidler, Quickly) |
| 5 | **MZ ES/TS 125/150, RT 125** | "Oldtimer bis 150 ccm" AI field, seen at Nutha | ES, TS, RT |
| 6 | Big oldtimers (Jawa, AWO, BK350, ETZ 250, Yamaha), sidecars, pre-war | AI-only background heats | low detail, mid LOD only |
| 7 | Kids' bikes | Kinderklasse (youngest rider 5) | small S50-based kids' racers (to verify what they really ride) |
| 8 | Cars/hot rods/trucks | autumn event cars, paddock dressing | Buick, hot rod 1929, Dodge pickup, Trabant, small Fiat/Zastava |

Detail tiers: hero (player's) 150-250k tris; rival/featured bikes (Eichi's, key NPCs) ~100k; crowd AI bikes 20-40k with 2 LODs.
Other events (same assets): Nutha spring **grass track**, autumn **sand track** (core), sprint/"Simsoncross"-style meets, Allgaeu-style multi-brand moped field (later).
Open: kids' class machines; exact West-moped models seen at Nutha; whether S4x classes get their own heats.
