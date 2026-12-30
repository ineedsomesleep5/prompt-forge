"""CLOSING TIME light rig. Owner: LIGHT. Called through power.apply(scene). Numbers that people tune are in common/look.json and in SPEC below.
build_static(col)  moon, night sky, haze box: this is seats/LIGHT/out/light.blend
apply(scene)       lamps for every tagged object, keys, material patch, exposure, view, Cycles settings"""
import sys, math, json, os, copy
sys.path.insert(0, r"{{FOLDER}}/common")
import bpy, numpy as np
from mathutils import Vector, Matrix
import ct, power
import mathutils

# watts for one lamp group. 'per' = watts per tagged object before clustering is NOT used: a cluster has one fixed wattage times mean ct_power
SPEC = dict(fountain=.22, counter=70.0, frond=9.0, palm=1.3, pendant_deg=100.0, menu=26.0, flash=160.0, fill_table=.35, fill_moon=1.6, bar_spread=125.0, bar=230.0, bar_up=42.0, panel_soffit=34.0, panel_gallery=20.0, mercury=170.0, neon=13.0, blade=6.5, sign=9.0, crt=5.0, bulb=16.0, halogen=34.0, exit=0.9, pendant=9.0)

def _area(name, col, loc, direction, sx, sy, spread=math.pi):
    d = bpy.data.lights.new(name, "AREA"); d.shape = "RECTANGLE"; d.size, d.size_y = max(sx, .05), max(sy, .05); d.spread = spread; ob = bpy.data.objects.new(name, d); col.objects.link(ob)
    ob.location = loc; ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = Vector(direction).to_track_quat("-Z", "Y"); return _hide(ob)
def _point(name, col, loc, r):
    d = bpy.data.lights.new(name, "POINT"); d.shadow_soft_size = r; ob = bpy.data.objects.new(name, d); col.objects.link(ob); ob.location = loc; return _hide(ob)
def _spot(name, col, loc, direction, r, deg, blend=.6):
    d = bpy.data.lights.new(name, "SPOT"); d.shadow_soft_size = r; d.spot_size = math.radians(deg); d.spot_blend = blend; ob = bpy.data.objects.new(name, d); col.objects.link(ob)
    ob.location = loc; ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = Vector(direction).to_track_quat("-Z", "Y"); return _hide(ob)
def _hide(ob):
    """the glowing body is the picture, the lamp only lights: never seen by the eye, mirrors or glass"""
    ob.visible_camera = False; ob.visible_glossy = False; ob.visible_transmission = False; ob.data.cycles.use_multiple_importance_sampling = False; return ob

def bounds(ob):
    M = ob.matrix_world; P = np.array([M @ Vector(c) for c in ob.bound_box]); return P.min(0), P.max(0)

# ------------------------------------------------------------ the static part
def build_static(col):
    L = power.look(); mo, sk, hz = L["moon"], L["sky"], L["haze"]
    d = bpy.data.lights.new("LIGHT_moon", "SUN"); d.energy = mo["strength"]; d.angle = math.radians(mo["angle_deg"]); d.color = power.kelvin(mo["kelvin"], .02) / power.kelvin(mo["kelvin"], .02).max()
    ob = bpy.data.objects.new("LIGHT_moon", d); col.objects.link(ob); ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = (-Vector(ct.MOON_DIR)).to_track_quat("-Z", "Y"); ob.location = (-20, 13, 30)
    # clouds drift over the moon: slow, never twice the same
    n = power._smooth(np.random.default_rng(5).random(power.N + 400), 260)[200:200 + power.N]; n = (n - n.min()) / np.ptp(n); mg = np.array(L.get("moon_gain", [[0, 1]]), float); ride = power._smooth(np.interp((power.F - 1) / ct.FPS, mg[:, 0], mg[:, 1]), 25); power._key(d, "energy", mo["strength"] * (.72 + .38 * n) * ride, tol=.0002)
    a = bpy.data.lights.new("LIGHT_moon_air", "SUN"); a.energy = mo["air"]; a.angle = math.radians(.5); a.color = d.color; ao = bpy.data.objects.new("LIGHT_moon_air", a); col.objects.link(ao); ao.rotation_mode = "QUATERNION"; ao.rotation_quaternion = ob.rotation_quaternion; ao.location = ob.location
    ao.hide_render = True                                                    # main pass: off. common/air_pre.py switches air and haze on for the separate air pass
    x, y, z = hz["box"]; bx = ct.box("LIGHT_haze", x, y, z, col); m = bpy.data.materials.new("LIGHT_haze"); nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); v = nt.nodes.new("ShaderNodeVolumeScatter")
    v.inputs["Density"].default_value = hz["density"]; v.inputs["Anisotropy"].default_value = hz["anisotropy"]; v.inputs["Color"].default_value = (.93, .96, 1, 1); nt.links.new(v.outputs[0], o.inputs["Volume"]); bx.data.materials.append(m)
    bx.visible_shadow = False; bx.visible_diffuse = False; bx.visible_glossy = False; bx.display_type = "WIRE"; bx.hide_render = True
    only = bpy.data.collections.new("LIGHT_air_receivers"); only.objects.link(bx); ao.light_linking.receiver_collection = only; w = hz.get("west")
    if w: b2 = ct.box("LIGHT_haze_west", *w, col); b2.data.materials.append(m); b2.visible_shadow = b2.visible_diffuse = b2.visible_glossy = False; b2.display_type = "WIRE"; b2.hide_render = True; only.objects.link(b2)      # air for the shaft through the broken rooflight of the west wing, only from f700 (air_pre.py)
    ao["note"] = "air pass only"      # this second moon lights nothing but the damp air
    return world(sk["strength"])
