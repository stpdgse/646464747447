"""Fest utilities: toilets, crowd barriers, road/info signs, entrance gate, tractor, ambulance, bike trailer, generator, light mast, bins, parasols. Metres, +Z up, front -Y, vehicles +X."""
import _path, bpy, bmesh, math, random
from mathutils import Vector
from lib import *
import tk_mats, tk_props, tk_build, tk_camp

def _root(name, col):
    r = bpy.data.objects.new(name, None); collection(col).objects.link(r); return r
def _k(root, o): o.parent = root; return o

def portaloo(name="toilet", loc=(0, 0, 0), color=(0.2, 0.5, 0.8), rot=0.0, col="Misc"):
    r = _root(name, col); out = [r]
    pl = tk_mats.painted(name + "_pl", color, 0.45); wh = tk_mats.painted("ToiletWhite", (0.88, 0.88, 0.86), 0.5); dk = mat("ToiletDark", (0.04, 0.04, 0.05), rough=0.5)
    W, D, H = 1.1, 1.1, 2.3
    out.append(_k(r, box(name + "_base", (W, D, 0.12), (0, 0, 0.06), bevel=0.02, seg=1, mat_=wh, col=col)))
    out.append(_k(r, box(name + "_body", (W - 0.04, D - 0.04, H - 0.2), (0, 0, 0.12 + (H - 0.2) / 2), bevel=0.03, seg=2, mat_=pl, col=col)))
    out.append(_k(r, box(name + "_roof", (W, D, 0.14), (0, 0.0, H - 0.08), rot=(0.0, 0.05, 0), bevel=0.04, seg=2, mat_=wh, col=col)))
    out.append(_k(r, box(name + "_door", (0.78, 0.03, 1.85), (0.0, -D / 2 + 0.015, 1.1), bevel=0.01, seg=1, mat_=tk_mats.painted(name + "_door", color, 0.45), col=col)))
    for i in range(5): out.append(_k(r, box(f"{name}_slat{i}", (0.6, 0.015, 0.012), (0, -D / 2 - 0.0, 1.55 + i * 0.045), mat_=dk, col=col, smooth=False)))   # ventilation slots
    out.append(_k(r, box(name + "_lockpl", (0.09, 0.02, 0.2), (0.28, -D / 2 - 0.005, 1.05), mat_=wh, col=col)))
    out.append(_k(r, box(name + "_lockind", (0.05, 0.01, 0.05), (0.28, -D / 2 - 0.018, 1.1), mat_=mat("LockGreen", (0.1, 0.8, 0.2), emit=(0.1, 0.8, 0.2)), col=col)))
    out.append(_k(r, box(name + "_handle", (0.02, 0.04, 0.16), (-0.3, -D / 2 - 0.015, 1.05), mat_=mat("Alu", (0.8, 0.8, 0.82), metal=0.9, rough=0.3), col=col)))
    out.append(_k(r, cyl(name + "_vent", 0.06, 0.18, (0.35, 0.3, H + 0.07), seg=10, mat_=wh, col=col)))
    r.location = loc; r.rotation_euler = (0, 0, rot); return out

def toilet_row(name="toilets", loc=(0, 0, 0), n=5, col="Misc", rng=None):
    rng = rng or random.Random(5); r = _root(name, col); out = [r]
    for i in range(n):
        for o in portaloo(f"{name}_t{i}", (i * 1.15, 0, 0), [(0.2, 0.5, 0.8), (0.2, 0.5, 0.8), (0.25, 0.6, 0.3), (0.85, 0.5, 0.1), (0.2, 0.5, 0.8)][i % 5], col=col):
            if o.parent is None: o.parent = r
            out.append(o)
    # hand wash station and sign
    out.append(_k(r, box(name + "_wash", (0.9, 0.5, 0.9), (n * 1.15 + 0.2, 0, 0.45), bevel=0.02, seg=2, mat_=tk_mats.painted("WashGrey", (0.7, 0.72, 0.72), 0.4), col=col)))
    r.location = loc; return out

