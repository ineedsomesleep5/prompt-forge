import re
p='work/ARMY/parts.py'; s=open(p,encoding='utf8').read()
i=s.index('def flap('); j=s.find('\ndef ',i+5); j=len(s) if j<0 else j
print(repr(s[j-200:j+60]))
new='''def flap(mb, m, c, seed, q=0, Rr=.2, tilt=(0, 0), L=.20):
    """neck cloth under the back half of the hat: drawn in to the neck, few uneven soft folds, spread on the shoulders, torn hem"""
    r = rng(seed); n, mm = (110, 40) if q == 0 else (14, 5); L = L + .10; a0, a1 = -.15 - .35 * r.random(), np.pi + .15 + .35 * r.random()
    th = np.linspace(a0, a1, n); v = np.linspace(0, 1, mm); T, Vv = np.meshgrid(th, v, indexing='ij'); Z0 = T * 0
    ln = L * (1 + .16 * fbm(np.stack([T * 1.3, Z0, Z0], -1), seed + 2, 1) + .05 * fbm(np.stack([T * 9, Z0, Z0], -1), seed + 3, 1)); S = Vv * ln
    amp = sst(.02, .16, S) * (.55 + .45 * fbm(np.stack([T * 1.1, Z0, Z0], -1), seed + 4, 1))
    fold = amp * (.020 * fbm(np.stack([T * 2.3 + .5 * Vv, Vv * .9, Z0], -1), seed, 1) + .009 * fbm(np.stack([T * 6.1, Vv * 1.6, Z0], -1), seed + 5, 1)) + .0025 * fbm(np.stack([T * 14, Vv * 9, Z0], -1), seed + 6, 1)
    R = np.interp(S, [0, .035, .10, .17, .24, .34], [.128, .124, .106, .108, .140, .182]) + fold
    sag = .010 * np.sin(np.pi * np.clip(S / .2, 0, 1)) * fbm(np.stack([T * 1.7, Vv * 2, Z0], -1), seed + 7, 1)
    P = np.stack([R * np.cos(T) * 1.04, -.018 + R * np.sin(T) * .98, 1.752 - S + sag], -1); mb.col = np.array(c); mb.wf = lambda V: _hn(V); K.solid(mb, m['cloth'], P, .0022, rnd=r.random(), uv=np.stack([T * .13, S], -1))
'''
s=s[:i]+new+s[j:]
open(p,'w',encoding='utf8').write(s)
