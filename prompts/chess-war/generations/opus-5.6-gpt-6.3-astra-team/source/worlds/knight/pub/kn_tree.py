"""small snow-laden firs (numpy). height 1, base at z 0. slots: 0 needles, 1 bark, 2 snow"""
import numpy as np
def fir(seed, whorls=17):
    g = np.random.default_rng(seed); V = []; F = []; M = []; n = 0
    def tube(P, R, k, m, flat=1.):
        nonlocal n
        P = np.array(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; up = np.where(np.abs(T[:, 2:]) > .9, [[1., 0, 0]], [[0, 0, 1.]]); A = np.cross(T, up); A /= np.linalg.norm(A, axis=1)[:, None]; B = np.cross(A, T); a = np.arange(k)/k*2*np.pi
        v = P[:, None]+(A[:, None]*np.cos(a)[None, :, None]+B[:, None]*np.sin(a)[None, :, None]*flat)*np.asarray(R)[:, None, None]; V.append(v.reshape(-1, 3)); i, j = np.meshgrid(np.arange(len(P)-1), np.arange(k), indexing="ij"); q = np.stack([i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j], -1).reshape(-1, 4)+n; F.append(np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])); M.append(np.full(2*len(q), m)); n += len(P)*k
    lean = g.normal(0, .02, 2); z = np.linspace(0, 1, 9); tube(np.stack([lean[0]*z*z, lean[1]*z*z, z], 1), .020*(1-z)+.002, 6, 1)
    for w in range(whorls):
        u = (w+g.uniform(-.2, .2))/whorls; h = .10+.86*u; L = (.255*(1-u)**.85+.018)*g.uniform(.85, 1.12); nb = int(round(9-4*u)); a0 = g.uniform(0, 6.28)
        for b in range(nb):
            a = a0+b/nb*6.28+g.uniform(-.25, .25); l = L*g.uniform(.72, 1.15); d = np.array([np.cos(a), np.sin(a), 0]); s = np.linspace(0, 1, 5); dr = g.uniform(.25, .55)*(1-.5*u); P = np.array([lean[0]*h*h, lean[1]*h*h, h])+d*(s*l)[:, None]+np.array([0, 0, 1.])*(-dr*l*s+.28*dr*l*s**3)[:, None]; tube(P, .0042*(1-s)+.0012, 3, 1)
            k = 11; t = np.repeat(np.linspace(.10, 1., k), 2); sd = np.tile([-1, 1], k); base = np.stack([np.interp(t, s, P[:, c]) for c in range(3)], 1); si = np.array([-d[1], d[0], 0]); tl = l*(.40*(1-t)**.7+.10)*g.uniform(.8, 1.2, 2*k); dv = d*.75+si*sd[:, None]*.85+np.array([0, 0, -.30]); dv /= np.linalg.norm(dv, axis=1)[:, None]
            tip = base+dv*tl[:, None]; wv = np.cross(dv, [0, 0, 1.]); wv /= np.linalg.norm(wv, axis=1)[:, None]; ww = (tl*.17)[:, None]; a_ = base-wv*ww; b_ = base+wv*ww; c_ = base+np.array([0, 0, -.012]); m = 2*k; V.append(np.concatenate([a_, b_, c_, tip])); i = np.arange(m)+n
            F.append(np.concatenate([np.stack([i, i+m, i+3*m], 1), np.stack([i+m, i+2*m, i+3*m], 1), np.stack([i+2*m, i, i+3*m], 1)])); M.append(np.zeros(3*m)); n += 4*m
            if g.random() < .97: q = s*.86+.06; pw = np.stack([np.interp(q, s, P[:, c]) for c in range(3)], 1)+[0, 0, .006]; tube(pw, l*(.23*np.sin(np.pi*np.clip(s*.9+.08, 0, 1))**.7+.01)*g.uniform(.7, 1.15), 6, 2, .42)
    return np.concatenate(V), np.concatenate(F), np.concatenate(M).astype(np.int32)
