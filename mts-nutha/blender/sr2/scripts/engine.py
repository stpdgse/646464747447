"""RH50 engine block: crankcase, covers, finned cylinder + head, plug, NKJ carb, air filter."""
import math, bmesh, bpy
from mathutils import Vector
from lib import *
from calib import *

CRANK = D(1018, 610)
CYL_ANGLE = math.radians(20)       # cylinder tilt from vertical, forward

def engine(col="Engine", carb_bore=0.014):
    alu = mat("AluCast", (0.50, 0.50, 0.52), 0.85, 0.52)
    alu_dark = mat("AluDark", (0.30, 0.31, 0.32), 0.9, 0.45)
    iron = mat("CastIron", (0.10, 0.10, 0.10), 0.7, 0.55)
    chrome = mat("Chrome", (0.8, 0.8, 0.82), 1.0, 0.12)
    black = mat("BlackRubber", (0.012, 0.012, 0.012), 0, 0.6)
    brass = mat("Brass", (0.75, 0.55, 0.2), 1.0, 0.3)
    out = []
    # crankcase / gearbox casting
    cc = [(860, 578), (885, 560), (945, 550), (1010, 555), (1060, 565), (1085, 592), (1090, 640), (1070, 680), (1020, 700), (950, 700), (900, 690), (870, 655), (858, 612)]
    cc = [(D(a, b).x, D(a, b).z) for a, b in cc]
    out.append(extrude("crankcase", cc, -0.075, 0.075, 0.010, 4, alu, col))
    # right (clutch) cover and left (magneto) cover
    cx, cz = CRANK.x, CRANK.z
    cov = [(D(a, b).x, D(a, b).z) for a, b in [(868, 580), (890, 565), (945, 556), (1010, 560), (1056, 570), (1080, 594), (1084, 638), (1064, 674), (1018, 692), (952, 692), (906, 684), (878, 654), (866, 612)]]
    out.append(extrude("clutch_cover", chaikin(cov, 2), -0.0745, -0.100, 0.011, 4, alu, col))
    # raised stadium nameplate and screws
    pl = [(D(a, b).x, D(a, b).z) for a, b in [(905, 612), (1038, 606), (1048, 622), (1038, 642), (905, 650), (896, 630)]]
    out.append(extrude("cover_nameplate", chaikin(pl, 3), -0.100, -0.1055, 0.0015, 2, alu_dark, col))
    lc = [(D(a, b).x, D(a, b).z) for a, b in [(876, 584), (896, 570), (948, 562), (1008, 566), (1050, 576), (1072, 598), (1076, 636), (1058, 668), (1016, 684), (954, 684), (912, 676), (886, 652), (876, 616)]]
    out.append(extrude("magneto_cover", chaikin(lc, 2), 0.0745, 0.098, 0.011, 4, alu, col))
    out.append(lathe("magneto_dome", [(0, 0), (0.028, 0), (0.026, 0.006), (0.0, 0.009)][::-1], 40, alu_dark, col, loc=(cx + 0.002, 0.098, cz), rot=(-math.pi / 2, 0, 0)))
    for i, (a, b) in enumerate([(900, 590), (1040, 592), (975, 676), (1050, 640)]):
        p = D(a, b)
        out.append(cyl(f"magneto_screw_{i}", 0.0042, 0.004, (p.x, 0.099, p.z), (math.pi / 2, 0, 0), 6, chrome, col))
    # cover screws
    for i in range(6):
        a = i * math.pi / 3 + 0.3
        out.append(cyl(f"cover_screw_{i}", 0.0042, 0.004, (cx + 0.012 + 0.086 * math.cos(a), -0.075 - 0.014, cz + 0.004 + 0.086 * math.sin(a)), (math.pi / 2, 0, 0), 6, chrome, col))
    # cylinder barrel with fins + head, built along local Z then tilted
    cyl_base = Vector((cx + 0.012, 0.0, cz + 0.050))
    axis = Vector((math.sin(CYL_ANGLE), 0, math.cos(CYL_ANGLE)))
    rot_y = CYL_ANGLE
    prof = [(0.0, 0.0), (0.030, 0.0), (0.0345, 0.004), (0.0345, 0.012)]
    z = 0.012
    for i in range(7):
        prof += [(0.0345, z), (0.0455, z + 0.0005), (0.0455, z + 0.0030), (0.0345, z + 0.0035)]
        z += 0.0074
    prof += [(0.0345, z), (0.0, z)]
    barrel = lathe("cylinder_barrel", prof, 64, iron, col, loc=cyl_base, rot=(0, rot_y, 0))
    out.append(barrel)
    hz = z
    hp = [(0.0, hz), (0.0375, hz), (0.0415, hz + 0.003)]
    zz = hz + 0.003
    for i in range(3):
        hp += [(0.0415, zz), (0.0465, zz + 0.0004), (0.0465, zz + 0.0028), (0.0415, zz + 0.0032)]
        zz += 0.0075
    hp += [(0.0415, zz), (0.034, zz + 0.006), (0.0, zz + 0.008)]
    head = lathe("cylinder_head", hp, 64, alu, col, loc=cyl_base, rot=(0, rot_y, 0))
    out.append(head)
    # spark plug M14 on the head, pointing sideways-forward
    plug_base = cyl_base + axis * (hz + 0.024)
    plug_dir = Vector((math.cos(CYL_ANGLE) * 0.8, 0.0, -math.sin(CYL_ANGLE) * 0.8 + 0.0)).normalized()
    ceramic = mat("Ceramic", (0.9, 0.9, 0.85), 0, 0.3)
    pb = plug_base + Vector((0.0, 0.0, 0.0))
    pdir = Vector((math.cos(CYL_ANGLE), 0, -math.sin(CYL_ANGLE)))   # perpendicular to cylinder axis, forward
    out.append(tube("plug_hex", [pb - pdir * 0.012, pb + pdir * 0.004], 0.0095, 6, 2, mat_=chrome, col=col, spline=False))
    out.append(tube("plug_ceramic", [pb + pdir * 0.004, pb + pdir * 0.034], 0.0072, 20, 2, mat_=ceramic, col=col, spline=False))
    out.append(tube("plug_terminal", [pb + pdir * 0.034, pb + pdir * 0.042], 0.0035, 12, 2, mat_=chrome, col=col, spline=False))
    out.append(tube("plug_cap", [pb + pdir * 0.032, pb + pdir * 0.052], 0.0085, 16, 2, mat_=black, col=col, spline=False))
    out.append(tube("plug_wire", [pb + pdir * 0.052, pb + pdir * 0.075 + Vector((-0.02, 0, 0.03)), pb + Vector((-0.12, 0.05, 0.085))], 0.0032, 8, 10, mat_=black, col=col))
    return out

