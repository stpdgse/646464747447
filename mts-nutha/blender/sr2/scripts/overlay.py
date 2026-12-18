import sys
from PIL import Image
render, photo, out = sys.argv[1:4]
tz = 0.42
R = Image.open(render).convert("RGBA")
P = Image.open(photo).convert("RGBA")
ox = int(round(256.7 - 640 + 0.575 * 638)); oy = int(round(326.6 - 638 * tz))
canvas = Image.new("RGBA", P.size)
canvas.paste(R, (ox, oy), R)
# translucent overlay + red silhouette outline
al = canvas.split()[3]
from PIL import ImageFilter, ImageChops
edge = ImageChops.subtract(al.filter(ImageFilter.MaxFilter(3)), al.filter(ImageFilter.MinFilter(3)))
col = Image.new("RGBA", P.size, (0, 255, 255, 255)); col.putalpha(edge)
mix = Image.blend(P, Image.alpha_composite(P, canvas), 0.55)
mix = Image.alpha_composite(mix, col)
mix.convert("RGB").crop((0, 100, 1280, 700)).resize((1920, 900)).save(out)
