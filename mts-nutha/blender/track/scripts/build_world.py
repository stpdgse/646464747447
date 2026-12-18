"""Build the whole Muehlenring Nutha site: track surface, infield, tyre walls, fences, gate, bales, marshal posts, buildings, camp, parking, trees.
Local frame x = long axis; the World empty rotates it 27 deg north of east. Writes previews, export/track_surface.* and layout.json."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import _path
from lib import *; import render, random, tk_mats, tk_tyre, tk_props, tk_build, tk_camp, tk_misc, tk_track as T, tk_world as W
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "previews"); EXP = os.path.join(HERE, "..", "export")
ROT = math.radians(27.0)

def to_world(x, y, z=0.0):
    c, s = math.cos(ROT), math.sin(ROT); return (x * c - y * s, x * s + y * c, z)

def build(quality="full"):
    reset(); rng = random.Random(2025)
    world = bpy.data.objects.new("World", None); collection("World").objects.link(world); world.rotation_euler = (0, 0, ROT)
    P = W.Placer(world)
    # ---- ground ------------------------------------------------------------------
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -0.07)); g = bpy.context.object; g.name = "ground"; g.scale = (3000, 3000, 1); g.data.materials.append(tk_mats.grass()); g.parent = world
    surf = T.build_track(); surf.parent = world
    strip = T.build_strip(); strip.parent = world
    # infield: flat mown grass slightly raised patch so the strip and the edges read
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -0.012)); inf = bpy.context.object; inf.name = "infield_grass"; inf.scale = (T.LEN + 2 * (T.R - 5.3), 2 * (T.R - 5.3), 1); inf.data.materials.append(tk_mats.grass("InfieldGrass"))
    inf.parent = world; inf.hide_render = True   # ground already covers it; kept as a Unity detail-layer hint
    sl = T.start_line(sd=T.LEN / 2 + 12.0)
    for o in sl: o.parent = world
    # ---- templates ---------------------------------------------------------------
    walls = []
    for v in range(6):
        P.template(f"tyre_wall_{v}", (lambda v=v: tk_tyre.wall_segment(f"tw{v}", 2.4, 3, random.Random(100 + v), 0.5, lod=1)))
    P.template("tyre_stack_black", lambda: tk_tyre.stack("tsb", 3, random.Random(7), painted=False, lod=1))
    P.template("tyre_stack_white", lambda: tk_tyre.stack("tsw", 2, random.Random(8), painted=True, lod=1))
    for v in range(2): P.template(f"fence_{v}", (lambda v=v: tk_props.fence(f"fn{v}", 6.0, rng=random.Random(40 + v))))
    P.template("bale_square", lambda: tk_props.square_bale("bq", random.Random(3)))
    P.template("bale_round", lambda: tk_props.round_bale("br", random.Random(4)))
    P.template("ziel_gate", lambda: tk_props.ziel_gate("zg", 13.0))
    P.template("marshal_post", lambda: tk_props.marshal_post("mp"))
    P.template("flag_chequer", lambda: tk_props.flag("fc", "chequer", stick=2.4, size=(0.9, 0.65)))
    P.template("flag_yellow", lambda: tk_props.flag("fy", "yellow", stick=2.2, size=(0.9, 0.65), wave=0.08))
    # ---- helpers along the lap ---------------------------------------------------
    def edge(sd, off, outer=True):
        c, tg, _ = T.at(sd); nout = Vector((tg.y, -tg.x)); d = T.half_width(sd) + off
        return (c + nout * d) if outer else (c - nout * d), tg
    gate_x = 12.0
    keepout = [(gate_x, -T.R - 6.5), (gate_x, -T.R + 6.5)]
    def blocked(p, r=3.2): return any((p - Vector(k)).length < r for k in keepout)
    # ---- tyre wall: outer edge all round, 2.4 m pieces, gaps at gate posts ----------
    sd = 0.0; k = 0
    while sd < T.TOTAL - 1.0:
        p, tg = edge(sd + 1.2, 0.55); a = math.atan2(tg.y, tg.x)
        if not blocked(p):
            start = edge(sd, 0.55)[0]; nxt = edge(sd + 2.4, 0.55)[0]; ang = math.atan2(*(reversed((nxt - start)[:2]))) if False else math.atan2((nxt - start).y, (nxt - start).x)
            P.place(f"tyre_wall_{rng.randrange(6)}", (start.x, start.y), ang)
        sd += 2.4; k += 1
    # tyre stacks at the inner edge of both turns, every ~9 m (apex markers)
    for a, b in ((T.LEN, T.LEN + math.pi * T.R), (2 * T.LEN + math.pi * T.R, T.TOTAL)):
        s = a + 4.0
        while s < b - 3.0:
            p, tg = edge(s, 0.7, outer=False); P.place("tyre_stack_white" if rng.random() < 0.6 else "tyre_stack_black", (p.x, p.y), rng.uniform(0, 6.28)); s += 9.0
    # ---- fence behind the wall: 6 m panels ----------------------------------------
    sd = 0.0
    while sd < T.TOTAL - 1.0:
        start = edge(sd, 2.3)[0]; nxt = edge(sd + 6.0, 2.3)[0]; mid = edge(sd + 3.0, 2.3)[0]
        if not blocked(mid, 5.0): P.place(f"fence_{rng.randrange(2)}", (start.x, start.y), math.atan2((nxt - start).y, (nxt - start).x))
        sd += 6.0
    # ---- finish gate, hay-bale chicane, marshal posts and flags --------------------
    P.place("ziel_gate", (gate_x, -T.R), -math.pi / 2)
    chic_x = -22.0
    P.place("bale_square", (chic_x, -T.R + 1.6, 0.18), math.pi / 2); P.place("bale_square", (chic_x, -T.R + 1.6, 0.54), math.pi / 2 + 0.06)
    P.place("tyre_stack_white", (chic_x + 0.2, -T.R + 3.2)); P.place("tyre_stack_black", (chic_x + 8.0, -T.R - 2.6))
    P.place("bale_round", (T.LEN / 2 + 5, -T.R + 6.5, 0.62), 0.0)  # round bales infield
    for i, (sdm, side) in enumerate(((T.LEN + 18, 1), (T.LEN + 70, 1), (2 * T.LEN + math.pi * T.R + 18, 1), (2 * T.LEN + math.pi * T.R + 68, 1))):
        p, tg = edge(sdm, 6.0); P.place("marshal_post", (p.x, p.y), math.atan2(tg.y, tg.x) + math.pi / 2 + math.pi)
        q, _ = edge(sdm - 4.0, 3.4); P.place("flag_yellow" if i % 2 else "flag_chequer", (q.x, q.y), math.atan2(tg.y, tg.x) + 0.3)
    q, _ = edge(T.LEN / 2 + 12 - 5.0, 3.2); P.place("flag_chequer", (q.x, q.y), 0.4)
    # ---- buildings & services ------------------------------------------------------
    P.template("rennstall", lambda: tk_build.rennstall("rs", rng=random.Random(9)))
    P.template("control_trailer", lambda: tk_build.control_trailer("ct"))
    P.template("registration_tent", lambda: tk_build.registration_tent("rg", rng=random.Random(4)))
    P.template("inspection_tent", lambda: tk_build.inspection_tent("in", rng=random.Random(5)))
    P.template("food_stand", lambda: tk_camp.food_stand("fs"))
    P.template("food_stand_2", lambda: tk_camp.food_stand("fs2", text="POMMES", rng=random.Random(9)))
    P.template("toilet_row", lambda: tk_misc.toilet_row("tr", n=5))
    P.template("crowd_barrier", lambda: tk_misc.crowd_barrier("cb", n=4))
    P.template("light_mast", lambda: tk_misc.light_mast("lm"))
    P.template("info_board", lambda: tk_misc.info_board("ib"))
    P.template("entrance_gate", lambda: tk_misc.entrance_gate("en"))
    P.template("tractor", lambda: tk_misc.tractor("tr2"))
    P.template("ambulance", lambda: tk_misc.ambulance("am"))
    P.template("bike_trailer", lambda: tk_misc.bike_trailer("bt"))
    P.template("generator", lambda: tk_misc.generator("ge"))
    P.template("waste_bin", lambda: tk_misc.waste_bin("wb"))
    P.template("mill", lambda: W.mill("ml"))
    vcol = [(0.78, 0.74, 0.62), (0.15, 0.25, 0.55), (0.65, 0.1, 0.08), (0.9, 0.9, 0.88)]
    for i, c in enumerate(vcol): P.template(f"van_{i}", (lambda c=c, i=i: tk_camp.van(f"vn{i}", color=c)))
    P.template("caravan_0", lambda: tk_camp.caravan("cv0")); P.template("caravan_1", lambda: tk_camp.caravan("cv1", color=(0.9, 0.9, 0.9), stripe=(0.15, 0.4, 0.2), awning=False))
    for i, c in enumerate(((0.2, 0.45, 0.75), (0.8, 0.5, 0.1), (0.2, 0.55, 0.25), (0.7, 0.15, 0.15))): P.template(f"dome_{i}", (lambda c=c, i=i: tk_camp.dome_tent(f"dm{i}", color=c)))
    P.template("camp_set", lambda: tk_camp.camp_set("cs", (0, 0, 0), rng=random.Random(1))); P.template("kettle_grill", lambda: tk_camp.kettle_grill("kg", (0, 0, 0))); P.template("beer_crates", lambda: tk_camp.beer_crates("bc", (0, 0, 0), n=3))
    for i in range(3): P.template(f"tree_{i}", (lambda i=i: W.tree(f"tree{i}", h=8.0 + 2.2 * i, rng=random.Random(50 + i), kind=("oak" if i % 2 == 0 else "lime"))))
    # control trailer + registration + inspection near the start straight, outside the fence
    p, tg = edge(gate_x - 15, 9.0); P.place("control_trailer", (p.x, p.y), math.atan2(tg.y, tg.x))
    P.place("registration_tent", (gate_x + 18, -T.R - 20)); P.place("inspection_tent", (gate_x + 28, -T.R - 20))
    P.place("light_mast", (gate_x + 8, -T.R - 12)); P.place("light_mast", (-gate_x - 8, T.R + 12))
    # Rennstall NE with stage + bar, mill behind, food stands and toilets
    P.place("rennstall", (62, 56), math.pi); P.place("mill", (88, 72), math.pi)
    P.place("food_stand", (30, 52), -math.pi / 2); P.place("food_stand_2", (30, 59), -math.pi / 2); P.place("toilet_row", (46, 40), 0.0); P.place("info_board", (22, 46), 0.0)
    # parking along the SE field road: rows of vans and caravans
    for r_ in range(2):
        for i in range(9):
            P.place(f"van_{rng.randrange(4)}", (14 + i * 5.4, -64 - r_ * 8.0), math.pi / 2 + rng.uniform(-0.06, 0.06))
    P.place("entrance_gate", (60, -52), 0.0)
    for i in range(4): P.place("crowd_barrier", (52 + i * 7.5 if False else 56 + i * 0, -50 + i * 0)) if False else None
    # paddock / camp west
    for i in range(5):
        for j in range(2):
            x = -138 + i * 9.5; y = 8 + j * 16
            P.place(f"caravan_{(i + j) % 2}", (x, y), rng.uniform(-0.08, 0.08)); P.place(f"van_{rng.randrange(4)}", (x + 5, y - 5.5), math.pi + rng.uniform(-0.1, 0.1))
            P.place("camp_set", (x - 1, y - 5), rng.uniform(-0.2, 0.2)); P.place(f"dome_{rng.randrange(4)}", (x + 3, y - 10), rng.uniform(0, 6)); P.place("kettle_grill", (x + 1.5, y - 7.2))
    P.place("tractor", (-110, 44), 0.3)
    P.place("ambulance", (-36, -50), 0.0); P.place("bike_trailer", (-30, -48), 0.0); P.place("generator", (-42, -48))
    # trees: tree line north and east
    for i in range(46):
        ang = math.radians(rng.uniform(-15, 120)); rr = rng.uniform(112, 128)
        P.place(f"tree_{rng.randrange(3)}", (math.cos(ang) * rr * 1.25, math.sin(ang) * rr), 0.0, rng.uniform(0.85, 1.2))
    for i in range(10): P.place(f"tree_{rng.randrange(3)}", (rng.uniform(100, 118), rng.uniform(40, 100)), 0.0, rng.uniform(0.9, 1.25))
    return P, world, surf, strip

if __name__ == "__main__":
    P, world, surf, strip = build()
    print("instances", len(P.layout), "objects", len(bpy.data.objects))
    os.makedirs(OUT, exist_ok=True); os.makedirs(EXP, exist_ok=True)
    json.dump({"units": "metres", "frame": "local x=long axis; world rotation +27 deg about Z (long axis WSW-ENE); race direction CCW (assumed)",
               "lap_length_m": round(T.TOTAL, 1), "half_width_straight": T.WH_STRAIGHT, "half_width_turn": T.WH_TURN, "start_finish": {"x": 12.0, "y": -T.R},
               "centreline": T.centreline_json(2.0), "placements": P.layout}, open(os.path.join(HERE, "..", "layout.json"), "w"), separators=(",", ":"))
    # export the track surface meshes (git-ignored) in the local frame; Unity applies the 27 deg rotation from layout.json
    bpy.ops.object.select_all(action='DESELECT')
    for o in (surf, strip, bpy.data.objects["start_line_checker"], bpy.data.objects["ground"]): o.select_set(True)
    bpy.context.view_layer.objects.active = surf
    world.rotation_euler = (0, 0, 0)
    bpy.ops.export_scene.fbx(filepath=os.path.join(EXP, "track_surface.fbx"), use_selection=True, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, path_mode='COPY', embed_textures=False)
    world.rotation_euler = (0, 0, ROT)
    render.setup(samples=24); sc = bpy.context.scene; sc.render.resolution_x = 1600; sc.render.resolution_y = 900
    bpy.data.objects.remove(bpy.data.objects["floor"])
    # light-weight views
    W3 = lambda x, y, z: to_world(x, y, z)
    render.shot(os.path.join(OUT, "track_aerial.png"), W3(-30, -150, 120), target=W3(10, 5, 0), lens=36)
    render.shot(os.path.join(OUT, "track_start_line.png"), W3(-4, -26.5 + 1.2, 1.6), target=W3(40, -26.5 + 0.3, 1.5), lens=28)
    render.shot(os.path.join(OUT, "track_turn.png"), W3(30, -18, 2.2), target=W3(52, -4, 0.8), lens=30)
    render.shot(os.path.join(OUT, "track_site.png"), W3(-10, -90, 22), target=W3(55, 40, 3), lens=30)
