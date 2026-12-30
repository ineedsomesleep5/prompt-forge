"""B5 THE BANNER (f433-552). Owner: FIRE. A burning war banner across the path at x = 51.8: simulated thread by thread (work/FIRE/cloth.py), mesh + PC2 (cloth_mesh.py), its fire (banner.py) as depth-sorted cards that ride on the film camera.
Everything is baked under cache/FIRE/banner; re-run banner.py after camera changes."""
import bpy, os, sys, math, json
import numpy as np
from mathutils import Vector
ROOT = os.path.dirname(os.path.abspath(__file__))
while not os.path.exists(os.path.join(ROOT, "core", "path.py")): ROOT = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(ROOT, "core"))
import path, fire
RANGE = (300, 560); GLOW = .55; XC, Y0, Y1, TOP, BOT = 51.78, -.66, .37, 3.35, .55; DISC = (-.06, 1.70, .27); HU, HV = -.080, 1.673; DX = .325
def P(*a): return os.path.join(ROOT, *a)
def cloth_material(S, uvname="cuv"):
    m = bpy.data.materials.new("FIRE_BANNER"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); M = lambda op, a, b=0., c=False: fire._math(nt, op, a, b, c); X = lambda a, b, f: fire._mix(nt, a, b, f)
    def at(n, o="Fac"): a = N("ShaderNodeAttribute"); a.attribute_name = n; return a.outputs[o]
    def ss(x, a, b): r = N("ShaderNodeMapRange"); r.interpolation_type = 'SMOOTHSTEP'; L(x, r.inputs[0]); r.inputs[1].default_value = a; r.inputs[2].default_value = b; return r.outputs[0]
    def nz(v, s, d=4., sc=None):
        t = N("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = s; t.inputs["Detail"].default_value = d
        if sc: mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = sc; L(v, mp.inputs[0]); v = mp.outputs[0]
        L(v, t.inputs["Vector"]); return t
    uv = at("cuv", "Vector"); wob = nz(uv, 26, 3); add = N("ShaderNodeVectorMath"); add.operation = 'MULTIPLY_ADD'; add.inputs[1].default_value = (.0045,) * 3; L(wob.outputs["Color"], add.inputs[0]); L(uv, add.inputs[2]); sp = N("ShaderNodeSeparateXYZ"); L(add.outputs[0], sp.inputs[0]); f = S.clock(nt, "f").outputs[0]
    # plain weave, coarse hemp yarn 2.8 mm
    u, v = M('MULTIPLY', sp.outputs[0], 357.), M('MULTIPLY', sp.outputs[1], 357.); iu, iv = M('FLOOR', u), M('FLOOR', v); cu, cv = M('SUBTRACT', M('MULTIPLY', M('FRACT', u), 2.), 1.), M('SUBTRACT', M('MULTIPLY', M('FRACT', v), 2.), 1.); eu, ev = M('MULTIPLY', cu, cu), M('MULTIPLY', cv, cv)
    ou = M('MULTIPLY', M('SINE', M('MULTIPLY', M('ADD', v, iu), math.pi)), .32); ov = M('MULTIPLY', M('SINE', M('MULTIPLY', M('ADD', u, iv), math.pi)), -.32); hu = M('MULTIPLY', M('SUBTRACT', 1., eu), M('ADD', ou, .68)); hv = M('MULTIPLY', M('SUBTRACT', 1., ev), M('ADD', ov, .68)); H = M('MAXIMUM', hu, hv); gap = M('MULTIPLY', eu, ev)
    s1 = nz(uv, 60, 3, (5.5, .25, 1)); s2 = nz(uv, 60, 3, (.25, 5.5, 1)); slub = M('MULTIPLY', M('ADD', s1.outputs[0], s2.outputs[0]), .5); cd = N("ShaderNodeCameraData"); near = M('SUBTRACT', 1., ss(cd.outputs["View Distance"], 2.4, 5.5)); Hn = M('ADD', M('MULTIPLY', H, near), M('MULTIPLY', M('SUBTRACT', 1., near), .62))
    # dye, painted disc, scorch
    big = nz(uv, 7, 5); fine = nz(uv, 160, 4); d = N("ShaderNodeVectorMath"); d.operation = 'DISTANCE'; L(uv, d.inputs[0]); d.inputs[1].default_value = (DISC[0], DISC[1], 0); dd = M('ADD', d.outputs["Value"], M('MULTIPLY', M('SUBTRACT', s2.outputs[0], .5), .009)); paint = nz(uv, 9, 5, (.9, 9., 1)); pst = N("ShaderNodeMapping"); pst.inputs["Rotation"].default_value = (0, 0, .55); pst.inputs["Scale"].default_value = (14., 170., 1.); L(uv, pst.inputs[0]); stroke = N("ShaderNodeTexNoise"); stroke.inputs["Scale"].default_value = 1.; stroke.inputs["Detail"].default_value = 5; L(pst.outputs[0], stroke.inputs["Vector"])
    de = M('ADD', dd, M('ADD', M('MULTIPLY', M('SUBTRACT', stroke.outputs[0], .5), .030), M('MULTIPLY', M('SUBTRACT', big.outputs[0], .5), .050))); disc = M('SUBTRACT', 1., ss(de, DISC[2] - .010, DISC[2] + .008)); dry = ss(M('ADD', M('MULTIPLY', stroke.outputs[0], .75), M('MULTIPLY', slub, .35)), .36, .56); wear = ss(M('ADD', M('MULTIPLY', slub, .45), M('MULTIPLY', big.outputs[0], .65)), .42, .60); disc = M('MULTIPLY', disc, M('ADD', M('MULTIPLY', M('MULTIPLY', dry, wear), .62), .30))
    dye = X((.020, .027, .056), (.072, .094, .150), ss(M('ADD', M('MULTIPLY', big.outputs[0], .75), M('MULTIPLY', slub, .45)), .42, .78)); shade = M('ADD', .72, M('MULTIPLY', M('SUBTRACT', slub, .30), 1.4))
    def seam(c, ax, w=.0016): return M('SUBTRACT', 1., ss(M('ABSOLUTE', M('SUBTRACT', sp.outputs[ax], c)), w * .4, w * 1.6))
    def stitch(c, ax): return M('MULTIPLY', M('MULTIPLY', M('SUBTRACT', 1., ss(M('ABSOLUTE', M('SUBTRACT', sp.outputs[ax], c)), .0008, .0020)), M('GREATER_THAN', M('FRACT', M('MULTIPLY', sp.outputs[1 - ax], 62.)), .42)), .55)
    seams = M('MAXIMUM', M('MAXIMUM', seam(-.305, 0), seam(.045, 0)), M('MAXIMUM', seam(Y1 - .028, 0), M('MAXIMUM', seam(Y0 + .028, 0), seam(TOP - .040, 1)))); sts = M('MAXIMUM', M('MAXIMUM', stitch(-.297, 0), stitch(.053, 0)), M('MAXIMUM', stitch(Y1 - .034, 0), M('MAXIMUM', stitch(Y0 + .034, 0), stitch(TOP - .046, 1))))
    dye = X(X(dye, (.006, .008, .014), M('MULTIPLY', seams, .85)), (.30, .27, .21), sts); col = X(dye, X((.34, .27, .17), (.62, .55, .43), M('MULTIPLY', wear, M('ADD', .35, M('MULTIPLY', stroke.outputs[0], .8)))), disc); csc = N('ShaderNodeVectorMath'); csc.operation = 'SCALE'; L(col, csc.inputs[0]); L(shade, csc.inputs['Scale']); col = csc.outputs[0]; sco = at("scorch"); sn = M('ADD', sco, M('MULTIPLY', M('SUBTRACT', big.outputs[0], .5), .7)); col = X(col, (.075, .032, .013), ss(sn, .28, .72))
    rip = N("ShaderNodeVectorMath"); rip.operation = 'DISTANCE'; L(uv, rip.inputs[0]); rip.inputs[1].default_value = (HU, HV, 0); after = M('MULTIPLY', ss(f, 475.5, 479.5), M('SUBTRACT', 1., ss(rip.outputs['Value'], .22, .52))); blot = nz(uv, 19, 7); burnt = M('MULTIPLY', after, ss(blot.outputs[0], .40, .56))
    rr = M('ADD', rip.outputs['Value'], M('ADD', M('MULTIPLY', M('SUBTRACT', blot.outputs[0], .5), .050), M('MULTIPLY', M('SUBTRACT', fine.outputs[0], .5), .010))); Rf = S.clock(nt, lambda q: float(np.interp(q, [470.6, 471.5, 473, 475, 477, 479, 482], [0., .010, .026, .050, .088, .150, .230]))).outputs[0]; ins = M('SUBTRACT', 1., ss(M('SUBTRACT', rr, Rf), -.004, .002)); halo = M('MULTIPLY', M('GREATER_THAN', Rf, .004), M('SUBTRACT', 1., ss(M('SUBTRACT', rr, Rf), .002, .045))); ringw = M('ADD', .0022, M('MULTIPLY', Rf, .030)); ring = M('MULTIPLY', M('GREATER_THAN', Rf, .004), M('SUBTRACT', 1., ss(M('DIVIDE', M('ABSOLUTE', M('SUBTRACT', rr, Rf)), ringw), .3, 1.5))); ins = M('MULTIPLY', ins, M('GREATER_THAN', Rf, .004))
    col = X(col, (.055, .022, .008), M('MULTIPLY', halo, .85)); bd = at("bd"); en = nz(uv, 55, 6); e2 = nz(uv, 420, 3); rag = M('ADD', M('MULTIPLY', M('SUBTRACT', en.outputs[0], .5), .030), M('MULTIPLY', M('SUBTRACT', e2.outputs[0], .5), .006)); q = M('ADD', bd, rag)       # metres above the ragged burnt edge
    age = M('SUBTRACT', f, at("tear")); torn = ss(age, -.1, 1.4); ch = M('MAXIMUM', M('SUBTRACT', 1., ss(q, .011, .040)), M('MAXIMUM', M('MULTIPLY', torn, .85), M('MAXIMUM', M('MULTIPLY', burnt, .93), M('MULTIPLY', ins, .90)))); col = X(col, (.006, .0055, .005), ch); col = X((0, 0, 0), col, M('ADD', M('MULTIPLY', Hn, .75), .25)); L(col, bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .88; bs.inputs["Specular IOR Level"].default_value = .25
    bs.inputs["Sheen Weight"].default_value = .25; bs.inputs["Sheen Roughness"].default_value = .4; b = N("ShaderNodeBump"); b.inputs["Distance"].default_value = .0013; L(M('MULTIPLY', near, .9), b.inputs["Strength"]); L(M('ADD', H, M('MULTIPLY', fine.outputs[0], .25)), b.inputs["Height"]); L(b.outputs[0], bs.inputs["Normal"])
    # fire light, measured from the flames themselves: front and through the weave
    im = bpy.data.images.load(P("cache", "FIRE", "banner2", "light_0300.exr")); im.source = 'SEQUENCE'; im.colorspace_settings.name = 'Non-Color'; t = N("ShaderNodeTexImage"); t.image = im; t.extension = 'EXTEND'; t.interpolation = 'Cubic'; iu_ = t.image_user; iu_.frame_start = 300; iu_.frame_offset = 299; iu_.frame_duration = 225; iu_.use_auto_refresh = True; L(at("iuv", "Vector"), t.inputs[0]); sl = N("ShaderNodeSeparateColor"); L(t.outputs[0], sl.inputs[0])
    comp = lambda x: M('DIVIDE', x, M('ADD', 1., M('MULTIPLY', x, 4.2)))
    lF, lB = comp(sl.outputs[0]), comp(sl.outputs[1])
    trans = X((.115, .042, .016), (.80, .37, .12), disc); trans = X(trans, (.16, .040, .008), ss(sn, .28, .72)); trans = X(trans, (.004, .001, .0), ch); th = M('ADD', M('MULTIPLY', M('SUBTRACT', 1., Hn), 2.1), M('MULTIPLY', slub, .5)); th = M('MULTIPLY', M('POWER', th, 1.5), 1.)
    def sc(c, k): n = N("ShaderNodeVectorMath"); n.operation = 'SCALE'; L(c, n.inputs[0]); L(k, n.inputs["Scale"]); return n.outputs[0]
    def mul(c, t3): n = N("ShaderNodeVectorMath"); n.operation = 'MULTIPLY'; L(c, n.inputs[0]); n.inputs[1].default_value = t3; return n.outputs[0]
    def plus(a, c): n = N("ShaderNodeVectorMath"); n.operation = 'ADD'; L(a, n.inputs[0]); L(c, n.inputs[1]); return n.outputs[0]
    # relief: the light comes from the flames below and beside
    ge = N("ShaderNodeNewGeometry"); dt = N("ShaderNodeVectorMath"); dt.operation = 'DOT_PRODUCT'; bn = N("ShaderNodeBump"); bn.inputs["Distance"].default_value = .0014; L(M('MULTIPLY', near, .7), bn.inputs["Strength"]); L(M('ADD', H, M('MULTIPLY', fine.outputs[0], .3)), bn.inputs["Height"]); L(bn.outputs[0], dt.inputs[0]); dt.inputs[1].default_value = (-.45, -.55, -.70); bf = M('SUBTRACT', 1., M('MULTIPLY', ge.outputs['Backfacing'], 2.)); rel = M('MAXIMUM', M('ADD', M('MULTIPLY', M('SUBTRACT', M('MULTIPLY', dt.outputs['Value'], bf), .45), 2.3), .85), .12); rb = M('MAXIMUM', M('SUBTRACT', 1.55, M('MULTIPLY', rel, .6)), .35)
    lF, lB = M('MULTIPLY', lF, rel), M('MULTIPLY', lB, rb)
    el = plus(sc(trans, M('MULTIPLY', M('MULTIPLY', lB, th), 38.)), mul(sc(col, M('MULTIPLY', lF, 10.)), (1., .40, .11)))
    d2 = N("ShaderNodeVectorMath"); d2.operation = 'DOT_PRODUCT'; L(bn.outputs[0], d2.inputs[0]); d2.inputs[1].default_value = (.955, .06, .29); thru = M('MULTIPLY', M('POWER', M('ABSOLUTE', d2.outputs['Value']), 1.8), M('ADD', .30, M('MULTIPLY', th, .75))); tcol = X((.060, .034, .030), (.62, .33, .15), disc); tcol = X(tcol, (.16, .055, .012), M('MULTIPLY', ss(sn, .28, .72), .8)); tcol = X(tcol, (0, 0, 0), ch); el = plus(el, sc(tcol, M('MULTIPLY', thru, GLOW)))
    # the ember line along burnt and torn edges, hot thread ends
    pat = ss(M('ADD', M('MULTIPLY', nz(uv, 38, 3).outputs[0], .7), M('MULTIPLY', e2.outputs[0], .45)), .44, .72); line = M('MULTIPLY', M('SUBTRACT', 1., ss(q, .0004, .0034)), pat); tl = M('MULTIPLY', M('MULTIPLY', ss(age, -.35, .5), M('SUBTRACT', 1., ss(age, 6., 26.))), M('MULTIPLY', pat, .8)); hot = M('MULTIPLY', at("hot"), M('ADD', M('MULTIPLY', pat, .7), .3)); vein = M('MULTIPLY', M('MULTIPLY', after, M('SUBTRACT', 1., ss(M('ABSOLUTE', M('SUBTRACT', blot.outputs[0], .485)), .002, .016))), M('MULTIPLY', pat, .75)); veins2 = M('MULTIPLY', M('MULTIPLY', ins, M('SUBTRACT', 1., ss(M('ABSOLUTE', M('SUBTRACT', blot.outputs[0], .5)), .004, .030))), M('MULTIPLY', pat, .7)); g = M('MAXIMUM', M('MAXIMUM', M('MAXIMUM', M('MAXIMUM', line, tl), hot), vein), M('MAXIMUM', M('MULTIPLY', ring, M('ADD', .62, M('MULTIPLY', pat, .5))), veins2)); gc = X((1., .10, .008), (1., .42, .09), g); el = plus(el, sc(gc, M('MULTIPLY', M('POWER', g, 1.6), 9.)))
    L(el, bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = 1.; m.cycles.emission_sampling = 'NONE'
    tr = N("ShaderNodeBsdfTranslucent"); L(col, tr.inputs[0]); mx = N("ShaderNodeMixShader"); mx.inputs[0].default_value = .22; L(bs.outputs[0], mx.inputs[1]); L(tr.outputs[0], mx.inputs[2]); ad = N("ShaderNodeAddShader"); em = N("ShaderNodeEmission"); 
    alive = M('MULTIPLY', M('LESS_THAN', f, at("tbreak")), M('GREATER_THAN', f, at("tborn"))); solid = M('MAXIMUM', at("thread"), M('MULTIPLY', M('GREATER_THAN', q, -.001), M('SUBTRACT', 1., M('MULTIPLY', M('GREATER_THAN', gap, M('SUBTRACT', .60, M('MULTIPLY', M('MULTIPLY', ss(f, 471.5, 476.5), M('SUBTRACT', 1., ss(rip.outputs['Value'], .05, .26))), .36))), near)))); al = M('MULTIPLY', alive, solid); tp = N("ShaderNodeBsdfTransparent"); mo = N("ShaderNodeMixShader"); L(al, mo.inputs[0]); L(tp.outputs[0], mo.inputs[1]); L(mx.outputs[0], mo.inputs[2]); L(mo.outputs[0], out.inputs[0]); return m
def cloth(S, c):
    D = np.load(P("cache", "FIRE", "banner2", "mesh.npz")); C = np.load(P("cache", "FIRE", "banner2", "cloth.npz")); me = bpy.data.meshes.new("FIRE_BANNER"); V, Fq = D["rest"], D["faces"]; me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(Fq.size); me.loops.foreach_set("vertex_index", Fq.ravel()); me.polygons.add(len(Fq)); me.polygons.foreach_set("loop_start", np.arange(0, Fq.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(Fq), bool))
    A = lambda n, k, d, v: fire._attr(me, n, k, d, v); uv = D["uv"]; Y, Z = C["yy"][:, 0], C["zz"][0]; A("cuv", 'FLOAT_VECTOR', 'POINT', np.c_[uv, uv[:, 0] * 0]); A("iuv", 'FLOAT_VECTOR', 'POINT', np.c_[np.interp(uv[:, 0], Y, np.arange(len(Y)) + .5) / len(Y), np.interp(uv[:, 1], Z, np.arange(len(Z)) + .5) / len(Z), uv[:, 0] * 0])
    for n in ("bd", "scorch", "hot", "tear", "thread"): A(n, 'FLOAT', 'POINT', D[n])
    for n in ("tbreak", "tborn"): A(n, 'FLOAT', 'FACE', D[n])
    o = bpy.data.objects.new("FIRE_BANNER", me); c.objects.link(o); me.materials.append(cloth_material(S)); mc = o.modifiers.new("cloth", 'MESH_CACHE'); mc.cache_format = 'PC2'; mc.filepath = P("cache", "FIRE", "banner2", "banner.pc2"); mc.frame_start = float(D["F0"]); mc.interpolation = 'LINEAR'; mc.deform_mode = 'OVERWRITE'; o["blur"] = 1; return o
def tube(V, F, pts, rad, n=12):
    b = len(V); pts = [Vector(p) for p in pts]
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); u = d.cross(Vector((.31, .2, .93))).normalized() if abs(d.z) < .9 else d.cross(Vector((1, 0, 0))).normalized(); w = d.cross(u); r = rad[i] if hasattr(rad, "__len__") else rad
        for j in range(n): a = math.tau * j / n; V.append(p + (u * math.cos(a) + w * math.sin(a)) * r)
    for i in range(len(pts) - 1):
        for j in range(n): F.append((b + i * n + j, b + i * n + (j + 1) % n, b + (i + 1) * n + (j + 1) % n, b + (i + 1) * n + j))
    F.append(tuple(b + j for j in range(n))[::-1]); F.append(tuple(b + (len(pts) - 1) * n + j for j in range(n)))
def pole(S, c, XC=XC + DX):
    """bamboo pole and crossbar, tied with straw rope; cloth loops"""
    rnd = np.random.default_rng(12); gz = getattr(S, "ground_z", lambda x, y: 0.)(XC, Y1 + .06); V, F = [], []
    def bamboo(a, b, r):
        a, b = Vector(a), Vector(b); l = (b - a).length; pts, rad = [], []; z = 0; nod = [0]
        while nod[-1] < l: nod.append(nod[-1] + rnd.uniform(.24, .33))
        t = np.unique(np.concatenate([np.linspace(0, l, 40)] + [np.array((k - .012, k - .004, k, k + .004, k + .014)) for k in nod if .02 < k < l - .02])); side = Vector((.6, .8, 0)).cross((b - a).normalized()).normalized()
        for s in t: k = min(abs(s - q) for q in nod); pts.append(a + (b - a) * (s / l) + side * .012 * math.sin(s * 1.9 + 1)); rad.append(r * (1 - .10 * s / l) * (1 + .13 * math.exp(-(k / .005) ** 2) - .04 * math.exp(-((k - .010) / .006) ** 2)))
        tube(V, F, pts, rad, 20)
    px = XC + .012; bamboo((px + .05, Y1 + .10, gz - .15), (px, Y1 + .045, TOP + .32), .021); bamboo((px + .035, Y1 + .20, TOP + .035), (px + .03, Y0 - .10, TOP + .06), .014); nb = len(F)
    def loop(ce, ax, r, turns=1., rr=.0035, n=36):
        ax = Vector(ax).normalized(); u = ax.cross(Vector((1, 0, 0))).normalized(); w = ax.cross(u); tube(V, F, [Vector(ce) + (u * math.cos(a) + w * math.sin(a)) * r + ax * (rr * 1.9 * a / math.tau - rr * turns) for a in np.linspace(0, math.tau * turns, int(n * turns) + 1)], rr, 8)
    for z in np.arange(BOT + .05, TOP, .30):
        if z > 1.25: loop((px + .01, Y1 + .045 + .055 * (TOP + .32 - z) / 3.6, z), (.05, 0, 1), .029, 1.6)
    for k, y in enumerate(np.linspace(Y0 + .02, Y1 - .02, 9)): loop((px + .03, y, TOP + .045), (0, 1, .02), .023 + (0, .034, .006, 0, .025, .005, 0, .014, 0)[k], 1.5 if k else 1.1)
    for k, ax in ((0, (0, .6, 1)), (1, (0, -.6, 1))): loop((px + .01, Y1 + .05, TOP + .05), ax, .034, 4., .0042)
    me = bpy.data.meshes.new("FIRE_POLE"); me.from_pydata([tuple(v) for v in V], [], F); me.polygons.foreach_set("use_smooth", [True] * len(F)); o = bpy.data.objects.new("FIRE_POLE", me); c.objects.link(o)
    for k, (base, dark) in enumerate((((.22, .135, .05), (.07, .035, .012)), ((.20, .15, .085), (.05, .035, .02)))):
        m = bpy.data.materials.new(f"FIRE_POLE{k}"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); co = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (60, 60, 2.5) if k == 0 else (300, 300, 300); L(co.outputs["Object"], mp.inputs[0]); n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1; n.inputs["Detail"].default_value = 6; L(mp.outputs[0], n.inputs["Vector"]); s = N("ShaderNodeSeparateXYZ"); L(co.outputs["Object"], s.inputs[0]); n2 = N("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 9; n2.inputs["Detail"].default_value = 5; L(co.outputs["Object"], n2.inputs["Vector"])
        ch = fire._math(nt, 'MULTIPLY', fire._math(nt, 'SUBTRACT', fire._math(nt, 'ADD', 1.95, fire._math(nt, 'MULTIPLY', n2.outputs[0], 1.6)), s.outputs[2]), 1.8, True); L(fire._mix(nt, fire._mix(nt, dark, base, n.outputs[0]), (.008, .007, .006), ch), bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .42 if k == 0 else .9
        bu = N("ShaderNodeBump"); bu.inputs["Distance"].default_value = .0012; L(n.outputs[0], bu.inputs["Height"]); L(bu.outputs[0], bs.inputs["Normal"]); me.materials.append(m)
    me.polygons.foreach_set("material_index", [0 if i < nb else 1 for i in range(len(F))]); return o
def flames(S, c, cam, js="cards", pre="f"):
    """cards ride on the camera: baked for exactly this lens, so they cover the picture pixel for pixel"""
    R = json.load(open(P("cache", "FIRE", "banner2", js + ".json"))); fr = sorted(map(int, R)); obs = []; pr = bpy.context.preferences.edit
    for k in range(len(R[str(fr[0])]["d"])):
        us = [f for f in fr if k in R[str(f)]["used"] and S.needs(f, f, 1)]
        if not us: continue
        o = bpy.data.objects.new(f"FIRE_B{pre}{k}", fire.card_mesh()); c.objects.link(o); o.data.materials.append(fire.rgb_material(f"FIRE_B{pre}{k}", P("cache", "FIRE", "banner2", f"{pre}{k}_{fr[0]:04d}.exr"), fr[-1])); o.parent = cam; o["blur"] = 1; obs.append(o)
        for a in ("visible_diffuse", "visible_shadow", "visible_volume_scatter"): setattr(o, a, False)
        old = pr.keyframe_new_interpolation_type; pr.keyframe_new_interpolation_type = 'CONSTANT'
        for f in fr:
            if not S.needs(f, f, 2): continue
            e = R[str(f)]; d = e["d"][k]; x0, x1, y0, y1 = [v * d * 36 / S.cam_at(f).lens for v in e["r"]]; o.location = ((x0 + x1) / 2, (y0 + y1) / 2, -d); o.scale = (x1 - x0, y1 - y0, 1); on = k in e["used"]; o.hide_render = not on; o.keyframe_insert("hide_render", frame=f)
            for dp in ("location", "scale"): o.keyframe_insert(dp, frame=f - .5)
        o.hide_render = True; o.keyframe_insert("hide_render", frame=1); o.keyframe_insert("hide_render", frame=fr[-1] + 1); pr.keyframe_new_interpolation_type = old
    return obs
def burst(S, c):
    """embers and scraps the arrow tears out of the cloth"""
    if not S.needs(474, 552): return
    D = np.load(P("cache", "FIRE", "banner2", "burst.npz")); me = bpy.data.meshes.new("FIRE_BURST"); V, Fq = D["rest"], D["faces"]; me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(Fq.size); me.loops.foreach_set("vertex_index", Fq.ravel()); me.polygons.add(len(Fq)); me.polygons.foreach_set("loop_start", np.arange(0, Fq.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(Fq), bool))
    for n, k in (("ember", "heat"), ("rim", "rim")): fire._attr(me, n, 'FLOAT', 'POINT', D[k])
    fire._attr(me, "lco", 'FLOAT_VECTOR', 'POINT', D["lco"])
    fire._flakes(); o = bpy.data.objects.new("FIRE_BURST", me); c.objects.link(o); me.materials.append(bpy.data.materials["FIRE_EMBER"]); mc = o.modifiers.new("burst", 'MESH_CACHE'); mc.cache_format = 'PC2'; mc.filepath = P("cache", "FIRE", "banner2", "burst.pc2"); mc.frame_start = float(D["F0"]); mc.interpolation = 'LINEAR'; mc.deform_mode = 'OVERWRITE'; o["blur"] = 1
    for f, h in ((1, True), (477, False), (553, True)): o.hide_render = h; o.keyframe_insert("hide_render", frame=f)
def drips(S):
    """burning crumbs that fall from the hem, world clock"""
    if S.needs(300, 478) and os.path.exists(P("cache", "FIRE", "banner2", "drip.pc2")): fire.pc2_mesh(S, "FIRE_DRIP", "banner2", "drip", ((1, True), (300, False), (486, True)))
def build(S):
    c = fire._coll(); cl = cloth(S, c); pole(S, c); burst(S, c); drips(S); flames(S, c, S.camera()); flames(S, c, S.camera(), "shaft", "g")
    for f, h in ((1, True), (RANGE[0], False), (512, True)): cl.hide_render = h; cl.keyframe_insert("hide_render", frame=f)
    ex = bpy.data.collections.new("FIRE_B5_NOT"); ex.objects.link(cl)
    for q in ex.collection_objects: q.light_linking.link_state = 'EXCLUDE'      # the cloth has its own measured fire light
    l = fire.lamp("SHAFT", (0, 0, 0), 1., (474, 510), .035); l["look_keep"] = 1; l.data.animation_data_clear()
    for f in range(474, 512): t = path.tip(f); l.location = (t[0] - .30, t[1] - .035, t[2] + .055); l.keyframe_insert("location", frame=f); l.data.energy = 1.3 * float(np.interp(f, [475, 479, 490, 508], [0, 1, .9, 0])) * fire.flicker(f * 1., 3); l.data.keyframe_insert("energy", frame=f)
    for i, (p, w, sz, r) in enumerate((((XC - .34, -.10, 1.10), 26, .16, (300, 560)), ((XC + .30, .10, 1.45), 30, .20, (300, 560)))):
        l = fire.lamp(f"BANNER{i}", p, w, r, sz); l["look_keep"] = 1; l.light_linking.receiver_collection = ex
