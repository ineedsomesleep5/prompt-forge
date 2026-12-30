f='work/POSE/look_soldier.py'; s=open(f,encoding='utf8').read()
s=s.replace('''def extras(c, rig, D, V, name, P0):
''','''CLOSEST = ('kick1', 'kneel1', 'crawl1', 'parry1', 'fallen1')        # the lens comes nearer than 1.5 m (the crossing pair has mail of real rings)
def mail_and_dents(c, name):
    """rings of iron mail on the sleeve cloth, dents in lacquer and iron: shading only"""
    done = set()
    for o in c.objects:
        if o.type != 'MESH': continue
        for sl in o.material_slots:
            m = sl.material
            if not m or not m.node_tree or m.name in done: continue
            done.add(m.name); nt = m.node_tree; N, L = nt.nodes, nt.links.new; b = next((x for x in N if x.type == 'BSDF_PRINCIPLED'), None); low = m.name.lower()
            if b is None: continue
            def mt(op, x, y=0., z=None):
                q = N.new('ShaderNodeMath'); q.operation = op
                for i, v in enumerate((x, y) if z is None else (x, y, z)):
                    if isinstance(v, (int, float)): q.inputs[i].default_value = v
                    else: L(v, q.inputs[i])
                return q.outputs[0]
            nrm = b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].is_linked else None
            if 'sleeves_hemp' in low:
                uv = N.new('ShaderNodeUVMap'); sx = N.new('ShaderNodeSeparateXYZ'); L(uv.outputs[0], sx.inputs[0]); a = .0088; ds = []
                for k in (0., .5):
                    x = mt('SUBTRACT', mt('FRACT', mt('ADD', mt('DIVIDE', sx.outputs[0], a), k)), .5); y = mt('MULTIPLY', mt('SUBTRACT', mt('FRACT', mt('ADD', mt('DIVIDE', sx.outputs[1], a * 1.2), k)), .5), 1.2); ds.append(mt('ABSOLUTE', mt('SUBTRACT', mt('SQRT', mt('ADD', mt('MULTIPLY', x, x), mt('MULTIPLY', y, y))), .47)))
                d = mt('DIVIDE', mt('MINIMUM', *ds), .115); h = mt('SQRT', mt('MAXIMUM', mt('SUBTRACT', 1., mt('MULTIPLY', d, d)), 0.)); k = mt('MINIMUM', mt('MULTIPLY', h, 1.8), 1.); no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 55.; tc = N.new('ShaderNodeTexCoord'); L(tc.outputs['Object'], no.inputs['Vector'])
                bp = N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = .0012; bp.inputs['Strength'].default_value = 1.; L(h, bp.inputs['Height']); nrm and L(nrm, bp.inputs['Normal']); L(bp.outputs[0], b.inputs['Normal'])
                for nm, col in (('Base Color', (.052, .045, .040, 1)), ('Roughness', .40), ('Metallic', .85)):
                    i = b.inputs[nm]; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA' if nm == 'Base Color' else 'FLOAT'; I = [q for q in mx.inputs if q.enabled]; O = next(q for q in mx.outputs if q.enabled)
                    L(k, I[0]); (L(i.links[0].from_socket, I[1]) if i.is_linked else setattr(I[1], 'default_value', i.default_value)); I[2].default_value = col; L(O, i)
            elif any(q in low for q in ('iron', 'lacq', 'urushi', 'lame', 'bowl')) and 'crest' not in low:
                tc = N.new('ShaderNodeTexCoord'); v = N.new('ShaderNodeTexVoronoi'); v.feature = 'SMOOTH_F1'; v.inputs['Scale'].default_value = 26.; L(tc.outputs['Object'], v.inputs['Vector']); g = N.new('ShaderNodeTexNoise'); g.inputs['Scale'].default_value = 9.; L(tc.outputs['Object'], g.inputs['Vector'])
                h = mt('MULTIPLY', mt('MINIMUM', v.outputs['Distance'], .45), mt('MAXIMUM', mt('SUBTRACT', g.outputs[0], .52), 0.)); bp = N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = .05; bp.inputs['Strength'].default_value = .8; L(h, bp.inputs['Height']); nrm and L(nrm, bp.inputs['Normal']); L(bp.outputs[0], b.inputs['Normal'])
    print("MAIL", name, sorted(q for q in done if 'hemp' in q.lower() or any(k in q.lower() for k in ('iron', 'lacq', 'urushi', 'lame', 'bowl')))[:14])
def extras(c, rig, D, V, name, P0):
''').replace('''    WR.hood(c, rig)
''','''    WR.hood(c, rig)
    if name in CLOSEST: mail_and_dents(c, name)
''')
open(f,'w',encoding='utf8',newline='\n').write(s)
