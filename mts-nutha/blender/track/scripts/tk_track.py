"""Mühlenring Nutha sand oval: stadium centreline, surface mesh with berms/ruts/loose-sand vertex colour, infield strip, layout export.
Local frame: long axis = +X, race direction counter-clockwise (assumed, not verified). Real-world rotation (27 deg N of E) is applied by the World empty."""
import _path, bpy, bmesh, math, json, random
from mathutils import Vector, noise
from lib import *
import tk_mats

LEN, R = 73.0, 26.5            # straights 73 m, centreline radius 26.5 m -> outer 135 x 62 m
TOTAL = 2 * LEN + 2 * math.pi * R
WH_STRAIGHT, WH_TURN = 4.5, 5.0   # half widths (track 9 m / 10 m)

def at(sd):
    """centreline point, unit tangent, curvature flag (1 in turns) at arclength sd (CCW, start on the south straight at x=-LEN/2)"""
    sd %= TOTAL; arc = math.pi * R
    if sd < LEN: return Vector((-LEN / 2 + sd, -R)), Vector((1, 0)), 0.0
    sd -= LEN
    if sd < arc:
        a = -math.pi / 2 + sd / R; return Vector((LEN / 2 + R * math.cos(a), R * math.sin(a))), Vector((-math.sin(a), math.cos(a))), 1.0
    sd -= arc
    if sd < LEN: return Vector((LEN / 2 - sd, R)), Vector((-1, 0)), 0.0
    sd -= LEN
    a = math.pi / 2 + sd / R; return Vector((-LEN / 2 + R * math.cos(a), R * math.sin(a))), Vector((-math.sin(a), math.cos(a))), 1.0

def _tw(sd):
    """smooth 0..1 turn weight (circular distance to the two turn arcs)"""
    arc = math.pi * R; sd %= TOTAL; best = 0.0
    for a, b in ((LEN, LEN + arc), (2 * LEN + arc, TOTAL)):
        if a <= sd <= b: return 1.0
        d = min(abs(sd - a), TOTAL - abs(sd - a), abs(sd - b), TOTAL - abs(sd - b))
        best = max(best, 1.0 - smooth(0.0, 10.0, d))
    return best

def half_width(sd): return WH_STRAIGHT + (WH_TURN - WH_STRAIGHT) * _tw(sd % TOTAL)

def smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

def surface(t, sd, tw):
    """height and looseness at normalised cross position t (-1 inner edge .. +1 outer edge) and arclength sd"""
    h = 0.0
    h += 0.14 * smooth(0.72, 1.0, t) * (0.3 + 0.7 * tw)           # outside berm of loose sand
    h += 0.05 * smooth(0.78, 1.0, -t) * tw                        # small inside berm
    for c, s_, a_ in ((0.55, 0.10, -0.034), (-0.2, 0.10, -0.022), (0.15, 0.08, -0.016)):   # racing-line grooves
        h += a_ * math.exp(-((t - c) / s_) ** 2)
    h += noise.noise(Vector((sd * 0.22, t * 2.6, 0.0))) * 0.010 + noise.noise(Vector((sd * 1.3, t * 9.0, 3.0))) * 0.004
    loose = 0.22 + 0.65 * smooth(0.55, 1.0, abs(t)) + 0.18 * noise.noise(Vector((sd * 0.5, t * 4.0, 7.0)))
    for c, s_, a_ in ((0.55, 0.12, 0.45), (-0.2, 0.12, 0.3), (0.15, 0.1, 0.2)): loose -= a_ * math.exp(-((t - c) / s_) ** 2) * (0.6 + 0.4 * tw)
    e = max(abs(t) - 0.975, 0.0) / 0.025
    h -= 0.03 * e
    return h, max(0.0, min(1.0, loose))

