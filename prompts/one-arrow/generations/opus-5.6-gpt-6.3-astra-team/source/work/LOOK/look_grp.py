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
ROOT = os.getcwd()
SKY = 2.2                      # radiance of the baked sky x this
BAND = (1.0, .80, .62)
BAND_DIR = (15, 8)             # azimuth from +X towards +Y, elevation, degrees
BAND_W = 1.0                   # W/m2 on a surface facing it
FIRE_LEVEL = {"GREAT": .05, "T10": .33, "T9": .58, "T4": .35, "T5": .26, "T6": .22, "torch": .4, "wood": .22}      # by the name FIRE_L_<name> / the kind in fire.FIRES; o["fire"] = name or kind also works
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
            # no extra window in the eye: every place high on the iris lies in the shadow of brow and lids (measured); the burning castle is the highlight
        at = (79.95, .03, 1.60); fr = [f for f in range(560, 866, 1) if f >= 814 or f % 12 == 0]
        stand(S, "A_KEY", (77.2, -2.5, float(os.environ.get("LOOK_KEYZ", 2.65))), at, 2.1, 1.35, float(os.environ.get("LOOK_AKEY", 104)), COLD, c, {600: .24, 740: .24, 762: .48, 776: .70, 800: 1., 864: 1.})      # comes up slowly while we creep in: snow on his shoulders must not clip at f752
        stand(S, "A_BOUNCE", (77.6, -.6, .55), (79.9, 0, 1.5), 4.6, 2.2, float(os.environ.get("LOOK_ABNC", 30)), (.62, .80, 1.0), c, {600: .24, 740: .24, 762: .44, 800: 1., 864: 1.}, spread=150)
        import fire; up = lambda f: 1 + .95 * max(0., min(1., (778 - f) / 28))      # the walk toward him: hot edges on crescent, helmet, shoulders cut him out of the smoke; close up they calm down
        w = lambda g: lambda f: g(f) * fire.rhythm(f) * up(f)      # the great fire as FIRE simulated it: the roof falls at f822 and flares over him
        g = w(flick(5.7, .07)); stand(S, "A_RIM", (81.5, 1.7, 2.3), at, 1.5, 2.4, 52, FIRELIGHT, c, {f: g(f) for f in fr})      # the warm low kick from the camera side is CATCH's (beats/B8.py)
        g = w(flick(3.3, .07)); stand(S, "A_RIM2", (81.3, -1.6, 1.9), at, .5, 1.3, 18, FIRELIGHT, c, {f: g(f) for f in fr})

def arrow_parts(S):
    """what my arrow lamps light. The splinters and the foe's arrow (B6) count always: they are hidden while the scene is built, or not, depending on the section, and f625 | 626 jumped"""
    ok = lambda o: o.type in ('MESH', 'CURVES'); return [o for o in S.made.get("arrow", []) if ok(o) and not o.hide_render] + [o for o in S.made.get("B6", []) if ok(o) and not any(k in o.name for k in ("GLINT", "SPARKS"))]

def arrow_light(S):
    """the hero must be found in half a second in every frame: two small lamps travel with the arrow and light nothing else: cold edge from ahead / above / left, warm from ahead / low / right"""
    obs = arrow_parts(S)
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
            aim = Vector((-.35, 0, 0)); o = stand(S, "ARROW_" + nm + part, d, aim, w, h, watt * k, col, c, {1: 1., 98: 1., 112: dip, 130: dip, 146: 1., 470: 1., 530: hl(1.), 586: hl(1.), 597: 1., 642: 1., 658: hl(1.), 720: hl(late), 864: hl(late)}, spread=140)      # late: in B7 the upper facet lies flat towards the lens and mirrors the cold lamp
            S.bake(o, "location", lambda f, d=Vector(d): Vector(S.path.tip(f)) + d)

def split_light(S):
    """f590-655, two arrows meet: the great fire stands to the right of the lens and behind the shafts. Hot edge on both arrows and every splinter, a weaker warm kick from the lens side shows the bamboo. The flash and the cold edge are ARROW's (beats/B6.py). Only on the arrows, travels with the tip"""
    obs = arrow_parts(S)
    if not obs or not S.needs(588, 656): return
    c = bpy.data.collections.new("LOOK_SPLIT"); [c.objects.link(o) for o in obs if o.name not in c.objects]
    for nm, d, w, h, watt, col, at, keys in (("SPLIT_BACK", (.95, .75, .42), .7, .5, 90, FIRELIGHT, (-.15, 0, 0), {588: 0., 599: 1.9, 614: 1.7, 626: 1.05, 638: .7, 654: 0.}), ("SPLIT_KICK", (.85, -.80, .10), .6, .4, 26, FIRELIGHT, (-.10, 0, 0), {588: 0., 599: 1.6, 614: 1.5, 626: .9, 638: .6, 654: 0.})):
        o = stand(S, nm, d, Vector(at), w, h, watt, col, c, keys, spread=160); S.bake(o, "location", lambda f, d=Vector(d): Vector(S.path.tip(f)) + d)

