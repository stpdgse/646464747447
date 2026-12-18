"""Re-download the three decal source pictures into refs/logos (git-ignored, copyrighted shop images) - then run process_decals.py."""
import json, os, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(H, "..", "refs", "logos"); os.makedirs(out, exist_ok=True)
for fn, u in json.load(open(os.path.join(H, "logo_sources.json"))).items():
    if u:
        open(os.path.join(out, fn), "wb").write(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read()); print("ok", fn)
