"""The sea on the walls and the ceiling of the storm: the body of version 1 (its volume files, only read), made calm and glassy, with long soft swells of its own; foam only at the edge.
So the picture is composed as before: the roof stays free, the floor on the left stays dry, everything that floats still fits.
python sea.py tag "1501:1616,1677:1716" [resume 1]     writes s_####.w for rig.py (no spray inside)"""
import sys; A = sys.argv[1:]; sys.argv = sys.argv[:1]
from liq import *
import liq, json, out, re
sys.path.append("D:/Blender Videos/museum/worlds/hall/sim/env/Lib/site-packages"); import openvdb as vdb
from wave_sim import CACHE, HERE, frames
_t = open("D:/Blender Videos/museum/worlds/storm/build.py", encoding="utf8").read(); _l = [q for q in _t.splitlines() if q.startswith("FZ, RW, HM")][0]; _i = _t.index("def S(f):"); _ns = {}; exec(_l+"\n"+_t[_i:_t.index("FR = [f for f")], _ns); Sf = _ns["S"]; SL = _ns["SL"]
nf = lambda f: min(1640., max(1456., 1501+(Sf(f)-7.0)/SL)); SRC = "D:/Blender Videos/museum/worlds/storm/cache/s/w_%04d.vdb"; H = .11
E = dict(sig=.24, a1=.24, a2=.095, a3=.040, edge=.24, foam=.75, spots=.8, k1=.15, k2=.55, k3=1.35); E.update({k.split("=")[0]: float(k.split("=")[1]) for k in os.environ.get("SEA", "").split(",") if "=" in k})
LO = np.array((-10.89, -47.96, -.55)); LO = np.round((LO-(-25.44, -47.94, -.44))/H)*H+(-25.44, -47.94, -.44); NN = (199, 437, 204); I0 = tuple(int(round(v)) for v in (LO-(-25.44, -47.94, -.44))/H)
def grid(n, name="surface"):
    g = next(q for q in vdb.readAll(SRC % n)[0] if q.name == name)
    if name == "surface": a = np.full(NN, -1., np.float32); g.copyToArray(a, ijk=I0); return np.clip(a*.5+.5, 0, 1)
    a = np.zeros((101, 220, 104), np.float32); w = np.array(g.transform.indexToWorld((0, 0, 0))); i = tuple(int(round(v)) for v in (LO-w)/.22); g.copyToArray(a, ijk=i); return a, w+np.array(i)*.22
@wp.kernel
def k_divw(a: F3, b: F3, o: F3): i, j, k = wp.tid(); o[i, j, k] = wp.where(b[i, j, k] > .04, a[i, j, k]/wp.max(b[i, j, k], .04), 0.0)
@wp.kernel
def k_only(a: F3, b: F3, g0: float, g1: float):
    """loose blobs go softly: water stays only where there is a good deal of it round about"""
    i, j, k = wp.tid(); a[i, j, k] = a[i, j, k]*wp.smoothstep(g0, g1, b[i, j, k])
@wp.func
def lambda_(u: wp.vec3, k: float, t: float) -> wp.vec4: return wp.vec4(u[0]*k, u[1]*k, u[2]*k, t)
@wp.func
def crest(n: float) -> float: a = 1.0-wp.sqrt(n*n*5.0+.03); return wp.max(0.0, a)*wp.max(0.0, a)
@wp.kernel
def k_swell(V: V1, N: V1, q: V1, th: F1, t: float, a1: float, a2: float, a3: float, k1: float, k2: float, k3: float, o: V1, h: F1):
    p = wp.tid(); s = wp.uint32(5); s2 = wp.uint32(17); s3 = wp.uint32(29); u = wp.vec3(q[p][0], q[p][1]*.62, q[p][2])
    c = lambda_(u, k1, t*.35); b = lambda_(u, k2, t*.60); d = lambda_(u, k3, t*.95); g = wp.clamp(.6+1.2*wp.noise(s3, lambda_(u, .11, t*.2)), .1, 1.4)
    w = 1.0+2.4*(1.0-wp.smoothstep(2.0, 5.5, V[p][2])); x = a1*wp.noise(s, c)*1.6+w*(a2*(crest(wp.noise(s2, b))-.25)*g*2.0+a3*(crest(wp.noise(s3, d))-.25)*g*2.0);      # rougher where it lies on the floor
    x = x*wp.smoothstep(.10, 1.0, th[p]); h[p] = x; o[p] = V[p]+N[p]*x