def crowd_barrier(name="barrier", loc=(0, 0, 0), n=3, col="Misc"):
    """Absperrgitter: n x 2.0 m steel panels with interlocking feet"""
    r = _root(name, col); out = [r]; steel = tk_mats.steel("BarrierSteel", 0.1); W, H = 2.0, 1.1
    for i in range(n):
        x = i * (W - 0.02)
        for sx in (-W / 2, W / 2):   # posts
            out.append(_k(r, cyl(f"{name}_p{i}{sx}", 0.018, H, (x + sx, 0, H / 2 + 0.0), seg=8, mat_=steel, col=col)))
        for z in (0.08, H - 0.05): out.append(_k(r, tube(f"{name}_r{i}{z}", [(x - W / 2, 0, z), (x + W / 2, 0, z)], 0.014, seg=6, n=1, mat_=steel, col=col, spline=False)))
        for k in range(1, 12): out.append(_k(r, cyl(f"{name}_v{i}{k}", 0.01, H - 0.12, (x - W / 2 + k * W / 12, 0, H / 2 + 0.0), seg=5, mat_=steel, col=col)))
        for sx in (-W / 2 + 0.1, W / 2 - 0.1): out.append(_k(r, box(f"{name}_f{i}{sx}", (0.05, 0.5, 0.025), (x + sx, 0, 0.0125), mat_=steel, col=col)))
    r.location = loc; return out

def road_sign(name, text, loc=(0, 0, 0), size=(1.2, 0.5), color=(0.1, 0.3, 0.6), fg=(0.95, 0.95, 0.95), h=2.2, rot=0.0, col="Misc", tsize=0.26):
    r = _root(name, col); out = [r]; steel = tk_mats.steel("SignPole", 0.1)
    out.append(_k(r, cyl(name + "_pole", 0.035, h, (0, 0, h / 2), seg=10, mat_=steel, col=col)))
    out.append(_k(r, box(name + "_board", (size[0], 0.02, size[1]), (0, -0.04, h - size[1] / 2 - 0.1), bevel=0.012, seg=1, mat_=mat("SignBoard_%s" % name, color, rough=0.45), col=col)))
    out.append(_k(r, box(name + "_edge", (size[0] - 0.06, 0.004, size[1] - 0.06), (0, -0.052, h - size[1] / 2 - 0.1), mat_=mat("SignFg_%s" % name, color, rough=0.45), col=col, smooth=False)))
    tsize = min(tsize, size[0] / (len(text) * 0.66))
    out.append(tk_build._text(name + "_txt", text, (0, -0.058, h - size[1] / 2 - 0.1), tsize, fg, r, col, extrude=0.002))
    r.location = loc; r.rotation_euler = (0, 0, rot); return out

def speed_sign(name, loc=(0, 0, 0), kmh="10", rot=0.0, col="Misc"):
    r = _root(name, col); out = [r]
    out.append(_k(r, cyl(name + "_pole", 0.035, 2.2, (0, 0, 1.1), seg=10, mat_=tk_mats.steel("SignPole", 0.1), col=col)))
    d = cyl(name + "_disc", 0.3, 0.02, (0, -0.04, 1.95), seg=32, mat_=mat("SignRed", (0.75, 0.05, 0.05), rough=0.4), col=col); d.rotation_euler = (math.pi / 2, 0, 0); out.append(_k(r, d))
    d2 = cyl(name + "_inner", 0.22, 0.02, (0, -0.052, 1.95), seg=32, mat_=mat("SignWhiteC", (0.95, 0.95, 0.95), rough=0.4), col=col); d2.rotation_euler = (math.pi / 2, 0, 0); out.append(_k(r, d2))
    out.append(tk_build._text(name + "_txt", kmh, (0, -0.066, 1.95), 0.26, (0.02, 0.02, 0.02), r, col, extrude=0.002))
    r.location = loc; r.rotation_euler = (0, 0, rot); return out

