exec(open('work/ARMY/edit_r2.py',encoding='utf8').read().split("ed('work/ARMY/soldier.py'")[0])
ed('work/ARMY/parts.py',[
 ("kr = surf(1.552, -np.pi / 2); kn = np.array([.004, -.02 - (kr if np.isfinite(kr) else .13) - .006, 1.550])","kr = surf(1.524, -np.pi / 2); kr = min(kr, .118) if np.isfinite(kr) else .112; kn = np.array([.004, -.02 - kr - .004, 1.519])"),
 ("[1.690, 1.632, 1.570, 1.552]","[1.690, 1.632, 1.553, 1.522]"),
 ("mk = (r.random() < .72)","mk = (r.random() < .90)")])
ed('work/ARMY/amats.py',[("a = k.n('ShaderNodeAttribute', attribute_type='INSTANCER'); a.attribute_name = 'dk'","c = k.mix(k.m('MULTIPLY', k.ss(k.noise(co, 210, 3, .75), .66, .74), .75), c, (.045, .040, .036)); c = k.mix(k.m('MULTIPLY', k.ss(k.noise(co, 9, 4, .6), .50, .72), .38), c, (.36, .34, .32)); a = k.n('ShaderNodeAttribute', attribute_type='INSTANCER'); a.attribute_name = 'dk'")])      # soot, ash, thin wet places
