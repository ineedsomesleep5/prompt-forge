p = 'beats/B2.py'; s = open(p, encoding='utf8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a); s = s.replace(a, b)
rep("ml.inputs[2].default_value = .85", "ml.inputs[2].default_value = 1.25"); rep("LN(n, .00016, .38)", "LN(n, .00018, .38)")
rep("n(52000), go, (.15, .9), (.05, .45)", "n(80000), go, (.15, .9), (.05, .45)")
rep("n(30000), E(T0 + .0006, .0026), (.15, 1.1), (.15, .5)", "n(45000), E(T0 + .0006, .0026), (.25, 1.5), (.15, .5)"); rep("n(80000), E(Tx, .0014), (.3, 2.1), (.15, .6)", "n(110000), E(Tx, .0014), (.45, 2.8), (.15, .6)")
open(p, 'w', encoding='utf8').write(s)