def entrance_gate(name="entrance", loc=(0, 0, 0), col="Misc", rng=None):
    """ticket booth + red/white barrier pole + banner 'EINTRITT'"""
    rng = rng or random.Random(3); r = _root(name, col); out = [r]; wd = tk_mats.wood("EntWood", (0.4, 0.28, 0.15))
    for k in range(2):
        for o in (box(f"{name}_b{k}", (1.4, 1.3, 2.2), (k * 4.4, 0, 1.1), bevel=0.015, seg=1, mat_=tk_mats.painted("BoothWhite", (0.88, 0.88, 0.85), 0.5), col=col),
                  box(f"{name}_win{k}", (0.9, 0.02, 0.6), (k * 4.4, -0.66, 1.5), mat_=mat("BoothGlass", (0.04, 0.06, 0.08), rough=0.08), col=col),
                  box(f"{name}_sill{k}", (1.0, 0.25, 0.04), (k * 4.4, -0.75, 1.17), mat_=wd, col=col),
                  box(f"{name}_roof{k}", (1.6, 1.5, 0.08), (k * 4.4, 0, 2.24), mat_=tk_mats.roof_tile("BoothRoof", (0.12, 0.12, 0.12)), col=col, bevel=0.01, seg=1)):
            out.append(_k(r, o))
    # barrier pole across the road (red/white), posts
    for sx in (0.9, 3.5): out.append(_k(r, box(f"{name}_bp{sx}", (0.12, 0.12, 1.0), (sx, -0.2, 0.5), mat_=tk_mats.steel("BarrierPost", 0.1), col=col)))
    for i in range(8):
        out.append(_k(r, box(f"{name}_pole{i}", (0.325, 0.07, 0.09), (0.9 + 0.1625 + i * 0.325, -0.2, 1.0), mat_=mat("PoleRed" if i % 2 == 0 else "PoleWhite", (0.8, 0.05, 0.05) if i % 2 == 0 else (0.92, 0.92, 0.9), rough=0.4), col=col)))
    out.append(_k(r, box(name + "_banner", (4.8, 0.03, 0.6), (2.2, -0.2, 3.0), mat_=mat("BannerRed", (0.7, 0.1, 0.08), rough=0.7), col=col)))
    for sx in (-0.1, 4.5): out.append(_k(r, cyl(f"{name}_bpost{sx}", 0.05, 3.4, (sx, -0.2, 1.7), seg=10, mat_=wd, col=col)))
    out.append(tk_build._text(name + "_txt", "EINTRITT", (2.2, -0.225, 3.0), 0.4, (0.95, 0.95, 0.9), r, col, extrude=0.01))
    r.location = loc; return out

