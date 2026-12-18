"""overlay for the S51 photo: render 1890x1260 centred at model (0.7, z 0.5), 904 px/m; photo crop (300,200)-(3450,2300) scaled 0.6."""
import sys
from PIL import Image, ImageFilter, ImageChops
render, photo, out = sys.argv[1:4]
R = Image.open(render).convert("RGBA"); P0 = Image.open(photo).convert("RGBA")
P = P0.crop((300, 200, 3450, 2300)).resize((1890, 1260), Image.LANCZOS)
pxm, hx, hy, hz, xc, zc = 904.0, 432.0, 955.0, 0.2655, 0.7, 0.5
ox = int(round(hx - (R.width / 2 + (0 - xc) * pxm))); oy = int(round(hy - (R.height / 2 - (hz - zc) * pxm)))
canvas = Image.new("RGBA", P.size); canvas.paste(R, (ox, oy), R)
al = canvas.split()[3]
edge = ImageChops.subtract(al.filter(ImageFilter.MaxFilter(3)), al.filter(ImageFilter.MinFilter(3)))
col = Image.new("RGBA", P.size, (255, 0, 80, 255)); col.putalpha(edge)
mix = Image.blend(P, Image.alpha_composite(P, canvas), 0.4)
Image.alpha_composite(mix, col).convert("RGB").save(out)
