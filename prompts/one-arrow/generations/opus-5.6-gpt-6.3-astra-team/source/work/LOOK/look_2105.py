"""LOOK: sky, dusk light, levels, haze passes for ONE ARROW.  film.py calls build(S) last.   Owner: LOOK

ONE light for the whole take, fixed in the world, never per section:
  LOOK_World   baked winter-dusk sky (publish/tex/LOOK_sky.exr): cold heavy cloud, low peach-grey band ahead at +X (a little to the left, +Y)
  LOOK_BAND    the same band as a wide soft sun (diffuse only): the back light on everything we fly towards. Never mirrored (the sky is)
LEVELS for everybody (scene-linear, camera exposure is 0, so numbers are what the lens sees):
  shaded snow about .15-.22 | sky overhead .15 | band .8-2.5 | a man against the light .004-.03 | flame body 3-8, hottest cores 12-30 (never above 40) | glowing charcoal .6-3 | torch flame 6-15 | ember 5-25
  Lamps that belong to flames: FIRE makes them and gives the object  o["fire"] = "fortress" | "banner" | "cart" | "torch" | any name, with a physically sensible power.
  LOOK multiplies them here by FIRE_LEVEL (once, at the end) and writes them for the glow in the air (post/haze.py).
  Beat owners may add lamps for one thing: prefix the name with your name, set o["look_keep"] = 1, tell LOOK. Small, motivated, no hard rectangles in steel.
Grade: post/grade.py --shot FILM (exposure ride, haze, lens, film curve, grain) runs over film frame numbers."""
import bpy, os, math, json, time
from mathutils import Vector
RANGE = (1, 864)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKY = 2.2                      # radiance of the baked sky x this
BAND = (1.0, .80, .62)
BAND_DIR = (15, 8)             # azimuth from +X towards +Y, elevation, degrees
BAND_W = 1.0                   # W/m2 on a surface facing it
FIRE_LEVEL = {"GREAT": .05, "T10": .24, "T9": .42, "T4": .26, "T5": .26, "T6": .22, "torch": .4, "wood": .22}      # by the name FIRE_L_<name> / the kind in fire.FIRES; o["fire"] = name or kind also works
MIST = 300.                    # metres. Mist pass = sqrt(distance / MIST): post/haze.py turns it back

def world(S):
    w = bpy.data.worlds.get("LOOK_World") or bpy.data.worlds.new("LOOK_World"); S.scene.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    im = N("ShaderNodeTexEnvironment"); im.image = bpy.data.images.load(os.path.join(ROOT, "publish", "tex", "LOOK_sky.exr"), check_existing=True); im.image.use_half_precision = True
    bg = N("ShaderNodeBackground"); bg.inputs["Strength"].default_value = SKY; L(im.outputs[0], bg.inputs[0])
    o = N("ShaderNodeOutputWorld"); L(bg.outputs[0], o.inputs[0]); w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 1024
    ms = w.mist_settings; ms.start, ms.depth, ms.falloff = 0., MIST, 'INVERSE_QUADRATIC'

def lamps(S):
    az, el = map(math.radians, BAND_DIR); d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
    l = bpy.data.lights.new("LOOK_BAND", 'SUN'); l.energy = BAND_W; l.angle = math.radians(34); l.color = BAND
    o = bpy.data.objects.new("LOOK_BAND", l); S.scene.collection.objects.link(o); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.location = d * 40 + Vector((40, 0, 0)); o.visible_glossy = False; o.visible_camera = False

def build(S):
    for o in [o for o in bpy.data.objects if o.name.startswith("LOOK_")]: bpy.data.objects.remove(o, do_unlink=True)
    world(S); lamps(S); s = S.scene
    for vl in s.view_layers: vl.use_pass_mist = True
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = 0; s.view_settings.gamma = 1; s.cycles.film_exposure = 1.0

def soft(l, edge=.42):
    """area light with a hot middle that dies to nothing at the edge: no CG rectangles in steel, lacquer and eyes"""
    l.use_nodes = True; nt = l.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    g = N("ShaderNodeNewGeometry"); v = N("ShaderNodeVectorMath"); v.operation = 'SUBTRACT'; v.inputs[1].default_value = (.5, .5, 0); L(g.outputs["Parametric"], v.inputs[0])
    n = N("ShaderNodeVectorMath"); n.operation = 'LENGTH'; L(v.outputs[0], n.inputs[0]); m = N("ShaderNodeMapRange"); m.interpolation_type = 'SMOOTHERSTEP'; L(n.outputs["Value"], m.inputs[0])
    for i, q in enumerate((.5, .5 - edge, 0., 2.4)): m.inputs[i + 1].default_value = q
    e = N("ShaderNodeEmission"); L(m.outputs[0], e.inputs["Strength"]); o = N("ShaderNodeOutputLight"); L(e.outputs[0], o.inputs[0])

