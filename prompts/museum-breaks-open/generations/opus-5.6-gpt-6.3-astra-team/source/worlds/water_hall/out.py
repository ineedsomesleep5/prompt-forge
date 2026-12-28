"""one moment of the liquid -> one file for Blender (zlib level 1 of plain arrays)"""
import numpy as np, zlib, json, os, time, threading
from concurrent.futures import ThreadPoolExecutor
def pack(path, A, meta):
    """arrays are cut in columns and byte planes: packs twice as well"""
    def one(k):
        a = np.ascontiguousarray(A[k]); b = a.reshape(len(a), -1) if a.size else a.reshape(0, 1); raw = np.ascontiguousarray(b.T).view(np.uint8).reshape(-1, a.dtype.itemsize).T.tobytes() if a.dtype.itemsize > 1 else np.ascontiguousarray(b.T).tobytes(); return k, a.dtype.str, a.shape, [zlib.compress(raw[i:i+(1 << 22)], 1) for i in range(0, max(1, len(raw)), 1 << 22)]
    with ThreadPoolExecutor(6) as ex: R = list(ex.map(one, A))
    h = json.dumps(dict(meta=meta, arr=[(k, t, s, [len(c) for c in L]) for k, t, s, L in R])).encode()
    with open(path+".tmp", "wb") as f:
        f.write(np.uint32(len(h)).tobytes()); f.write(h)
        for _, _, _, L in R:
            for c in L: f.write(c)
    os.replace(path+".tmp", path); return os.path.getsize(path)
def unpack(path):
    with open(path, "rb") as f: n = int(np.frombuffer(f.read(4), np.uint32)[0]); H = json.loads(f.read(n)); body = f.read()
    J = []; o = 0
    for k, t, s, L in H["arr"]:
        for c in L: J.append((o, c)); o += c
    with ThreadPoolExecutor(6) as ex: P = list(ex.map(lambda q: zlib.decompress(body[q[0]:q[0]+q[1]]), J))
    A = {}; i = 0
    for k, t, s, L in H["arr"]:
        raw = b"".join(P[i:i+len(L)]); i += len(L); d = np.dtype(t); n = s[0]; c = int(np.prod(s[1:])) if len(s) > 1 else 1; b = np.frombuffer(raw, np.uint8)
        if d.itemsize > 1: b = np.ascontiguousarray(b.reshape(d.itemsize, -1).T)
        A[k] = np.ascontiguousarray(b.reshape(-1).view(d).reshape(c, n).T).reshape(s)
    return A, H["meta"]
def seen(P, cam, pad=1.12, near=2.5, mirror=True, asp=.8):
    """inside the picture of this camera (or of the mirror floor)"""
    M = np.linalg.inv(np.array(cam["m"])); t = 18./cam["lens"]*pad; r = np.zeros(len(P), bool)
    for s in ((1, -1) if mirror else (1,)): q = (P*np.array([1, 1, s], np.float32))@M[:3, :3].T.astype(np.float32)+M[:3, 3].astype(np.float32); z = -q[:, 2]; r |= ((np.abs(q[:, 0]) < z*t*asp+near*.6) & (np.abs(q[:, 1]) < z*t+near*.6) & (z > -near))
    return r
def quant(x, lo, hi): return np.clip((x-lo)/(hi-lo)*65535+.5, 0, 65535).astype(np.uint16)
JOB = [None, None]
def wait():
    """the last file is on the disk (or the trouble it had comes up here)"""
    if JOB[0] is not None: JOB[0].join(); JOB[0] = None
    if JOB[1] is not None: e = JOB[1]; JOB[1] = None; raise e
def save(path, S, D, cams, more=None, budget=6_000_000, log=True):
    """cams: list of cameras that will look at this moment (in the space of the water). Everything is taken off the card here, the slow rest runs beside the next steps of the simulation (one file at a time)"""
    wait(); t = time.time(); n = lambda a: a if isinstance(a, np.ndarray) else a.numpy(); sh_ = min(1., 1.3*getattr(S, "wK", 1.)); white = S.white(sh_); lone = S.lone(); fluff = S.fluff(); mist = S.mist(); S.count(); cnt = S.cnt.numpy(); D = {q: n(D[q]) for q in ("V", "Q", "ae", "th", "vel", "r0", "r1")}; t1 = time.time()-t
    def go():
        try: _rest(path, S, D, cams, more, budget, log, sh_, white, lone, fluff, mist, cnt, t1)
        except BaseException as e: JOB[1] = e
    JOB[0] = threading.Thread(target=go); JOB[0].start()
