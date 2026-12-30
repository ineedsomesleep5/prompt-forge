import re
def edit(p, reps):
    s = open(p, encoding='utf8').read()
    for a, b in reps:
        assert s.count(a) == 1, (p, s.count(a), a[:90]); s = s.replace(a, b)
    compile(s, p, 'exec'); open(p, 'w', encoding='utf8').write(s)
# ---- the mask: worn lacquer
p = 'work/ARCHER/bdraw.py'; s = open(p, encoding='utf8').read()
a = s.index("    chip = R(M('ADD', M('ADD', M('MULTIPLY', high, .55)"); b = s.index("def tarnish(m):")
s = s[:a] + '''    def vary(sc, off): x = N.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY_ADD'; L.new(rco, x.inputs[0]); x.inputs[1].default_value = sc; x.inputs[2].default_value = off; return x.outputs[0]
    def tex(vec, det=3.): x = N.new('ShaderNodeTexNoise'); L.new(vec, x.inputs['Vector']); x.inputs['Scale'].default_value = 1.; x.inputs['Detail'].default_value = det; return x.outputs[0]
    def cracks(sc, w0, w1):
        d = N.new('ShaderNodeVectorMath'); d.operation = 'MULTIPLY_ADD'; q = N.new('ShaderNodeTexNoise'); L.new(rco, q.inputs['Vector']); q.inputs['Scale'].default_value = sc * .8; L.new(q.outputs[1], d.inputs[0]); d.inputs[1].default_value = (.55 / sc,) * 3; L.new(rco, d.inputs[2])
        v = N.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; L.new(d.outputs[0], v.inputs['Vector']); v.inputs['Scale'].default_value = sc; return R(v.outputs['Distance'], w0, w1, 1., 0.)
    c5 = lambda v, k: M('MULTIPLY', M('SUBTRACT', v, .5), k)
    sp = N.new('ShaderNodeSeparateXYZ'); L.new(rco, sp.inputs[0]); prot = R(M('MULTIPLY', sp.outputs[1], -1.), .150, .190); patch = noise(38., 4, 7.)
    # e = how much it has been rubbed and knocked: ridges, then what sticks out. Lacquer -> old red ground -> dark iron
    e = M('ADD', M('ADD', M('MULTIPLY', high, .95), M('MULTIPLY', prot, .20)), M('ADD', M('ADD', M('MULTIPLY', mid, .85), M('MULTIPLY', fine, .25)), c5(big, .55))); worn = R(e, WEAR, WEAR + .035); iron = R(e, WEAR + .085, WEAR + .125); rub = R(e, WEAR - .22, WEAR)
    soot = M('MULTIPLY', M('MULTIPLY', M('MAXIMUM', R(M('ADD', big, c5(mid, .7)), .44, .70), R(M('ADD', cav, c5(mid, .6)), .16, .52)), .88), M('SUBTRACT', 1., M('MULTIPLY', rub, .75)))
    rime = M('MULTIPLY', M('MULTIPLY', R(M('ADD', cav, c5(fine, .7)), .26, .50), R(M('ADD', big, c5(mid, .5)), .54, .40)), R(fine, .38, .60, .0, .62))
    crk = M('MULTIPLY', M('MAXIMUM', M('MULTIPLY', cracks(420., .015, .075), R(patch, .44, .58)), M('MULTIPLY', cracks(135., .006, .030), R(big, .60, .46))), M('SUBTRACT', 1., worn))
    scr = M('MAXIMUM', R(tex(vary((1500., 90., 260.), (3., 1., 2.))), .66, .72), R(tex(vary((240., 110., 1700.), (1., 5., 4.))), .67, .73))
    c0 = b.inputs['Base Color'].links[0].from_socket; k_ = N.new('ShaderNodeVectorMath'); k_.operation = 'MULTIPLY'; L.new(c0, k_.inputs[0]); k_.inputs[1].default_value = (.62, .42, .42)
    c = mix(worn, k_.outputs[0], (.105, .021, .012)); c = mix(iron, c, (.060, .054, .050)); c = mix(M('MULTIPLY', scr, .30), c, (.11, .075, .062)); c = mix(M('MULTIPLY', crk, .80), c, (.004, .003, .003)); c = mix(soot, c, (.0075, .0065, .0062)); c = mix(rime, c, (.44, .47, .50)); L.new(c, b.inputs['Base Color'])
    bare = M('MULTIPLY', iron, M('SUBTRACT', 1., soot)); L.new(M('MULTIPLY', bare, .85), b.inputs['Metallic'])
    r0 = b.inputs['Roughness'].links[0].from_socket; rg = M('ADD', M('ADD', M('ADD', r0, M('MULTIPLY', soot, .36)), M('ADD', M('MULTIPLY', worn, .30), M('MULTIPLY', rime, .30))), M('ADD', M('ADD', c5(mid, .45), c5(patch, .55)), .16)); L.new(M('MAXIMUM', M('MINIMUM', rg, .92), .20), b.inputs['Roughness'])
    k0 = b.inputs['Coat Weight'].links[0].from_socket; gone = M('MINIMUM', M('ADD', M('ADD', M('MULTIPLY', soot, 1.05), worn), M('ADD', rime, M('MULTIPLY', crk, .8))), 1.); L.new(M('MULTIPLY', M('MULTIPLY', M('MULTIPLY', k0, .80), R(M('ADD', patch, c5(mid, .5)), .36, .60, .12, 1.)), M('SUBTRACT', 1., gone)), b.inputs['Coat Weight'])
    q0 = b.inputs['Coat Roughness'].links[0].from_socket; L.new(M('ADD', M('ADD', M('MULTIPLY', q0, .7), M('MULTIPLY', R(mid, .35, .65), .20)), M('MULTIPLY', scr, .18)), b.inputs['Coat Roughness']); b.inputs['Specular IOR Level'].default_value = .24
    # relief: lacquer has an edge where it has gone, cracks are open, the top coat was laid by hand. The coat gets it too: that is what breaks the even gloss
    ht = M('ADD', M('ADD', M('MULTIPLY', worn, -.75), M('MULTIPLY', iron, -.45)), M('ADD', M('MULTIPLY', crk, -.60), M('ADD', M('MULTIPLY', scr, -.12), M('ADD', c5(fine, .35), c5(mid, .9)))))
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .85; bp.inputs['Distance'].default_value = .00022; L.new(ht, bp.inputs['Height'])
    if b.inputs['Normal'].is_linked: L.new(b.inputs['Normal'].links[0].from_socket, bp.inputs['Normal'])
    L.new(bp.outputs[0], b.inputs['Normal']); L.new(bp.outputs[0], b.inputs['Coat Normal'])
WEAR = float(opt('--wear', 1.12))
''' + s[b:]
# gold: scratched, roots nearly black
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
rep("a2.inputs[1].default_value = .30; L.new(a.outputs[0], a2.inputs[2])", "a2.inputs[1].default_value = .62; L.new(a.outputs[0], a2.inputs[2])")
rep("    put('Base Color', (.075, .038, .014), (.62, .50, .40)); put('Roughness', .72, .14)", '''    put('Base Color', (.040, .019, .008), (.62, .50, .40)); put('Roughness', .74, .12)
    def scratch(sc, lo):
        v = N.new('ShaderNodeVectorMath'); v.operation = 'MULTIPLY'; L.new(rco.outputs['Vector'], v.inputs[0]); v.inputs[1].default_value = sc; q = N.new('ShaderNodeTexNoise'); L.new(v.outputs[0], q.inputs['Vector']); q.inputs['Scale'].default_value = 1.; q.inputs['Detail'].default_value = 2.
        g = N.new('ShaderNodeMapRange'); g.interpolation_type = 'SMOOTHSTEP'; L.new(q.outputs[0], g.inputs['Value']); g.inputs['From Min'].default_value = lo; g.inputs['From Max'].default_value = lo + .07; return g.outputs['Result']
    mxx = N.new('ShaderNodeMath'); mxx.operation = 'MAXIMUM'; L.new(scratch((260., 200., 2600.), .60), mxx.inputs[0]); L.new(scratch((2200., 900., 240.), .63), mxx.inputs[1]); f = mxx; f.name = 'Result'
    class _F: outputs = {'Result': mxx.outputs[0]}
    f = _F; put('Base Color', (.10, .058, .026), (1., 1., 1.)); put('Roughness', .62, .0)
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .7; bp.inputs['Distance'].default_value = .00012; h = N.new('ShaderNodeMath'); h.operation = 'MULTIPLY_ADD'; L.new(mxx.outputs[0], h.inputs[0]); h.inputs[1].default_value = -.8; L.new(x.outputs[0], h.inputs[2]); L.new(h.outputs[0], bp.inputs['Height'])
    if b.inputs['Normal'].is_linked: L.new(b.inputs['Normal'].links[0].from_socket, bp.inputs['Normal'])
    L.new(bp.outputs[0], b.inputs['Normal'])''')