def tractor(name="tractor", loc=(0, 0, 0), color=(0.15, 0.45, 0.2), col="Misc"):
    r = _root(name, col); out = [r]; pb = tk_mats.painted(name + "_paint", color, 0.4); blk = mat("TractorBlack", (0.03, 0.03, 0.03), rough=0.6); st = tk_mats.steel("TractorSteel", 0.2)
    rub = tk_mats.rubber("TractorTyre", 0.5); rim = tk_mats.painted("TractorRim", (0.85, 0.7, 0.1), 0.5)
    out.append(_k(r, box(name + "_hood", (1.4, 0.85, 0.75), (1.0, 0, 1.15), bevel=0.08, seg=3, mat_=pb, col=col)))
    out.append(_k(r, box(name + "_grille", (0.03, 0.6, 0.45), (1.72, 0, 1.1), mat_=blk, col=col)))
    out.append(_k(r, box(name + "_chassis", (2.4, 0.7, 0.35), (0.6, 0, 0.75), bevel=0.04, seg=2, mat_=blk, col=col)))
    out.append(_k(r, box(name + "_trans", (1.2, 0.75, 0.55), (-0.6, 0, 1.0), bevel=0.06, seg=2, mat_=pb, col=col)))
    # cab frame (4 posts + roof) + glass
    for sx in (-1.0, -0.0):
        for sy in (-0.45, 0.45): out.append(_k(r, box(f"{name}_cp{sx}{sy}", (0.07, 0.07, 1.4), (sx - 0.2, sy, 1.75), mat_=pb, col=col)))
    out.append(_k(r, box(name + "_croof", (1.4, 1.1, 0.07), (-0.7, 0, 2.48), bevel=0.02, seg=1, mat_=pb, col=col)))
    out.append(_k(r, box(name + "_glass", (0.02, 0.88, 1.05), (-0.2, 0, 1.75), mat_=mat("CarGlass", (0.04, 0.06, 0.08), rough=0.08, metal=0.3), col=col)))
    out.append(_k(r, box(name + "_seat", (0.4, 0.4, 0.45), (-0.55, 0, 1.45), bevel=0.04, seg=2, mat_=blk, col=col)))
    out.append(_k(r, box(name + "_column", (0.05, 0.05, 0.4), (-0.05, 0, 1.45), mat_=blk, col=col)))
    out.append(_k(r, cyl(name + "_steer", 0.17, 0.03, (-0.05, 0, 1.62), rot=(0.9, 0, 0), seg=20, mat_=blk, col=col)))
    out.append(_k(r, cyl(name + "_exh", 0.04, 0.8, (1.6, 0.25, 1.9), seg=10, mat_=mat("Exhaust", (0.25, 0.15, 0.1), rough=0.6, metal=0.4), col=col)))
    for sy in (-0.43, 0.43):
        out.append(_k(r, box(f"{name}_hl{sy}", (0.04, 0.15, 0.1), (1.71, sy * 0.85, 1.3), mat_=mat("Headlamp", (0.95, 0.95, 0.85), rough=0.05, emit=(0.7, 0.7, 0.6)), col=col)))
    # wheels: big rear, small front
    for s in (-1, 1):
        for (x, R, w) in ((-0.8, 0.75, 0.42), (1.55, 0.45, 0.22)):
            t = lathe(f"{name}_t{s}{x}", [(R * 0.62, -w / 2), (R * 0.9, -w * 0.5), (R * 0.99, -w * 0.3), (R, 0), (R * 0.99, w * 0.3), (R * 0.9, w * 0.5), (R * 0.62, w / 2)], seg=40, mat_=rub, col=col, close_axis=False)
            t.rotation_euler = (math.pi / 2, 0, 0); t.location = (x, s * (0.62 if R > 0.6 else 0.52), R); out.append(_k(r, t))
            h = cyl(f"{name}_h{s}{x}", R * 0.64, w * 1.04, (x, s * (0.62 if R > 0.6 else 0.52), R), rot=(math.pi / 2, 0, 0), seg=24, mat_=rim, col=col); out.append(_k(r, h))
    out.append(_k(r, box(name + "_hitch", (1.2, 0.2, 0.12), (-1.1, 0, 0.75), mat_=st, col=col)))
    r.location = loc; return out

def ambulance(name="ambulance", loc=(0, 0, 0), col="Misc"):
    out = tk_camp.van(name, loc, (0.92, 0.92, 0.9), col)
    r = out[0]
    L, W = 4.7, 1.85
    for s in (-1, 1):
        out.append(_k(r, box(f"{name}_str{s}", (4.2, 0.012, 0.25), (-0.1, s * (W / 2 + 0.006), 0.32 + 0.85), mat_=mat("AmbStripe", (0.95, 0.5, 0.05), rough=0.4), col=col, smooth=False)))
        out.append(_k(r, box(f"{name}_crs{s}", (0.4, 0.014, 0.1), (-0.8, s * (W / 2 + 0.008), 0.32 + 1.3), mat_=mat("AmbCross", (0.1, 0.4, 0.8), rough=0.4), col=col)))
        out.append(_k(r, box(f"{name}_crs2{s}", (0.1, 0.014, 0.4), (-0.8, s * (W / 2 + 0.008), 0.32 + 1.3), mat_=mat("AmbCross", (0.1, 0.4, 0.8), rough=0.4), col=col)))
    out.append(_k(r, box(name + "_lightbar", (0.35, 1.3, 0.12), (1.05, 0, 0.32 + 1.86), bevel=0.04, seg=2, mat_=mat("LightBlue", (0.1, 0.3, 0.9), rough=0.1, emit=(0.1, 0.3, 0.9)), col=col)))
    for sy_ in (-0.5, 0.5): out.append(_k(r, box(f"{name}_lbleg{sy_}", (0.06, 0.06, 0.3), (1.05, sy_, 0.32 + 1.78), mat_=mat("LightBlue", (0.1, 0.3, 0.9)), col=col)))
    out.append(tk_build._text(name + "_txt", "KRANKENWAGEN", (-1.2, -W / 2 + 0.005, 0.32 + 0.85), 0.14, (0.8, 0.1, 0.1), r, col, rot=(math.pi / 2, 0, 0), extrude=0.002))
    return out

