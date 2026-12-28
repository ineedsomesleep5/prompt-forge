"""what the water carries on its skin: flow coordinates (u along the crest, v along the flow, metres) and foam (0..1+). Lives on a grid of half the fineness, is carried by the solver's speed."""
import numpy as np, warp as wp, os
from flip import samp, vel, trace, A3, DEV
@wp.kernel
def c_adv(a: A3, out: A3, u: A3, v: A3, w: A3, s: float):
    i, j, k = wp.tid(); p = wp.vec3(float(i)*2.0+1.0, float(j)*2.0+1.0, float(k)*2.0+1.0); q = trace(u, v, w, p, -s); out[i, j, k] = samp(a, q[0]*0.5-0.5, q[1]*0.5-0.5, q[2]*0.5-0.5)
@wp.kernel
def c_in(V: A3, U: A3, A: A3, src: int, v0: float, h2: float, y0: float, a0: float):
    """fresh water at the right wall"""
    i, j, k = wp.tid()
    if i >= V.shape[0]-src: V[i, j, k] = v0+float(i)*h2; U[i, j, k] = y0+(float(j)+0.5)*h2; A[i, j, k] = a0
@wp.kernel
def c_foam(A: A3, u: A3, v: A3, w: A3, phi: A3, dt: float, h: float, lo: float, hi: float, gain: float, decay: float):
    """foam is born where the water tears (the speed changes strongly within a cell) close to the air; it decays slowly"""
    i, j, k = wp.tid(); p = wp.vec3(float(i)*2.0+1.0, float(j)*2.0+1.0, float(k)*2.0+1.0); f = samp(phi, p[0]-0.5, p[1]-0.5, p[2]-0.5); a = A[i, j, k]*(1.0-decay*dt)
    if f > -4.0 and f < 3.0:
        e = 1.5; dx = vel(u, v, w, p+wp.vec3(e, 0.0, 0.0))-vel(u, v, w, p-wp.vec3(e, 0.0, 0.0)); dy = vel(u, v, w, p+wp.vec3(0.0, e, 0.0))-vel(u, v, w, p-wp.vec3(0.0, e, 0.0)); dz = vel(u, v, w, p+wp.vec3(0.0, 0.0, e))-vel(u, v, w, p-wp.vec3(0.0, 0.0, e))
        g = wp.sqrt(wp.dot(dx, dx)+wp.dot(dy, dy)+wp.dot(dz, dz))/(2.0*e*h); a = a+dt*gain*wp.smoothstep(lo, hi, g)*wp.max(0.0, 1.3-a)
    A[i, j, k] = a
class Coat:
    def __init__(s, sim, U, V, A, y0, inflow, src=3, a0=.12, lo=1.2, hi=5., gain=5., decay=.18):
        s.sim = sim; m = tuple(q//2 for q in sim.n); s.f = [wp.array(np.asarray(a, np.float32), dtype=float, device=DEV) for a in (U, V, A)]; s.t = [wp.zeros(m, dtype=float, device=DEV) for _ in range(3)]; s.m = m; s.time = 0.; s.v0 = float(np.asarray(V)[-1].mean())-(m[0]-1)*sim.h*2; s.k = dict(y0=y0, inflow=inflow, src=src, a0=a0, lo=lo, hi=hi, gain=gain, decay=decay)
    def step(s, dt):
        S = s.sim; k = s.k
        for i in range(3): wp.launch(c_adv, s.m, [s.f[i], s.t[i], *S.vel, dt/S.h], device=DEV); s.f[i], s.t[i] = s.t[i], s.f[i]
        s.time += dt; wp.launch(c_in, s.m, [s.f[1], s.f[0], s.f[2], k["src"], s.v0+k["inflow"]*s.time, S.h*2, k["y0"], k["a0"]], device=DEV); wp.launch(c_foam, s.m, [s.f[2], *S.vel, S.phi, dt, S.h, k["lo"], k["hi"], k["gain"], k["decay"]], device=DEV)
    def pack(s):
        """only the cells near the surface: mask bits + half floats"""
        p = s.sim.phi.numpy(); q = np.minimum.reduce([p[a::2, b::2, c::2][:s.m[0], :s.m[1], :s.m[2]] for a in (0, 1) for b in (0, 1) for c in (0, 1)]); q2 = np.maximum.reduce([p[a::2, b::2, c::2][:s.m[0], :s.m[1], :s.m[2]] for a in (0, 1) for b in (0, 1) for c in (0, 1)]); m = (q < 4.5) & (q2 > -4.5); return dict(cm=np.packbits(m.ravel()), cu=s.f[0].numpy()[m].astype(np.float32), cv=s.f[1].numpy()[m].astype(np.float32), ca=s.f[2].numpy()[m].astype(np.float16))
def unpack(z, n):
    m = tuple(q//2 for q in n); b = np.unpackbits(z["cm"])[:int(np.prod(m))].astype(bool).reshape(m); r = []
    for k, d in (("cu", 0), ("cv", 0), ("ca", 0)): a = np.full(m, d, np.float32); a[b] = z[k].astype(np.float32); r.append(a)
    return r, b
