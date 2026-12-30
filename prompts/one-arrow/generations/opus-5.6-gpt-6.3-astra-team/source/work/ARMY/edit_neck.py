p='work/ARMY/parts.py'; s=open(p,encoding='utf8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# hood: a neck again, cloth bunched in it
rep("dr = np.interp(Z, [1.45, 1.50, 1.58, 1.64, 1.70], [.128, .108, .094, .090, 0.]) * (1 + .10 * np.sin(T) + .05 * np.sin(T * 3 + seed))","dr = np.interp(Z, [1.45, 1.49, 1.535, 1.575, 1.64, 1.70], [.128, .102, .080, .080, .088, 0.]) * (1 + .10 * np.sin(T) + .06 * np.sin(T * 3 + seed) + .05 * fbm(np.stack([np.cos(T) * 1.7, np.sin(T) * 1.7, Z * 9], -1), seed + 31, 1., 2)) + .013 * np.exp(-((Z - 1.548 - .012 * np.sin(T + seed) - .008 * np.sin(2 * T)) / .011) ** 2) + .010 * np.exp(-((Z - 1.515 - .010 * np.sin(T + seed * 2)) / .009) ** 2)")
rep("dr = np.interp(Z, [1.45, 1.50, 1.58, 1.64], [.128, .110, .094, .088]) * (1 + .08 * np.sin(T) + .05 * np.sin(T * 3 + seed))","dr = np.interp(Z, [1.45, 1.49, 1.54, 1.58, 1.64], [.128, .104, .086, .086, .088]) * (1 + .08 * np.sin(T) + .06 * np.sin(T * 3 + seed) + .06 * fbm(np.stack([np.cos(T) * 1.7, np.sin(T) * 1.7, Z * 9], -1), seed + 31, 1., 2))")
# neck cloth of the hat: hanging folds that open towards the hem, slit behind
i=s.index("    amp = sst(.02, .16, S) *"); j=s.index("    sag = .010",i)
s=s[:i]+'''    amp = sst(.02, .20, S) * (.6 + .6 * fbm(np.stack([T * 1.1, Z0, Z0], -1), seed + 4, 1)); n1_ = r.uniform(3.2, 4.6); wv_ = np.sin(T * n1_ + 1.9 * fbm(np.stack([T * 1.4, Vv * .8, Z0], -1), seed, 1) + seed); wv_ = np.sign(wv_) * np.abs(wv_) ** .75
    fold = amp * (.021 * wv_ + .017 * fbm(np.stack([T * 3.1 + .5 * Vv, Vv * .7, Z0], -1), seed, 1) + .010 * fbm(np.stack([T * 7.5, Vv * 1.2, Z0], -1), seed + 5, 1)) + .003 * fbm(np.stack([T * 14, Vv * 9, Z0], -1), seed + 6, 1); cut = np.exp(-((T - np.pi / 2 - .25 * (r.random() - .5)) / .10) ** 2) * sst(.35, 1., Vv); fold = fold + .030 * cut
    R = np.interp(S, [0, .035, .10, .17, .24, .34], [.128, .122, .104, .098, .122, .176]) + fold
'''+s[j:]
rep("ln = L * (1 + .16 * fbm(np.stack([T * 1.3, Z0, Z0], -1), seed + 2, 1) + .05 *","ln = L * (1 + .24 * fbm(np.stack([T * 1.3, Z0, Z0], -1), seed + 2, 1) - .16 * np.exp(-((T - np.pi / 2) / .16) ** 2) + .07 *")
open(p,'w',encoding='utf8').write(s)