def bike_trailer(name="biketrailer", loc=(0, 0, 0), col="Misc"):
    r = _root(name, col); out = [r]; steel = tk_mats.steel("TrailerSteel", 0.2); wd = tk_mats.wood("TrailerDeck", (0.4, 0.3, 0.18))
    out.append(_k(r, box(name + "_deck", (2.6, 1.3, 0.06), (0, 0, 0.55), mat_=wd, bevel=0.004, seg=1, col=col)))
    for s in (-1, 1): out.append(_k(r, box(f"{name}_rail{s}", (2.6, 0.05, 0.07), (0, s * 0.68, 0.55), mat_=steel, col=col)))
    for s in (-1, 1): out.append(_k(r, tube(f"{name}_draw{s}", [(1.3, s * 0.5, 0.52), (2.3, s * 0.03, 0.52)], 0.025, seg=8, n=1, mat_=steel, col=col, spline=False)))
    out.append(_k(r, cyl(name + "_hitch", 0.05, 0.1, (2.35, 0, 0.52), seg=12, mat_=steel, col=col)))
    out.append(_k(r, box(name + "_ramp", (1.0, 0.9, 0.04), (-1.75, 0, 0.32), rot=(0, -0.45, 0), mat_=steel, col=col)))
    for s in (-1, 1):
        for o in tk_camp._wheel(f"{name}_w{s}", 0.28, 0.16, (0.0, s * 0.72, 0.28), r, col): out.append(o)
        out.append(_k(r, box(f"{name}_fend{s}", (0.7, 0.22, 0.03), (0.0, s * 0.72, 0.6), bevel=0.01, seg=1, mat_=steel, col=col)))
    for k in range(2): out.append(_k(r, box(f"{name}_chock{k}", (0.8, 0.04, 0.1), (-0.3 + k * 1.1, 0, 0.62), rot=(0, 0, 0), mat_=steel, col=col)))
    r.location = loc; return out

def generator(name="generator", loc=(0, 0, 0), col="Misc"):
    r = _root(name, col); out = [r]; pb = tk_mats.painted(name + "_p", (0.8, 0.12, 0.08), 0.4); steel = tk_mats.steel("GenSteel", 0.1)
    out.append(_k(r, box(name + "_frame", (1.2, 0.6, 0.06), (0, 0, 0.35), mat_=steel, col=col)))
    out.append(_k(r, box(name + "_body", (1.1, 0.55, 0.65), (0, 0, 0.7), bevel=0.05, seg=2, mat_=pb, col=col)))
    out.append(_k(r, box(name + "_panel", (0.4, 0.02, 0.35), (0.25, -0.285, 0.78), mat_=mat("GenPanel", (0.06, 0.06, 0.07), rough=0.5), col=col)))
    for i, c in enumerate(((0.9, 0.7, 0.05), (0.1, 0.5, 0.1), (0.8, 0.1, 0.1))): out.append(_k(r, cyl(f"{name}_sock{i}", 0.03, 0.03, (0.14 + i * 0.12, -0.3, 0.74), rot=(math.pi / 2, 0, 0), seg=10, mat_=mat("Sock%d" % i, c), col=col)))
    out.append(_k(r, cyl(name + "_exh", 0.03, 0.2, (-0.4, 0.2, 1.1), seg=8, mat_=steel, col=col)))
    for sx in (-0.5, 0.5):
        for s in (-1, 1): out.append(_k(r, cyl(f"{name}_foot", 0.04, 0.35, (sx, s * 0.25, 0.17), seg=8, mat_=steel, col=col)))
    r.location = loc; return out

