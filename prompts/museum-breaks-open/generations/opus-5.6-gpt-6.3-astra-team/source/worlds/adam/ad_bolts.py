"""ADAM: the last arcs before the touch (plain numpy): a few real bolts from finger tip to finger tip. Each runs steadily from one end to the other (no loops), forks, thick at the start, thin at the end"""
import numpy as np, os
from ad_time import *
F0, F1 = 1364, 1386
_H = {}
def _hand(w):
    if w not in _H:
        z = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "hand_%s.npz" % w)) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")) else np.load(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "hand_%s.npz" % w))
        co, q = z["co"].astype(float), z["q"]; n = np.cross(co[q[:, 2]]-co[q[:, 0]], co[q[:, 3]]-co[q[:, 1]]); N = np.zeros_like(co); [np.add.at(N, q[:, i], n) for i in range(4)]; N /= np.linalg.norm(N, axis=1)[:, None]+1e-9
        k = np.linalg.norm(co-G, axis=1) < 40; _H[w] = co[k], N[k]
    return _H[w]
def hand(w, f):
    """points and normals near the tip as they stand in frame f (God has turned his hand)"""
    co, N = _hand(w); co, N = co.copy(), N.copy()
    if w == "god":
        a = twist(f); c, s = math.cos(a), math.sin(a); y, z = co[:, 1]-TW_PIV[0], co[:, 2]-TW_PIV[1]; co[:, 1], co[:, 2] = TW_PIV[0]+c*y-s*z, TW_PIV[1]+s*y+c*z; y, z = N[:, 1].copy(), N[:, 2].copy(); N[:, 1], N[:, 2] = c*y-s*z, s*y+c*z
    return co+move(f)[0 if w == "adam" else 1], N
def rough(n, g, k=.55):
    """a jagged line of n = 2^m+1 values that starts and ends at 0"""
    v = np.zeros(2); a = 1.
    while len(v) < n: m = (v[1:]+v[:-1])/2+g.normal(size=len(v)-1)*a; w = np.empty(2*len(v)-1); w[0::2] = v; w[1::2] = m; v = w; a *= k
    return v
def line(a, b, bulge, g, amp, n=33):
    """from a to b, bent by bulge, jagged only across its way: it can never turn back on itself"""
    u = np.linspace(0, 1, n)[:, None]; d = b-a; L = np.linalg.norm(d); d = d/L; e1 = np.cross(d, bulge+[1e-3, 2e-3, 1e-3]); e1 /= np.linalg.norm(e1)+1e-9; e2 = np.cross(d, e1); return a+(b-a)*u+bulge*(4*u*(1-u))+e1*(rough(n, g)[:, None]*L*amp)+e2*(rough(n, g)[:, None]*L*amp)