def _rest(path, S, D, cams, more, budget, log, sh_, white, lone, fluff, mist, cnt, t1):
    t = time.time(); V = D["V"]; k = np.zeros(len(V), bool)
    for c in cams: k |= seen(V, c)
    Q = D["Q"]; fk = k[Q].any(1); Q = Q[fk]; k[:] = False; k[Q.ravel()] = True; new = np.cumsum(k)-1; Q = new[Q].astype(np.int32); V = V[k]; lo, hi = np.array(S.lo), np.array(S.lo+S.n*S.dx); f = lambda a: a[k]
    A = dict(V=quant(V, lo, hi), Q=np.concatenate([Q[:, :1], np.diff(Q, axis=1)], 1).astype(np.int32), ae=(np.clip(f(D["ae"]), 0, 1)*255).astype(np.uint8), th=(np.sqrt(np.clip(f(D["th"]), 0, 6)/6)*255).astype(np.uint8), vel=np.clip(f(D["vel"])*4, -127, 127).astype(np.int8), r0=np.clip((V-D["r0"][k])*512, -32767, 32767).astype(np.int16), r1=np.clip((V-D["r1"][k])*512, -32767, 32767).astype(np.int16)); A["Q"][1:, 0] = np.diff(A["Q"][:, 0].copy())
    p, kd, l, v = white; l_ = lone; lx, lv = l_[:2]; ls = l_[2] if len(l_) > 2 else np.abs(np.sin(lv@np.array([1.3, 2.1, 3.7], np.float32)*9.7)) % 1.; E = np.array(cams[0]["m"])[:3, 3]; n0 = len(p)
    def thin(P, share):
        s = np.zeros(len(P), bool); d = np.full(len(P), 1e9, np.float32)
        for c in cams: q = seen(P, c, 1.03, .4); s |= q; d = np.minimum(d, np.linalg.norm(P-np.array(c["m"], np.float32)[:3, 3], axis=1))
        return s, d
    s, d = thin(p, 1); u = l[:, 1]; w = np.clip((16./np.maximum(d, 3.))**1.3, .08, 1.); w = np.where(s, w, 0)*np.where(kd > .3, np.clip(d/40., .04, .6), 1.); K = min(1., budget/max(1., w.sum()/sh_), sh_); S.wK = K; w = w*K; h = (u*7919.+u*u*3571.) % 1.; q = h < w; A.update(Pn=(u[q]*65535).astype(np.uint16), Pv=np.clip(v[q]*4, -127, 127).astype(np.int8), P=quant(p[q], lo, hi), num=(u[q]*255).astype(np.uint8), kind=(np.clip(kd[q], 0, 1.2)*200).astype(np.uint8), life=(np.clip(l[q, 0], 0, 5)*51).astype(np.uint8), big=np.clip(np.maximum(w[q], .01)**-.3*16, 0, 255).astype(np.uint8))
    wx, wd, wa, wv, wr0, wr1 = fluff; nw = len(wx); s = np.zeros(nw, bool)
    for c in cams:
        for z_ in (1, -1):                  # only what the camera (or the mirror of the floor) can see: 60 cm deep into the white water
            M_ = np.linalg.inv(np.array(c["m"])); q = (wx*np.array([1, 1, z_], np.float32))@M_[:3, :3].T.astype(np.float32)+M_[:3, 3].astype(np.float32); z = -q[:, 2]; t_ = 18./c["lens"]*1.04; ok = (np.abs(q[:, 0]) < z*t_*.8+.2) & (np.abs(q[:, 1]) < z*t_+.2) & (z > .15); i = np.nonzero(ok)[0]; zz = z[i]; f_ = np.maximum(zz, .5); a = ((q[i, 0]/(f_*t_*.8)*.5+.5)*180).astype(np.int32).clip(0, 179)*225+((q[i, 1]/(f_*t_)*.5+.5)*225).astype(np.int32).clip(0, 224); zb = np.full(180*225, 1e9, np.float32); np.minimum.at(zb, a, zz); s[i] |= zz < zb[a]+.6
    sh = min(1., 2_600_000/max(1, s.sum())); s &= wd <= sh
    A.update(W0=np.clip((wx[s]-wr0[s])*512, -32767, 32767).astype(np.int16), W1=np.clip((wx[s]-wr1[s])*512, -32767, 32767).astype(np.int16), W=quant(wx[s], lo, hi), Wn=(wd[s]*65535).astype(np.uint16), Wa=(np.clip(wa[s], 0, 1)*255).astype(np.uint8), Wv=np.clip(wv[s]*4, -127, 127).astype(np.int8)); more = dict(more or {}, wshare=float(sh))
    s, d = thin(lx, 1); A.update(Ln=(ls[s]*65535).astype(np.uint16), L=quant(lx[s], lo, hi), Lv=np.clip(lv[s]*4, -127, 127).astype(np.int8))
    m, mlo, mh = mist; ix = np.argwhere(m > .5);
    if len(ix): a, b = ix.min(0), ix.max(0)+1; m = m[a[0]:b[0], a[1]:b[1], a[2]:b[2]]; mlo = mlo+a*mh
    else: m = m[:1, :1, :1]
    c_ = np.minimum(cnt, 8.)/8.; b_ = 4; n_ = [q//b_ for q in c_.shape]; c_ = c_[:n_[0]*b_, :n_[1]*b_, :n_[2]*b_].reshape(n_[0], b_, n_[1], b_, n_[2], b_).mean((1, 3, 5)); A["occ"] = (c_*255).astype(np.uint8).reshape(-1)      # how much of each coarse cell is water: shadows inside the spray
    A["mist"] = m.astype(np.float16).reshape(-1); up = np.array([0., 0., (more or {}).get("dz", 0.)]); mb = pack(path, A, dict(lo=(lo+up).tolist(), hi=(hi+up).tolist(), dx=S.dx, t=S.t, mdim=list(m.shape), mlo=[float(q) for q in mlo+up], mh=mh, odim=n_, oh=S.dx*b_, ver=4, **(more or {})))/2**20
    if log: print("SAVED %s verts %.2fM quads %.2fM points %.2fM of %.2fM lone %.2fM fluff %.2fM of %.2fM  %.0f MB off the card %.1fs, rest %.1fs" % (os.path.basename(path), len(V)/1e6, len(Q)/1e6, len(A["P"])/1e6, n0/1e6, len(A["L"])/1e6, len(A["W"])/1e6, nw/1e6, mb, t1, time.time()-t), flush=True)