def stand(S, name, loc, at, w, h, watt, color, coll, keys=None, spread=110):
    """a lamp on a stand for one hero: lights only the objects in coll (light linking), fixed in the world for the whole film"""
    l = bpy.data.lights.new("LOOK_" + name, 'AREA'); l.shape = 'ELLIPSE'; l.size, l.size_y = w, h; l.energy = watt; l.color = color; l.spread = math.radians(spread); soft(l)
    o = bpy.data.objects.new("LOOK_" + name, l); S.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False
    o.light_linking.receiver_collection = coll
    if keys: S.key(l, "energy", {f: watt * v for f, v in keys.items()})
    return o

COLD = (.52, .74, 1.0); FIRELIGHT = (1.0, .42, .13)
def flick(seed, amt=.16):
    """a near fire on the world clock: hangs during the flight, lives in B8"""
    import path
    def g(f): t = path.tw(f); return 1 + amt * (.55 * math.sin(t * 21.3 + seed) + .30 * math.sin(t * 38.9 + seed * 2.3) + .25 * math.sin(t * 8.7 + seed * .7))
    return g
def heroes(S):
    """A at x 80 (looks -X at a bright snowfield): small cold key = catchlight, broad snow bounce from low in front, warm flickering kick of a near fire on the camera side, fire rims from behind"""
    c = S.info.get("A")
    if c is not None:
        film = [o for o in c.all_objects if "_eye." in o.name and o.name.endswith("_film")]      # the wet mirror of the eyes: the castle burns in it at the end, so my big lamps stay out of it and one small window sits under the upper lid
        if film:
            a = c; c = bpy.data.collections.new("LOOK_A_NO_FILM"); [c.objects.link(o) for o in a.all_objects if o not in film]; e = bpy.data.collections.new("LOOK_A_FILM"); [e.objects.link(o) for o in film]
            stand(S, "A_EYE", (79.631, -1.626, 3.478), (79.9078, 0, 1.60), .70, .52, 8, COLD, e, {600: 2.7, 770: 2.7, 806: 1., 864: 1.})
        at = (79.95, .03, 1.60); fr = [f for f in range(560, 866, 1) if f >= 814 or f % 12 == 0]
        stand(S, "A_KEY", (77.2, -2.5, float(os.environ.get("LOOK_KEYZ", 2.65))), at, 2.1, 1.35, float(os.environ.get("LOOK_AKEY", 104)), COLD, c, {600: .45, 752: .45, 776: .70, 800: 1., 864: 1.})      # comes up slowly while we creep in: snow on his shoulders must not clip at f752
        stand(S, "A_BOUNCE", (77.6, -.6, .55), (79.9, 0, 1.5), 4.6, 2.2, float(os.environ.get("LOOK_ABNC", 30)), (.62, .80, 1.0), c, {600: .42, 752: .42, 800: 1., 864: 1.}, spread=150)
        import fire; w = lambda g: lambda f: g(f) * fire.rhythm(f)      # the great fire as FIRE simulated it: the roof falls at f822 and flares over him
        g = w(flick(5.7, .07)); stand(S, "A_RIM", (81.5, 1.7, 2.3), at, 1.5, 2.4, 52, FIRELIGHT, c, {f: g(f) for f in fr})      # the warm low kick from the camera side is CATCH's (beats/B8.py)
        g = w(flick(3.3, .07)); stand(S, "A_RIM2", (81.3, -1.6, 1.9), at, .5, 1.3, 18, FIRELIGHT, c, {f: g(f) for f in fr})