def light_mast(name="lightmast", loc=(0, 0, 0), h=7.0, col="Misc"):
    r = _root(name, col); out = [r]; steel = tk_mats.steel("MastSteel", 0.15)
    out.append(_k(r, cyl(name + "_pole", 0.07, h, (0, 0, h / 2), seg=12, mat_=steel, col=col, r2=0.045)))
    out.append(_k(r, box(name + "_foot", (0.5, 0.5, 0.05), (0, 0, 0.025), mat_=steel, col=col)))
    out.append(_k(r, box(name + "_arm", (1.3, 0.08, 0.08), (0, 0, h), mat_=steel, col=col)))
    for i in range(4):
        out.append(_k(r, box(f"{name}_lamp{i}", (0.3, 0.12, 0.3), (-0.45 + i * 0.3, -0.12, h - 0.02), rot=(0.4, 0, 0), bevel=0.02, seg=1, mat_=mat("FloodBody", (0.1, 0.1, 0.1), rough=0.5, metal=0.4), col=col)))
        out.append(_k(r, box(f"{name}_lens{i}", (0.24, 0.01, 0.24), (-0.45 + i * 0.3, -0.19, h - 0.05), rot=(0.4, 0, 0), mat_=mat("FloodGlow", (1, 0.95, 0.8), emit=(1, 0.95, 0.8)), col=col)))
    r.location = loc; return out

def waste_bin(name="bin", loc=(0, 0, 0), color=(0.1, 0.35, 0.15), col="Misc"):
    r = _root(name, col); out = [r]
    out.append(_k(r, cyl(name + "_body", 0.3, 0.95, (0, 0, 0.475), seg=20, mat_=tk_mats.painted(name + "_p", color, 0.45), col=col, r2=0.27)))
    out.append(_k(r, cyl(name + "_lid", 0.31, 0.05, (0, 0, 0.97), seg=20, mat_=mat("BinLid", (0.1, 0.1, 0.1), rough=0.5), col=col)))
    out.append(_k(r, box(name + "_hole", (0.2, 0.04, 0.12), (0, -0.29, 0.75), mat_=mat("BinDark", (0.02, 0.02, 0.02)), col=col)))
    r.location = loc; return out

def parasol(name="parasol", loc=(0, 0, 0), color=(0.8, 0.12, 0.1), col="Misc"):
    r = _root(name, col); out = [r]
    out.append(_k(r, cyl(name + "_pole", 0.02, 2.4, (0, 0, 1.2), seg=8, mat_=tk_mats.steel("ParasolPole", 0.05), col=col)))
    cone = cyl(name + "_top", 1.3, 0.4, (0, 0, 2.3), seg=16, mat_=tk_mats.cloth(name + "_fab", color), col=col, r2=0.02); out.append(_k(r, cone))
    out.append(_k(r, cyl(name + "_base", 0.28, 0.05, (0, 0, 0.025), seg=16, mat_=mat("ParasolBase", (0.35, 0.35, 0.35), rough=0.8), col=col)))
    r.location = loc; return out

def info_board(name="infoboard", loc=(0, 0, 0), col="Misc", rot=0.0):
    """wooden timetable board with legs: 'ZEITPLAN'"""
    r = _root(name, col); out = [r]; wd = tk_mats.wood("BoardWood", (0.38, 0.26, 0.15))
    out.append(_k(r, box(name + "_board", (1.6, 0.06, 1.1), (0, 0, 1.45), mat_=mat("BoardGreen", (0.07, 0.18, 0.12), rough=0.8), bevel=0.01, seg=1, col=col)))
    for sx in (-0.75, 0.75): out.append(_k(r, box(f"{name}_leg{sx}", (0.08, 0.1, 2.1), (sx, 0.0, 1.05), mat_=wd, col=col)))
    out.append(_k(r, box(name + "_cap", (1.8, 0.14, 0.05), (0, 0, 2.05), mat_=wd, col=col)))
    out.append(tk_build._text(name + "_txt", "ZEITPLAN", (0, -0.04, 1.8), 0.2, (0.95, 0.95, 0.9), r, col, extrude=0.003))
    for i, (t_, ) in enumerate((("SA 10:00 TRAINING",), ("SA 14:00 LAEUFE",), ("SO 10:00 FINALE",), ("SO 15:00 SIEGEREHRUNG",))):
        out.append(tk_build._text(f"{name}_l{i}", t_, (0, -0.04, 1.55 - i * 0.18), 0.1, (0.9, 0.9, 0.85), r, col, extrude=0.002))
    r.location = loc; r.rotation_euler = (0, 0, rot); return out