def build_track(name="track_surface", ds=0.6, ncols=30, mat_=None, col="Track"):
    rows = int(TOTAL / ds); bm = bmesh.new()
    ts = [math.sin(math.pi / 2 * (2 * i / (ncols - 1) - 1)) for i in range(ncols)]
    V = []; info = []
    for r in range(rows):
        sd = r * TOTAL / rows; c, tg, _ = at(sd); nout = Vector((tg.y, -tg.x)); tw = _tw(sd); wh = half_width(sd)
        row = []
        for t in ts:
            h, lo = surface(t, sd, tw); p = c + nout * (t * wh)
            v = bm.verts.new((p.x, p.y, h)); row.append(v); info.append((v, lo, sd, t * wh))
        V.append(row)
    for r in range(rows):
        for i in range(ncols - 1):
            try: bm.faces.new((V[r][i], V[r][i + 1], V[(r + 1) % rows][i + 1], V[(r + 1) % rows][i]))
            except ValueError: pass
    uv = bm.loops.layers.uv.verify(); lc = bm.loops.layers.color.new("loose")
    lo = {v: (l, sd, x) for v, l, sd, x in info}
    for f in bm.faces:
        for l in f.loops:
            lv, sd, x = lo[l.vert]; l[lc] = (lv, lv, lv, 1.0)
            su = sd if not (f.verts[0] in lo and False) else sd
            l[uv].uv = ((sd % TOTAL) / 4.0, x / 4.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # fix the u seam: loops on the last row wrapping to sd=0 get u=TOTAL/4
    for f in bm.faces:
        us = [l[uv].uv[0] for l in f.loops]
        if max(us) - min(us) > 10:
            for l in f.loops:
                if l[uv].uv[0] < 5: l[uv].uv = (l[uv].uv[0] + TOTAL / 4.0, l[uv].uv[1])
    return finish(bm, name, mat_ or tk_mats.track_sand(), True, col)

def build_strip(name="infield_strip", mat_=None, col="Track", width=5.0):
    """sand cross-strip splitting the infield (from the measured aerial schematic), a flat ribbon along a Bezier"""
    P = [Vector(p) for p in ((-20, 22.0), (-28, 8.0), (-22, -8.0), (-2, -22.0))]
    pts = []
    for i in range(41):
        t = i / 40; a = (1 - t) ** 3; b = 3 * (1 - t) ** 2 * t; c_ = 3 * (1 - t) * t * t; d = t ** 3
        pts.append(P[0] * a + P[1] * b + P[2] * c_ + P[3] * d)
    bm = bmesh.new(); rows = []
    for i, p in enumerate(pts):
        tg = (pts[min(i + 1, 40)] - pts[max(i - 1, 0)]).normalized(); n = Vector((-tg.y, tg.x)); row = []
        for k in range(7):
            u = (k / 6 - 0.5) * 2; q = p + n * u * width / 2; h = 0.004 - 0.03 * smooth(0.9, 1.0, abs(u)) + noise.noise(Vector((i * 0.2, u * 2, 1))) * 0.004
            row.append(bm.verts.new((q.x, q.y, h)))
        rows.append(row)
    for i in range(40):
        for k in range(6): bm.faces.new((rows[i][k], rows[i][k + 1], rows[i + 1][k + 1], rows[i + 1][k]))
    uv = bm.loops.layers.uv.verify(); lc = bm.loops.layers.color.new("loose")
    for f in bm.faces:
        for l in f.loops: l[lc] = (0.55, 0.55, 0.55, 1); l[uv].uv = (l.vert.co.x / 4, l.vert.co.y / 4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(bm, name, mat_ or tk_mats.track_sand(), True, col)

def start_line(name="start_line", sd=LEN / 2 + 12 + 0.0, col="Track"):
    """white line + chequered band across the track at arclength sd (south straight)"""
    c, tg, _ = at(sd); wh = half_width(sd); out = []
    m = tk_mats.checker("FlagChecker", 8.0)
    ck = box(name + "_checker", (0.9, wh * 2, 0.01), (c.x, c.y, 0.022), mat_=m, col=col, smooth=False)
    # UV for the checker: box default has none; give a simple planar UV
    me = ck.data; uvl = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        for li in p.loop_indices: v = me.vertices[me.loops[li].vertex_index].co; uvl.data[li].uv = ((v.x + 0.3) / 1.2, (v.y + wh) / (2 * wh) * 8 / 1.0 * 0.5)
    return [ck]

def centreline_json(step=2.0):
    pts = []
    sd = 0.0
    while sd < TOTAL:
        c, tg, _ = at(sd); pts.append({"s": round(sd, 2), "x": round(c.x, 3), "y": round(c.y, 3), "tx": round(tg.x, 4), "ty": round(tg.y, 4), "half_width": round(half_width(sd), 2), "turn": round(_tw(sd), 3)})
        sd += step
    return pts
