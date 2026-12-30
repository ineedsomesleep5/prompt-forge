"""FIRE: the roof of TURRET2 (left of the keep) caves in, f498-756, second version.  embers = cache/FIRE/fall2 (work/FIRE/fall2.py), smoke = HOUSE6's own pictures set on that roof.
build(S, F): F = core/fire.py's names.  From f757 on core/fire.py shows the first version again (the roof is out of the picture then; R10 and R11 stay as they are)."""
import bpy, math, json, os
import path
RANGE = (498, 756)
def te(f): return max(0., 12 * (path.tw(min(f, 600)) - path.tw(505))) + (5 * (path.tw(min(f, 780)) - path.tw(600)) if f > 600 else 0.)      # event clock, = work/FIRE/fall.py
def ember_mat(S, F, wmin):
    """opaque hot flakes that cool with age: yellow-orange at the root, deep orange, dark red, black.  Never white: the glow stays under the level of the flames"""
    m = bpy.data.materials.new("FIRE_SPARK2"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new; m.cycles.emission_sampling = 'NONE'; M = F._math
    at = lambda n: (lambda a: (setattr(a, "attribute_name", n), a.outputs["Fac"])[1])(N("ShaderNodeAttribute")); clk = S.clock(nt, te).outputs[0]; wm = S.clock(nt, lambda f: float(wmin[max(0, min(len(wmin) - 1, int(f) - RANGE[0]))])).outputs[0]; w = at("w"); thin = M(nt, 'DIVIDE', w, M(nt, 'SQRT', M(nt, 'ADD', M(nt, 'MULTIPLY', w, w), M(nt, 'MULTIPLY', wm, wm))))      # share of the drawn width that is really ember
    age = M(nt, 'DIVIDE', M(nt, 'MAXIMUM', M(nt, 'SUBTRACT', clk, at("born")), 0.), at("life")); T = M(nt, 'MULTIPLY', at("hot"), M(nt, 'EXPONENT', M(nt, 'MULTIPLY', M(nt, 'POWER', age, 1.25), -.85), 0.))
    r = N("ShaderNodeValToRGB"); r.color_ramp.interpolation = 'LINEAR'; e = r.color_ramp.elements; e[0].position, e[0].color = 0., (.30, .010, .001, 1); e[1].position, e[1].color = .95, (1., .40, .060, 1)
    for p, c in ((.30, (.85, .060, .003, 1)), (.60, (1., .185, .012, 1))): e.new(p).color = c
    L(T, r.inputs[0]); em = N("ShaderNodeEmission"); L(r.outputs[0], em.inputs[0]); L(M(nt, 'MULTIPLY', M(nt, 'MULTIPLY', M(nt, 'POWER', T, 2.4), at("gain")), M(nt, 'MULTIPLY', thin, S.clock(nt, lens(F)).outputs[0])), em.inputs[1]); tr = N("ShaderNodeBsdfTransparent"); cc = N("ShaderNodeCombineColor"); tv = M(nt, 'SUBTRACT', 1., M(nt, 'MULTIPLY', thin, .88)); [L(tv, cc.inputs[i]) for i in range(3)]; L(cc.outputs[0], tr.inputs[0]); ad = N("ShaderNodeAddShader"); L(em.outputs[0], ad.inputs[0]); L(tr.outputs[0], ad.inputs[1]); o = N("ShaderNodeOutputMaterial"); L(ad.outputs[0], o.inputs[0]); return m
def rafter_mat(S, F):
    """charred beams: black, glowing only in the cracks and on the underside, and only once the roof gives way"""
    m = bpy.data.materials.new("FIRE_RAFTER"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); m.cycles.emission_sampling = 'NONE'; M = F._math
    a = N("ShaderNodeAttribute"); a.attribute_name = "lco"; h = N("ShaderNodeAttribute"); h.attribute_name = "ember"; n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.6; n.inputs["Detail"].default_value = 7; n.inputs["Roughness"].default_value = .62; L(a.outputs["Vector"], n.inputs["Vector"])
    g = M(nt, 'MULTIPLY', M(nt, 'SUBTRACT', M(nt, 'ADD', n.outputs[0], M(nt, 'MULTIPLY', h.outputs["Fac"], .30)), .60), 4.2, True); up = S.clock(nt, lambda f: min(1., te(f) / .22) ** 2).outputs[0]
    end = S.clock(nt, lambda f: (lambda u: u * u * (3 - 2 * u))(max(0., min(1., (f - 736) / 20.)))).outputs[0]; g = M(nt, 'MAXIMUM', g, M(nt, 'MULTIPLY', end, .74))          # f736-756: over to the look of the first version, which takes over at f757 at the edge of the picture
    bs.inputs["Base Color"].default_value = (.016, .014, .013, 1); bs.inputs["Roughness"].default_value = .85; L(F._mix(nt, (1., .085, .006), (1., .33, .040), g), bs.inputs["Emission Color"]); L(M(nt, 'MULTIPLY', M(nt, 'MULTIPLY', M(nt, 'POWER', g, 1.7), up), 4.2), bs.inputs["Emission Strength"]); return m
POWER = 30.
def lens(F):
    """the lens spreads every ember over a disc (4 px at f680, 14 px at f560 and f650): part of the lost brightness comes back"""
    C = {int(e["n"]): e for e in json.load(open(F.P("core", "cams", "FILM.json")))["f"]}
    def g(f): e = C[max(1, min(864, int(f)))]; l = e["lens"] / 1000; c = l * l / (e["fstop"] * (e["focus"] - l)) / .036 * 1920; return POWER * ((min(c, 20.) + 5.) / 9.3) ** .8
    return g
SMOKE = (("s0", .945, .85, 1., .55, 3.4), ("s1", .905, .55, .85, .40, 2.2))      # picture, distance (embers .92), opacity, sky light, fire light, flame
K = .70; FOOT = (142., 23.5, 2.9)
def smoke(S, F, z0):
    import ground; C = json.load(open(F.P("cache", "FIRE", "HOUSE6", "cards.json"))); a6 = F.FIRES["HOUSE6"]["at"]; FC = {int(e["n"]): e["loc"] for e in json.load(open(F.P("core", "cams", "FILM.json")))["f"]}; C0 = (60., 0., 1.7); out = []
    foot = (FOOT[0], FOOT[1], z0 + FOOT[2])
    for s, dist, op, sky, warm, flame in SMOKE:
        cd = C[s[1:]] if s[1:] in C else C[s]; fr = sorted(int(f) for f in cd if int(f) <= 697); last = fr[-1]; first = F.P("cache", "FIRE", "HOUSE6", f"{s}_{fr[0]:04d}.exr"); nm = f"FIRE_FALLSMOKE_{s}"
        m = F.card_material(nm, first, last, flame=1., smoke=1., sky=1., power=1.7); nt = m.node_tree; L = nt.links.new; fade = S.clock(nt, lambda f: (lambda u: u * u * (3 - 2 * u))(min(1., te(f) / .30))).outputs[0]; M = F._math
        em = [n for n in nt.nodes if n.type == 'EMISSION']; gains = (flame, warm, sky)
        for e, g in zip(em, gains): src = e.inputs[1].links[0].from_socket; L(M(nt, 'MULTIPLY', M(nt, 'MULTIPLY', src, g), fade), e.inputs[1])
        em[2].inputs[0].default_value = (.060, .062, .070, 1); tex = next(n for n in nt.nodes if n.type == 'TEX_IMAGE'); cc = next(n for n in nt.nodes if n.type in ('COMBINE_COLOR', 'COMBRGB')); inv = M(nt, 'SUBTRACT', 1., M(nt, 'MULTIPLY', M(nt, 'MULTIPLY', tex.outputs[1], op), fade), True); [L(inv, cc.inputs[i]) for i in range(3)]
        o = bpy.data.objects.new(nm, F.card_mesh()); F._coll().objects.link(o); o.data.materials.append(m)
        for a in ("visible_diffuse", "visible_shadow", "visible_volume_scatter"): setattr(o, a, False)
        K_ = {}
        for f in S.span():
            f_ = max(1, min(864, f)); x, y, z, w, sx, sy = cd[str(max(fr[0], min(last, f_)))]; cam = FC[f_]; c6 = FC[max(fr[0], min(last, f_))]; yaw = math.atan2(foot[1] - cam[1], foot[0] - cam[0]) - math.pi; dy = yaw - (math.atan2(a6[1] - c6[1], a6[0] - c6[0]) - math.pi); u = min(1., te(f) / .30); k = K * (.60 + .40 * u * u * (3 - 2 * u) + .10 * max(0., te(f) - .3))
            dx, dz = x - a6[0], y - a6[1]; p = (foot[0] + k * (dx * math.cos(dy) - dz * math.sin(dy)), foot[1] + k * (dx * math.sin(dy) + dz * math.cos(dy)), foot[2] + k * (z - a6[2])); K_[f] = (tuple(c + (q - c) * dist for q, c in zip(p, C0)), yaw, (sx * k * dist, sy * k * dist, 1.))
        S.key(o, "location", {f: v[0] for f, v in K_.items()}, 'LINEAR'); S.key(o, "scale", {f: v[2] for f, v in K_.items()}, 'LINEAR'); S.key(o, "rotation_euler", {f: (math.pi / 2, 0, v[1] + math.pi / 2) for f, v in K_.items()}, 'LINEAR'); out.append(o)
    return out
def build(S, F):
    if not S.needs(*RANGE, 0): return
    import numpy as np, ground; z0 = float(ground.ground_z(141., 25.)); D = np.load(F.P("cache", "FIRE", "fall2", "fall2.npz")); o = F.pc2_mesh(S, "FIRE_FALL2", "fall2", "fall2", ((1, True), (498, False), (757, True))); me = o.data
    for n in ("born", "life", "hot", "gain", "w"): F._attr(me, n, 'FLOAT', 'POINT', D[n])
    me.materials.clear(); me.materials.append(rafter_mat(S, F)); me.materials.append(ember_mat(S, F, D["wmin"])); ns = int(D["nsp"]); me.polygons.foreach_set("material_index", (np.arange(len(me.polygons)) < ns).astype(np.int32))
    for q in smoke(S, F, z0):
        for f, h in ((1, True), (498, False), (757, True)): q.hide_render = h; q.keyframe_insert("hide_render", frame=f)