def arrow_light(S):
    """the hero must be found in half a second in every frame: two small lamps travel with the arrow and light nothing else: cold edge from ahead / above / left, warm from ahead / low / right"""
    obs = [o for o in S.made.get("arrow", []) + S.made.get("B6", []) if o.type in ('MESH', 'CURVES') and not o.hide_render]
    if not obs: return
    b6 = S.made.get("B6", []); head = [o for o in obs if "SHAFT" not in o.name.upper() and not (o in b6 and "HEAD" not in o.name.upper())]; shaft = [o for o in obs if o not in head]      # the split bamboo of B6 counts as shaft
    near = [o for o in bpy.data.objects if o.type == 'LIGHT' and o.name.startswith("CAM_FIRE_") and not o.light_linking.receiver_collection]      # the strong fire lamps of B4 light the men; the polished head would mirror them as a burnt white patch (f318)
    if near and head:
        c = bpy.data.collections.new("LOOK_NOT_THE_HEAD"); [c.objects.link(o) for o in head]
        for q in c.collection_objects: q.light_linking.link_state = 'EXCLUDE'
        for o in near: o.light_linking.receiver_collection = c
    for part, group, k in (("", head, 1.), ("_SHAFT", shaft, .42)):      # the lacquered shaft mirrors a lamp along its whole length and turns into a chrome pipe: it gets less
        if not group: continue
        c = bpy.data.collections.new("LOOK_ARROW_ONLY" + part); [c.objects.link(o) for o in group]
        for nm, d, w, h, watt, col, dip, late in (("EDGE", (1.15, .75, 1.05), 1.5, .5, 20, COLD, .6, .38), ("EDGE_WARM", (1.3, -.95, -.25), 1.2, .4, 9, FIRELIGHT, .33, .8)):      # dip: f112-130 the polished flat mirrors the lamp straight into the lens
            hl = lambda v: v if part or HEAD_LATE < 0 else HEAD_LATE
            aim = Vector((-.35, 0, 0)); o = stand(S, "ARROW_" + nm + part, d, aim, w, h, watt * k, col, c, {1: 1., 98: 1., 112: dip, 130: dip, 146: 1., 470: 1., 530: hl(1.), 650: hl(1.), 720: hl(late), 864: hl(late)}, spread=140)      # late: in B7 the upper facet lies flat towards the lens and mirrors the cold lamp
            S.bake(o, "location", lambda f, d=Vector(d): Vector(S.path.tip(f)) + d)

HEAD_LATE = float(os.environ.get("LOOK_HEAD", -1))      # B6, B7: the lamps that travel with the arrow filled whole facets of the head; there the steel lives from the real world only
RAKE = float(os.environ.get("LOOK_RAKE", 0))
def rake(S):
    """the fire at the foot of the castle, low and very wide: rakes over the snow toward the lens, so drift edges and tracks glow and every man and wheel throws a long cold shadow at us.
    Fixed in the world for the whole film. Not on the army itself (it stays a dark mass behind A) and not in the polished arrowhead"""
    if not RAKE: return
    l = bpy.data.lights.new("LOOK_RAKE", 'AREA'); l.shape = 'ELLIPSE'; l.size, l.size_y = 46, 7; l.energy = RAKE; l.color = FIRELIGHT; l.spread = math.radians(150); soft(l)
    o = bpy.data.objects.new("LOOK_RAKE", l); S.scene.collection.objects.link(o); at = Vector((117., 0., 9.)); o.location = at; o.rotation_euler = (Vector((66., 0., 0.)) - at).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False
    no = [q for q in S.made.get("army", []) + S.made.get("arrow", []) if q.type != 'LIGHT']
    if no:
        c = bpy.data.collections.new("LOOK_NOT_RAKED"); [c.objects.link(q) for q in set(no)]
        for q in c.collection_objects: q.light_linking.link_state = 'EXCLUDE'
        o.light_linking.receiver_collection = c

POOL = float(os.environ.get("LOOK_POOL", .22))
def pool(S):
    """B's back torch hangs 2.3 m over fresh snow and burns the brightest patch of the picture into the bottom edge (f100-121), under the arrow. The snow gets its own weak copy of that lamp, everything else keeps the full one"""
    q = bpy.data.objects.get("ARCHER_BACK"); g = [o for o in bpy.data.objects if o.type == 'MESH' and any(m.material and m.material.name.startswith("WORLD_ground") for m in o.material_slots)]
    if not q or not g or POOL >= 1: return
    c = q.light_linking.receiver_collection or bpy.data.collections.new("LOOK_BACK_not"); [c.objects.link(o) for o in g if o.name not in c.objects]; q.light_linking.receiver_collection = c
    for z in c.collection_objects: z.light_linking.link_state = 'EXCLUDE'
    l = q.data.copy(); l.energy *= POOL; o = bpy.data.objects.new("LOOK_B_POOL", l); S.scene.collection.objects.link(o); bpy.context.view_layer.update(); o.matrix_world = q.matrix_world.copy(); o.visible_camera = False; o["look_keep"] = 1
    k = bpy.data.collections.new("LOOK_B_POOL"); [k.objects.link(x) for x in g]; o.light_linking.receiver_collection = k; print("LOOK: snow pool of B's torch", len(g), "tiles x", POOL)

