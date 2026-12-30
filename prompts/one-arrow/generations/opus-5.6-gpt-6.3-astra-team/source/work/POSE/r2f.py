f='work/POSE/look_soldier.py'; s=open(f,encoding='utf8').read()
a='trans=.03, thread=.0008); WR.face_wrap('; assert s.count(a)==1
s=s.replace(a,'trans=.03, thread=.0012 if name == "cross2" else .0009); breath(m, 1. if name == "cross2" else .7); WR.face_wrap(')
s=s.replace('def extras(c, rig, D, V, name, P0):\n','''def breath(m, k):
    """rime where a man has breathed through his face cloth for an hour (UV of wear.face_wrap: metres, mouth at u = 0, v = .148)"""
    nt = m.node_tree; N, L = nt.nodes, nt.links.new; b = next(x for x in N if x.type == 'BSDF_PRINCIPLED')
    def mt(op, x, y=0.):
        q = N.new('ShaderNodeMath'); q.operation = op
        for i, v in enumerate((x, y)):
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L(v, q.inputs[i])
        return q.outputs[0]
    uv = N.new('ShaderNodeUVMap'); sx = N.new('ShaderNodeSeparateXYZ'); L(uv.outputs[0], sx.inputs[0]); du = mt('MINIMUM', sx.outputs[0], mt('SUBTRACT', .56, sx.outputs[0])); dv = mt('MULTIPLY', mt('SUBTRACT', sx.outputs[1], .150), 1.25); r = mt('SQRT', mt('ADD', mt('MULTIPLY', du, du), mt('MULTIPLY', dv, dv)))
    def noise(sc, d): q = N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = sc; q.inputs['Detail'].default_value = d; L(uv.outputs[0], q.inputs['Vector']); return q.outputs[0]
    a, c = noise(95., 5.), noise(1500., 3.); q = mt('ADD', mt('MULTIPLY', mt('SUBTRACT', .062, r), 16.), mt('MULTIPLY', mt('SUBTRACT', a, .5), 2.2)); q = mt('MINIMUM', mt('MAXIMUM', q, 0.), 1.); q = mt('MULTIPLY', mt('MULTIPLY', q, mt('MINIMUM', mt('MAXIMUM', mt('MULTIPLY', mt('SUBTRACT', c, .36), 4.), .15), 1.)), .80 * k)
    for nm, col in (('Base Color', (.50, .53, .57, 1)), ('Roughness', .92)):
        i = b.inputs[nm]; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA' if nm == 'Base Color' else 'FLOAT'; I = [z for z in mx.inputs if z.enabled]; O = next(z for z in mx.outputs if z.enabled); L(q, I[0]); (L(i.links[0].from_socket, I[1]) if i.is_linked else setattr(I[1], 'default_value', i.default_value)); I[2].default_value = col; L(O, i)
    nrm = b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].is_linked else None; bp = N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = .0008; bp.inputs['Strength'].default_value = .9; L(q, bp.inputs['Height']); nrm and L(nrm, bp.inputs['Normal']); L(bp.outputs[0], b.inputs['Normal'])
def extras(c, rig, D, V, name, P0):
''',1)
open(f,'w',encoding='utf8',newline='\n').write(s)
f='work/POSE/wear.py'; s=open(f,encoding='utf8').read()
a='G = G + noise(TT, Z * 2.2, seed + 1, 9) * .0008'; assert s.count(a)==1
s=s.replace(a,a+'''
    if F > 1:       # small sharp creases: across the mouth, and gathered beside the nose
        k3 = np.sin(dz * 330 + 26 * X0 ** 2 / .01 * .12 + 2.4 * noise(TT * 2, Z * .8, seed + 21, 5)); k4 = np.sin(ang * 23 + 3.0 * noise(TT * 2, Z, seed + 22, 5) + sd); G = G + (.0019 * q(k3) + .0024 * q(k4) * np.clip((far - .02) / .04, 0, 1)) * np.clip((.13 - far) / .05, .2, 1)''')
open(f,'w',encoding='utf8',newline='\n').write(s)
