import re
R="{{FOLDER}}/seats/DECAY/"
# 1 balloon -> heart, shiny
s=open(R+"booth.py",encoding="utf-8").read()
a=s.index("def balloon("); b=s.index("def car(")
new='''def balloon(S, x, y, r):
    """foil heart balloon, months old: flat welded rim, wrinkles running in from the rim, sunken belly, curled ribbon"""
    nr, na = 22, 132; tt = np.arange(na) / na * 2 * np.pi; H = np.c_[16 * np.sin(tt) ** 3, 13 * np.cos(tt) - 5 * np.cos(2 * tt) - 2 * np.cos(3 * tt) - np.cos(4 * tt)] / 16 * .215; H[:, 1] += .03; ph = r.uniform(0, 6, 5); v = []
    wr = sum(A * np.sin(k * tt + p) for A, k, p in ((1.0, 31, ph[0]), (.8, 47, ph[1]), (.6, 19, ph[2]), (.4, 66, ph[3])))
    for s in (1, -1):
        for i in range(nr + 1):
            t = i / nr; t2 = min(1.0, t * 1.07)                              # the last ring is the flat weld
            for j in range(na):
                p = H[j] * t; z = .068 * max(0, 1 - t2 ** 2.1) ** .62 + .0052 * wr[j] * t2 ** 3 * (1 - t2) ** .45 * 1.9; sink = .040 * math.exp(-((p[0] + .05) / .075) ** 2 - ((p[1] + .02) / .10) ** 2) if s > 0 else 0; fold = .006 * mn.noise(Vector((p[0] * 14, p[1] * 14, s * 3)))
                v.append((p[0], p[1], s * z - sink + fold * (1 - t2) + .006 * math.sin(p[0] * 16 + 1) * t))
    n = (nr + 1) * na; f = []
    for b in (0, n):
        for i in range(nr):
            for j in range(na): q = (b + i * na + j, b + (i + 1) * na + j, b + (i + 1) * na + (j + 1) % na, b + i * na + (j + 1) % na); f.append(q if b else q[::-1])
    v = np.array(v); M = rotz(np.array([-2.35])) @ rotx(np.array([.30])); low = (M[0] @ v.T).T[:, 2].min(); foil = pr.paint("foilheart", (.72, .055, .13), .13, 1.0, .10); S.add(v, f, foil, M, [(x, y, -low + .001)]); rb = pr.paint("ribbon", (.45, .42, .36), .4, 0, .3); tip = M[0] @ np.array([0, H[:, 1].min(), 0]); p = [(x + tip[0], y + tip[1], max(.004, tip[2] - low))]; a = 3.6
    for k in range(26): a += r.normal(.45, .35); p.append((p[-1][0] + .045 * math.cos(a * .7), p[-1][1] + .045 * math.sin(a * .7) - .006, .004 + .014 * abs(math.sin(k * 1.3))))
    v, f = tube(pr.smooth_path(p, 4), .0026, 4); S.add(v, f, rb); pr.reg("a foil heart balloon, months after the party", (x, y, .06), .42, "from f630")
def strips(S, r):
    """the booth's strips: four small dark pictures of an empty seat, narrow border"""
    pic = lt.mat("DECAY_strip_pic2", lambda g: (lambda u: g.mixs(g.fresnel(1.45), g.diffuse(g.mixc(g.mixc((.10, .035, .030), (.040, .018, .018), g.sst(-.6, .7, g.m("SINE", g.sep(u)[0] * 34.0))), (.020, .018, .020), g.sst(.40, .30, g.sep(u)[1]) * g.sst(.36, .27, g.abs(g.sep(u)[0] - .5)))), g.glossy((1, 1, 1), .16)))(g.attr("UVMap") if False else V_uv(g))); rim = lt.mat("DECAY_strip_rim", lambda g: g.mixs(g.fresnel(1.45), g.diffuse((.30, .275, .23)), g.glossy((1, 1, 1), .18)))
    for x, y in ((32.55, 4.35), (32.9, 4.12), (33.35, 4.28), (33.1, 3.75), (32.2, 3.95)):
        a = r.uniform(0, 6.28); cu = r.uniform(.5, 1.6); us = [-.0205, -.0186, .0186, .0205]; vs = [-.1]
        for k in range(4): vs += [-.0982 + k * .0493, -.0982 + k * .0493 + .0474]
        vs.append(.1); vs = sorted(set(vs + [0.0])) if False else vs; z = lambda v: .0014 + cu * 1.1 * max(0, v) ** 2 + cu * .5 * max(0, -v - .03) ** 2; nv = len(vs) - 1
        for i in range(3):
            for j in range(nv):
                q = [(us[i], vs[j], z(vs[j])), (us[i + 1], vs[j], z(vs[j])), (us[i + 1], vs[j + 1], z(vs[j + 1])), (us[i], vs[j + 1], z(vs[j + 1]))]; S.add(np.array(q), [(0, 1, 2, 3)], pic if i == 1 and j % 2 == 1 else rim, rotz(np.array([a])), [(x, y, 0)], smooth=False, uv=np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float))
def V_uv(g): return dk.V(g, g.node("ShaderNodeUVMap").outputs[0])
'''
s=s[:a]+new+s[b:]
s=s.replace("balloon(S, 34.75, 4.10, r);","balloon(S, 34.75, 4.10, r); strips(S, r);")
open(R+"booth.py","w",encoding="utf-8").write(s)
# 2 old strips into their own object
p=open(R+"paper3.py",encoding="utf-8").read()
old="    S = by(33)\n    for x, y in ((32.55, 4.35)"
assert old in p
p=p.replace(old,"    S = OLD                                                                 # hidden from dk.SWAP, booth.strips takes their place\n    for x, y in ((32.55, 4.35)").replace("def extra(by, r, reg):","OLD = Soup()\ndef extra(by, r, reg):",1)
open(R+"paper3.py","w",encoding="utf-8").write(p)
f=open(R+"fset.py",encoding="utf-8").read()
f=f.replace("    for k, s in S.items():\n","""    o = p3.OLD.obj("DECAY_strips_old", zones["ESC"])
    if o is not None:
        o.hide_render = False; o.keyframe_insert("hide_render", frame=1); o.hide_render = True; o.keyframe_insert("hide_render", frame=dk.SWAP)
        for c in dk._fcurves(o):
            for q_ in c.keyframe_points: q_.interpolation = "CONSTANT"
    for k, s in S.items():\n""",1)
open(R+"fset.py","w",encoding="utf-8").write(f)