def world(strength):
    """night sky: near black zenith, thin moonlit cloud. Seen through the broken glass and in the puddles"""
    w = bpy.data.worlds.get("LIGHT_sky") or bpy.data.worlds.new("LIGHT_sky"); nt = w.node_tree; nt.nodes.clear(); N = nt.nodes.new; o = N("ShaderNodeOutputWorld"); b = N("ShaderNodeBackground"); tc = N("ShaderNodeTexCoord")
    mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.6, 2.4, 3.2); no = N("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.9; no.inputs["Detail"].default_value = 5; no.inputs["Roughness"].default_value = .56; no.inputs["Distortion"].default_value = .5
    nt.links.new(tc.outputs["Generated"], mp.inputs[0]); nt.links.new(mp.outputs[0], no.inputs[0]); r = N("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[0].color = .36, (.10, .16, .30, 1); e[1].position, e[1].color = .70, (1.0, 1.12, 1.35, 1); nt.links.new(no.outputs[0], r.inputs[0])
    dp = N("ShaderNodeVectorMath"); dp.operation = "DOT_PRODUCT"; dp.inputs[1].default_value = Vector(ct.MOON_DIR).normalized(); nt.links.new(tc.outputs["Generated"], dp.inputs[0]); g = N("ShaderNodeMapRange"); g.inputs[1].default_value = .80; g.inputs[2].default_value = 1.0; g.inputs[3].default_value = 1.0; g.inputs[4].default_value = 7.0; g.interpolation_type = "SMOOTHERSTEP"
    nt.links.new(dp.outputs["Value"], g.inputs[0]); mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = strength; nt.links.new(g.outputs[0], mu.inputs[0]); nt.links.new(r.outputs[0], b.inputs[0]); nt.links.new(mu.outputs[0], b.inputs[1]); nt.links.new(b.outputs[0], o.inputs[0])
    w.cycles.sampling_method = "NONE"; return w

# ------------------------------------------------------------ lamps from tagged objects
def _zone(p, kind):
    side = 0 if abs(p[1]) < 1.2 else (1 if p[1] > 0 else -1); return side
def _clusters(items, reach, mixed=False):
    """greedy: same circuit and kind, closer than reach -> one lamp"""
    out = []
    for it in sorted(items, key=lambda i: (i["ev"], i["ob"].name)):
        for c in out:
            if (mixed or c[0]["ev"] == it["ev"]) and np.linalg.norm(np.mean([m["c"] for m in c], 0) - it["c"]) < reach and abs(c[0]["c"][2] - it["c"][2]) < (1.7 if mixed else .8): c.append(it); break
        else: out.append([it])
    return out
def _rgb(ob, default=(1, 1, 1)): return np.array(ob["ct_rgb"][:3] if "ct_rgb" in ob else default, float)
def _toward(c):
    """horizontal direction from a storefront or counter into the open room"""
    if c[0] > 41.5:
        if abs(c[1]) > 9: return (0, -1 if c[1] > 0 else 1, 0)
        return (-1, 0, 0)
    return (0, -1 if c[1] > 0 else 1, 0)

def _pw(ob):
    """ct_power is relative: 1 = normal. Watts from older files (anything above 2) count as 1"""
    p = float(ob.get("ct_power", 1)); return p if p <= 2 else 1.0
def _ride(ev, kind):
    """slow gain over the film for one family of lamps (look.json "ride": name -> [[seconds, gain], ...]). Names: a bank id, "B" = all concourse banks, "F" = all food court banks, or a kind (neon, crt, halogen)"""
    R = power.look().get("ride", {}); b = power.bank_of(ev) or ""; k = R.get(b) or (R.get(b[0]) if b else None) or R.get(str(ev).split("_")[0] if not b and ev != "ALWAYS" else "") or R.get(kind)
    if not k: return None
    k = np.array(k, float); return power._smooth(np.interp((power.F - 1) / ct.FPS, k[:, 0], k[:, 1]), 25)
def make_lamps(scene, col):
    items = []; best = {}
    for ob in power.tagged(scene):                                      # the lead tube of each bank: a hanging bar, nearest to the middle
        if ob["ct_kind"] == "tube" and power.bank_of(ob["ct_ev"]) and ob.get("ct_fate") in (None, "ok"):
            if "ct_lead" in ob: del ob["ct_lead"]
            a, b = bounds(ob); c = (a + b) / 2; best.setdefault(power.bank_of(ob["ct_ev"]), []).append((-int(c[2] > 7.6), abs(float(c[1])), ob.name))
    for v in best.values(): bpy.data.objects[min(v)[2]]["ct_lead"] = 1
    for ob in power.tagged(scene):
        if ob.get("ct_lamp", 1) == 0 or ob.get("ct_power", 1) == 0: continue
        a, b = bounds(ob); items.append(dict(ob=ob, ev=ob["ct_ev"], kind=ob["ct_kind"], a=a, b=b, c=(a + b) / 2, s=b - a, cv=power.curve_of(ob), pw=_pw(ob)))
    made = []; S = {**SPEC, **power.look().get("watts", {})}; BG = power.look().get("bank_gain", {}); BT = power.look().get("bank_tint", {})
    def key(o, cl, watts, base=(1, 1, 1), fam=None):
        cv = power.group([m["cv"] for m in cl]) if len(cl) > 1 else cl[0]["cv"]; g = _ride(cl[0]["ev"], fam or cl[0]["kind"])
        if g is not None: cv = copy.copy(cv); cv.lit = cv.lit * g
        w = watts * float(np.mean([m["pw"] for m in cl])) * BG.get(power.bank_of(cl[0]["ev"]), 1.0); bk = power.bank_of(cl[0]["ev"]); base = np.asarray(base, float) * np.array(BT.get(bk) or BT.get(bk[:1]) or BT.get(fam or cl[0]["kind"]) or (1, 1, 1), float); power.key_light(o, cv, w, base); o["light_src"] = cl[0]["ev"]; made.append(o)
    def span(cl): return np.min([m["a"] for m in cl], 0), np.max([m["b"] for m in cl], 0)
    by = lambda *k: [i for i in items if i["kind"] in k]
    for cl in _clusters(by("tube", "sign"), 3.4):
        a, b = span(cl); c, s = (a + b) / 2, b - a; n = f"LIGHT_{cl[0]['ev']}_{len(made)}"
        if cl[0]["ev"] == "ALWAYS":                                     # EXIT signs
            key(_area(n, col, c + np.array(_toward_exit(c)) * .08, _toward_exit(c), .34, .2), cl, S["exit"], (1, .04, .02)); continue
        flat = s[2] < .35 and max(s[0], s[1]) > .5 and (cl[0]["kind"] == "tube")
        if flat and s[1] > 2.4 and c[2] > 7.5:
            key(_area(n, col, c - np.array([0, 0, .06]), (0, 0, -1), s[0] + .1, s[1], math.radians(S["bar_spread"])), cl, S["bar"] * min(s[1] / 6.6, 1)); c[2] < 9.3 and c[0] < 41 and key(_area(n + "_up", col, c + np.array([0, 0, .03]), (0, 0, 1), s[0] + .1, s[1]), cl, S["bar_up"] * min(s[1] / 6.6, 1))
        elif flat: key(_area(n, col, c - np.array([0, 0, .03]), (0, 0, -1), s[0], s[1]), cl, S["panel_soffit"] if c[2] < 6 else S["panel_gallery"])
        else:
            d = np.array(_toward(c), float); w = max(s[0], s[1])
            if cl[0]["ev"].startswith("MENU"):                      # food court: the boards light tables and floor in front of them, not the far wall; a second soft lamp in front of the counter lights its tiles
                if w < 1.5: continue
                key(_area(n, col, c + d * .1, d + np.array([0, 0, -.95]), w, .7, math.radians(125)), cl, S["menu"], _rgb(cl[0]["ob"]))
                key(_area(n + "_counter", col, c + d * 1.9 + np.array([0, 0, .45]), -d * .5 + np.array([0, 0, -1]), w * .85, .3, math.radians(105)), cl, S["counter"], (1.12, .88, .60)); continue
            key(_area(n, col, c + d * (.08 + abs(d @ s) / 2), d + np.array([0, 0, -.25]), w, max(s[2], .2)), cl, (S["menu"] if cl[0]["ev"].startswith("MENU") else S["sign"]) * np.clip(w * max(s[2], .2) / 1.0, .3, 3), _rgb(cl[0]["ob"]))
    for cl in _clusters(by("mercury"), 1.0): c = np.mean([m["c"] for m in cl], 0); key(_spot(f"LIGHT_merc_{len(made)}", col, c - np.array([0, 0, .05]), (0, 0, -1), .13, 128, .8), cl, S["mercury"] * (1 if c[2] > 6 else .25))
    for cl in _clusters(by("neon"), 1.5):
        a, b = span(cl); c, s = (a + b) / 2, b - a; col_ = np.mean([_rgb(m["ob"], (1, .3, .4)) * m["pw"] for m in cl], 0); blade = s[1] > s[0] * 1.6 and c[0] < 41
        if blade or c[0] > 41.5 and abs(c[1]) < 9: key(_point(f"LIGHT_neon_{cl[0]['ev']}", col, c, .22), cl, S["blade"] * (S["frond"] if "FROND" in cl[0]["ev"] else S["palm"] if cl[0]["ev"] == "PALM" else 1), col_ * .88 + .12 * float(col_ @ power.LUM) if cl[0]["ev"][:4] in ("FRON", "PALM") else col_)
        else: d = np.array(_toward(c), float); key(_area(f"LIGHT_neon_{cl[0]['ev']}", col, c + d * .16, d + np.array([0, 0, -.35]), max(s[0], .3), max(s[2], .2)), cl, S["neon"], col_)
    for cl in _clusters(by("crt"), 1.15, True): a, b = span(cl); c, s = (a + b) / 2, b - a; d = np.array(_toward(c), float); key(_area(f"LIGHT_crt_{cl[0]['ev']}", col, c + d * (abs(d @ s) / 2 + .06), d + np.array([0, 0, -.12]), max(s[0], .3), max(s[2], .3)), cl, S["crt"] * min(len(cl), 6) ** .8, np.mean([_rgb(m["ob"], (.45, .62, 1.0)) for m in cl], 0))
    for cl in _clusters(by("bulb"), .9):
        c = np.mean([m["c"] for m in cl], 0); pend = cl[0]["ev"] in ("ALWAYS", "PENDANT")
        if pend:
            for m in cl: m["cv"].lit = np.minimum(m["cv"].lit, 1.0)
            key(_spot("LIGHT_pendant", col, c - np.array([0, 0, .02]), (0, 0, -1), .035, S["pendant_deg"], 1.0), cl, S["pendant"], fam="pendant")
        elif cl[0]["ev"] == "CLOCK": continue
        else: key(_point(f"LIGHT_bulb_{cl[0]['ev']}_{len(made)}", col, c, .10), cl, S["bulb"] * min(len(cl), 6) / 6)
    for cl in _clusters(by("halogen"), 1.2): c = np.mean([m["c"] for m in cl], 0); up = cl[0]["ev"].startswith("FOUNTAIN"); key(_spot(f"LIGHT_hal_{cl[0]['ev']}_{len(made)}", col, c + np.array([0, 0, .05 if up else -.05]), (0, 0, 1 if up else -1), .05, 120, .7), cl, S["halogen"] * (S["fountain"] if up else 1), _rgb(cl[0]["ob"]))
    for cl in _clusters(by("flash"), 2.0): c = np.mean([m["c"] for m in cl], 0); key(_area("LIGHT_booth_flash", col, c + np.array([0, -.03, 0]), (0, -1, -.1), .22, .14), cl[:1], S["flash"]); key(_area("LIGHT_booth_glow", col, (ct.PHOTOBOOTH[0], ct.PHOTOBOOTH[1] - 1.0, 1.35), (0, -1, -.15), 1.0, 1.1), cl[:1], S["flash"] * S.get("flash_out", .5))
    ck = power.look().get("court")
    if S.get("court") and ck:                                           # the end of the hall in the hero wide and, very faint, behind the cup: night sky falling through the broken skylight on floor and walls of the court
        c = power.Curve(); c.kind = "fill"; k = np.array(ck, float); c.lit = power._smooth(np.interp((power.F - 1) / ct.FPS, k[:, 0], k[:, 1]), 15); c.lit[c.lit < 1e-6] = 0; c.rgb = np.tile(power.norm(power.kelvin(7800)), (power.N, 1)); c.cath = c.lit * 0
        o = _area("LIGHT_court_moon", col, (ct.COURT_C[0], ct.COURT_C[1], 9.3), (0, 0, -1), 7.0, 7.0); power.key_light(o, c, S["court"], tol=1e-7); made.append(o)
    if S.get("back_moon"):                                              # before the power comes back: moonlight from the food court roof runs down the wet floor and the escalator rails. Gone when the tubes strike
        c = power.Curve(); c.kind = "fill"; q = np.clip((power.F - 97) / 30.0, 0, 1); c.lit = 1 - q * q * (3 - 2 * q); c.rgb = np.tile(power.norm(power.kelvin(7600)), (power.N, 1)); c.cath = c.lit * 0
        o = _area("LIGHT_back_moon", col, (40.5, 1.5, 8.6), (-math.cos(math.radians(26)), 0, -math.sin(math.radians(26))), 4.5, .7, math.radians(32)); o.visible_glossy = True; power.key_light(o, c, S["back_moon"]); made.append(o)
    pd = [i for i in items if i["kind"] == "bulb" and i["ev"] in ("ALWAYS", "PENDANT")]
    if pd:                                                             # what the lit tabletop and the pale roof give back to the side of the cup we look at
        w = np.clip((power.F - 1010) / 90.0, 0, 1); w = w * w * (3 - 2 * w); cu = Vector(ct.CUP); e = 2 ** (power.exposure_curve().max() - power.exposure_curve())
        for n, at, k, W, sz in (("LIGHT_fill_table", (.30, -.52, .06), 3000, S["fill_table"], .40), ("LIGHT_fill_moon", (-.5, 2.1, 1.3), 8200, S["fill_moon"], 1.0)):
            c = power.Curve(); c.kind = "fill"; c.lit = w.copy(); c.rgb = np.tile(power.norm(power.kelvin(k)), (power.N, 1)); c.cath = w * 0; P = cu + Vector(at); o = _area(n, col, P, cu + Vector((0, 0, .05)) - P, sz, sz); power.key_light(o, c, W); made.append(o)
    groups = {}
    for i in by("halogen", "tube", "sign"):
        p = i["ev"].split("_")[0]
        if p in SPILL and i["c"][0] < 41 and (i["kind"] == "halogen" or abs(i["c"][1]) > 6.1): groups.setdefault(p, []).append(i)
    for p, cl in groups.items():                                        # shop light that falls out over the floor of the mall
        name, side, x0, x1 = ct.STORES[p]; w, rgb = SPILL[p]; d = Vector((0, -side, -.62)); key(_area(f"LIGHT_spill_{p}", col, ((x0 + x1) / 2, side * 6.12, 1.75), d, (x1 - x0) * .8, 1.7, math.radians(150)), cl, w * S.get("spill", 1), rgb, "spill")
    return made
SPILL = dict(RECORD=(26, (1, .55, .52)), FASHION=(30, (1, .93, .82)), ARCADE=(20, (.55, .16, 1.0)), TV=(9, (.55, .7, 1)), JEWEL=(6, (1, 1, 1)), SHOES=(12, (1, .9, .75)), PRETZEL=(10, (1, .8, .55)), TRAVEL=(6, (.7, .9, 1)))
def _toward_exit(c): return (-1, 0, 0) if c[0] > 20 else (1, 0, 0)

def settings(scene):
    L = power.look(); v = scene.view_settings; v.view_transform = L.get("view_transform", "AgX")
    try: v.look = L.get("view_look", "None")
    except TypeError as e: print("look:", e)
    v.gamma = L.get("gamma", 1.0); ev = power.exposure_curve(); v.exposure = float(ev[0]); power._key(scene, "view_settings.exposure", ev, tol=.002)
    c = scene.cycles; r = scene.render; c.use_light_tree = True; c.caustics_reflective = c.caustics_refractive = False; c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces, c.volume_bounces = 4, 1, 2, 4, 6, 0
    c.sample_clamp_direct, c.sample_clamp_indirect = 0, 4; c.use_adaptive_sampling = False; c.samples = 96;      # TABLE measured it: adaptive stops too early in the dark and loses up to one stop
    power._key(scene, "cycles.use_light_tree", np.where(power.F < 1345, 1.0, 0.0)); [setattr(k, "interpolation", "CONSTANT") for k in scene.animation_data.action.fcurve_ensure_for_datablock(scene, "cycles.use_light_tree").keyframe_points]
    c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.blur_glossy = .6
    r.use_motion_blur = True; r.motion_blur_shutter = .5; r.use_persistent_data = True; r.film_transparent = False

def mist(scene):
    """distance (3 to 63 m) in the ALPHA of the linear EXR: grade.py turns it into a trace of damp dust in the air. No volume, no extra pass file. Files saved as RGB simply have no mist"""
    vl = scene.view_layers[0]; vl.use_pass_mist = True; m = scene.world.mist_settings; m.start, m.depth, m.falloff = 3.0, 60.0, "LINEAR"
    for g in [g for g in bpy.data.node_groups if g.name.startswith("LIGHT_mist")]: bpy.data.node_groups.remove(g)
    g = bpy.data.node_groups.new("LIGHT_mist", "CompositorNodeTree"); g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); N = g.nodes.new; rl, sa, o = N("CompositorNodeRLayers"), N("CompositorNodeSetAlpha"), N("NodeGroupOutput"); rl.scene = scene
    try: sa.mode = "REPLACE_ALPHA"
    except Exception: (sa.inputs.get("Type") or sa.inputs.get("Mode")).default_value = "Replace Alpha"
    g.links.new(rl.outputs["Image"], sa.inputs["Image"]); g.links.new(rl.outputs["Mist"], sa.inputs["Alpha"]); g.links.new(sa.outputs[0], o.inputs[0]); scene.compositing_node_group = g; scene.render.use_compositing = True
    if hasattr(scene.render, "compositor_precision"): scene.render.compositor_precision = "FULL"

def apply(scene, report=True):
    col = ct.coll("LIGHT_LAMPS"); power.WINDOWS = {}
    for o in list(col.objects): bpy.data.objects.remove(o)
    bpy.context.view_layer.update(); lamps = make_lamps(scene, col); tg = power.tagged(scene); rows = []; mats = set()
    for ob in tg:
        c = power.curve_of(ob); power.key_object(ob, c); a, b = bounds(ob); mats.update(m for m in ob.data.materials if m) if ob.data else None
        rows.append(dict(name=ob.name, ev=ob["ct_ev"], kind=ob["ct_kind"], fate=c.fate, on=c.on, off=c.off, hits=c.hits, pos=[round(float(v), 2) for v in (a + b) / 2]))
    for m in mats: power.patch_material(m)
    if "LIGHT_sky" in bpy.data.worlds: scene.world = bpy.data.worlds["LIGHT_sky"]
    settings(scene); power.look().get("mist") and mist(scene); p = ct.COMMON + "/lamps.json"; full = {"SHELL", "SHOPS", "MACHINES", "TABLE"} <= {r["name"].split("_")[0] for r in rows}      # a test with half the seats must not overwrite the list
    if full: json.dump(rows, open(p + ".tmp", "w"), indent=0); os.replace(p + ".tmp", p)
    if report: print(f"LIGHT: {len(tg)} tagged, {len(lamps)} lamps, {len(mats)} emissive materials", flush=True)
    return dict(tagged=len(tg), lamps=len(lamps))

def deliver():
    """python tools/bl.py build LIGHT common/rig.py"""
    s = ct.reset(); c = ct.coll("LIGHT"); s.world = build_static(c); c["world"] = s.world; ct.save("LIGHT", "light.blend")
if __name__ == "__main__": deliver()