HEAD_LATE = float(os.environ.get("LOOK_HEAD", .3))      # B6, B7: the lamps that travel with the arrow filled whole facets of the head; there the steel lives from the real world only
RAKE = float(os.environ.get("LOOK_RAKE", 2400))
MIRROR = float(os.environ.get("LOOK_MIRROR", .4))
def rake(S):
    """the fire at the foot of the castle, low and very wide: rakes over the snow toward the lens, so drift edges and tracks glow and every man and wheel throws a long cold shadow at us.
    Fixed in the world for the whole film. Not on the army itself (it stays a dark mass behind A) and not in the polished arrowhead.
    The wet lane of the melee shows it as a mirror image, a row of gold spots in the middle of the picture (f338-398): there the ground gets most of it from a twin that lights but is not mirrored"""
    if not RAKE: return
    import fire; no = {q for q in S.made.get("army", []) + S.made.get("arrow", []) if q.type != 'LIGHT'}; F = [1, 740, 800] + list(range(814, 865))
    def lamp(nm, keys, link, state, mirror=True):
        l = bpy.data.lights.new(nm, 'AREA'); l.shape = 'ELLIPSE'; l.size, l.size_y = 46, 7; l.energy = RAKE; l.color = FIRELIGHT; l.spread = math.radians(46); soft(l)
        o = bpy.data.objects.new(nm, l); S.scene.collection.objects.link(o); at = Vector((117., 0., 9.)); o.location = at; o.rotation_euler = (Vector((66., 0., 0.)) - at).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; o.visible_glossy = mirror
        S.key(l, "energy", {f: RAKE * v for f, v in keys.items()})
        if link:
            c = bpy.data.collections.new(nm + "_link"); [c.objects.link(q) for q in link]; o.light_linking.receiver_collection = c
            for q in c.collection_objects: q.light_linking.link_state = state
    g = {o for o in bpy.data.objects if o.type == 'MESH' and any(m.material and m.material.name.startswith("WORLD_ground") for m in o.material_slots)} if S.needs(318, 424) else set(); full = {f: fire.rhythm(f) for f in F}
    lamp("LOOK_RAKE", full, no | g, 'EXCLUDE')
    if g:
        m = MIRROR; lamp("LOOK_RAKE_GROUND", {**{f: v for f, v in full.items() if f > 424}, 1: 1., 318: 1., 338: m, 398: m, 424: 1.}, g, 'INCLUDE'); lamp("LOOK_RAKE_GROUND_DULL", {1: 0., 318: 0., 338: 1 - m, 398: 1 - m, 424: 0.}, g, 'INCLUDE', False); print("LOOK: raking light on", len(g), "ground tiles, mirror image x", m)

def cold_snow(S):
    """falling snow at B's camp: cold grey-white against the dark forest. His two strong front fires (beats/B1.py) lit every flake in the picture the same orange; only the torch behind him still warms the ones near it"""
    fl = [o for o in bpy.data.objects if o.name.startswith("WORLD_snow_")]
    for q in filter(None, (bpy.data.objects.get(n) for n in ("ARCHER_KEY", "ARCHER_BACK"))):
        if not fl: return
        c = q.light_linking.receiver_collection or bpy.data.collections.new("LOOK_" + q.name + "_not"); [c.objects.link(o) for o in fl if o.name not in c.objects]; q.light_linking.receiver_collection = c
        for z in c.collection_objects: z.light_linking.link_state = 'EXCLUDE'

POOL = float(os.environ.get("LOOK_POOL", .10))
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

def clash_light(S):
    """the crossed swords, the middle of the film (blades at 38, 0, 1.43): the burning gate behind them cuts helmets and shoulders out of the smoke, and each bite of the steel (f334, f367) lights both faces for a moment. Only on these two men"""
    c = bpy.data.collections.get("POSE_FIGHTERS")
    if not c or not S.needs(330, 400): return
    ob = {o for q in c.children_recursive if "cross1" in q.name or "cross2" in q.name for o in q.all_objects if o.type in ('MESH', 'CURVES', 'CURVE')}
    if not ob: print("LOOK: clash light found nobody", [q.name for q in c.children_recursive][:12]); return
    k = bpy.data.collections.new("LOOK_CLASH"); [k.objects.link(o) for o in ob]; at = (38., 0, 1.6)
    for nm, y in (("CLASH_RIM_L", 1.9), ("CLASH_RIM_R", -1.9)): stand(S, nm, (42.4, y, 2.5), at, 1.0, .6, float(os.environ.get("LOOK_CLASH", 90)), FIRELIGHT, k, {1: 0., 342: 0., 354: 1., 390: 1., 398: 0.}, spread=70)
    l = bpy.data.lights.new("LOOK_CLASH_FLASH", 'POINT'); l.shadow_soft_size = .03; l.color = (1., .68, .36); o = bpy.data.objects.new("LOOK_CLASH_FLASH", l); S.scene.collection.objects.link(o); o.location = (37.94, 0, 1.47); o.visible_camera = False; o.light_linking.receiver_collection = k
    P = float(os.environ.get("LOOK_FLASH", 9)); S.key(l, "energy", {332: 0., 333: 0., 334: .55 * P, 335: .35 * P, 337: .12 * P, 340: 0., 366: 0., 367: P, 368: .8 * P, 370: .4 * P, 373: .1 * P, 376: 0.}); print("LOOK: clash light on", len(ob), "parts")