# real drops and crystals round nostrils and mouth
rep("def soften(o, small=45, rounds=6):", '''def melt(c):
    """his breath: melted drops close to nostrils and mouth, rime needles in a ring further out. Real geometry, sits on the shell and moves with it"""
    import numpy as np
    o = next(o for o in c.all_objects if o.name.startswith('MASK_B_shell')); me = o.data; me.calc_loop_triangles(); n = len(me.vertices); v = np.empty(n * 3, 'f'); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); t = np.empty(len(me.loop_triangles) * 3, 'i'); me.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3)
    inn = np.empty(n, 'f'); me.attributes['inner'].data.foreach_get('value', inn); a, b_, d = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; m = np.cross(b_ - a, d - a); ar = np.linalg.norm(m, axis=1) + 1e-15; m /= ar[:, None]; r = np.random.default_rng(77)
    ok = (inn[t].max(1) < .5) & (m[:, 1] < .25); w2 = r.random((len(t), 2)); q = w2.sum(1) > 1; w2[q] = 1 - w2[q]; P_ = a + (b_ - a) * w2[:, :1] + (d - a) * w2[:, 1:]
    lip = np.sqrt((np.maximum(np.abs(P_[:, 0]) - .030, 0)) ** 2 + (np.maximum(np.abs(P_[:, 2] - 1.561) - .024, 0)) ** 2); nos = np.sqrt((np.abs(P_[:, 0]) - .011) ** 2 + (P_[:, 2] - 1.603) ** 2 + (.5 * (P_[:, 1] + .185)) ** 2); D_ = np.minimum(lip, nos * .9); clump = .5 + .5 * np.sin(P_[:, 0] * 310 + 2 * np.sin(P_[:, 2] * 190)) * np.sin(P_[:, 2] * 270 + 1.7 * np.sin(P_[:, 0] * 230 + 1))
    def frame(N_): u = np.cross(N_, [0, 0, 1.]); u /= np.linalg.norm(u, axis=1)[:, None] + 1e-9; return u, np.cross(N_, u)
    def pick(p, k): p = np.where(ok, p, 0) * ar; return r.choice(len(t), min(k, int((p > 0).sum())), replace=False, p=p / p.sum())
    def add(name, V, F, mat, smooth):
        k = bpy.data.meshes.new(name); k.from_pydata(V.tolist(), [], F.tolist()); k.materials.append(mat); k.polygons.foreach_set('use_smooth', [smooth] * len(k.polygons)); x = o.copy(); x.data = k; x.name = name; c.objects.link(x)
        for md in list(x.modifiers):
            if md.type != 'ARMATURE': x.modifiers.remove(md)
        if any(md.type == 'ARMATURE' for md in x.modifiers): x.vertex_groups.clear(); x.vertex_groups.new(name='head').add(range(len(k.vertices)), 1., 'REPLACE')
        x['part'] = 'MASK'; print('MELT', name, len(V), [md.type for md in x.modifiers], x.parent_type); return x
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.); bv = np.array([x.co[:] for x in bm.verts]); bf = np.array([[x.index for x in f.verts] for f in bm.faces]); bm.free()
    i = pick(np.exp(-(D_ / .0075) ** 2) * (.15 + clump), NDROP); k = len(i); s_ = np.clip(r.lognormal(math.log(.00042), .50, k), .00016, .00125); u, w = frame(m[i]); w *= -np.sign(w[:, 2:3] + 1e-9); sag = 1 + r.uniform(.0, .55, k) * (s_ > .0006); fl = r.uniform(.48, .72, k); X = bv[None] * 1.
    V = P_[i][:, None] + (u[:, None] * X[..., :1] + w[:, None] * (X[..., 1:2] * sag[:, None, None]) + m[i][:, None] * (X[..., 2:3] * fl[:, None, None] + .10)) * s_[:, None, None]; F = (bf[None] + (np.arange(k) * len(bv))[:, None, None]).reshape(-1, 3)
    mt = bpy.data.materials.new('ARCHER_meltwater'); mt.use_nodes = True; p = next(x for x in mt.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value = (.95, .97, 1, 1); p.inputs['Transmission Weight'].default_value = 1.; p.inputs['IOR'].default_value = 1.33; p.inputs['Roughness'].default_value = .02; add('ARCHER_MASK_drops', V.reshape(-1, 3), F, mt, True)
    # needles: thin three-sided spikes and small plates, standing off the lacquer in tufts
    i = pick(np.exp(-((D_ - .0165) / .0085) ** 2) * np.clip(clump * 1.5 - .45, 0, 1) ** 1.5 + .05 * np.exp(-(D_ / .035) ** 2) * (clump > .7), NNEED); k = len(i); L_ = np.clip(r.lognormal(math.log(.00062), .45, k), .0002, .0019); u, w = frame(m[i]); dr = m[i] * r.uniform(.35, 1.1, (k, 1)) + u * r.normal(0, .55, (k, 1)) + w * r.normal(0, .55, (k, 1)); dr /= np.linalg.norm(dr, axis=1)[:, None]; u, w = frame(dr); wd = L_ * r.uniform(.10, .26, k); th = r.uniform(0, 6.283, k); V = []
    for q in range(3): an = th + q * 2.094; V.append(P_[i] - m[i] * .00003 + (u * np.cos(an)[:, None] + w * np.sin(an)[:, None]) * wd[:, None])
    V.append(P_[i] + dr * L_[:, None]); V = np.stack(V, 1).reshape(-1, 3); F = (np.array([(0, 1, 3), (1, 2, 3), (2, 0, 3)])[None] + (np.arange(k) * 4)[:, None, None]).reshape(-1, 3)
    mt = bpy.data.materials.new('ARCHER_needles'); mt.use_nodes = True; p = next(x for x in mt.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value = (.72, .75, .79, 1); p.inputs['Transmission Weight'].default_value = .35; p.inputs['IOR'].default_value = 1.31; p.inputs['Roughness'].default_value = .30; add('ARCHER_MASK_needles', V, F, mt, False)
NDROP, NNEED = int(opt('--drops', 260)), int(opt('--needles', 5200))
def soften(o, small=45, rounds=6):''')
rep("print('T frost %.0f' % (time.time() - t0))", "melt(c); print('T frost %.0f' % (time.time() - t0))")
compile(s, p, 'exec'); open(p, 'w', encoding='utf8').write(s)
# ---- B2: snow dust, neutral, half as strong, in clumps
edit('beats/B2.py', [
 ("d.inputs[0].default_value = (.84, .88, .93, 1); t.inputs[0].default_value = (.86, .91, .97, 1); mx.inputs[0].default_value = .62; e.inputs[0].default_value = (.66, .82, 1., 1)", "d.inputs[0].default_value = (.82, .83, .85, 1); t.inputs[0].default_value = (.82, .83, .85, 1); mx.inputs[0].default_value = .55; e.inputs[0].default_value = (.92, .94, .98, 1)"),
 ("ml.inputs[1].default_value = 5.; ml.inputs[2].default_value = 1.0;", "ml.inputs[1].default_value = 2.4; ml.inputs[2].default_value = GLOW;"),
 ('def rime(name="ARCHER_rime"):', 'GLOW = .42      # own light of the dust (stands for the dusk sky it scatters); ARROW uses the same level\ndef rime(name="ARCHER_rime"):'),
 ("b.inputs[\"Emission Color\"].default_value = (.72, .86, 1., 1)", "b.inputs[\"Emission Color\"].default_value = (.92, .95, 1., 1)"),
 ("dens = np.clip(.62 + .60 * fld(L_, 9., 0) + .45 * fld(L_, 31., 1), .03, 1.4);", "dens = np.clip(.42 + .85 * fld(L_, 9., 0) + .65 * fld(L_, 31., 1), .004, 1.6) ** 1.35;"),
 ("dens = np.clip(.40 + .8 * fld(P0, 26., 0) + .4 * fld(P0, 70., 1), .02, 1.5)", "dens = np.clip(.24 + 1.05 * fld(P0, 26., 0) + .6 * fld(P0, 70., 1), .003, 1.6) ** 1.35"),
 (".9, 320, (.58, .78, 1.))", ".9, 160, (.88, .93, 1.))"), ("{97: 320., 130: 320., 160: 0.}", "{97: 160., 130: 160., 160: 0.}"),
 ('ck = S.clock(g, "tw")', 'import path; t8 = path.tw(107); ck = S.clock(g, lambda f: path.tw(f) + 1.8 * max(0., path.tw(f) - t8) ** 2 / (max(0., path.tw(f) - t8) + .004))      # once the shot is out time runs on a little faster for the dust: it slows, hangs, drifts off with the wind and sinks'),
])
# ---- B1: one breath out after the shot
edit('beats/B1.py', [
 ('f0=-12, f1=78, lead=.12):', 'f0=-12, f1=78, lead=.12, rate=1., rise=20, out=46):'),
 ("lambda f: max(0., path.tw(f) - T0), max(0, f0 - 1), f1 + 2)", "lambda f: max(0., path.tw(f) - T0) * rate, max(0, f0 - 1), f1 + 2)"),
 ("ss(f0, f0 + 20, f) * (1 - ss(46, f1, f))", "ss(f0, f0 + rise, f) * (1 - ss(out, f1, f))"),
 ('(-.35, 1.5, 0), cam.at(30)["loc"])\n', '(-.35, 1.5, 0), cam.at(30)["loc"])\n    steam(S, H @ Vector((0, -.176, 1.562)), H.to_3x3() @ Vector((.02, -1, -.16)), (-.35, 1.5, 0), cam.at(107)["loc"], strength=.9, name="ARCHER_breath2", f0=99, f1=132, lead=0., rate=9., rise=7, out=116)      # held through the draw, let go with the shot\n'),
])
# ---- bow roll: from above against the clock, the string swings round the front of the hand towards the lens (it went through the wrist before)
q = 'work/ARCHER/bow.py'; s = open(q, encoding='utf8').read(); a = s.index("for f in range(96, 173): t_ ="); b = s.index("\n", a)
s = s[:a] + "for f in range(96, 173): t_ = max(0., path.tw(f) - path.tw(fx)); e.rotation_euler = (math.radians(4 * sst(0, .02, t_)), math.radians(-6 * sst(0, .02, t_)), min(4.7, 110 * (t_ - .003 * (1 - math.exp(-t_ / .003))))); e.keyframe_insert('rotation_euler', frame=f)" + s[b:]
compile(s, q, 'exec'); open(q, 'w', encoding='utf8').write(s)
