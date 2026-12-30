import re
# ---- signs: TV and ARCADE boards in front of SHELL's 55 mm wall band
s = open("signs.py", encoding="utf8").read(); i, j, k, l = (s.index("def tv(coll)"), s.index("def plastic("), s.index("def arcade(coll)"), len(s)); m = re.search(r"\ndef ", s[k + 5:]); l = k + 5 + m.start() if m else l
def fwd(t):
    t = re.sub(r"(?<![\d])\.056(?!\d)", ".081", t); t = t.replace(".0545", ".0795"); assert t.count("ALU(), seams=4)") == 1; return t.replace("ALU(), seams=4)", "ALU(), .075, seams=4)")
s = s[:i] + fwd(s[i:j]) + s[j:k] + fwd(s[k:l]) + s[l:]; open("signs.py", "w", encoding="utf8", newline="\n").write(s)
# ---- mannequins: fewer triangles where nobody can see them
f = open("fashion.py", encoding="utf8").read()
f = f.replace('def gridpiece(', '''def dec(V, Q, ratio):
    """collapse decimation of a bare mesh, remembered on disk"""
    import hashlib, os
    V, Q = np.asarray(V, float), np.asarray(Q, int); h = hashlib.md5(V.tobytes() + Q.tobytes() + str(ratio).encode()).hexdigest()[:14]; fn = f"{TEX}/dec_{h}.npz"
    if os.path.exists(fn): d = np.load(fn); return d["V"], d["F"]
    u, inv = np.unique(Q, return_inverse=True); me = bpy.data.meshes.new("dec"); me.from_pydata(V[u].tolist(), [], inv.reshape(Q.shape).tolist()); o = bpy.data.objects.new("dec", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("d", "DECIMATE"); m.ratio = ratio; m.use_collapse_triangulate = True
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); W = np.array([v.co[:] for v in e.vertices]); F = np.array([p.vertices[:] for p in e.polygons]); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); np.savez(fn, V=W, F=F); return W, F
def gridpiece(''', 1)
f = f.replace('P = V.reshape(nz, nt, 3); L = np.linalg.norm(np.roll', 'P = V.reshape(nz, nt, 3); rows = np.unique(np.r_[np.arange(0, nz, 2), nz - 1]); P = P[rows]; nz = len(rows); V = P.reshape(-1, 3); a_ = np.arange(nz - 1)[:, None] * nt; b_ = np.arange(nt)[None]; c_ = (b_ + 1) % nt; Q = np.stack([a_ + b_, a_ + nt + b_, a_ + nt + c_, a_ + c_], -1).reshape(-1, 4); L = np.linalg.norm(np.roll', 1)
f = f.replace('if shoe: g.add(V, Q[cz >= .088], g.k(sk), smooth=True); n0 = g.n - len(V); g.F.append((Q[cz < .088] + n0, g.k(shoe), None, True))', 'if shoe: g.add(*dec(V, Q[cz >= .088], .25), g.k(sk), smooth=True); g.add(V, Q[cz < .088], g.k(shoe), smooth=True)', 1)
f = f.replace('else: g.add(V, Q, g.k(sk), smooth=True)\n    for k in "LR"', 'else: g.add(*dec(V, Q, .25), g.k(sk), smooth=True)\n    for k in "LR"', 1)
f = f.replace('t = np.linspace(.05, 1.0, 9) * r.uniform(1.45, 1.75)', 't = np.linspace(.05, 1.0, 6) * r.uniform(1.45, 1.75)').replace('az = np.full(9, a)', 'az = np.full(6, a)').replace('np.linspace(0, 1, 9) ** .6', 'np.linspace(0, 1, 6) ** .6').replace('k = np.linspace(.12, 1, 8)[:, None]; L = Ln', 'k = np.linspace(.15, 1, 8 if style == "curls" else 5)[:, None]; L = Ln')
# plaid shirt 40 cm further into the shop, its platform follows a little
a = 'stand("D", 19.35, .82, .168, 27,'; assert a in f; f = f.replace(a, 'stand("D", 19.35, 1.22, .168, 27,'); a = '(19.5, .9, 1.7, 1.2, .16)'; assert a in f; f = f.replace(a, '(19.5, 1.15, 1.7, 1.2, .16)')
open("fashion.py", "w", encoding="utf8", newline="\n").write(f)