MEN_FILL = float(os.environ.get("LOOK_MEN", .35))
def men_fill(S):
    """the dressed fighters of B4 (|y| < 3) are seen against the fire: a very broad cold sky light from behind the lens, only on them, so lacquer, cloth and masks keep their colour. Fixed in the world, parallel, no falloff"""
    c = bpy.data.collections.get("POSE_FIGHTERS")
    if not c or not MEN_FILL: return
    l = bpy.data.lights.new("LOOK_MEN_FILL", 'SUN'); l.energy = MEN_FILL; l.angle = math.radians(70); l.color = (.60, .79, 1.0); o = bpy.data.objects.new("LOOK_MEN_FILL", l); S.scene.collection.objects.link(o)
    o.rotation_euler = Vector((-1, .22, .58)).to_track_quat('Z', 'Y').to_euler(); o.location = (10, 3, 12); o.visible_camera = False; o.light_linking.receiver_collection = c

def level(o):
    n = o.get("fire") or (o.name[7:] if o.name.startswith("FIRE_L_") else None)
    if not n: return None
    if o.get("look_keep"): return 1.      # its owner has set the level against the real light: listed for the glow in the air, not scaled
    import fire
    for k in FIRE_LEVEL:
        if n.startswith(k): return FIRE_LEVEL[k]
    return FIRE_LEVEL.get(fire.FIRES.get(n.split(".")[0], {}).get("kind"), FIRE_LEVEL["wood"])

def finish(S):
    """after everybody: levels of the fire lamps; list of them for the glow in the air (post/haze.py)"""
    from shot import fcurves
    heroes(S); arrow_light(S); men_fill(S); rake(S); pool(S); out = []; done = {}; bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT']:
        g = level(o)
        if g is None: continue
        l = o.data; key = [(1, l.energy)]; ad = l.animation_data; fc = [c for c in (fcurves(l) if ad and ad.action else []) if c.data_path == "energy"]
        if l.name not in done:
            done[l.name] = 1
            if fc:
                for p in fc[0].keyframe_points: p.co.y *= g; p.handle_left.y *= g; p.handle_right.y *= g
                fc[0].update()
            else: l.energy *= g
        if o.parent or o.constraints or (o.animation_data and (o.animation_data.action or o.animation_data.drivers)): continue      # travels: has no fixed place, would differ from section to section
        key = [(round(p.co.x, 2), round(p.co.y, 3)) for p in fc[0].keyframe_points] if fc else [(1, l.energy)]
        out.append(dict(name=o.name, at=[round(v, 3) for v in o.matrix_world.translation], col=[round(c, 3) for c in l.color], r=max(.35, 3 * getattr(l, "shadow_soft_size", .1)), k=key))
    if os.environ.get("LOOK_GROUPS"):      # tests only: one render, every lamp of mine in its own pass, strengths are found in post (work/LOOK/lg.py)
        vl = S.scene.view_layers[0]
        for o in [o for o in bpy.data.objects if o.type == 'LIGHT']:
            n = next((v for k, v in (("LOOK_RAKE", "rake"), ("LOOK_ARROW_EDGE_WARM_SHAFT", None), ("LOOK_ARROW_EDGE_SHAFT", None), ("LOOK_ARROW_EDGE", "head"), ("LOOK_A_RIM", "rim"), ("LOOK_A_KEY", "key"), ("LOOK_A_BOUNCE", "key"), ("LOOK_A_EYE", "eye"), ("LOOK_B_POOL", "pool"), ("FIRE_L_T4", "torch"), ("FIRE_L_T5", "torch"), ("FIRE_L_T9", "torch"), ("FIRE_L_T10", "torch"), ("CATCH_", "kick")) if o.name.startswith(k)), None)
            if n: (n in [g.name for g in vl.lightgroups]) or vl.lightgroups.add(name=n); o.lightgroup = n
    if out:      # merged by name: a run with --only does not lose the others
        d = os.path.join(ROOT, "cache", "LOOK"); os.makedirs(d, exist_ok=True); p = os.path.join(d, "lamps.json")
        try: old = {q["name"]: q for q in json.load(open(p))}
        except Exception: old = {}
        for q in out: t = old.get(q["name"], {}).get("t", 0); q["t"] = t if time.time() - t < 1800 else int(time.time())      # last seen: LOOK removes lamps nobody builds any more
        new = json.dumps(sorted({**old, **{q["name"]: q for q in out}}.values(), key=lambda q: q["name"]))
        if new != json.dumps(sorted(old.values(), key=lambda q: q["name"])): t = p + f".{os.getpid()}"; open(t, "w").write(new); os.replace(t, p)
        print("LOOK: levels set on", len(done), "fire lamps")
