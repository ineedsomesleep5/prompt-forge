p = 'work/ARCHER/bdraw.py'; s = open(p, encoding='utf8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a); s = s.replace(a, b)
rep("c = mix(chip, c0, (.030, .019, .014)); c = mix(soot, c, (.011, .009, .008)); c = mix(rime, c, (.50, .53, .57))", "k_ = N.new('ShaderNodeVectorMath'); k_.operation = 'MULTIPLY'; L.new(c0, k_.inputs[0]); k_.inputs[1].default_value = (.60, .42, .42); c = mix(chip, k_.outputs[0], (.010, .008, .008)); c = mix(soot, c, (.007, .006, .006)); c = mix(rime, c, (.44, .48, .53))")
rep("M('ADD', .10, M('MULTIPLY', M('ADD', chip, rime), .30))), .9)", "M('ADD', .24, M('MULTIPLY', M('ADD', chip, rime), .30))), .9)")
rep("M('MULTIPLY', k0, .46)", "M('MULTIPLY', k0, .72)")
rep("L.new(M('ADD', M('ADD', q0, .13), M('MULTIPLY', mid, .16)), b.inputs['Coat Roughness'])", "L.new(M('ADD', M('MULTIPLY', q0, .7), M('MULTIPLY', mid, .10)), b.inputs['Coat Roughness']); b.inputs['Specular IOR Level'].default_value = .22      # deep urushi: no broad sheen, only small hard lights in the top coat")
rep("def soften(o, small=45", '''def tarnish(m):
    """MASK_gold: old gold leaf, brown in the roots and hollows, dull"""
    nt = m.node_tree; N, L = nt.nodes, nt.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); rco = N.new('ShaderNodeAttribute'); rco.attribute_name = 'rco'; cv = N.new('ShaderNodeAttribute'); cv.attribute_name = 'cav'; ro = N.new('ShaderNodeAttribute'); ro.attribute_name = 'root'
    x = N.new('ShaderNodeTexNoise'); L.new(rco.outputs['Vector'], x.inputs['Vector']); x.inputs['Scale'].default_value = 140.; x.inputs['Detail'].default_value = 6.; x.inputs['Roughness'].default_value = .68
    a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; L.new(cv.outputs['Fac'], a.inputs[0]); a.inputs[1].default_value = .55; L.new(x.outputs[0], a.inputs[2]); a2 = N.new('ShaderNodeMath'); a2.operation = 'MULTIPLY_ADD'; L.new(ro.outputs['Fac'], a2.inputs[0]); a2.inputs[1].default_value = .30; L.new(a.outputs[0], a2.inputs[2])
    f = N.new('ShaderNodeMapRange'); f.interpolation_type = 'SMOOTHSTEP'; L.new(a2.outputs[0], f.inputs['Value']); f.inputs['From Min'].default_value = .42; f.inputs['From Max'].default_value = .78
    def put(name, dark, mul):
        i = b.inputs[name]; src = i.links[0].from_socket if i.is_linked else None; v = i.default_value
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA' if name == 'Base Color' else 'FLOAT'; ip = [q for q in mx.inputs if q.enabled]; L.new(f.outputs['Result'], ip[0])
        if name == 'Base Color':
            k = N.new('ShaderNodeVectorMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = mul
            if src: L.new(src, k.inputs[0])
            else: k.inputs[0].default_value = tuple(v)[:3]
            L.new(k.outputs[0], ip[1]); ip[2].default_value = (*dark, 1)
        else:
            k = N.new('ShaderNodeMath'); k.operation = 'ADD'; k.inputs[1].default_value = mul
            if src: L.new(src, k.inputs[0])
            else: k.inputs[0].default_value = v
            L.new(k.outputs[0], ip[1]); ip[2].default_value = dark
        L.new(next(q for q in mx.outputs if q.enabled), i)
    put('Base Color', (.075, .038, .014), (.62, .50, .40)); put('Roughness', .72, .14)
def soften(o, small=45''')
rep("                if on and '--clean' not in A: grime(sl.material)\n", "                if on and '--clean' not in A: grime(sl.material)\n                if gd and '--clean' not in A: tarnish(sl.material)\n")
rep("on = sl.material.name.startswith('MASK_oni') and '~s' not in sl.material.name;", "on = sl.material.name.startswith('MASK_oni') and '~s' not in sl.material.name; gd = sl.material.name.startswith('MASK_gold') and '~s' not in sl.material.name;")
rep("else (.06, .22)", "else (.05, .12)")
open(p, 'w', encoding='utf8').write(s)
p = 'beats/B1.py'; s = open(p, encoding='utf8').read()
rep('.11, 46, (1, .62, .32))', '.11, 12, (1, .62, .32))')
rep("    g.light_linking.receiver_collection = mc\n", """    g.light_linking.receiver_collection = mc
    mk = lamp(S, "MASKKEY", (3.5, 2.75, 2.75), (.1, .1, 1.60), .38, 230, (1, .52, .22)); mk.light_linking.receiver_collection = mc; mk.light_linking.blocker_collection = hb = bpy.data.collections.new("ARCHER_headonly")      # for the mask: a smaller fire from his left and a little above. Cuts the forms, puts the eyes in the shadow of the brow
    for o in c.all_objects:
        if o.get("part") in ("MASK", "KABUTO"): hb.objects.link(o)
    nm = bpy.data.collections.new("ARCHER_notmask"); [nm.objects.link(o) for o in mc.objects]; ky.light_linking.receiver_collection = nm      # KEY keeps lighting everything else
    for q in nm.collection_objects: q.light_linking.link_state = 'EXCLUDE'
""")
rep("    w.light_linking.receiver_collection = wc;", """    w2 = lamp(S, "GLINT_COLD", (.10, 3.10, .72), (.1, .1, 1.58), .55, 900, (.50, .72, 1.)); w2.visible_diffuse = False; w2.visible_transmission = False; w2.light_linking.receiver_collection = wc; w2.light_linking.blocker_collection = wc      # and the snow light beside him
    w.light_linking.receiver_collection = wc;""")
open(p, 'w', encoding='utf8').write(s)
