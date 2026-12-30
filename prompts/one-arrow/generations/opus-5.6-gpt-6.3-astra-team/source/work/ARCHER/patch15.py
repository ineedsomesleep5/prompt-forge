p = 'beats/B2.py'; s = open(p, encoding='utf8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a); s = s.replace(a, b)
rep("ml.inputs[1].default_value = 2.2; ml.inputs[2].default_value = .10", "ml.inputs[1].default_value = 5.; ml.inputs[2].default_value = .85")      # rime throws light forward: seen against the light it is far brighter than a matt surface
rep("LN(n, .000125, .38)", "LN(n, .00016, .38)"); rep("top = dict(powder=.00034", "top = dict(powder=.00042")
rep(".9, 150, (.58, .78, 1.))", ".9, 320, (.58, .78, 1.))"); rep("{97: 150., 130: 150., 160: 0.}", "{97: 320., 130: 320., 160: 0.}")
rep("n(105000)", "n(130000)"); rep("n(38000)", "n(52000)"); rep("n(42000)", "n(60000)")
rep("dens = np.clip(.42 + .75 * fld(L_, 9., 0)", "dens = np.clip(.62 + .60 * fld(L_, 9., 0)")
open(p, 'w', encoding='utf8').write(s)
p = 'beats/B1.py'; s = open(p, encoding='utf8').read()
rep("mk.light_linking.receiver_collection = mc;", 'S.key(mk.data, "energy", {1: 300., 62: 300., 95: 430.}); mk.light_linking.receiver_collection = mc;')
open(p, 'w', encoding='utf8').write(s)
