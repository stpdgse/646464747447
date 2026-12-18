"""Silhouette-over-photo comparison. usage: overlay.py render.png photo.jpg out.jpg pxm_disp hubx_disp huby_disp(full upscaled) hubz xc zc [scale=3]
render: orthographic side render of 1620x1215 covering 1620/pxm m, centred on (xc,zc)."""
import sys
from PIL import Image, ImageFilter, ImageChops
render, photo, out = sys.argv[1:4]
pxm, hx, hy, hz, xc, zc = map(float, sys.argv[4:10]); s = float(sys.argv[10]) if len(sys.argv) > 10 else 3.0
R = Image.open(render).convert("RGBA"); P0 = Image.open(photo).convert("RGBA")
P = P0.resize((int(P0.width * s), int(P0.height * s)), Image.LANCZOS)
ox = int(round(hx - (R.width / 2 + (0 - xc) * pxm))); oy = int(round(hy - (R.height / 2 - (hz - zc) * pxm)))
canvas = Image.new("RGBA", P.size); canvas.paste(R, (ox, oy), R)
al = canvas.split()[3]
edge = ImageChops.subtract(al.filter(ImageFilter.MaxFilter(3)), al.filter(ImageFilter.MinFilter(3)))
col = Image.new("RGBA", P.size, (255, 0, 80, 255)); col.putalpha(edge)
mix = Image.blend(P, Image.alpha_composite(P, canvas), 0.45)
Image.alpha_composite(mix, col).convert("RGB").save(out)