def close_men(S):
    """f200-216: we slip under a hat brim and the two men beside the lens (10.99,.36 and 10.40,-.45) fill half the picture: a low warm edge from the castle's side and a breath of cold sky from behind us, only on side B's men, so the dark foreground still reads as straw and cloth"""
    if not S.needs(198, 218): return
    ob = [o for o in bpy.data.objects if o.name.startswith("ARMY_") and o.type in ('MESH', 'CURVES', 'CURVE')]
    if not ob: return
    k = bpy.data.collections.new("LOOK_CLOSE_MEN"); [k.objects.link(o) for o in ob]
    stand(S, "MEN_RIM", (12.2, -.5, 1.72), (10.75, .05, 1.5), .35, .35, float(os.environ.get("LOOK_MRIM", 2.6)), FIRELIGHT, k, {1: 0., 199: 0., 204: 1., 213: 1., 218: 0.}, spread=85)
    stand(S, "MEN_COLD", (9.3, 0., 1.35), (10.75, .02, 1.5), .9, .7, float(os.environ.get("LOOK_MCOLD", 2.2)), (.60, .79, 1.0), k, {1: 0., 200: 0., 204: .9, 208: 2.4, 213: 2.4, 218: 0.}, spread=100); print("LOOK: close men light on", len(ob), "objects")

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
    heroes(S); arrow_light(S); split_light(S); men_fill(S); clash_light(S); close_men(S); rake(S); pool(S); cold_snow(S); out = []; done = {}; bpy.context.view_layer.update()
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
            n = next((v for k, v in (("LOOK_RAKE_GROUND_DULL", "raked"), ("LOOK_RAKE_GROUND", "rakeg"), ("LOOK_RAKE", "rake"), ("LOOK_MEN_RIM", "mrim"), ("LOOK_MEN_COLD", "mcold"), ("LOOK_CLASH_RIM", "crim"), ("LOOK_CLASH_FLASH", "cflash"), ("LOOK_SPLIT_BACK", "back"), ("LOOK_SPLIT_KICK", "kick6"), ("ARROW_FLASH", "flash"), ("ARROW_CLASH", "clash"), ("ARROW_FLOWER", "flower"), ("LOOK_ARROW_EDGE_WARM_SHAFT", "shaftw"), ("LOOK_ARROW_EDGE_SHAFT", "shaftc"), ("LOOK_ARROW_EDGE_WARM", "headw"), ("LOOK_ARROW_EDGE", "headc"), ("LOOK_A_RIM", "rim"), ("LOOK_A_KEY", "key"), ("LOOK_A_BOUNCE", "key"), ("LOOK_A_EYE", "eye"), ("LOOK_B_POOL", "pool"), ("FIRE_L_T4", "torch"), ("FIRE_L_T5", "torch"), ("FIRE_L_T9", "torch"), ("FIRE_L_T10", "torch"), ("FIRE_L_BANNER", "banner"), ("FIRE_L_GREAT", "great"), ("FIRE_L_CART", "cart"), ("FIRE_L_STAKES", "stakes"), ("FIRE_L_", "fires"), ("CATCH_", "kick")) if o.name.startswith(k)), None)
            if n: (n in [g.name for g in vl.lightgroups]) or vl.lightgroups.add(name=n); o.lightgroup = n
    if out:      # merged by name: a run with --only does not lose the others
        d = os.path.join(ROOT, "cache", "LOOK"); os.makedirs(d, exist_ok=True); p = os.path.join(d, "lamps.json")
        try: old = {q["name"]: q for q in json.load(open(p))}
        except Exception: old = {}
        for q in out: t = old.get(q["name"], {}).get("t", 0); q["t"] = t if time.time() - t < 1800 else int(time.time())      # last seen: LOOK removes lamps nobody builds any more
        new = json.dumps(sorted({**old, **{q["name"]: q for q in out}}.values(), key=lambda q: q["name"]))
        if new != json.dumps(sorted(old.values(), key=lambda q: q["name"])): t = p + f".{os.getpid()}"; open(t, "w").write(new); os.replace(t, p)
        print("LOOK: levels set on", len(done), "fire lamps")
