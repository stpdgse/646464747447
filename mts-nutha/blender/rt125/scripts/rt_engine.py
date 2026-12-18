import _path, math
from mathutils import Vector
from lib import *
from calib_rt import *
from rt_body import BLACK, CHROME

CRANK = D(790, 645)

def build(col="Engine"):
    alu = mat("AluCast", (0.50, 0.50, 0.52), 0.85, 0.52); dark = mat("AluDark", (0.30, 0.31, 0.32), 0.9, 0.45)
    iron = mat("CastIron", (0.10, 0.10, 0.10), 0.7, 0.55); ch = CHROME(); bk = BLACK()
    box_black = mat("BakeliteBlack", (0.015, 0.015, 0.017), 0.0, 0.35, coat=0.6)
    rub = mat("BlackRubber", (0.012, 0.012, 0.012), 0, 0.6); brass = mat("Brass", (0.75, 0.55, 0.2), 1.0, 0.3)
    out = []
    # crank/gearbox casting (cast alu, rounded)
    cc = [(690, 612), (760, 588), (870, 586), (930, 606), (944, 650), (930, 690), (880, 704), (760, 706), (700, 692), (686, 652)]
    cp = [(D(a, b).x, D(a, b).z) for a, b in cc]
    out.append(extrude("crankcase", chaikin(cp, 2), -0.078, 0.078, 0.014, 4, alu, col))
    # right side: two oval covers (clutch/gear) with screws
    for k, (a, b, r) in enumerate([(722, 650, 0.043), (852, 644, 0.052)]):
        p = D(a, b)
        c = lathe(f"cover_right_{k}", [(0, 0), (r, 0), (r + 0.003, 0.003), (r + 0.003, 0.010), (r - 0.004, 0.014), (0, 0.015)][::-1], 56, alu, col, loc=(p.x, -0.078, p.z), rot=(math.pi / 2, 0, 0))
        out.append(c)
        for i in range(6):
            q = i * math.pi / 3
            out.append(cyl(f"cover_screw_{k}_{i}", 0.0038, 0.004, (p.x + (r - 0.008) * math.cos(q), -0.094, p.z + (r - 0.008) * math.sin(q)), (math.pi / 2, 0, 0), 6, ch, col))
    # left side: big magneto/flywheel cover
    p = D(830, 646)
    out.append(lathe("cover_left", [(0, 0), (0.078, 0), (0.082, 0.004), (0.082, 0.016), (0.074, 0.026), (0.050, 0.030), (0, 0.032)][::-1], 64, alu, col, loc=(p.x, 0.078, p.z), rot=(-math.pi / 2, 0, 0)))
    # cylinder: finned block, slightly forward-leaning
    cb = D(878, 592); lean = math.radians(5)
    nf = 11
    out.append(box("cyl_core", (0.118, 0.080, 0.120), cb + Vector((0.004, 0, 0.060)), (0, lean, 0), 0.012, 3, iron, col))
    for i in range(nf):
        z = 0.008 + i * 0.0108
        out.append(box(f"cyl_fin_{i}", (0.158, 0.114, 0.0034), cb + Vector((math.sin(lean) * z, 0, z)), (0, lean, 0), 0.0016, 1, iron, col))
    zt = 0.008 + nf * 0.0108
    out.append(box("head_core", (0.130, 0.090, 0.060), cb + Vector((math.sin(lean) * (zt + 0.016), 0, zt + 0.016)), (0, lean, 0), 0.012, 3, alu, col))
    for i in range(4):
        z = zt + i * 0.0105
        out.append(box(f"head_fin_{i}", (0.150, 0.108, 0.0034), cb + Vector((math.sin(lean) * z, 0, z)), (0, lean, 0), 0.0016, 1, alu, col))
    # spark plug + cap + lead
    top = cb + Vector((math.sin(lean) * (zt + 0.046), 0, zt + 0.046))
    out.append(tube("plug_body", [top + Vector((0.00, 0.030, -0.014)), top + Vector((0.00, 0.075, 0.025))], 0.0075, 16, 2, mat_=mat("Ceramic", (0.9, 0.9, 0.85), 0, 0.3), col=col, spline=False))
    out.append(tube("plug_cap", [top + Vector((0.00, 0.072, 0.023)), top + Vector((0.00, 0.097, 0.040))], 0.0095, 16, 2, mat_=rub, col=col, spline=False))
    out.append(tube("plug_lead", [top + Vector((0.00, 0.097, 0.040)), top + Vector((-0.04, 0.110, 0.030)), top + Vector((-0.10, 0.100, -0.020))], 0.0034, 8, 12, mat_=rub, col=col))
    # carburettor (slide type, round) behind the cylinder, intake stub, air-filter box with silencer
    cp_ = D(772, 548)
    out.append(tube("intake_stub", [cp_ + Vector((0.082, 0, 0.0)), cp_ + Vector((0.040, 0, 0.0)), cp_], 0.0165, 20, 6, mat_=alu, col=col))
    out.append(lathe("carb_body", [(0, -0.040), (0.0175, -0.040), (0.0185, -0.034), (0.0185, 0.034), (0.0175, 0.040), (0, 0.040)], 40, mat("CarbZinc", (0.58, 0.60, 0.62), 0.9, 0.38), col, loc=cp_ + Vector((-0.0, 0, 0)), rot=(0, math.pi / 2, 0)))
    out.append(cyl("carb_slide", 0.0145, 0.062, cp_ + Vector((0, 0, 0.040)), (0, 0, 0), 28, ch, col))
    out.append(cyl("carb_bowl", 0.021, 0.046, cp_ + Vector((0, 0, -0.032)), (0, 0, 0), 32, mat("CarbZinc"), col))
    out.append(cyl("tickler", 0.0035, 0.030, cp_ + Vector((0.016, 0, 0.026)), (0, 0, 0), 10, brass, col))
    out.append(box("air_filter_box", (0.094, 0.108, 0.120), D(628, 548), (0, 0, 0), 0.014, 4, box_black, col))
    out.append(lathe("mz_badge", [(0, 0), (0.016, 0), (0.017, 0.002), (0, 0.003)][::-1], 28, ch, col, loc=(D(628, 548).x, -0.056, D(628, 548).z + 0.012), rot=(math.pi / 2, 0, 0)))
    # finned flywheel/dynamo cap seen on the right behind the air box
    pr = D(616, 524)
    out.append(lathe("dynamo_cap", [(0, 0), (0.038, 0), (0.041, 0.004), (0.041, 0.028), (0.034, 0.034), (0, 0.036)][::-1], 56, alu, col, loc=(pr.x, -0.048, pr.z), rot=(math.pi / 2, 0, 0)))
    for i in range(14):
        q = i * 2 * math.pi / 14
        out.append(box(f"dynamo_slot_{i}", (0.004, 0.003, 0.016), (pr.x + 0.030 * math.cos(q), -0.086, pr.z + 0.030 * math.sin(q)), (0, -q + math.pi / 2, 0), 0.0, 1, dark, col))
    # kick-starter and gear lever on the left
    kp = D(702, 690)
    out.append(tube("kick_lever", [Vector((kp.x, 0.180, kp.z)), Vector((kp.x - 0.055, 0.182, kp.z - 0.006)), Vector((kp.x - 0.115, 0.184, kp.z + 0.014))], 0.0085, 12, 8, mat_=ch, col=col))
    out.append(tube("kick_pedal", [Vector((kp.x - 0.115, 0.182, kp.z + 0.014)), Vector((kp.x - 0.115, 0.232, kp.z + 0.014))], 0.0160, 16, 2, mat_=rub, col=col, spline=False))
    gp = D(742, 724)
    out.append(tube("gear_lever", [Vector((gp.x, 0.162, gp.z)), Vector((gp.x - 0.060, 0.166, gp.z - 0.020)), Vector((gp.x - 0.130, 0.168, gp.z + 0.000))], 0.0075, 12, 8, mat_=ch, col=col))
    out.append(tube("gear_pedal", [Vector((gp.x - 0.130, 0.166, gp.z)), Vector((gp.x - 0.130, 0.205, gp.z))], 0.0140, 16, 2, mat_=rub, col=col, spline=False))
    out.append(tube('kick_shaft', [Vector((kp.x, 0.090, kp.z)), Vector((kp.x, 0.180, kp.z))], 0.0070, 12, 2, mat_=ch, col=col, spline=False))
    out.append(tube('gear_shaft', [Vector((gp.x, 0.090, gp.z)), Vector((gp.x, 0.162, gp.z))], 0.0070, 12, 2, mat_=ch, col=col, spline=False))
    return out
