import re
p = 'work/ARCHER/bdraw.py'; s = open(p, encoding='utf8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
rep("def soften(o, small=45", '''def grime(m):
    """MASK_oni after a night of war: soot in patches and in every fold, more chips on the ridges, lacquer gone dull, rime caught in some wrinkles"""
    nt = m.node_tree; N, L = nt.nodes, nt.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    def M(op, *a):
        x = N.new('ShaderNodeMath'); x.operation = op
        for i, v in enumerate(a): (setattr(x.inputs[i], 'default_value', v) if isinstance(v, (int, float)) else L.new(v, x.inputs[i]))
        return x.outputs[0]
    def R(v, a, b_, c=0., d=1.):
        x = N.new('ShaderNodeMapRange'); x.interpolation_type = 'SMOOTHSTEP'; L.new(v, x.inputs['Value'])
        for k, w in zip(('From Min', 'From Max', 'To Min', 'To Max'), (a, b_, c, d)): x.inputs[k].default_value = w
        return x.outputs['Result']
    def at(n): x = N.new('ShaderNodeAttribute'); x.attribute_name = n; return x
    def noise(sc, det, off=0.):
        x = N.new('ShaderNodeTexNoise'); v = N.new('ShaderNodeVectorMath'); v.operation = 'ADD'; v.inputs[1].default_value = (off, off * .7, -off); L.new(rco, v.inputs[0]); L.new(v.outputs[0], x.inputs['Vector']); x.inputs['Scale'].default_value = sc; x.inputs['Detail'].default_value = det; x.inputs['Roughness'].default_value = .65; return x.outputs[0]
    def mix(f, a, col):
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; ip = [i for i in x.inputs if i.enabled]; L.new(f, ip[0]); L.new(a, ip[1]); ip[2].default_value = (*col, 1); return next(o for o in x.outputs if o.enabled)
    rco = at('rco').outputs['Vector']; cav = at('cav').outputs['Fac']; high = at('high').outputs['Fac']; big, mid, fine = noise(17., 5, 3.), noise(75., 5, 1.), noise(520., 4, 2.)
    chip = R(M('ADD', M('ADD', M('MULTIPLY', high, .55), M('MULTIPLY', mid, .9)), M('MULTIPLY', fine, .22)), 1.02, 1.07); soot = M('MULTIPLY', M('MAXIMUM', R(M('ADD', big, M('MULTIPLY', M('SUBTRACT', mid, .5), .7)), .46, .74), R(M('ADD', cav, M('MULTIPLY', M('SUBTRACT', mid, .5), .6)), .22, .62)), .80)
    rime = M('MULTIPLY', M('MULTIPLY', R(M('ADD', cav, M('MULTIPLY', M('SUBTRACT', fine, .5), .7)), .26, .50), R(M('ADD', big, M('MULTIPLY', M('SUBTRACT', mid, .5), .5)), .54, .40)), R(fine, .38, .60, .0, .62))
    c0 = b.inputs['Base Color'].links[0].from_socket; c = mix(chip, c0, (.030, .019, .014)); c = mix(soot, c, (.011, .009, .008)); c = mix(rime, c, (.50, .53, .57)); L.new(c, b.inputs['Base Color'])
    r0 = b.inputs['Roughness'].links[0].from_socket; L.new(M('MINIMUM', M('ADD', M('ADD', r0, M('MULTIPLY', soot, .30)), M('ADD', .10, M('MULTIPLY', M('ADD', chip, rime), .30))), .9), b.inputs['Roughness'])
    k0 = b.inputs['Coat Weight'].links[0].from_socket; L.new(M('MULTIPLY', M('MULTIPLY', k0, .62), M('SUBTRACT', 1., M('MINIMUM', M('ADD', M('ADD', M('MULTIPLY', soot, .9), chip), rime), 1.))), b.inputs['Coat Weight'])
    q0 = b.inputs['Coat Roughness'].links[0].from_socket; L.new(M('ADD', M('ADD', q0, .10), M('MULTIPLY', mid, .16)), b.inputs['Coat Roughness'])
def soften(o, small=45''')
rep("            if sl.material and sl.material.node_tree: sl.material = frost.dress(sl.material, sn, fr, 0.)\n", """            if sl.material and sl.material.node_tree:
                on = sl.material.name.startswith('MASK_oni') and '~s' not in sl.material.name; sl.material = frost.dress(sl.material, sn, fr, 0.)
                if on and '--clean' not in A: grime(sl.material)
""")
a = s.index("        if o.get('part') == 'CLOTH' and sk and not sk.use_relative"); b = s.index("        if o.get('part') == 'HANDS' and o.get('hand') == 'R' and sk:", a)
s = s[:a] + """        if o.get('part') == 'CLOTH' and sk and not sk.use_relative and len(sk.key_blocks) > 1:      # ordinary relative keys: absolute ones (eval_time) crash Blender now and then
            ms = list(ks_ms); sk.use_relative = True; kb = sk.key_blocks
            for b_ in kb: b_.relative_key = kb[0]; b_.slider_min, b_.slider_max = 0., 1.
            prev = None
            for f in F:
                t_ = min(ms[-1], max(ms[0], path.tw(f) * 1000)); i = min(len(ms) - 2, max(0, int(np.searchsorted(ms, t_, side='right')) - 1)); u = (t_ - ms[i]) / (ms[i + 1] - ms[i])
                for j in range(1, len(kb)): kb[j].value = 1 - u if j == i else u if j == i + 1 else 0.; kb[j].keyframe_insert('value', frame=f)
            continue
""" + s[b:]
open(p, 'w', encoding='utf8').write(s)
p = 'beats/B2.py'; s = open(p, encoding='utf8').read()
s = re.sub(r"LN\(n, 0\.000(6|7)(\d+)", lambda m: "LN(n, %.5f" % (float('.000' + m.group(1) + m.group(2)) / 1.6 * 1.2), s)
for a, b in (("n = 22000; rod(st", "n = 46000; rod(st"), ("n = 7000; rod(st", "n = 15000; rod(st"), ("n = 9000; rod(st", "n = 22000; rod(st"), ("n = 9000; rod(bo", "n = 15000; rod(bo"), ("n = 17000; rod(bo", "n = 26000; rod(bo"), ("glint=16.", "glint=24.")): rep(a, b)
open(p, 'w', encoding='utf8').write(s); print(re.findall(r"LN\(n, [\d.]+", s))
