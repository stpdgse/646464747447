"""Download MPFB (Blender extension, GPL add-on) and the CC0 MakeHuman asset packs it needs.
Run with plain python3. Everything lands in refs/ (git-ignored) and in MPFB's user data folder."""
import os, sys, json, urllib.request, zipfile, glob
HERE = os.path.dirname(os.path.abspath(__file__)); REFS = os.path.join(HERE, "..", "refs"); os.makedirs(REFS, exist_ok=True)
BLVER = "5.3"
DATA = os.path.expanduser(f"~/.config/blender/{BLVER}/extensions/.user/user_default/mpfb/data")
PACKS = ["makehuman_system_assets/makehuman_system_assets", "shirts01/shirts01", "pants01/pants01", "shoes01/shoes01", "hats01/hats01", "skins02/skins02", "suits01/suits01", "hair01/hair01"]
def get(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 1000: return
    print("downloading", url); urllib.request.urlretrieve(url, dest)
def main():
    api = json.load(urllib.request.urlopen("https://extensions.blender.org/api/v1/extensions/"))
    e = [x for x in api["data"] if x["id"] == "mpfb"][0]; get(e["archive_url"], os.path.join(REFS, "mpfb.zip")); print("MPFB", e["version"])
    os.makedirs(DATA, exist_ok=True)
    for p in PACKS:
        z = os.path.join(REFS, os.path.basename(p) + "_cc0.zip")
        try: get(f"https://files.makehumancommunity.org/asset_packs/{p}_cc0.zip", z)
        except Exception as ex: print("skip", p, ex); continue
        try: zipfile.ZipFile(z).extractall(DATA)
        except Exception as ex: print("bad zip", p, ex); os.remove(z)
    print("assets in", DATA)
if __name__ == "__main__": main()
