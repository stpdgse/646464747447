#!/usr/bin/env python3
"""Re-download all media for the MTS Nutha project into ./media (run from the mts-nutha folder).

  python tools/fetch_assets.py                 # images, documents, satellite tiles
  TAVILY_API_KEY=... python tools/fetch_assets.py --sources   # also source page texts + video transcripts

The media folder is git-ignored (copyrighted photos, press, club PDFs, Esri imagery: private planning use only).
"""
import json, math, os, re, subprocess, sys, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

def get(url, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r, open(dst, "wb") as f:
        f.write(r.read())

def images():
    for e in json.load(open("tools/images-manifest.json")):
        dst = "media/" + e["file"]
        if os.path.exists(dst): continue
        try: get(e["url"], dst); print("ok ", dst)
        except Exception as ex: print("ERR", dst, ex)

def documents():
    for e in json.load(open("tools/documents-manifest.json")):
        dst = "media/" + e["file"]
        if os.path.exists(dst): continue
        try: get(e["url"], dst); print("ok ", dst)
        except Exception as ex: print("ERR", dst, ex)

def satellite(lat=51.9609, lon=12.0194, z=18, n=4):
    """Stitch a n x n Esri World Imagery mosaic around the oval (needs pillow)."""
    from PIL import Image
    t = 2 ** z
    x = int((lon + 180) / 360 * t)
    y = int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * t)
    x0, y0 = x - n // 2, y - n // 2
    im = Image.new("RGB", (256 * n, 256 * n))
    for i in range(n):
        for j in range(n):
            u = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y0 + j}/{x0 + i}"
            tmp = f"media/images/satellite/_t_{i}_{j}.jpg"
            get(u, tmp); im.paste(Image.open(tmp), (i * 256, j * 256)); os.remove(tmp)
    out = f"media/images/satellite/muehlenring-z{z}-esri.png"
    im.save(out); print("ok ", out)

def sources():
    key = os.environ.get("TAVILY_API_KEY")
    if not key: print("set TAVILY_API_KEY to fetch sources"); return
    for folder, lst in json.load(open("tools/sources-urls.json")).items():
        d = "media/" + ("transcripts" if folder == "transcripts" else "sources")
        os.makedirs(d, exist_ok=True)
        for i in range(0, len(lst), 5):
            body = json.dumps({"urls": lst[i:i + 5], "extract_depth": "advanced"}).encode()
            req = urllib.request.Request("https://api.tavily.com/extract", body,
                {"Authorization": "Bearer " + key, "Content-Type": "application/json"})
            j = json.load(urllib.request.urlopen(req, timeout=180))
            for r in j.get("results", []):
                t = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", r["raw_content"]); t = re.sub(r"\n\s*\n+", "\n\n", t)
                s = re.sub(r"[^A-Za-z0-9]+", "-", re.sub(r"^https?://(www\.)?", "", r["url"])).strip("-")[:90]
                fn = f"{d}/{folder}-{s}.md"
                open(fn, "w").write(f"<!-- source: {r['url']} -->\n\n" + t); print("ok ", fn)

if __name__ == "__main__":
    images(); documents()
    try: satellite()
    except Exception as ex: print("satellite skipped:", ex)
    if "--sources" in sys.argv: sources()
