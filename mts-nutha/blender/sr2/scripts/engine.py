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
    out.append(lathe("magneto_cover", [(0, 0), (0.086, 0), (0.092, 0.004), (0.094, 0.016), (0.086, 0.024), (0.060, 0.028), (0.0, 0.030)][::-1], 64, alu_dark, col,
                     loc=(cx + 0.012, 0.075, cz + 0.004), rot=(-math.pi / 2, 0, 0)))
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
    """BVF NKJ needle-jet slide carb on the cylinder's rear intake, with float bowl, tickler, cable cap."""
    chrome = mat("Chrome"); alu = mat("AluCast", (0.50, 0.50, 0.52), 0.85, 0.52); brass = mat("Brass", (0.75, 0.55, 0.2), 1.0, 0.3)
    black = mat("BlackRubber", (0.012, 0.012, 0.012), 0, 0.6)
    out = []
    # intake manifold stub from cylinder (rear) going rearward & upward
    base = Vector((CRANK.x - 0.052, 0.0, CRANK.z + 0.112))
    out.append(tube("intake_stub", [CRANK + Vector((0.06, 0, 0.085)), base + Vector((0.040, 0, 0.0)), base], 0.0165, 20, 6, mat_=alu, col=col))
    c = base + Vector((-0.040, 0, 0.0))
    body = lathe("carb_body", [(0, -0.040), (0.0145, -0.040), (0.0175, -0.036), (0.0175, 0.036), (0.0145, 0.040), (0, 0.040)], 40, alu, col, loc=c, rot=(0, math.pi / 2, 0))
    out.append(body)
    # mixing-chamber top (slide chamber, vertical)
    out.append(cyl("carb_top", 0.0135, 0.050, c + Vector((0, 0, 0.040)), seg=28, mat_=chrome, col=col))
    out.append(cyl("carb_top_cap", 0.0105, 0.012, c + Vector((0, 0, 0.071)), seg=24, mat_=chrome, col=col))
    # float bowl below
    out.append(lathe("float_bowl", [(0, -0.044), (0.019, -0.044), (0.022, -0.040), (0.022, -0.012), (0.0175, -0.0), (0, 0)], 40, alu, col, loc=c + Vector((0, 0, -0.016)), rot=(0, 0, 0)))
    # tickler (Tupfer) on bowl top
    out.append(cyl("tickler_stem", 0.0032, 0.022, c + Vector((0.012, 0, 0.004)), seg=10, mat_=brass, col=col))
    out.append(cyl("tickler_knob", 0.0065, 0.005, c + Vector((0.012, 0, 0.017)), seg=16, mat_=brass, col=col))
    # fuel union + banjo (from tap)
    out.append(tube("fuel_union", [c + Vector((0.0, 0.012, -0.01)), c + Vector((0.0, 0.036, -0.01))], 0.0038, 10, 2, mat_=brass, col=col, spline=False))
    # air-intake mouth + bellows to filter
    out.append(tube("carb_bellows", [c + Vector((-0.04, 0, 0)), c + Vector((-0.085, 0, 0.004)), c + Vector((-0.125, 0, -0.004))], 0.0245, 24, 8, mat_=black, col=col))
    out.append(lathe("air_filter", [(0, -0.032), (0.040, -0.032), (0.046, -0.027), (0.046, 0.027), (0.040, 0.032), (0, 0.032)], 48, mat("FilterBlack", (0.03, 0.03, 0.035), 0.5, 0.5), col, loc=c + Vector((-0.16, 0, -0.004)), rot=(0, math.pi / 2, 0)))
    return out
