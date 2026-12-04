"""Shared Blender (bpy) helpers for the WWI low-poly PS1-style asset pipeline.

Conventions (see ../README.md):
  * 1 Blender unit = 1 metre, real-world dimensions.
  * Blender is Z-up / -Y forward; FBX is exported for Unity (Y-up, +Z forward).
    Models are built with the NOSE / front pointing along +Y in Blender
    (which becomes +Z forward in Unity), up = +Z (Unity +Y), model right = +X.
  * Textures are small (256x256) and must be imported in Unity with Filter Mode = Point.
  * Ambient occlusion is baked into the vertex colour attribute "AO" (white = open,
    dark = occluded); the material multiplies it with the albedo texture.
"""
import math
import os
import random

import bpy  # must be imported first: it registers bmesh / mathutils
import bmesh
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageFilter

TEX_SIZE = 256


# --------------------------------------------------------------------------- scene
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    sc.render.fps = 30
    return sc


def collection(name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


# --------------------------------------------------------------------------- textures
def _noise(rng, size, scale):
    """Tileable-ish value noise in [0,1], size x size."""
    n = max(2, size // scale)
    small = rng.random((n, n)).astype(np.float32)
    img = Image.fromarray((small * 255).astype(np.uint8)).resize((size, size), Image.BICUBIC)
    return np.asarray(img, dtype=np.float32) / 255.0


def make_texture(name, base_rgb, outdir, grime=0.5, mud=0.0, streak=0.0, pattern=None,
                 seed=1, wear=0.3, panel_lines=0):
    """Generate a muted, grimy, 256x256 PS1-style albedo texture and save it as PNG.

    base_rgb : (r,g,b) 0-255 base colour (already desaturated by the caller)
    grime    : 0..1 general dirt amount (darkening noise)
    mud      : 0..1 mud splatter at the lower part of the texture (v small = bottom)
    streak   : 0..1 vertical weathering streaks
    pattern  : None | 'lozenge' | 'plywood' | 'canvas' | 'metal' | 'wood'
    """
    os.makedirs(outdir, exist_ok=True)
    rng = np.random.default_rng(seed)
    s = TEX_SIZE
    base = np.zeros((s, s, 3), np.float32) + np.array(base_rgb, np.float32) / 255.0

    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    if pattern == 'canvas':
        weave = 0.5 + 0.5 * np.sin(xx * 1.9) * np.sin(yy * 1.9)
        base *= (0.93 + 0.07 * weave)[..., None]
    elif pattern == 'plywood':
        grain = _noise(rng, s, 2) * 0.5 + 0.5 * np.sin(yy * 0.35 + _noise(rng, s, 16) * 6)
        base *= (0.85 + 0.15 * grain)[..., None]
    elif pattern == 'wood':
        grain = 0.5 + 0.5 * np.sin(xx * 0.45 + _noise(rng, s, 24) * 8)
        base *= (0.8 + 0.2 * grain)[..., None]
    elif pattern == 'metal':
        brushed = _noise(rng, s, 1)
        brushed = np.asarray(Image.fromarray((brushed * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(2)), np.float32) / 255
        base *= (0.88 + 0.12 * brushed)[..., None]
    elif pattern in ('brick', 'stone'):
        # running-bond brick (course 16 px high, brick 32 px wide) or irregular rubble stone, with dark mortar joints
        ch, bw = (16, 32) if pattern == 'brick' else (24, 44)
        tone = np.zeros((s, s), np.float32)
        mortar = np.zeros((s, s), np.float32)
        for row in range(0, s, ch):
            off = (bw // 2) * ((row // ch) % 2)
            wv = 0 if pattern == 'brick' else rng.integers(-6, 7)
            for cx in range(-off, s, bw + wv if pattern == 'stone' else bw):
                x0, x1 = max(cx, 0), min(cx + bw, s)
                if x1 <= x0:
                    continue
                tone[row:row + ch, x0:x1] = rng.uniform(0.78, 1.08)
                mortar[row:row + 1, x0:x1] = 1
                mortar[row:row + ch, x0:x0 + 1] = 1
        base *= tone[..., None]
        base = np.where(mortar[..., None] > 0, base * 0.55 + 0.12, base)
    elif pattern == 'lozenge':
        # Printed lozenge (hexagon-ish) camouflage fabric, five muted colours.
        cols = np.array([(112, 120, 92), (96, 108, 112), (140, 128, 96), (118, 100, 108), (88, 100, 80)],
                        np.float32) / 255.0
        cell = 32
        for cy in range(0, s, cell):
            for cx in range(0, s, cell):
                c = cols[rng.integers(0, len(cols))]
                # diamond shaped lozenge inside each cell
                dx = np.abs(xx[cy:cy + cell, cx:cx + cell] - (cx + cell / 2)) / (cell / 2)
                dy = np.abs(yy[cy:cy + cell, cx:cx + cell] - (cy + cell / 2)) / (cell / 2)
                m = ((dx + dy) <= 1.0)[..., None]
                base[cy:cy + cell, cx:cx + cell] = np.where(m, c, base[cy:cy + cell, cx:cx + cell] * 0.8)

    # panel lines (sheet metal / ply seams)
    for i in range(panel_lines):
        pos = int((i + 0.5) * s / max(panel_lines, 1))
        base[pos:pos + 1, :, :] *= 0.55
        base[:, pos:pos + 1, :] *= 0.7

    # generic grime = low freq darkening + speckle
    low = _noise(rng, s, 32)
    mid = _noise(rng, s, 8)
    spec = _noise(rng, s, 1)
    dirt = (0.55 * low + 0.35 * mid + 0.10 * spec)
    base *= (1.0 - grime * 0.55 * dirt)[..., None]

    # vertical streaks
    if streak > 0:
        st = _noise(rng, s, 4)[:1, :]
        st = np.repeat(st, s, axis=0)
        st = np.asarray(Image.fromarray((st * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)), np.float32) / 255
        base *= (1.0 - streak * 0.35 * st)[..., None]

    # mud: heavy at the bottom of the texture (v=0 is the image bottom in Blender, so image row s-1)
    if mud > 0:
        mud_col = np.array([66, 54, 40], np.float32) / 255.0
        h = (yy / s)  # 0 top row .. 1 bottom row
        threshold = 1.0 - mud * (0.15 + 0.75 * _noise(rng, s, 8))
        mask = (h > threshold)[..., None]
        splat = (_noise(rng, s, 3) > (1.0 - mud * 0.25))[..., None]
        base = np.where(mask | splat, base * 0.25 + mud_col * 0.75, base)

    # edge wear: light chipping
    if wear > 0:
        chips = (_noise(rng, s, 2) > (1.0 - wear * 0.18))[..., None]
        base = np.where(chips, base * 0.6 + np.array([0.45, 0.42, 0.38]) * 0.4, base)

    # keep it muted: pull saturation down ~20%, then quantise a bit for the retro feel
    grey = base.mean(axis=2, keepdims=True)
    base = grey + (base - grey) * 0.82
    base = np.clip(base, 0, 1)
    base = np.round(base * 31) / 31  # 5-bit per channel, PS1 style
    img = Image.fromarray((base * 255).astype(np.uint8), 'RGB')
    path = os.path.join(outdir, name + '.png')
    img.save(path)
    return path


# --------------------------------------------------------------------------- materials
def make_material(name, tex_path, roughness=0.9, metallic=0.0, emission=None, use_alpha=False):
    """Principled BSDF: albedo = Image(Closest) * VertexColor 'AO'. Point filtered for the PS1 look."""
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(tex_path, check_existing=True)
    tex.image.colorspace_settings.name = 'sRGB'
    tex.interpolation = 'Closest'
    attr = nt.nodes.new('ShaderNodeVertexColor')
    attr.layer_name = 'AO'
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    nt.links.new(tex.outputs['Color'], mix.inputs['A'])
    nt.links.new(attr.outputs['Color'], mix.inputs['B'])
    nt.links.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = metallic
    if emission is not None:
        bsdf.inputs['Emission Color'].default_value = (*emission, 1)
        bsdf.inputs['Emission Strength'].default_value = 1.0
    if use_alpha:
        nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
        mat.surface_render_method = 'DITHERED'
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    return mat


# --------------------------------------------------------------------------- mesh building
class MeshBuilder:
    """Collects geometry (verts / faces / per-face material slot / UVs) into one Blender mesh object."""

    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new('UVMap')
        self.mats = []  # material names by slot index

    def slot(self, mat):
        if mat.name not in self.mats:
            self.mats.append(mat.name)
        return self.mats.index(mat.name)

    # -- primitives -------------------------------------------------------------
    def _finish(self, geom_faces, mat, uvscale, matrix, flat=True):
        idx = self.slot(mat)
        for f in geom_faces:
            f.material_index = idx
            f.smooth = not flat
        return geom_faces

    def box(self, center, size, mat, rot=(0, 0, 0), uvscale=1.0, flat=True, taper=None):
        """Axis aligned (then rotated) box. size = (x,y,z) full extents."""
        m = Matrix.Translation(center) @ _euler(rot)
        res = bmesh.ops.create_cube(self.bm, size=1.0)
        verts = res['verts']
        for v in verts:
            v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        if taper:  # (tx, tz) end scale of the +Y end relative to -Y end
            for v in verts:
                t = (v.co.y / size[1]) + 0.5
                v.co.x *= 1 + (taper[0] - 1) * t
                v.co.z *= 1 + (taper[1] - 1) * t
        bmesh.ops.transform(self.bm, matrix=m, verts=verts)
        faces = list({f for v in verts for f in v.link_faces})
        self._uv_box(faces, uvscale)
        return self._finish(faces, mat, uvscale, m, flat)

    def cylinder(self, p0, p1, r0, r1, mat, segs=8, caps=True, flat=True, uvscale=1.0, scale_xz=(1.0, 1.0)):
        """Cone-frustum / cylinder from p0 to p1 (world coords)."""
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        length = d.length
        if length < 1e-6:
            return []
        res = bmesh.ops.create_cone(self.bm, cap_ends=caps, cap_tris=False, segments=segs,
                                    radius1=r0, radius2=r1, depth=length)
        verts = res['verts']
        for v in verts:
            v.co.x *= scale_xz[0]
            v.co.y *= scale_xz[1]
        rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        m = Matrix.Translation((p0 + p1) / 2) @ rot
        bmesh.ops.transform(self.bm, matrix=m, verts=verts)
        faces = list({f for v in verts for f in v.link_faces})
        self._uv_cyl(faces, verts, uvscale)
        return self._finish(faces, mat, uvscale, m, flat)

    def tube_ring_frame(self, rings, mat, flat=True, uvscale=1.0, close_ends=True, closed_ring=True,
                        double_sided=False):
        """Loft through a list of rings. Each ring = list of Vector (same vertex count).
        closed_ring=False lofts an open strip (no wrap-around face, no end caps).
        double_sided=True also adds the reversed faces (for thin panels seen from both sides)."""
        bm = self.bm
        rv = [[bm.verts.new(p) for p in ring] for ring in rings]
        faces = []
        n = len(rv[0])
        span = n if closed_ring else n - 1
        for a, b in zip(rv[:-1], rv[1:]):
            for i in range(span):
                j = (i + 1) % n
                try:
                    faces.append(bm.faces.new((a[i], a[j], b[j], b[i])))
                except ValueError:
                    pass
        if close_ends and closed_ring:
            for ring in (rv[0], rv[-1]):
                try:
                    faces.append(bm.faces.new(ring))
                except ValueError:
                    pass
        if closed_ring:
            bmesh.ops.recalc_face_normals(bm, faces=faces)
        if double_sided:
            faces += self._back_faces(faces)
        self._uv_planar_world(faces, uvscale)
        return self._finish(faces, mat, uvscale, None, flat)

    def _back_faces(self, faces):
        """Reversed copies of faces on duplicated vertices (BMesh refuses a second face on the same verts)."""
        out = []
        for f in list(faces):
            nv = [self.bm.verts.new(v.co) for v in reversed(f.verts)]
            try:
                out.append(self.bm.faces.new(nv))
            except ValueError:
                pass
        return out

    def quad(self, p0, p1, p2, p3, mat, uvscale=1.0, flat=True, double_sided=False):
        v = [self.bm.verts.new(p) for p in (p0, p1, p2, p3)]
        faces = [self.bm.faces.new(v)]
        if double_sided:
            faces += self._back_faces(faces)
        self._uv_planar_world(faces, uvscale)
        return self._finish(faces, mat, uvscale, None, flat)

    def polygon_prism(self, pts2d, z0, z1, mat, plane='XY', uvscale=1.0, flat=True):
        """Extrude a 2D outline (list of (a,b)) between two offsets along the plane normal.
        plane 'XY' extrudes along Z, 'XZ' along Y, 'YZ' along X."""
        bm = self.bm

        def P(a, b, c):
            if plane == 'XY':
                return Vector((a, b, c))
            if plane == 'XZ':
                return Vector((a, c, b))
            return Vector((c, a, b))

        lo = [bm.verts.new(P(a, b, z0)) for a, b in pts2d]
        hi = [bm.verts.new(P(a, b, z1)) for a, b in pts2d]
        faces = []
        n = len(pts2d)
        for i in range(n):
            j = (i + 1) % n
            faces.append(bm.faces.new((lo[i], lo[j], hi[j], hi[i])))
        faces.append(bm.faces.new(lo))
        faces.append(bm.faces.new(list(reversed(hi))))
        bmesh.ops.recalc_face_normals(bm, faces=faces)
        self._uv_planar_world(faces, uvscale)
        return self._finish(faces, mat, uvscale, None, flat)

    # -- UV helpers -------------------------------------------------------------
    def _uv_box(self, faces, scale):
        for f in faces:
            n = f.normal
            ax = max(range(3), key=lambda i: abs(n[i]))
            for l in f.loops:
                c = l.vert.co
                u, v = {0: (c.y, c.z), 1: (c.x, c.z), 2: (c.x, c.y)}[ax]
                l[self.uv].uv = (u * scale * 0.5 % 1.0 if False else u * scale * 0.5, v * scale * 0.5)

    def _uv_planar_world(self, faces, scale):
        for f in faces:
            n = f.normal
            ax = max(range(3), key=lambda i: abs(n[i]))
            for l in f.loops:
                c = l.vert.co
                u, v = {0: (c.y, c.z), 1: (c.x, c.z), 2: (c.x, c.y)}[ax]
                l[self.uv].uv = (u * scale * 0.5, v * scale * 0.5)

    def _uv_cyl(self, faces, verts, scale):
        for f in faces:
            for l in f.loops:
                c = l.vert.co
                ang = math.atan2(c.y, c.x) / (2 * math.pi) + 0.5
                l[self.uv].uv = (ang * scale, c.z * scale * 0.5)

    # -- output -----------------------------------------------------------------
    def build(self, col=None):
        mesh = bpy.data.meshes.new(self.name)
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-5)
        self.bm.normal_update()
        self.bm.to_mesh(mesh)
        self.bm.free()
        ob = bpy.data.objects.new(self.name, mesh)
        (col or bpy.context.scene.collection).objects.link(ob)
        for mn in self.mats:
            mesh.materials.append(bpy.data.materials[mn])
        mesh.update()
        return ob


def _euler(rot):
    from mathutils import Euler
    return Euler(rot, 'XYZ').to_matrix().to_4x4()


# --------------------------------------------------------------------------- vertex AO bake
def bake_vertex_ao(obs, samples=24, max_dist=0.8, strength=0.85, seed=3):
    """Per-vertex ambient occlusion by ray casting against all given objects (world space).
    Writes a byte-colour attribute 'AO' on each object (grey value)."""
    rng = random.Random(seed)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    # combined BVH of all objects
    verts, polys = [], []
    for ob in obs:
        me = ob.data
        base = len(verts)
        mw = ob.matrix_world
        verts += [mw @ v.co for v in me.vertices]
        polys += [[base + i for i in p.vertices] for p in me.polygons]
    bvh = BVHTree.FromPolygons(verts, polys, epsilon=0.0)
    dirs = []
    for _ in range(samples):  # cosine-weighted hemisphere in local frame (z up)
        u1, u2 = rng.random(), rng.random()
        r = math.sqrt(u1)
        th = 2 * math.pi * u2
        dirs.append(Vector((r * math.cos(th), r * math.sin(th), math.sqrt(max(0.0, 1 - u1)))))
    for ob in obs:
        me = ob.data
        mw = ob.matrix_world
        nmat = mw.to_3x3().inverted().transposed()
        # vertex normals averaged from faces
        vn = [Vector() for _ in me.vertices]
        for p in me.polygons:
            for vi in p.vertices:
                vn[vi] += p.normal
        attr = me.color_attributes.get('AO') or me.color_attributes.new('AO', 'BYTE_COLOR', 'CORNER')
        vao = []
        for vi, v in enumerate(me.vertices):
            n = (nmat @ vn[vi]).normalized() if vn[vi].length > 0 else Vector((0, 0, 1))
            o = mw @ v.co + n * 0.01
            t = n.cross(Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))).normalized()
            b = n.cross(t)
            hit = 0
            for d in dirs:
                wd = (t * d.x + b * d.y + n * d.z).normalized()
                loc, nor, idx, dist = bvh.ray_cast(o, wd, max_dist)
                if loc is not None:
                    hit += 1.0 - dist / max_dist
            occ = hit / samples
            # sky/ground factor: surfaces facing down are darker (mud / underside)
            sky = 0.5 + 0.5 * n.z
            vao.append(max(0.18, 1.0 - strength * occ) * (0.78 + 0.22 * sky))
        li = 0
        for p in me.polygons:
            for li_ in p.loop_indices:
                val = vao[me.loops[li_].vertex_index]
                attr.data[li_].color = (val, val, val, 1.0)
        me.color_attributes.active_color = attr
    return True


# --------------------------------------------------------------------------- misc scene helpers
def empty(name, loc, parent=None, size=0.1, kind='PLAIN_AXES', col=None):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = kind
    e.empty_display_size = size
    e.location = loc
    (col or bpy.context.scene.collection).objects.link(e)
    if parent is not None:
        e.parent = parent
        e.matrix_parent_inverse = parent.matrix_world.inverted()
    return e


def collision_box(name, center, size, parent=None, col=None):
    """A simple box collision mesh object, named so Unity users can strip/convert it."""
    mb = MeshBuilder(name)
    dummy = bpy.data.materials.get('_collider') or bpy.data.materials.new('_collider')
    mb.box(center, size, dummy)
    ob = mb.build(col)
    ob.display_type = 'WIRE'
    if parent is not None:
        ob.parent = parent
    return ob


def triangle_count(obs):
    n = 0
    for ob in obs:
        if ob.type != 'MESH':
            continue
        me = ob.data
        me.calc_loop_triangles()
        n += len(me.loop_triangles)
    return n


# --------------------------------------------------------------------------- export
def export_fbx(path, objects, with_anim=False, bake_anim=True):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.fbx(
        filepath=path,
        use_selection=True,
        global_scale=1.0,
        apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_ALL',
        axis_forward='-Z',
        axis_up='Y',
        bake_space_transform=True,
        object_types={'MESH', 'EMPTY', 'ARMATURE'},
        use_mesh_modifiers=True,
        mesh_smooth_type='FACE',
        use_custom_props=True,
        colors_type='SRGB',
        path_mode='STRIP',
        embed_textures=False,
        bake_anim=with_anim,
        bake_anim_use_all_actions=with_anim,
        bake_anim_use_nla_strips=False,
        bake_anim_simplify_factor=0.0,   # 1.0 dropped constant channels (lost non-rest constant poses); 0.0 keeps every bone's keys
        bake_anim_use_all_bones=False,   # each clip only keys the bones it animates (clips can layer in Unity)
        add_leaf_bones=False,
    )
    return path


def render_preview(path, objects, size=(960, 540), views=(('iso', (1, -1, 0.6)),), target=None,
                   dist_mult=2.7, light_energy=3.0):
    """Quick EEVEE preview PNG(s) for checking the look. Returns list of paths."""
    sc = bpy.context.scene
    # No GPU/EGL in the cloud container, so previews use Cycles on the CPU.
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 24
    sc.cycles.use_denoising = False
    sc.render.resolution_percentage = 100
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.image_settings.file_format = 'PNG'
    # bounds
    mn = Vector((1e9,) * 3)
    mx = Vector((-1e9,) * 3)
    for ob in objects:
        if ob.type != 'MESH':
            continue
        for c in ob.bound_box:
            w = ob.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))
    ctr = target or (mn + mx) / 2
    radius = (mx - mn).length / 2
    # world
    world = bpy.data.worlds.new('W') if not sc.world else sc.world
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.42, 0.45, 0.48, 1)
    bg.inputs['Strength'].default_value = 1.0
    sun = bpy.data.objects.get('PreviewSun')
    if not sun:
        sd = bpy.data.lights.new('PreviewSun', 'SUN')
        sd.energy = light_energy
        sun = bpy.data.objects.new('PreviewSun', sd)
        sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(50), 0, math.radians(35))
    cam = bpy.data.objects.get('PreviewCam')
    if not cam:
        cd = bpy.data.cameras.new('PreviewCam')
        cd.lens = 50
        cam = bpy.data.objects.new('PreviewCam', cd)
        sc.collection.objects.link(cam)
    sc.camera = cam
    outs = []
    for vname, vec in views:
        d = Vector(vec).normalized() * radius * dist_mult
        cam.location = ctr + d
        direction = ctr - cam.location
        cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
        p = path.replace('.png', f'_{vname}.png')
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        outs.append(p)
    return outs
