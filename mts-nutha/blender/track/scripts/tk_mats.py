"""Procedural materials for the fest kit (Blender preview look; Unity rebuilds them with textures)."""
import _path, bpy
from lib import *

def _nodes(name):
    if name in bpy.data.materials: return bpy.data.materials[name], None
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    return m, nt

def _noise(nt, scale, detail=8, rough=0.55, stretch=(1, 1, 1), loc=None):
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
    return n

def _principled(nt):
    b = nt.nodes.new("ShaderNodeBsdfPrincipled"); o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(b.outputs["BSDF"], o.inputs["Surface"]); return b

def _ramp(nt, a, b, pa=0.4, pb=0.6):
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = pa; r.color_ramp.elements[1].position = pb
    r.color_ramp.elements[0].color = (*a, 1); r.color_ramp.elements[1].color = (*b, 1); return r

def _mix(nt, a=None, b=None):
    m = nt.nodes.new("ShaderNodeMix"); m.data_type = 'RGBA'
    if a is not None: m.inputs[6].default_value = (*a, 1)
    if b is not None: m.inputs[7].default_value = (*b, 1)
    return m

def rubber(name="TyreRubber", dirt=0.18, white=0.0, seed=0.0):
    """worn car tyre: black rubber, dusty/muddy film, optional chipped white paint (white=0..1 = amount of paint left)."""
    m, nt = _nodes(name)
    if nt is None: return m
    b = _principled(nt); b.inputs["Roughness"].default_value = 0.85
    n1 = _noise(nt, 6.0, 10); n2 = _noise(nt, 38.0, 6); n3 = _noise(nt, 2.2, 4)
    L = nt.links.new
    # dust film: tan colour in the noise highlights, stronger on upward-facing surfaces
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(geo.outputs["Normal"], sep.inputs["Vector"])
    up = nt.nodes.new("ShaderNodeMapRange"); up.inputs["From Min"].default_value = -0.2; up.inputs["From Max"].default_value = 0.9; L(sep.outputs["Z"], up.inputs["Value"])
    d = nt.nodes.new("ShaderNodeMath"); d.operation = 'MULTIPLY_ADD'; d.inputs[1].default_value = 0.8; d.inputs[2].default_value = dirt * 0.6
    L(n1.outputs["Fac"], d.inputs[0])
    dm = nt.nodes.new("ShaderNodeMath"); dm.operation = 'MULTIPLY'; L(d.outputs["Value"], dm.inputs[0]); L(up.outputs["Result"], dm.inputs[1])
    dr = _ramp(nt, (0, 0, 0), (1, 1, 1), 0.42, 0.85); L(dm.outputs["Value"], dr.inputs["Fac"])
    base = _mix(nt, (0.020, 0.020, 0.022), (0.24, 0.185, 0.12)); L(dr.outputs["Color"], base.inputs[0])
    col = base
    if white > 0:
        # white paint on sidewalls and top, chipped away by noise; leaves rubber visible
        pm = nt.nodes.new("ShaderNodeMath"); pm.operation = 'MULTIPLY_ADD'; pm.inputs[1].default_value = 0.8; pm.inputs[2].default_value = white * 0.9 - 0.15; L(n2.outputs["Fac"], pm.inputs[0])
        pr = _ramp(nt, (0, 0, 0), (1, 1, 1), 0.38, 0.52); L(pm.outputs["Value"], pr.inputs["Fac"])
        paint = _mix(nt, None, (0.80, 0.80, 0.77)); L(base.outputs[2], paint.inputs[6]); L(pr.outputs["Color"], paint.inputs[0])
        # dust over the paint too
        dust = _mix(nt, None, (0.42, 0.35, 0.26)); L(paint.outputs[2], dust.inputs[6]); L(dr.outputs["Color"], dust.inputs[0])
        col = dust
    L(col.outputs[2], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.15; L(n2.outputs["Fac"], bump.inputs["Height"]); L(bump.outputs["Normal"], b.inputs["Normal"])
    return m

def straw(name="Straw"):
    m, nt = _nodes(name)
    if nt is None: return m
    b = _principled(nt); b.inputs["Roughness"].default_value = 0.92
    s1 = _noise(nt, 30.0, 6, 0.65, (1.0, 1.0, 6.0)); s2 = _noise(nt, 140.0, 4, 0.55, (1.0, 1.0, 8.0)); s3 = _noise(nt, 2.0, 3)
    L = nt.links.new
    r1 = _ramp(nt, (0.30, 0.19, 0.05), (0.80, 0.58, 0.18), 0.30, 0.70); L(s1.outputs["Fac"], r1.inputs["Fac"])
    mx = _mix(nt, None, None); L(r1.outputs["Color"], mx.inputs[6]); mx.inputs[7].default_value = (0.26, 0.20, 0.09, 1); L(s3.outputs["Fac"], mx.inputs[0])
    L(mx.outputs[2], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 1.0; bump.inputs["Distance"].default_value = 0.01; L(s2.outputs["Fac"], bump.inputs["Height"]); L(bump.outputs["Normal"], b.inputs["Normal"])
    return m

def wood(name="WoodWeathered", tone=(0.30, 0.22, 0.14)):
    m, nt = _nodes(name)
    if nt is None: return m
    b = _principled(nt); b.inputs["Roughness"].default_value = 0.8
    g1 = _noise(nt, 6.0, 8, 0.6, (1.0, 1.0, 0.18)); g2 = _noise(nt, 40.0, 5, 0.5, (1.0, 1.0, 0.1)); g3 = _noise(nt, 1.5, 3)
    L = nt.links.new
    r = _ramp(nt, (tone[0] * 0.35, tone[1] * 0.35, tone[2] * 0.35), (tone[0] * 1.1, tone[1] * 1.1, tone[2] * 1.1), 0.3, 0.7); L(g1.outputs["Fac"], r.inputs["Fac"])
    gr = _mix(nt, None, (0.30, 0.29, 0.27)); L(r.outputs["Color"], gr.inputs[6]); L(g3.outputs["Fac"], gr.inputs[0])
    L(gr.outputs[2], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.5; L(g2.outputs["Fac"], bump.inputs["Height"]); L(bump.outputs["Normal"], b.inputs["Normal"])
    return m

def steel(name="SteelGalv", rust=0.25):
    m, nt = _nodes(name)
    if nt is None: return m
    b = _principled(nt); b.inputs["Metallic"].default_value = 0.9; b.inputs["Roughness"].default_value = 0.45
    n1 = _noise(nt, 5.0, 8); L = nt.links.new
    r = _ramp(nt, (0.55, 0.56, 0.58), (0.28, 0.12, 0.05), 0.55 - rust * 0.3, 0.75 - rust * 0.3); L(n1.outputs["Fac"], r.inputs["Fac"])
    L(r.outputs["Color"], b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.35; rr.inputs["To Max"].default_value = 0.85; L(n1.outputs["Fac"], rr.inputs["Value"]); L(rr.outputs["Result"], b.inputs["Roughness"])
    return m

def cloth(name, color, rough=0.75):
    m, nt = _nodes(name)
    if nt is None: return m
    b = _principled(nt); b.inputs["Roughness"].default_value = rough; b.inputs["Base Color"].default_value = (*color, 1)
    try: b.inputs["Sheen Weight"].default_value = 0.3
    except Exception: pass
    n = _noise(nt, 90.0, 3); bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.15
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    m.use_backface_culling = False
    return m

def checker(name="FlagChecker", scale=8.0):
    m, nt = _nodes(name)
    if nt is None: return m
    b = _principled(nt); b.inputs["Roughness"].default_value = 0.7
    ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = scale
    ck.inputs["Color1"].default_value = (0.02, 0.02, 0.02, 1); ck.inputs["Color2"].default_value = (0.92, 0.92, 0.9, 1)
    uv = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(uv.outputs["UV"], ck.inputs["Vector"]); nt.links.new(ck.outputs["Color"], b.inputs["Base Color"])
    return m

def sand(name="TrackSand", tint=(0.43, 0.32, 0.17)):
    m, nt = _nodes(name)
    if nt is None: return m
    b = _principled(nt); b.inputs["Roughness"].default_value = 0.95; L = nt.links.new
    n1 = _noise(nt, 0.6, 5); n2 = _noise(nt, 14.0, 6); n3 = _noise(nt, 80.0, 3)
    r = _ramp(nt, (tint[0] * 0.65, tint[1] * 0.65, tint[2] * 0.65), (tint[0] * 1.25, tint[1] * 1.2, tint[2] * 1.15), 0.3, 0.7); L(n1.outputs["Fac"], r.inputs["Fac"])
    mx = _mix(nt, None, (0.42, 0.28, 0.17)); L(r.outputs["Color"], mx.inputs[6]); L(n2.outputs["Fac"], mx.inputs[0])
    L(mx.outputs[2], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.5; bump.inputs["Distance"].default_value = 0.02
    comb = nt.nodes.new("ShaderNodeMath"); comb.operation = 'ADD'; L(n2.outputs["Fac"], comb.inputs[0]); L(n3.outputs["Fac"], comb.inputs[1])
    L(comb.outputs["Value"], bump.inputs["Height"]); L(bump.outputs["Normal"], b.inputs["Normal"])
    return m

def grass(name="Grass"):
    m, nt = _nodes(name)
    if nt is None: return m
    b = _principled(nt); b.inputs["Roughness"].default_value = 0.95; L = nt.links.new
    n1 = _noise(nt, 1.2, 5); n2 = _noise(nt, 30.0, 6)
    r = _ramp(nt, (0.11, 0.17, 0.05), (0.25, 0.30, 0.11), 0.3, 0.7); L(n1.outputs["Fac"], r.inputs["Fac"])
    L(r.outputs["Color"], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.4; L(n2.outputs["Fac"], bump.inputs["Height"]); L(bump.outputs["Normal"], b.inputs["Normal"])
    return m

def brick(name="BrickRed", scale=6.0):
    m, nt = _nodes(name)
    if nt is None: return m
    b = _principled(nt); b.inputs["Roughness"].default_value = 0.9; L = nt.links.new
    bk = nt.nodes.new("ShaderNodeTexBrick"); bk.inputs["Scale"].default_value = scale
    bk.inputs["Color1"].default_value = (0.42, 0.14, 0.09, 1); bk.inputs["Color2"].default_value = (0.30, 0.09, 0.06, 1); bk.inputs["Mortar"].default_value = (0.55, 0.53, 0.48, 1)
    bk.inputs["Mortar Size"].default_value = 0.012; bk.inputs["Brick Width"].default_value = 0.5; bk.inputs["Row Height"].default_value = 0.14
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sp.inputs["Vector"])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = 'ADD'; L(sp.outputs["X"], ad.inputs[0]); L(sp.outputs["Y"], ad.inputs[1])
    cb = nt.nodes.new("ShaderNodeCombineXYZ"); L(ad.outputs["Value"], cb.inputs["X"]); L(sp.outputs["Z"], cb.inputs["Y"]); L(cb.outputs["Vector"], bk.inputs["Vector"])
    n = _noise(nt, 4.0, 5); mx = _mix(nt, None, (0.12, 0.05, 0.03)); mx.inputs[0].default_value = 0.35
    L(bk.outputs["Color"], mx.inputs[6]); L(n.outputs["Fac"], mx.inputs[0]); L(mx.outputs[2], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.8; bump.inputs["Distance"].default_value = 0.01; L(bk.outputs["Fac"], bump.inputs["Height"]); L(bump.outputs["Normal"], b.inputs["Normal"])
    return m

def painted(name, color, rough=0.55, wear=0.25):
    """painted sheet metal / wood with edge dirt"""
    m, nt = _nodes(name)
    if nt is None: return m
    b = _principled(nt); b.inputs["Roughness"].default_value = rough; L = nt.links.new
    n1 = _noise(nt, 3.0, 6); n2 = _noise(nt, 60.0, 4)
    mx = _mix(nt, color, (color[0] * 0.55, color[1] * 0.55, color[2] * 0.5)); L(n1.outputs["Fac"], mx.inputs[0]); mx.inputs[6].default_value = (*color, 1)
    L(mx.outputs[2], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.15; L(n2.outputs["Fac"], bump.inputs["Height"]); L(bump.outputs["Normal"], b.inputs["Normal"])
    return m

def roof_tile(name="RoofSheet", color=(0.12, 0.06, 0.045)):
    m, nt = _nodes(name)
    if nt is None: return m
    b = _principled(nt); b.inputs["Roughness"].default_value = 0.6; b.inputs["Metallic"].default_value = 0.3; L = nt.links.new
    n1 = _noise(nt, 2.5, 6); r = _ramp(nt, color, (color[0] * 2.2, color[1] * 2.1, color[2] * 2.0), 0.35, 0.8); L(n1.outputs["Fac"], r.inputs["Fac"]); L(r.outputs["Color"], b.inputs["Base Color"])
    return m

def track_sand(name="TrackSandLoose"):
    """sand driven by the 'loose' vertex colour: 0 = packed dark racing line, 1 = loose light sand / berm"""
    m, nt = _nodes(name)
    if nt is None: return m
    b = _principled(nt); b.inputs["Roughness"].default_value = 0.95; L = nt.links.new
    vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "loose"
    sep = nt.nodes.new("ShaderNodeSeparateColor"); L(vc.outputs["Color"], sep.inputs["Color"])
    n1 = _noise(nt, 0.8, 5); n2 = _noise(nt, 18.0, 6); n3 = _noise(nt, 120.0, 3)
    packed = _ramp(nt, (0.30, 0.15, 0.07), (0.40, 0.21, 0.10), 0.3, 0.7); L(n2.outputs["Fac"], packed.inputs["Fac"])
    loose = _ramp(nt, (0.62, 0.38, 0.19), (0.76, 0.50, 0.27), 0.3, 0.7); L(n1.outputs["Fac"], loose.inputs["Fac"])
    mx = _mix(nt); L(sep.outputs["Red"], mx.inputs[0]); L(packed.outputs["Color"], mx.inputs[6]); L(loose.outputs["Color"], mx.inputs[7]); L(mx.outputs[2], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.6; bump.inputs["Distance"].default_value = 0.02
    comb = nt.nodes.new("ShaderNodeMath"); comb.operation = 'ADD'; L(n2.outputs["Fac"], comb.inputs[0]); L(n3.outputs["Fac"], comb.inputs[1])
    L(comb.outputs["Value"], bump.inputs["Height"]); L(bump.outputs["Normal"], b.inputs["Normal"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.8; rr.inputs["To Max"].default_value = 0.97; L(sep.outputs["Red"], rr.inputs["Value"]); L(rr.outputs["Result"], b.inputs["Roughness"])
    return m
