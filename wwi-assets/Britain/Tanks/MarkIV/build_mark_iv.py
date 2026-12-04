"""British Mark IV (male + female): hull, cab, sponsons, guns, 2x ~87 animated track plates, hatches/doors, damage-ready parts.
Run: /opt/venvs/wwi/bin/python -I build_mark_iv.py [--preview]      Output: export/Mark_IV_Male.fbx, Mark_IV_Female.fbx
Axes: +Y = front, +X = right, Z up, 1 unit = 1 m.   Bones are +Y aligned with zero roll, so pose axes == world axes."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
import wwi_lib as L  # noqa: E402

OUT = os.path.join(HERE, 'export')
TEXD = os.path.join(OUT, 'textures')
RAD = math.radians
HULL_HW = 1.00                 # hull half width
TRK_X0, TRK_X1 = 1.05, 1.57    # track band x range (0.52 m plates)
PITCH = 0.20
PLATE_T = 0.0225


def V(*a):
    return Vector(a) if len(a) > 1 else Vector(a[0])


# ---- track path (y, z), clockwise, bottom run heading -Y ------------------------------------------------
CORNERS = [(2.75, 0.0), (-2.70, 0.0), (-4.15, 0.85), (-3.55, 2.05), (3.30, 2.05), (4.15, 1.30)]


def rounded_path(pts, r=0.42, steps=6):
    n = len(pts)
    out = []
    for i in range(n):
        p0, p1, p2 = V(*pts[i - 1], 0), V(*pts[i], 0), V(*pts[(i + 1) % n], 0)
        a = p1 + (p0 - p1).normalized() * min(r, (p0 - p1).length / 2)
        b = p1 + (p2 - p1).normalized() * min(r, (p2 - p1).length / 2)
        for k in range(steps + 1):
            t = k / steps
            q = a * (1 - t) ** 2 + p1 * 2 * t * (1 - t) + b * t * t
            out.append((q.x, q.y))
    return out


def densify(pts, step=0.02):
    out = []
    n = len(pts)
    for i in range(n):
        a, b = V(*pts[i], 0), V(*pts[(i + 1) % n], 0)
        d = (b - a).length
        m = max(1, int(d / step))
        for k in range(m):
            q = a.lerp(b, k / m)
            out.append((q.x, q.y))
    return out


class Loop:
    """Closed polyline with arc-length lookup: point, tangent angle, outward normal."""

    def __init__(self, pts):
        self.p = [V(*q) for q in pts]
        self.s = [0.0]
        for i in range(len(self.p)):
            self.s.append(self.s[-1] + (self.p[(i + 1) % len(self.p)] - self.p[i]).length)
        self.len = self.s[-1]

    def at(self, s):
        s %= self.len
        lo, hi = 0, len(self.p)
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if self.s[mid] <= s:
                lo = mid
            else:
                hi = mid
        a, b = self.p[lo], self.p[(lo + 1) % len(self.p)]
        f = (s - self.s[lo]) / max(1e-9, self.s[lo + 1] - self.s[lo])
        t = (b - a).normalized()
        return a.lerp(b, f), t

    def frame(self, s, off=0.0):
        p, t = self.at(s)
        n = Vector((-t.y, t.x))
        return p + n * off, math.atan2(t.y, t.x), n


def make_materials():
    def m(key, rgb, **kw):
        rough = kw.pop('rough', 0.9)
        met = kw.pop('metal', 0.0)
        return L.make_material('M_' + key, L.make_texture('t_' + key, rgb, TEXD, **kw), roughness=rough, metallic=met)
    return {
        'hull': m('mk4hull', (104, 106, 88), pattern='metal', grime=0.85, mud=0.85, streak=0.7, seed=61, wear=0.5, panel_lines=4),
        'track': m('mk4track', (88, 74, 62), pattern='metal', grime=0.9, mud=0.9, seed=62, wear=0.6),
        'steel': m('mk4steel', (78, 78, 74), pattern='metal', grime=0.7, mud=0.2, seed=63, wear=0.5, rough=0.5, metal=0.6),
        'wood': m('mk4wood', (112, 84, 58), pattern='wood', grime=0.8, mud=0.5, seed=64),
        'slit': m('mk4slit', (28, 28, 26), pattern=None, grime=0.3, mud=0.0, seed=65),
        'brass': m('mk4brass', (140, 116, 70), pattern='metal', grime=0.6, seed=66, metal=0.6),
    }


def rivets(mb, mat, p0, p1, n, nrm, size=0.045):
    p0, p1, nrm = V(p0), V(p1), V(nrm)
    for i in range(n):
        c = p0.lerp(p1, (i + 0.5) / n) + nrm * 0.012
        mb.box(c, (size, size, size) if abs(nrm.x) < 0.5 else (size * 0.6, size, size), mat)


class Tank:
    def __init__(self, variant):
        self.variant = variant
        L.reset_scene()
        self.col = L.collection('MarkIV_' + variant)
        self.M = make_materials()
        self.parts = []          # (object, bone)
        self.hierarchy = {}      # bone -> (parent, head, tail)
        self.order = []

    # ---- bones ----
    def bone(self, name, head, parent='Hull', length=0.12):
        self.hierarchy[name] = (parent, V(head), V(head) + V(0, length, 0))
        self.order.append(name)

    def part(self, name, bone):
        mb = L.MeshBuilder(name)
        return mb, bone

    def commit(self, mb, bone):
        ob = mb.build(self.col)
        self.parts.append((ob, bone))
        return ob


def build(variant, preview=False):
    T = Tank(variant)
    M = T.M
    male = variant == 'Male'
    T.bone('Hull', (0, 0, 1.0), parent=None, length=0.5)
    path = Loop(densify(rounded_path(CORNERS)))
    nplates = int(round(path.len / PITCH))
    pitch = path.len / nplates
    print(f'{variant}: path length {path.len:.2f} m, {nplates} plates/side, pitch {pitch:.3f}')

    # ------------------------------------------------------------------ hull
    mb, bn = T.part('Hull', 'Hull')
    mb.polygon_prism([(-3.35, 0.55), (-3.35, 1.80), (-2.90, 1.95), (2.40, 1.95), (3.40, 1.35), (3.40, 0.55)], -HULL_HW, HULL_HW, M['hull'], plane='YZ')
    # cab (driver / commander) on the front roof, top at z = 2.49
    mb.polygon_prism([(0.95, 1.95), (0.95, 2.43), (2.55, 2.43), (2.80, 2.15), (2.80, 1.95)], -0.60, 0.60, M['hull'], plane='YZ')
    for sx in (-0.34, 0.0, 0.34):                                    # front visor slits
        mb.box((sx, 2.805, 2.30), (0.20, 0.03, 0.050), M['slit'])
    for sg in (-1, 1):
        for yy in (1.45, 2.05):
            mb.box((sg * 0.605, yy, 2.28), (0.03, 0.16, 0.05), M['slit'])  # side visors
    # roof rails + roof stiffeners, engine deck vents
    for sx in (-0.5, 0.5):
        mb.box((sx, -1.2, 2.00), (0.09, 4.3, 0.06), M['steel'])
    for yy in (-3.0, -2.4, -1.8):
        mb.box((0, yy, 1.97), (1.6, 0.12, 0.03), M['steel'])
    # rear plate details + engine access, side armour rivet rows
    mb.box((0, -3.36, 1.20), (1.60, 0.04, 1.00), M['hull'])
    for sg in (-1, 1):
        for z in (0.70, 1.00, 1.30, 1.60, 1.88):
            rivets(mb, M['steel'], (sg * (HULL_HW + 0.002), -3.2, z), (sg * (HULL_HW + 0.002), 3.2, z), 36, (sg, 0, 0))
    for z in (0.70, 1.00, 1.30, 1.60):
        rivets(mb, M['steel'], (-0.95, -3.37, z), (0.95, -3.37, z), 16, (0, -1, 0))
    # grab rails and tow-rope eyes at the front, headlamp-free nose plate
    mb.box((0, 3.42, 0.95), (1.9, 0.06, 0.50), M['hull'])
    for sg in (-1, 1):
        mb.cylinder((sg * 0.7, 3.46, 0.90), (sg * 0.7, 3.62, 0.90), 0.05, 0.05, M['steel'], segs=8)
    T.commit(mb, bn)

    # ------------------------------------------------------------------ track frames, rollers, sprockets, idlers (per side)
    spr_c = V(-3.15, 0.62)
    for sg, side in ((-1, 'L'), (1, 'R')):
        xin, xout = (TRK_X0, TRK_X1)
        mb, bn = T.part(f'Frame_{side}', 'Hull')
        xs0, xs1 = sorted((sg * xin, sg * xout))
        n = len(path.p)
        step = 6
        for i in range(0, n, step):
            q0, ang, nrm = path.frame(path.s[i], -0.19)
            q1, _, _ = path.frame(path.s[(i + step) % n], -0.19)
            d = (q1 - q0)
            if d.length < 1e-4:
                continue
            c = (q0 + q1) / 2
            mb.box(((xs0 + xs1) / 2, c.x, c.y), (xout - xin - 0.04, d.length + 0.01, 0.30), M['hull'], rot=(math.atan2(d.y, d.x), 0, 0))
        for yy in (2.6, 1.7, 0.8, -0.1, -1.0, -1.9):   # bogie roller covers on the outer face
            ox = sg * (xout + 0.012)
            mb.cylinder((ox, yy, 0.17), (ox + sg * 0.03, yy, 0.17), 0.14, 0.14, M['steel'], segs=14)
            for k in range(6):
                a = k * math.pi / 3
                mb.box((ox + sg * 0.035, yy + 0.09 * math.cos(a), 0.17 + 0.09 * math.sin(a)), (0.02, 0.02, 0.02), M['steel'])
        T.commit(mb, bn)
        # sprocket (animated) + idler
        T.bone(f'Sprocket_{side}', (sg * (xout + 0.03), spr_c.x, spr_c.y), parent='Hull')
        mb, bn = T.part(f'Sprocket_{side}', f'Sprocket_{side}')
        ox = sg * (xout + 0.03)
        mb.cylinder((ox, spr_c.x, spr_c.y), (ox + sg * 0.05, spr_c.x, spr_c.y), 0.38, 0.38, M['steel'], segs=18)
        mb.cylinder((ox + sg * 0.05, spr_c.x, spr_c.y), (ox + sg * 0.08, spr_c.x, spr_c.y), 0.10, 0.10, M['steel'], segs=10)
        for k in range(8):
            a = k * math.pi / 4
            mb.box((ox + sg * 0.065, spr_c.x + 0.30 * math.cos(a), spr_c.y + 0.30 * math.sin(a)), (0.03, 0.09, 0.09), M['hull'], rot=(a, 0, 0))
            mb.box((ox + sg * 0.05, spr_c.x + 0.19 * math.cos(a), spr_c.y + 0.19 * math.sin(a)), (0.02, 0.05, 0.22), M['steel'], rot=(a + math.pi / 2, 0, 0))
        T.commit(mb, bn)

    # ------------------------------------------------------------------ track plates (animated, one bone each)
    plate_rest = {}
    for sg, side in ((-1, 'L'), (1, 'R')):
        mb, _ = T.part(f'Tracks_{side}', 'Hull')
        x_c = sg * (TRK_X0 + TRK_X1) / 2
        weights = {}
        for k in range(nplates):
            s = k * pitch
            q, ang, nrm = path.frame(s, -PLATE_T)
            plate_rest[(side, k)] = (q, ang)
            bname = f'Plate_{side}{k:02d}'
            T.bone(bname, (x_c, q.x, q.y), parent='Hull', length=0.05)
            v0 = len(mb.bm.verts)
            mb.box((0, 0, 0), (0.52, pitch - 0.004, 0.045), M['track'])
            mb.box((0, 0, 0.032), (0.50, 0.030, 0.028), M['track'])           # grouser bar
            mb.box((sg * 0.0, 0.0, -0.034), (0.40, 0.10, 0.025), M['steel'])   # inner drive pad
            mb.bm.verts.ensure_lookup_table()
            xf = Vector((x_c, q.x, q.y))
            rot = Euler((ang, 0, 0))
            for v in mb.bm.verts[v0:]:
                v.co = (rot.to_matrix() @ v.co) + xf
            weights[bname] = list(range(v0, len(mb.bm.verts)))
        ob = mb.build(T.col)
        # map vertex indices (remove_doubles may merge: rebuild groups by nearest plate bone head)
        T.parts.append((ob, ('PLATES', side)))
    # ------------------------------------------------------------------ sponsons, guns, doors
    for sg, side in ((-1, 'L'), (1, 'R')):
        if male:
            outline = [(HULL_HW, 0.55), (HULL_HW, 1.58), (1.80, 1.58), (2.06, 1.36), (2.06, 0.90), (1.62, 0.55)]
        else:
            outline = [(HULL_HW, 0.98), (HULL_HW, 1.58), (1.84, 1.58), (1.84, 0.98)]
        T.bone(f'Sponson_{side}', (sg * 1.55, 0.6, 1.0), parent='Hull')
        mb, bn = T.part(f'Sponson_{side}', f'Sponson_{side}')
        pts = [(sg * a, b) for a, b in outline]
        mb.polygon_prism(pts, -0.30, 1.35, M['hull'], plane='XZ')
        for z in ((0.70, 1.00, 1.30, 1.50) if male else (1.10, 1.30, 1.50)):
            rivets(mb, M['steel'], (sg * 1.5, -0.28, z), (sg * 1.9, -0.28, z), 5, (0, -1, 0))
            rivets(mb, M['steel'], (sg * 1.5, 1.37, z), (sg * 1.9, 1.37, z), 5, (0, 1, 0))
        T.commit(mb, bn)
        if male:                      # 6-pounder: mantlet block, barrel, recuperator, shield
            gx, gy, gz = sg * 1.75, 1.35, 1.06
            T.bone(f'Gun_{side}', (gx, gy, gz), parent=f'Sponson_{side}')
            mb, bn = T.part(f'Gun_{side}', f'Gun_{side}')
            mb.box((gx, gy + 0.02, gz), (0.30, 0.10, 0.30), M['steel'])
            mb.cylinder((gx, gy, gz), (gx, gy + 0.95, gz), 0.040, 0.033, M['steel'], segs=12, flat=False)
            mb.cylinder((gx, gy + 0.05, gz + 0.075), (gx, gy + 0.60, gz + 0.075), 0.026, 0.026, M['steel'], segs=8, flat=False)
            mb.cylinder((gx, gy + 0.93, gz), (gx, gy + 0.99, gz), 0.045, 0.045, M['steel'], segs=10, flat=False)
            mb.box((gx, gy - 0.20, gz), (0.12, 0.34, 0.14), M['steel'])    # breech
            T.commit(mb, bn)
        else:                         # two Lewis guns per sponson: ball mount, perforated jacket, pan magazine
            for idx, dz in ((1, 0.0), (2, 0.0)):
                gx = sg * (1.58 if idx == 1 else 1.82)
                gy, gz = (1.37, 1.30) if idx == 1 else (1.37, 1.30)
                if idx == 2:
                    gx, gy, gz = sg * 1.80, 1.37, 1.30
                    gx = sg * 1.80
                    gx = sg * 1.80
                nm = f'Gun_{side}' if idx == 1 else f'Gun_{side}2'
                gxx = sg * (1.58 if idx == 1 else 1.82)
                T.bone(nm, (gxx, gy, gz), parent=f'Sponson_{side}')
                mb, bn = T.part(nm, nm)
                mb.cylinder((gxx, gy - 0.02, gz), (gxx, gy + 0.05, gz), 0.075, 0.075, M['steel'], segs=12, flat=False)
                mb.cylinder((gxx, gy + 0.05, gz), (gxx, gy + 0.62, gz), 0.035, 0.035, M['steel'], segs=12, flat=False)
                mb.cylinder((gxx, gy + 0.62, gz), (gxx, gy + 0.80, gz), 0.011, 0.011, M['steel'], segs=8, flat=False)
                mb.cylinder((gxx, gy - 0.18, gz + 0.12), (gxx, gy - 0.18 + 0.035, gz + 0.12), 0.095, 0.095, M['steel'], segs=14, flat=False)  # pan
                mb.box((gxx, gy - 0.20, gz), (0.05, 0.22, 0.10), M['steel'])
                T.commit(mb, bn)
        if not male:                  # large door under the half-height sponson (hinged along Y at the lower edge)
            T.bone(f'Sponson_Door_{side}', (sg * 1.84, 0.6, 0.55), parent=f'Sponson_{side}')
            mb, bn = T.part(f'Sponson_Door_{side}', f'Sponson_Door_{side}')
            mb.box((sg * 1.84, 0.52, 0.76), (0.04, 1.30, 0.44), M['hull'])
            for z in (0.62, 0.90):
                rivets(mb, M['steel'], (sg * 1.86, 0.0, z), (sg * 1.86, 1.04, z), 6, (sg, 0, 0))
            mb.box((sg * 1.87, 0.52, 0.80), (0.03, 0.14, 0.05), M['steel'])
            T.commit(mb, bn)

    # ------------------------------------------------------------------ hatches, rear door, front/rear Lewis, roof gear
    for sg, side in ((-1, 'L'), (1, 'R')):
        T.bone(f'Hatch_Cab_{side}', (sg * 0.60, 1.75, 2.43), parent='Hull')
        mb, bn = T.part(f'Hatch_Cab_{side}', f'Hatch_Cab_{side}')
        mb.box((sg * 0.34, 1.75, 2.45), (0.50, 0.56, 0.04), M['hull'])
        mb.box((sg * 0.34, 1.75, 2.48), (0.18, 0.18, 0.02), M['steel'])
        rivets(mb, M['steel'], (sg * 0.12, 1.52, 2.465), (sg * 0.56, 1.52, 2.465), 4, (0, 0, 1), size=0.03)
        T.commit(mb, bn)
    T.bone('Door_Rear', (-0.38, -3.40, 0.62), parent='Hull')
    mb, bn = T.part('Door_Rear', 'Door_Rear')
    mb.box((0.0, -3.41, 1.10), (0.76, 0.04, 0.96), M['hull'])
    for z in (0.75, 1.10, 1.45):
        mb.box((0.30, -3.44, z), (0.08, 0.03, 0.05), M['steel'])
    T.commit(mb, bn)
    T.bone('Lewis_Front', (0, 2.82, 2.20), parent='Hull')
    mb, bn = T.part('Lewis_Front', 'Lewis_Front')
    mb.cylinder((0, 2.80, 2.20), (0, 2.88, 2.20), 0.08, 0.08, M['steel'], segs=12, flat=False)
    mb.cylinder((0, 2.88, 2.20), (0, 3.45, 2.20), 0.034, 0.034, M['steel'], segs=12, flat=False)
    mb.cylinder((0, 3.45, 2.20), (0, 3.60, 2.20), 0.011, 0.011, M['steel'], segs=8, flat=False)
    T.commit(mb, bn)
    if male:                          # rear side-port Lewis guns
        for sg, side in ((-1, 'L'), (1, 'R')):
            T.bone(f'Lewis_Rear_{side}', (sg * 1.0, -1.5, 1.2), parent='Hull')
            mb, bn = T.part(f'Lewis_Rear_{side}', f'Lewis_Rear_{side}')
            mb.cylinder((sg * 1.0, -1.5, 1.2), (sg * 1.0, -0.8, 1.2), 0.032, 0.032, M['steel'], segs=10, flat=False)
            mb.cylinder((sg * 1.0, -1.5, 1.2), (sg * 1.0, -1.44, 1.2), 0.07, 0.07, M['steel'], segs=10, flat=False)
            T.commit(mb, bn)
    # unditching beam on roof rails (detachable), exhaust silencer, grenade screen
    T.bone('Beam', (0, -1.2, 2.17), parent='Hull')
    mb, bn = T.part('Unditching_Beam', 'Beam')
    mb.box((0, -1.2, 2.17), (3.50, 0.24, 0.24), M['wood'])
    for sx in (-1.0, -0.5, 0.5, 1.0):
        mb.box((sx, -1.2, 2.17), (0.04, 0.27, 0.27), M['steel'])
    for sg in (-1, 1):
        mb.box((sg * 1.76, -1.2, 2.17), (0.05, 0.26, 0.26), M['steel'])
    T.commit(mb, bn)
    T.bone('Exhaust', (0, -3.1, 2.15), parent='Hull')
    mb, bn = T.part('Exhaust', 'Exhaust')
    mb.cylinder((0, -3.15, 2.15), (0, -1.60, 2.15), 0.16, 0.16, M['steel'], segs=14, flat=False)
    for yy in (-3.0, -2.6, -2.2, -1.8):
        mb.cylinder((0, yy - 0.02, 2.15), (0, yy + 0.02, 2.15), 0.175, 0.175, M['steel'], segs=14, flat=False)
    mb.cylinder((0, -3.15, 2.05), (0, -3.15, 1.85), 0.06, 0.06, M['steel'], segs=8, flat=False)
    T.commit(mb, bn)
    T.bone('Grenade_Screen', (0, 0, 2.25), parent='Hull')
    mb, bn = T.part('Grenade_Screen', 'Grenade_Screen')
    for sx in (-0.9, -0.6, -0.3, 0.3, 0.6, 0.9):
        mb.box((sx, -1.2, 2.40), (0.015, 4.0, 0.015), M['steel'])
    for yy in (-3.0, -2.4, -1.8, -1.2, -0.6, 0.0, 0.6):
        mb.box((0, yy, 2.40), (1.9, 0.015, 0.015), M['steel'])
    for sx in (-0.95, 0.95):
        for yy in (-3.0, 0.6):
            mb.box((sx, yy, 2.20), (0.02, 0.02, 0.40), M['steel'])
    T.commit(mb, bn)

    # ------------------------------------------------------------------ assemble: armature, skinning
    arm_data = bpy.data.armatures.new('MarkIV_Rig')
    arm = bpy.data.objects.new('MarkIV_Rig', arm_data)
    T.col.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for name in T.order:
        par, head, tail = T.hierarchy[name]
        b = arm_data.edit_bones.new(name)
        b.head, b.tail, b.roll = head, tail, 0.0
        eb[name] = b
    for name in T.order:
        par = T.hierarchy[name][0]
        if par:
            eb[name].parent = eb[par]
    bpy.ops.object.mode_set(mode='OBJECT')
    objs = []
    for ob, bone in T.parts:
        if isinstance(bone, tuple):          # plates: group by nearest plate bone
            side = bone[1]
            heads = {n: T.hierarchy[n][1] for n in T.order if n.startswith(f'Plate_{side}')}
            groups = {}
            for v in ob.data.vertices:
                best = min(heads, key=lambda n: (heads[n] - v.co).length_squared)
                groups.setdefault(best, []).append(v.index)
            for n, idx in groups.items():
                ob.vertex_groups.new(name=n).add(idx, 1.0, 'REPLACE')
        else:
            vg = ob.vertex_groups.new(name=bone)
            vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
        mod = ob.modifiers.new('Armature', 'ARMATURE')
        mod.object = arm
        ob.parent = arm
        objs.append(ob)
    # colliders + sockets
    cols = [L.collision_box('COL_Hull', (0, 0, 1.2), (2.0, 6.8, 1.9), parent=arm, col=T.col)]
    for sg, side in ((-1, 'L'), (1, 'R')):
        cols.append(L.collision_box(f'COL_Track_{side}', (sg * 1.31, 0, 1.03), (0.52, 8.1, 2.06), parent=arm, col=T.col))
        cols.append(L.collision_box(f'COL_Sponson_{side}', (sg * 1.55, 0.6, 1.1), (1.1, 1.7, 1.0), parent=arm, col=T.col))
    att = []
    for n, p in (('ATT_Muzzle_L', (-1.75, 2.35, 1.06)), ('ATT_Muzzle_R', (1.75, 2.35, 1.06)), ('ATT_Muzzle_Front', (0, 3.60, 2.20)),
                 ('ATT_Exhaust', (0, -3.15, 2.15)), ('ATT_Engine_Smoke', (0, -2.2, 2.0)), ('ATT_Driver', (0.3, 1.9, 2.1)),
                 ('ATT_Commander', (-0.3, 1.9, 2.1)), ('ATT_Camera_Chase', (0, -9.0, 4.0)), ('ATT_Dust_L', (-1.31, -3.5, 0.1)),
                 ('ATT_Dust_R', (1.31, -3.5, 0.1)), ('ATT_Hit_Fire_Fuel', (0, -3.0, 1.4)), ('ATT_Shell_Eject_L', (-1.5, 0.6, 1.0)),
                 ('ATT_Shell_Eject_R', (1.5, 0.6, 1.0))):
        att.append(L.empty(n, p, parent=arm, col=T.col))
    bpy.context.view_layer.update()
    L.bake_vertex_ao(objs, samples=10, max_dist=0.5, strength=0.8)

    # ------------------------------------------------------------------ animation (30 fps)
    arm.animation_data_create()
    for pb in arm.pose.bones:
        pb.rotation_mode = 'XYZ'
    names = [b.name for b in arm.pose.bones]

    def reset():
        for pb in arm.pose.bones:
            pb.rotation_euler = (0, 0, 0)
            pb.location = (0, 0, 0)

    def new_action(name, end):
        a = bpy.data.actions.new(name)
        arm.animation_data.action = a
        a.frame_start, a.frame_end = 0, end
        reset()
        return a

    def kb(name, frame, loc=None, rot=None):
        pb = arm.pose.bones[name]
        if loc is not None:
            pb.location = loc
            pb.keyframe_insert('location', frame=frame)
        if rot is not None:
            pb.rotation_euler = rot
            pb.keyframe_insert('rotation_euler', frame=frame)

    def track_clip(name, sides, nfr=12, scale=1.0):
        new_action(name, nfr)
        for f in range(nfr + 1):
            t = pitch * f / nfr * scale
            for side in sides:
                for k in range(nplates):
                    q0, a0 = plate_rest[(side, k)]
                    q, ang, _ = path.frame(k * pitch + t, -PLATE_T)
                    d = ang - a0
                    d = (d + math.pi) % (2 * math.pi) - math.pi
                    kb(f'Plate_{side}{k:02d}', f, loc=(0, q.x - q0.x, q.y - q0.y), rot=(d, 0, 0))
                kb(f'Sprocket_{side}', f, rot=(-(t / 0.38), 0, 0))     # sprocket turns with the track (bottom run moves -Y)
    track_clip('Track_Drive', ('L', 'R'))
    track_clip('Track_L', ('L',))
    track_clip('Track_R', ('R',))
    # hatches / doors
    new_action('Hatches_Open', 30)
    for f, k in ((0, 0.0), (20, 1.0), (30, 1.0)):
        kb('Hatch_Cab_L', f, rot=(0, RAD(-100) * k, 0))
        kb('Hatch_Cab_R', f, rot=(0, RAD(100) * k, 0))
        kb('Door_Rear', f, rot=(0, 0, RAD(-105) * k))
        if not male:
            kb('Sponson_Door_L', f, rot=(0, RAD(85) * k, 0))
            kb('Sponson_Door_R', f, rot=(0, RAD(-85) * k, 0))
    new_action('Hatches_Close', 30)
    for f, k in ((0, 1.0), (20, 0.0), (30, 0.0)):
        kb('Hatch_Cab_L', f, rot=(0, RAD(-100) * k, 0))
        kb('Hatch_Cab_R', f, rot=(0, RAD(100) * k, 0))
        kb('Door_Rear', f, rot=(0, 0, RAD(-105) * k))
        if not male:
            kb('Sponson_Door_L', f, rot=(0, RAD(85) * k, 0))
            kb('Sponson_Door_R', f, rot=(0, RAD(-85) * k, 0))
    guns = ['Gun_L', 'Gun_R'] + ([] if male else ['Gun_L2', 'Gun_R2'])
    new_action('Gun_Recoil', 20)
    for f, k in ((0, 0.0), (2, 1.0), (10, 0.3), (20, 0.0)):
        for g in guns:
            kb(g, f, loc=(0, -0.22 * k if male else -0.03 * k, 0))
    new_action('Gun_Traverse', 60)
    for f, yaw, pit in ((0, 0, 0), (15, 12, 4), (30, 0, 8), (45, -12, 0), (60, 0, 0)):
        for g in guns:
            kb(g, f, rot=(RAD(pit), 0, RAD(yaw)))
    new_action('Engine_Idle', 12)
    for f, a in ((0, 0.0), (3, 0.25), (6, 0.0), (9, -0.25), (12, 0.0)):
        kb('Hull', f, loc=(0, 0, 0.004 * (1 if f % 6 == 3 else 0)), rot=(RAD(0.12 * a * 4), RAD(0.10 * a * 4), 0))
    arm.animation_data.action = None
    reset()
    meshes = objs
    tris = L.triangle_count(meshes)
    print(f'{variant}: parts {len(meshes)} bones {len(names)} TRIANGLES {tris}')
    fbx = os.path.join(OUT, f'Mark_IV_{variant}.fbx')
    L.export_fbx(fbx, [arm] + meshes + att + cols, with_anim=True)
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    print(f'{variant}: BOUNDS x(width) {mx.x - mn.x:.3f} y(length) {mx.y - mn.y:.3f} z(height) {mx.z - mn.z:.3f}')
    if preview:
        for c in cols:
            c.hide_render = True
        os.makedirs(os.path.join(OUT, 'previews'), exist_ok=True)
        L.render_preview(os.path.join(OUT, 'previews', f'mk4_{variant.lower()}.png'), meshes, size=(900, 520),
                         views=(('q34', (0.9, 0.8, 0.35)), ('side', (1.0, 0.0, 0.1)), ('top', (0.0, 0.1, 1.0)), ('rear', (0.5, -1.0, 0.3))), dist_mult=2.7)


if __name__ == '__main__':
    os.makedirs(TEXD, exist_ok=True)
    pv = '--preview' in sys.argv
    for v in ('Male', 'Female'):
        build(v, pv)