def extract(ph, plo, h, iso=.5):
    """skin of a field, as in liq.skin"""
    pn = ph.shape; m = wp.zeros(pn, dtype=wp.int32); wp.launch(liq.k_cell, pn, [ph, iso, 0, m]); f = m.flatten(); off = wp.zeros(f.shape[0], dtype=wp.int32); wp.utils.array_scan(f, off, inclusive=False); n = int(off[-1:].numpy()[0]+f[-1:].numpy()[0]);
    if n < 8: return wp.array(np.tile(np.array(plo, np.float32), (3, 1)), dtype=wp.vec3), wp.array(np.tile(np.float32([0, 0, 1]), (3, 1)), dtype=wp.vec3), np.array([[0, 1, 2, 2]], np.int32)      # no sea left: one speck in a far corner
    l = wp.zeros(n, dtype=wp.int32); wp.launch(liq.k_list, f.shape[0], [f, off, l])
    V = wp.zeros(n, dtype=wp.vec3); N = wp.zeros(n, dtype=wp.vec3); cid = wp.zeros(n, dtype=wp.int64); wp.launch(liq.k_verts, n, [l, ph, iso, pn[1], pn[2], 0, 0, plo, h, V, N, l, cid]); Q = []; tq = wp.zeros(n, dtype=wp.vec4i); ok = wp.zeros(n, dtype=wp.int32); of = wp.zeros(n, dtype=wp.int32)      # the list is already in the order of the cells
    for ax in range(3):
        wp.launch(liq.k_face, n, [cid, ph, iso, ax, tq, ok, n]); wp.utils.array_scan(ok, of, inclusive=False); c = int(of[-1:].numpy()[0]+ok[-1:].numpy()[0])
        if c: q = wp.zeros(c, dtype=wp.vec4i); wp.launch(liq.k_fcomp, n, [tq, ok, of, q, 0]); Q.append(q.numpy())
    return V, N, np.concatenate(Q)
_ax = [LO[i]+(np.arange(NN[i]))*H for i in range(3)]; X, Y, Z = np.meshgrid(*_ax, indexing="ij", sparse=True)
XV = np.where(Z < 12.7, 9.85, np.where(Z < 18.4, 9.75-(9.75-5.2)*(1-np.sqrt(np.clip(1-((Z-12.7)/5.7)**2, 0, 1))), 5.2*np.sqrt(np.clip(1-((Z-18.4)/2.5)**2, 0, 1))))
AIR = np.broadcast_to((np.abs(X) < XV) & (Z > 0) & (Z < 20.9) & (Y < -.3) & (Y > -47.5), NN).astype(np.float32)
def blur(a, n):
    b = wp.zeros(a.shape, dtype=float)
    for _ in range(n):
        for ax in range(3): wp.launch(liq.k_blur, a.shape, [a, b, ax, .5]); a, b = b, a
    return a
def rot(P, t):
    """places that turn with the water round the axis of the hall (the same turn as in version 1)"""
    a = 1.5*t; c, s = np.cos(a), np.sin(a); x, z = P[:, 0], P[:, 2]-9.2; return np.stack([x*c+z*s, P[:, 1], z*c-x*s], 1).astype(np.float32)
