import re
p='beats/B8.py'; t=open(p,encoding='utf-8',newline='').read(); nl='\r\n' if '\r\n' in t else '\n'
a=t.index("    r = np.random.default_rng(5); bm = __import__('bmesh').new()"); b=t.index("me.materials.append(m)\n".replace('\n',nl),a)
new="    r = np.random.default_rng(5); me = bpy.data.meshes.new('CATCH_ember'); m = bpy.data.materials.new('CATCH_ember'); ember_look(S, me, m); "
t=t[:a]+new+t[b:]
fn='''def ember_look(S, me, m):
    """a crumb of glowing soot, .3 mm long: blurred by its own speed it is a thin hot thread (the first one was a .7 mm ball = an orange pill at full size). Core yellow-white, edge orange-red"""
    bm = __import__('bmesh').new(); __import__('bmesh').ops.create_icosphere(bm, subdivisions=4, radius=1.); me.clear_geometry(); bm.to_mesh(me); bm.free(); co = np.array([v.co for v in me.vertices]); x, y, z = co.T
    co *= (1 + .26 * np.sin(x * 2.6 + 1) * np.cos(y * 3.1) + .17 * np.sin(z * 5 + 2 + x * 3) + .09 * np.sin(y * 9 + z * 7))[:, None]; co *= EMBER; me.vertices.foreach_set('co', co.astype(np.float32).ravel()); me.shade_smooth(); me.update()
    k = K.NT(m); p = k.n('ShaderNodeTexCoord').outputs['Object']; n = k.noise(p, 7000, 4, .7); lw = k.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; core = k.m('MULTIPLY', k.ss(lw.outputs['Facing'], .80, .12), k.ss(n, .30, .62, .35, 1.)); T = value(S, k, 'T', lambda f: .8 + .2 * math.sin(f * .31) + .12 * math.sin(f * .83 + 1))
    k.out(Base_Color=(.02, .015, .012), Roughness=.9, Emission_Color=k.mix(core, (1., .085, .010), (1., .40, .095)), Emission_Strength=k.m('MULTIPLY', T, k.f(core, 5., 52.)))
EMBER = np.array([.000165, .000115, .000095])
'''.replace('\n',nl)
i=t.index("def ember(S):"); t=t[:i]+fn+t[i:]
open(p,'w',encoding='utf-8',newline='').write(t)
