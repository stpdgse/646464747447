import bpy, math
from mathutils import Vector
def setup(engine="CYCLES", w=1600, h=900, samples=32):
    sc = bpy.context.scene
    sc.render.engine = engine
    sc.render.resolution_x = w; sc.render.resolution_y = h
    if engine == "CYCLES":
        sc.cycles.device = "CPU"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'AgX'
    wd = bpy.data.worlds.new("W"); wd.use_nodes = True
    sc.world = wd
    nt = wd.node_tree; bg = nt.nodes["Background"]
    try:
        sky = nt.nodes.new("ShaderNodeTexSky"); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_elevation = math.radians(38); sky.sun_rotation = math.radians(40); sky.sun_size = math.radians(1.2)
        nt.links.new(sky.outputs["Color"], bg.inputs["Color"]); bg.inputs[1].default_value = 0.12; sky.sun_intensity = 0.5
    except Exception as ex:
        print("sky failed", ex); bg.inputs[0].default_value = (0.82, 0.84, 0.88, 1); bg.inputs[1].default_value = 0.55
    for n, loc, e, col in (("fill", (-4, 3, 3), 60, (.85, .9, 1)), ("rim", (-2, -3, 2.5), 60, (1, 1, 1))):
        l = bpy.data.lights.new(n, 'AREA'); l.energy = e; l.size = 3; l.color = col
        o = bpy.data.objects.new(n, l); sc.collection.objects.link(o); o.location = loc
        d = Vector((0.5, 0, 0.35)) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    # shadow catcher floor
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0.6, 0, -0.0005))
    fl = bpy.context.object; fl.name = "floor"
    m = bpy.data.materials.new("floor"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.28, 0.25, 0.20, 1); fl.data.materials.append(m)
def cam(name, loc, target=(0.55, 0, 0.45), ortho=None, lens=60):
    sc = bpy.context.scene
    c = bpy.data.cameras.new(name); c.lens = lens
    if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho
    o = bpy.data.objects.new(name, c); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = o
    return o
def shot(path, loc, target=(0.55, 0, 0.45), ortho=None, lens=60):
    cam("cam", loc, target, ortho, lens)
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
