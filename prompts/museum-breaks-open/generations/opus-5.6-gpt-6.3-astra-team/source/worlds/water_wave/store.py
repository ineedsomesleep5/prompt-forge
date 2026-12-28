"""small files for the frames of a simulation: the band of the surface and the particles near it (16 bit places, half floats)"""
import numpy as np, zlib, os, threading, queue
import warp as wp
from flip import samp, A3, DEV
@wp.kernel
def k_near(x: wp.array(dtype=wp.vec3), phi: A3, lim: float, keep: wp.array(dtype=int)):
    t = wp.tid(); p = x[t]; keep[t] = wp.where(samp(phi, p[0]-0.5, p[1]-0.5, p[2]-0.5) > lim, 1, 0)
class Saver:
    """writes in the background, so that the card does not wait"""
    def __init__(s, sim, out, org, lim=-1.3, part=1., extra=()):
        s.sim, s.out, s.org, s.lim, s.part = sim, out, org, lim, part; s.extra = extra; s.q = queue.Queue(3); s.t = [threading.Thread(target=s.work, daemon=True) for _ in range(3)]; [t.start() for t in s.t]
    def __call__(s, f):
        S = s.sim; N = S.np; k = wp.zeros(N, dtype=int, device=DEV); wp.launch(k_near, N, [S.x, S.phi, s.lim, k], device=DEV); k = k.numpy() > 0
        if s.part < 1: k &= np.random.default_rng(1).random(N) < s.part
        x = S.x[:N].numpy()[k]; v = S.pv[:N].numpy()[k]; s.q.put((f, S.phi.numpy(), x, v, {k: a for e in s.extra for k, a in e.pack().items()}))
    def work(s):
        while True:
            j = s.q.get()
            if j is None: return
            f, p, x, v, ex = j; ph = np.round(np.clip(p, -4, 4)*31).astype(np.int8); n = np.array(p.shape); c = zlib.compress(ph.tobytes(), 1); q = np.round(x/n*65535).astype(np.uint16); t = os.path.join(s.out, "s_%04d.tmp.npz" % f); np.savez(t, phi=np.frombuffer(c, np.uint8), n=n, x=q, v=v.astype(np.float16), h=s.sim.h, o=np.array(s.org), **ex); os.replace(t, t.replace(".tmp", ""))
    def close(s): [s.q.put(None) for _ in s.t]; [t.join() for t in s.t]
def load(p):
    z = np.load(p); n = tuple(int(q) for q in z["n"]); return dict(phi=np.frombuffer(zlib.decompress(z["phi"].tobytes()), np.int8).reshape(n), n=n, x=z["x"].astype(np.float32)/65535*np.array(n, np.float32), v=z["v"].astype(np.float32), h=float(z["h"]), o=z["o"])
class Meta:
    """a few numbers that go into every file"""
    def __init__(s, **k): s.k = {"m_"+a: np.float64(b) for a, b in k.items()}
    def pack(s): return dict(s.k)
