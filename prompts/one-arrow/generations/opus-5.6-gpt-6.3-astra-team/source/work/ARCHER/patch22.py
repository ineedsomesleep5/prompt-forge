p = 'work/ARCHER/bdraw.py'; s = open(p, encoding='utf8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a); s = s.replace(a, b)
rep("    sh = math.sin(t * 2 * math.pi * 11) * math.exp(-t / .05) if t > 0 else 0.\n", """    sh = math.sin(t * 2 * math.pi * 11) * math.exp(-t / .05) if t > 0 else 0.
    jo = math.sin(t * 2 * math.pi * 19) * math.exp(-t / .045) * JO if t > 0 else 0.      # 35 kg gone: the chest springs open and back (peak f109, back f118)
""")
rep("chest=(-12.5 - 1.5 * d - 3.5 * k, -1.2 * br + .8 * d, .8 * sh)", "chest=(-12.5 - 1.5 * d - 3.5 * k - 2.2 * jo, -1.2 * br + .8 * d - 1.4 * jo, .8 * sh + 2.4 * jo)")
rep("head=(82 + .5 * k, 3 - .5 * d + .6 * sh,", "head=(82 + .5 * k + HC[0] * jo, 3 - .5 * d + .6 * sh + HC[1] * jo,"); rep("clav=26 + 1.5 * sh)", "clav=26 + 1.5 * sh + 4.5 * jo)")
rep("def pose(f=97):", "JO = float(opt('--jolt', 1.)); HC = [float(x) for x in opt('--hc', '0,0').split(',')]\ndef pose(f=97):")
rep("            Rw = Matrix.Rotation(-fl, 3, hinge)", "            rt = max(0., t); fl += g[0] * .055 * math.sin(2 * math.pi * 27 * rt) * math.exp(-rt / .035); fo += .040 * math.sin(2 * math.pi * 34 * rt + .4) * math.exp(-rt / .030) * (rt > 0)      # the plates rattle\n            Rw = Matrix.Rotation(-fl, 3, hinge)")
rep("math.sin(2 * math.pi * 6 * t2) * math.exp(-t2 / .12))", "math.sin(2 * math.pi * 6 * t2) * math.exp(-t2 / .12) + .45 * math.sin(2 * math.pi * 31 * t2) * math.exp(-t2 / .035))")
rep("math.sin(2 * math.pi * 5.2 * t2) * math.exp(-t2 / .12))", "math.sin(2 * math.pi * 5.2 * t2) * math.exp(-t2 / .12) + .55 * math.sin(2 * math.pi * 26 * t2 + .3) * math.exp(-t2 / .035) * (t2 > 0))")
a = s.index("if __name__ == \"__main__\" and '--solve' in A:"); b = s.index("\n", s.index("for f in (1, 50, 97", a))
s = s[:b] + "\n        X = (W @ D['head']).to_3x3(); print('HEAD', f, 'fwd', tuple(round(q, 4) for q in X @ Vector((0, -1, 0))), 'eye', tuple(round(q, 4) for q in W @ D['head'] @ Vector((0, -.12, 1.62)))) if False else None" + s[b:]
s = s.replace("for f in (1, 50, 97, 100, 106, 115, 130, 160):", "for f in (1, 50, 97, 100, 103, 106, 109, 113, 118, 130, 160):"); s = s.replace("if False else None", "")
open(p, 'w', encoding='utf8').write(s)
