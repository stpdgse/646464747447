"""Turn the downloaded shop decal pictures (refs/logos, git-ignored) into transparent PNG textures (textures/, git-ignored).
Exterior white background (connected to the image border) becomes transparent; the yellow tank lettering is recoloured to white/silver."""
import os, sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); REFS = os.path.join(HERE, "..", "refs", "logos"); OUT = os.path.join(HERE, "..", "textures")
os.makedirs(OUT, exist_ok=True)

def cutout(path, out, recolour=None, thr=232, pad=6, max_w=1600):
    im = Image.open(path).convert("RGB"); a = np.asarray(im).astype(np.int16)
    white = (a[..., 0] > thr) & (a[..., 1] > thr) & (a[..., 2] > thr)
    lab, n = ndi.label(white)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    alpha = np.where(bg, 0, 255).astype(np.uint8)
    # soften the edge by one pixel (anti-aliasing halo)
    alpha = np.where(ndi.binary_erosion(alpha > 0, iterations=1), 255, alpha // 2).astype(np.uint8)
    rgb = a.copy().astype(np.uint8)
    if recolour:
        yel = (a[..., 0] > 170) & (a[..., 1] > 170) & (a[..., 2] < 140)
        rgb[yel] = recolour
    ys, xs = np.where(alpha > 0)
    box = (max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + pad, a.shape[1]), min(ys.max() + pad, a.shape[0]))
    out_im = Image.fromarray(np.dstack([rgb, alpha]), "RGBA").crop(box)
    if out_im.width > max_w: out_im = out_im.resize((max_w, int(out_im.height * max_w / out_im.width)), Image.LANCZOS)
    out_im.save(os.path.join(OUT, out)); print(out, out_im.size)

if __name__ == "__main__":
    cutout(os.path.join(REFS, "logo_19.png"), "tank_simson.png", recolour=(244, 244, 240))
    cutout(os.path.join(REFS, "logo_39.jpg"), "side_s51_12v.png")
    cutout(os.path.join(REFS, "logo_43.jpg"), "tank_simson_alt.png")
    # recolour the cyan "51"/"12 VOLT" of the shop decal to the darker blue of the factory decal
    im = Image.open(os.path.join(OUT, "side_s51_12v.png")).convert("RGBA"); a = np.asarray(im).copy()
    cy = (a[..., 2] > 170) & (a[..., 0] < 90) & (a[..., 1] > 110)
    a[cy, 0], a[cy, 1], a[cy, 2] = 38, 108, 208
    Image.fromarray(a, "RGBA").save(os.path.join(OUT, "side_s51_12v.png"))
    # generated vector-style textures
    from PIL import ImageDraw, ImageFont
    def font(sz):
        for f in ("DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"):
            try: return ImageFont.truetype(f, sz)
            except Exception: pass
        return ImageFont.load_default()
    im = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(256, 8), (504, 256), (256, 504), (8, 256)], fill=(12, 12, 14, 255))
    d.polygon([(256, 44), (468, 256), (256, 468), (44, 256)], outline=(235, 235, 235, 255), width=14)
    f = font(150); tw = d.textlength("IFA", font=f); d.text((256 - tw / 2, 256 - 88), "IFA", font=f, fill=(240, 240, 240, 255))
    im.save(os.path.join(OUT, "ifa_diamond.png"))
    im = Image.new("RGBA", (1024, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = font(190)
    d.text((12, 20), "simson", font=f, fill=(150, 150, 154, 255)); im.save(os.path.join(OUT, "simson_cover.png"))
    print("generated ifa_diamond.png, simson_cover.png")
