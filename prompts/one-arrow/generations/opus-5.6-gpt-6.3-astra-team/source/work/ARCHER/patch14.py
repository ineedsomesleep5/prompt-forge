p = 'beats/B2.py'; s = open(p, encoding='utf8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a); s = s.replace(a, b)
rep('b.inputs["Emission Color"].default_value = (1., .74, .48, 1)', 'b.inputs["Emission Color"].default_value = (.72, .86, 1., 1)')
rep("rnd = M('POWER', g.outputs[\"Random Per Island\"], 2.2)", "rnd = M('MULTIPLY', M('GREATER_THAN', g.outputs[\"Random Per Island\"], .90), g.outputs[\"Random Per Island\"])")      # one chip in ten can catch the light at all
rep("def crystal(name, seed, mat, coll, lump=False):", '''def rime(name="ARCHER_rime"):
    """fine rime: matt, cold white, light goes through; three grains in a hundred catch the light"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    d, t, e, a1, mx, o, g, c, ml = (N("ShaderNode" + k) for k in ("BsdfDiffuse", "BsdfTranslucent", "Emission", "AddShader", "MixShader", "OutputMaterial", "NewGeometry", "Math", "Math"))
    d.inputs[0].default_value = (.84, .88, .93, 1); t.inputs[0].default_value = (.86, .91, .97, 1); mx.inputs[0].default_value = .62; e.inputs[0].default_value = (.66, .82, 1., 1)
    c.operation = 'GREATER_THAN'; c.inputs[1].default_value = .97; L(g.outputs["Random Per Island"], c.inputs[0]); ml.operation = 'MULTIPLY_ADD'; L(c.outputs[0], ml.inputs[0]); ml.inputs[1].default_value = 2.2; ml.inputs[2].default_value = .10; L(ml.outputs[0], e.inputs[1])
    L(d.outputs[0], mx.inputs[1]); L(t.outputs[0], mx.inputs[2]); L(mx.outputs[0], a1.inputs[0]); L(e.outputs[0], a1.inputs[1]); L(a1.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m
def speck(name, seed, mat, coll):
    """four faces: smaller than a pixel, only its light counts"""
    r = np.random.default_rng(seed); v = np.array([(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]) * .62 * r.uniform(.6, 1.25, (4, 3)); me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], [(0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2)]); me.materials.append(mat); o = bpy.data.objects.new(name, me); coll.objects.link(o); return o
def crystal(name, seed, mat, coll, lump=False):''')
a = s.index('    for kind, mats in (("hoar",'); b = s.index("    obs = []\n", a)
s = s[:a] + '''    for kind, mats in (("powder", [rime()]), ("grain", [ice("ARCHER_ice_clear", (.93, .96, 1.), .12, .75, .08, 26.), ice("ARCHER_ice_white", (.86, .90, .95), .35, .25, .08, 14.)]), ("lump", [ice("ARCHER_snowlump", (.80, .84, .89), .7, .0, .04, 0.)])):
        k = bpy.data.collections.new("ARCHER_src_" + kind); src[kind] = k
        for i in range(7): speck(f"ARCHER_{kind}{i}", 31 + i, mats[0], k) if kind == 'powder' else crystal(f"ARCHER_{kind}{i}", 31 + i, mats[i % len(mats)], k, kind == 'lump')
''' + s[b:]
rep('    S.show(obs, 98, 190); S.made["B2"] = obs', '''    # the frost is seen against a cold sky glow; the two big warm lamps of B1 leave it alone, the torch behind him (RIM) stays warm on its side
    fc = bpy.data.collections.new("ARCHER_flyonly"); [fc.objects.link(o) for o in obs]
    cb = lamp(S, "FROSTBACK", (1.3, 2.7, 2.7), (.25, .0, 1.5), .9, 150, (.58, .78, 1.)); cb.light_linking.receiver_collection = fc; S.key(cb.data, "energy", {97: 150., 130: 150., 160: 0.})
    for nm in ("ARCHER_KEY", "ARCHER_BACK"):
        q = bpy.data.objects.get(nm)
        if not q: continue
        ex = q.light_linking.receiver_collection
        if ex is None: ex = q.light_linking.receiver_collection = bpy.data.collections.new(nm + "_not")
        for o in obs:
            if o.name not in ex.objects: ex.objects.link(o)
        for z in ex.collection_objects: z.light_linking.link_state = 'EXCLUDE'
    S.show(obs, 98, 190); S.made["B2"] = obs''')
open(p, 'w', encoding='utf8').write(s)