def carb(col="Engine", bore=0.014):
    """BVF NKJ 12/14 mm needle-jet slide carb (shape from ost2rad product photo): horizontal body, tall conical slide cap with knurled ring,
    big round float bowl with brass drain plug, tickler plunger, mounting flange with two ears, round air-side cap."""
    chrome = mat("Chrome"); alu = mat("AluCast"); brass = mat("Brass", (0.75, 0.55, 0.2), 1.0, 0.3)
    zinc = mat("CarbZinc", (0.58, 0.60, 0.62), 0.9, 0.38)
    black = mat("BlackRubber", (0.012, 0.012, 0.012), 0, 0.6)
    out = []
    base = Vector((CRANK.x - 0.052, 0.0, CRANK.z + 0.112))
    out.append(tube("intake_stub", [CRANK + Vector((0.06, 0, 0.085)), base + Vector((0.040, 0, 0.0)), base], 0.0165, 20, 6, mat_=alu, col=col))
    c = base + Vector((-0.040, 0, 0.0))
    # main body (axis = X)
    out.append(lathe("carb_body", [(0, -0.037), (0.0175, -0.037), (0.0185, -0.033), (0.0185, 0.030), (0.0170, 0.037), (0, 0.037)], 40, zinc, col, loc=c, rot=(0, math.pi / 2, 0)))
    # air-side round cap (knurled)
    out.append(lathe("carb_aircap", [(0, -0.052), (0.0185, -0.052), (0.0195, -0.049), (0.0195, -0.040), (0.0185, -0.037), (0, -0.037)], 40, alu, col, loc=c, rot=(0, math.pi / 2, 0)))
    # flange with two ears
    out.append(box("carb_flange", (0.014, 0.062, 0.020), c + Vector((0.040, 0, 0.0)), (0, 0, 0), 0.004, 2, zinc, col))
    for s in (-1, 1):
        out.append(cyl(f"carb_flange_bolt_{s}", 0.0035, 0.016, c + Vector((0.040, 0.027 * s, 0.0)), (0, 0, 0), 8, chrome, col))
    # slide chamber: neck + knurled ring + conical cap
    out.append(lathe("carb_slide_neck", [(0, 0.012), (0.0175, 0.012), (0.0175, 0.026), (0.0, 0.026)], 36, zinc, col, loc=c))
    out.append(lathe("carb_slide_ring", [(0.0150, 0.022), (0.0212, 0.022), (0.0212, 0.034), (0.0150, 0.034)], 36, alu, col, loc=c))
    out.append(lathe("carb_slide_cap", [(0.0, 0.034), (0.0180, 0.034), (0.0165, 0.044), (0.0140, 0.054), (0.0115, 0.063), (0.0100, 0.067), (0.0045, 0.067), (0.0045, 0.0715), (0.0, 0.0715)], 36, zinc, col, loc=c))
    # float bowl + drain plug
    out.append(lathe("float_bowl", [(0, -0.062), (0.0195, -0.062), (0.0235, -0.058), (0.0240, -0.050), (0.0240, -0.016), (0.0205, -0.010), (0.0, -0.010)], 44, zinc, col, loc=c))
    out.append(lathe("float_bowl_ring", [(0.0238, -0.030), (0.0252, -0.030), (0.0252, -0.027), (0.0238, -0.027)], 44, zinc, col, loc=c))
    out.append(cyl("bowl_drain", 0.0065, 0.008, c + Vector((0, 0, -0.066)), (0, 0, 0), 6, brass, col))
    # tickler (Tupfer) plunger beside the slide chamber, mixture screw on the front
    out.append(cyl("tickler_guide", 0.0058, 0.020, c + Vector((0.021, 0, 0.012)), (0, 0, 0), 14, zinc, col))
    out.append(cyl("tickler_stem", 0.0030, 0.028, c + Vector((0.021, 0, 0.026)), (0, 0, 0), 10, chrome, col))
    out.append(cyl("tickler_knob", 0.0065, 0.005, c + Vector((0.021, 0, 0.042)), (0, 0, 0), 16, chrome, col))
    out.append(cyl("mixture_screw", 0.0042, 0.016, c + Vector((0.012, -0.0, -0.022)), (0, math.pi / 2, 0), 12, brass, col))
    # fuel union (banjo) on the bowl side
    out.append(tube("fuel_union", [c + Vector((0.0, 0.020, -0.028)), c + Vector((0.0, 0.040, -0.028))], 0.0040, 10, 2, mat_=brass, col=col, spline=False))
    # bellows hose + wet air filter canister
    out.append(tube("carb_bellows", [c + Vector((-0.052, 0, 0)), c + Vector((-0.095, 0, 0.003)), c + Vector((-0.128, 0, -0.004))], 0.0235, 24, 8, mat_=black, col=col))
    out.append(lathe("air_filter", [(0, -0.032), (0.040, -0.032), (0.046, -0.027), (0.046, 0.027), (0.040, 0.032), (0, 0.032)], 48, mat("FilterBlack", (0.03, 0.03, 0.035), 0.5, 0.5), col, loc=c + Vector((-0.16, 0, -0.004)), rot=(0, math.pi / 2, 0)))
    return out