def bolts(f):
    """-> P (n, 33, 3), R (n, 33), number of main bolts"""
    c = cam(f)[0]; D = np.linalg.norm(c-G); grp = (f-F0)//3; ga, g = np.random.default_rng(900+grp), np.random.default_rng(7000+f)      # the feet stay three frames, the shape is new in every frame
    out_ = []
    for w in ("adam", "god"):
        co, N = hand(w, f); v = c-co; v /= np.linalg.norm(v, axis=1)[:, None]; d = np.linalg.norm(co-G, axis=1); _p, dr, up, _l = cam(f); rt = np.cross(dr, up); rt /= np.linalg.norm(rt); u2 = np.cross(rt, dr); out_.append((co, (N*v).sum(1), d, (co-G)@u2, (co-G)@rt))
    P, R = [], []; mains = 4; lanes = np.array([-.62, -.16, .24, .66])*D*.40+ga.normal(0, .02, 4)*D
    for i in range(mains):
        e = []
        for (co, fa, d, h, s), sg in zip(out_, (-1, 1)):
            want = lanes[i]*ga.uniform(.75, 1.15); reach = D*ga.uniform(.09, .24); score = np.abs(h-want)+np.abs(np.abs(s)-reach)*1.1+(fa < .12)*50+(s*sg < 0)*3; e.append(co[int(np.argmin(score))])
        a, b = e if (i+grp) % 2 else e[::-1]; mid = (a+b)/2; L = np.linalg.norm(b-a); toc = (c-mid)/np.linalg.norm(c-mid); bu = toc*L*.20+(mid-G)*.10; q = line(a, b, bu, g, .085); P.append(q); R.append(np.linspace(1., .42, 33)*(1. if i in (1, 2) else .8)*D*.0030)
        for _ in range(int(g.integers(2, 5))):                                     # forks: they leave at a sharp angle, forwards, and die in the air
            j = int(g.integers(4, 24)); t = q[min(32, j+4)]-q[j]; t /= np.linalg.norm(t)+1e-9; z = np.cross(t, toc); z /= np.linalg.norm(z)+1e-9; sd = np.sign((q[j]-G)@z) or 1.; dv = t*g.uniform(.6, 1.)+z*sd*g.uniform(.45, 1.)+toc*g.uniform(-.1, .35); ln = L*g.uniform(.22, .55); q2 = line(q[j], q[j]+dv/np.linalg.norm(dv)*ln, np.zeros(3), g, .10); P.append(q2); R.append(np.linspace(.55, .04, 33)*D*.0030)
            if g.random() < .7: j2 = int(g.integers(8, 22)); dv2 = dv/np.linalg.norm(dv)+z*g.uniform(-.8, .8)+toc*g.uniform(-.2, .3); P.append(line(q2[j2], q2[j2]+dv2/np.linalg.norm(dv2)*ln*g.uniform(.3, .6), np.zeros(3), g, .10)); R.append(np.linspace(.30, .03, 33)*D*.0030)
    m = [k for k in range(len(R)) if R[k][-1] > R[k][0]*.3]; return np.array(P), np.array(R), m
def tubes(P, r, ns=10):
    """soft tubes round the main bolts for their glow -> V, F"""
    V, F = [], []
    for q in P:
        q = q[::2]; q = np.array([q[max(0, i-1):i+2].mean(0) if 0 < i < len(q)-1 else q[i] for i in range(len(q))]); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; e = np.cross(t, [.3, .5, .81]); e /= np.linalg.norm(e, axis=1)[:, None]; h = np.cross(t, e); k0 = len(V); n = len(q)
        for i in range(n):
            w = r*(math.sin(math.pi*(i+.35)/(n-.3))**.35)
            for a in range(ns): an = 2*math.pi*a/ns; V.append(q[i]+(e[i]*math.cos(an)+h[i]*math.sin(an))*w)
        F += [(k0+i*ns+a, k0+i*ns+(a+1) % ns, k0+(i+1)*ns+(a+1) % ns, k0+(i+1)*ns+a) for i in range(n-1) for a in range(ns)]
    return np.array(V), np.array(F)
if __name__ == "__main__":
    import cv2
    S = []
    for f in (1366, 1372, 1376, 1380, 1381, 1385):
        W, H_ = 432, 540; im = np.zeros((H_, W, 3), np.uint8); p, d, u, l = cam(f); rt = np.cross(d, u); rt /= np.linalg.norm(rt); u2 = np.cross(rt, d); fpx = lambda X: (lambda q: np.stack([W/2+(q@rt)/(q@d)*l/36*H_, H_/2-(q@u2)/(q@d)*l/36*H_], -1))(X-p)
        for w, col in (("adam", (90, 110, 130)), ("god", (130, 120, 100))):
            co, N = hand(w, f); k = ((p-co)*N).sum(1) > 0; [cv2.circle(im, tuple(int(x) for x in q), 5, col, -1) for q in fpx(co[k]) if abs(q).max() < 3000]
        P, R, m = bolts(f)
        for q, r in zip(P, R):
            X = fpx(q); D = np.linalg.norm(p-G)
            for a, b, t in zip(X[:-1], X[1:], r): cv2.line(im, tuple(int(x*8) for x in a), tuple(int(x*8) for x in b), (255, 255, 255), max(1, round(2*t/D*l/36*H_)), cv2.LINE_AA, 3)
        cv2.putText(im, str(f), (6, 18), 0, .5, (0, 0, 255)); S.append(im)
    cv2.imwrite("test/bolts.png", np.vstack([np.hstack(S[:3]), np.hstack(S[3:])]))