AW = None
def make(f, path, cam):
    global AW
    t0 = time.time(); q = nf(f); n = int(round(q)); L = [(max(1456, min(1640, n+k)), w) for k, w in ((-1, .25), (0, .5), (1, .25))]; occ = sum(w*grid(k) for k, w in L); it = max(1, int(round((E["sig"]/H)**2*2)))
    if f >= 1684: sm = lambda a, b, x: (lambda u: u*u*(3-2*u))(min(1., max(0., (x-a)/(b-a)))); occ = occ*np.clip(Z-(-1.5+4.9*sm(1683, 1689, f)), 0, 1)*(1-sm(1703, 1711.5, f))      # from here on the lower part is the simulated flood (RUN=back)
    if AW is None: AW = blur(wp.array(AIR, dtype=float), it)
    ph = wp.zeros(NN, dtype=float); wp.launch(k_divw, NN, [blur(wp.array(occ*AIR, dtype=float), it), AW, ph]); big = blur(wp.clone(ph), 60); wp.launch(k_only, NN, [ph, big, .16, .30]); del big; plo = wp.vec3(*map(float, LO)); V, N, Q = extract(ph, plo, H); c = len(V); th = wp.zeros(c, dtype=float); wp.launch(liq.k_thick, c, [V, N, ph, plo, H, th, 6.]); S = Sf(f); r = rot(V.numpy(), S); o = wp.zeros(c, dtype=wp.vec3); h = wp.zeros(c, dtype=float)
    wp.launch(k_swell, c, [V, N, wp.array(r, dtype=wp.vec3), th, float(S*2.2), *[float(E[k]) for k in ("a1", "a2", "a3", "k1", "k2", "k3")], o, h]); v = o.numpy(); T = th.numpy(); hn = h.numpy(); fg, fo = grid(n, "foam"); g = np.clip(((v-fo)/.22+.5).astype(int), 0, np.array(fg.shape)-1); fv = fg[g[:, 0], g[:, 1], g[:, 2]]
    R = lambda k, s: np.sin(r@np.array(k, np.float32)*s); nz = .5+.25*(R((1., .7, .4), 1.1)+R((-.6, 1., .8), 1.9)*.7+R((.3, -1.2, 1.), 3.1)*.5); ae = np.clip((E["edge"]-T)/E["edge"], 0, 1)**.7*np.clip(nz*1.3, 0, 1)*.75*E["foam"]; ae = np.maximum(ae, np.clip((fv-.62)/.38, 0, 1)*np.clip(nz*1.6-.75, 0, 1)*.55*E["spots"]*np.clip((4.5-v[:, 2])/1.5, 0, 1))
    k = np.zeros(c, bool); k |= out.seen(v, cam); fk = k[Q].any(1); Q = Q[fk]; k[:] = False; k[Q.ravel()] = True; new = np.cumsum(k)-1; Q = new[Q].astype(np.int32); v = v[k]; r = r[k]; lo, hi = LO-1., LO+np.array(NN)*H+1.; dr = np.clip((v-r)*512, -32767, 32767).astype(np.int16)
    a = dict(V=out.quant(v, lo, hi), Q=np.concatenate([Q[:, :1], np.diff(Q, axis=1)], 1).astype(np.int32), ae=(np.clip(ae[k], 0, 1)*255).astype(np.uint8), th=(np.sqrt(np.clip(T[k], 0, 6)/6)*255).astype(np.uint8), vel=np.zeros((len(v), 3), np.int8), r0=dr, r1=dr); a["Q"][1:, 0] = np.diff(a["Q"][:, 0].copy()); z3 = lambda t: np.zeros((0, 3), t); z1 = lambda t: np.zeros(0, t)
    a.update(Pn=z1(np.uint16), Pv=z3(np.int8), P=z3(np.uint16), num=z1(np.uint8), kind=z1(np.uint8), life=z1(np.uint8), big=z1(np.uint8), W0=z3(np.int16), W1=z3(np.int16), W=z3(np.uint16), Wn=z1(np.uint16), Wa=z1(np.uint8), Wv=z3(np.int8), Ln=z1(np.uint16), L=z3(np.uint16), Lv=z3(np.int8), mist=np.zeros(1, np.float16))
    p = np.clip((ph.numpy()-.3)/.4, 0, 1)*AIR; b_ = 4; n_ = [q//b_ for q in p.shape]; p = p[:n_[0]*b_, :n_[1]*b_, :n_[2]*b_].reshape(n_[0], b_, n_[1], b_, n_[2], b_).mean((1, 3, 5)); a["occ"] = (p*255).astype(np.uint8).reshape(-1)
    mb = out.pack(path, a, dict(lo=lo.tolist(), hi=hi.tolist(), olo=(LO-H/2).tolist(), dx=H, t=S, mdim=[1, 1, 1], mlo=[0., 0., 0.], mh=.4, odim=n_, oh=H*b_, ver=4, f=f, fl=1., w0=1., sea=1.))/2**20; print("SEA f%d body %d  %.2fM verts, foam on %.3f of the skin, swell rms %.3f m, %.0f MB, %.1fs" % (f, n, len(v)/1e6, (ae > .25).mean(), hn.std(), mb, time.time()-t0), flush=True)
if __name__ == "__main__":
    D = CACHE+"/"+A[0]; os.makedirs(D, exist_ok=True); CAM = json.load(open(HERE+"/data/cam_storm.json")); T0 = time.time()
    for f in frames(A[1]):
        p = D+"/s_%04d.w" % f
        if len(A) > 2 and A[2] == "1" and os.path.exists(p): continue
        make(f, p, CAM[str(f)])
        if time.time()-T0 > float(os.environ.get("MAXS", "1400")): print("STOP for the next turn"); break
    print("DONE %.0fs, most memory on the card %.1f GB" % (time.time()-T0, wp.get_mempool_used_mem_high("cuda:0")/2**30), flush=True)
