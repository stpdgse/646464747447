"""Fest people generator on top of MPFB (free, CC0 asset packs). Each person = rigged body + clothes + hair + eyes, built from a seed.
Units: MPFB scale 0.1 -> metres. Armature = person root, +Y forward? (MPFB faces -Y; we rotate on export/placement)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
import bpy, random, math, mpfb_boot
mpfb_boot.boot()
from bl_ext.user_default.mpfb.services.humanservice import HumanService

def _c(n): return f"{n}/{n}.mhclo"
SKIN = {  # (gender, age band) -> candidates; mostly central European
    ("m", "young"): ["young_caucasian_male", "young_caucasian_male2", "toigo_light_skin_male_bronze", "toigo_light_skin_male_freckles", "toigo_light_skin_male_ginger"],
    ("m", "mid"): ["middleage_caucasian_male", "mindfront_aksel_skin", "toigo_light_skin_male_bronze"],
    ("m", "old"): ["old_caucasian_male", "onlytheghosts_old_eurasian_male"],
    ("f", "young"): ["young_caucasian_female", "young_caucasian_female2"],
    ("f", "mid"): ["middleage_caucasian_female"], ("f", "old"): ["old_caucasian_female"],
}
SKIN_OTHER = {("m", "young"): ["young_asian_male", "young_african_male"], ("m", "mid"): ["middleage_asian_male", "middleage_african_male"], ("m", "old"): ["old_asian_male"],
              ("f", "young"): ["young_asian_female", "young_african_female"], ("f", "mid"): ["middleage_asian_female"], ("f", "old"): ["old_asian_female"]}
OUTFITS_M = [["male_casualsuit01"], ["male_casualsuit02"], ["male_casualsuit03"], ["male_casualsuit04"], ["male_casualsuit05"], ["male_casualsuit06"], ["male_worksuit01"],
             ["elvs_crude_t-shirt_male", "cortu_cargo_pants"], ["namuhekam_male_polo_shirt", "cortu_cargo_pants"], ["elvs_crude_t-shirt_male", "cortu_jeans_shorts"], ["toigo_fisherman_sweater", "cortu_cargo_pants"]]
OUTFITS_F = [["female_casualsuit01"], ["female_casualsuit02"], ["female_sportsuit01"], ["joepal_crude_t-shirt_female", "cortu_cargo_pants"], ["toigo_basic_tucked_t-shirt", "cortu_cargo_pants"], ["toigo_fisherman_sweater", "toigo_wool_pants"], ["joepal_crude_t-shirt_female", "cortu_jeans_shorts"]]
SHOES_M = ["shoes01", "shoes02", "shoes03", "shoes04", "shoes05", "shoes06", "culturalibre_hero_boots_1", "culturalibre_hero_boots_3", "culturalibre_male_boots", "toigo_ankle_boots_male"]
SHOES_F = ["shoes01", "shoes02", "toigo_ankle_boots_female", "culturalibre_heroine_boots_1", "toigo_flats"]
HATS = ["jujube_newsboy_cap", "fedora01", "grinsegold_uncle_joshis_hat"]
HAIR_M = ["short01", "short02", "short03", "short04"]; HAIR_F = ["short01", "short03", "bob01", "bob02", "long01", "ponytail01", "braid01"]

def _band(age): return "young" if age < 0.6 else ("mid" if age < 0.78 else "old")

def random_spec(seed, role="crowd", gender=None, age=None):
    r = random.Random(seed); g = gender if gender else ("m" if r.random() < 0.62 else "f")
    if age is None:
        x = r.random(); age = r.uniform(0.47, 0.58) if x < 0.45 else (r.uniform(0.60, 0.76) if x < 0.85 else r.uniform(0.80, 0.92))
    band = _band(age); other = r.random() < 0.07
    skin = r.choice((SKIN_OTHER if other else SKIN)[(g, band)])
    race = {"african": 0.1, "asian": 0.1, "caucasian": 0.8}
    if other: race = {"african": 0.4 if "african" in skin else 0.1, "asian": 0.4 if "asian" in skin else 0.1, "caucasian": 0.2}
    outfit = list(r.choice(OUTFITS_M if g == "m" else OUTFITS_F)); shoe = r.choice(SHOES_M if g == "m" else SHOES_F)
    hat = r.choice(HATS) if (r.random() < 0.28 and g == "m") or r.random() < 0.10 else None
    hair = None if hat == "fedora01" and False else r.choice(HAIR_M if g == "m" else HAIR_F)
    if g == "m" and band == "old" and r.random() < 0.4: hair = None
    return dict(seed=seed, role=role, gender=g, age=age, skin=skin, race=race, outfit=outfit, shoes=shoe, hat=hat, hair=hair,
                height=r.uniform(0.40, 0.72) if g == "m" else r.uniform(0.30, 0.62), weight=r.uniform(0.38, 0.78), muscle=r.uniform(0.3, 0.7), proportions=r.uniform(0.4, 0.6),
                eyebrow=r.choice(range(1, 13)), eyes=r.choice(["low-poly"]))

def build_person(spec, name=None, rig="game_engine", high_detail=False):
    name = name or f"person_{spec['seed']}"
    ph = {"age": spec["age"], "cupsize": 0.5, "firmness": 0.5, "gender": 1.0 if spec["gender"] == "m" else 0.0, "height": spec["height"], "muscle": spec["muscle"], "proportions": spec["proportions"], "race": spec["race"], "weight": spec["weight"]}
    clothes = [_c(c) for c in spec["outfit"]] + ([_c(spec["shoes"])] if spec.get("shoes") else []) + ([_c(spec["hat"])] if spec.get("hat") else [])
    d = {"clothes": clothes, "color_adjustments": {}, "expressions": [], "eyebrows": _c("eyebrow%03d" % spec["eyebrow"]), "eyelashes": _c("eyelashes01"), "eyes": _c("high-poly" if high_detail else "low-poly"),
         "eyes_material_settings": {}, "eyes_material_type": "MAKESKIN", "hair": _c(spec["hair"]) if spec.get("hair") else "", "makeup": [], "phenotype": ph, "proxy": "", "rig": rig,
         "skin_material_settings": {}, "skin_material_type": "MAKESKIN", "skin_mhmat": f"{spec['skin']}/{spec['skin']}.mhmat", "targets": [], "teeth": _c("teeth_base"), "tongue": _c("tongue01"), "name": name}
    s = HumanService.get_default_deserialization_settings(); s["scale"] = 0.1; s["subdiv_levels"] = 0 if not high_detail else 1
    body = HumanService.deserialize_from_dict(d, s)
    arm = bpy.data.objects[name]
    return arm, body

def parts(arm): return [o for o in bpy.data.objects if o.parent == arm and o.type == 'MESH']
