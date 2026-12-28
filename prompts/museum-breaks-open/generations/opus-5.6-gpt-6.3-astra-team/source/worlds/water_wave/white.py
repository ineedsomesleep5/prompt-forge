"""white water: spray and mist torn off by the simulation. Every particle is a small cloud of drops (drawn as many drops by splat.py). Places in cells, speeds in m/s."""
import numpy as np, warp as wp
from flip import samp, vel, A3, DEV
from skin import grd
V3 = wp.array(dtype=wp.vec3); F1 = wp.array(dtype=float); I1 = wp.array(dtype=int)
@wp.func
def curl(p: wp.vec3, s: wp.uint32):
    """eddies of the air, three sizes"""
    a = wp.curlnoise(s, p*0.055); b = wp.curlnoise(s, p*0.17+wp.vec3(7.1, 3.3, 1.7)); c = wp.curlnoise(s, p*0.52+wp.vec3(1.1, 9.3, 5.7)); return a*1.0+b*0.7+c*0.45
@wp.kernel
def w_emit(x: V3, pv: V3, phi: A3, u: A3, v: A3, w: A3, n_out: I1, base: int, cap: int, X: V3, V: V3, S: V3, Q: wp.array(dtype=wp.uint32), rate: float, dt: float, h: float, z0: float, z1: float, seed: int, prime: float, wind: wp.vec3, oz: float, g: float, kw: wp.vec3, A: A3, CU: A3, CV: A3):
    """S = (age s, size class 0 mist .. 1 big drops, mass)"""
    t = wp.tid(); p = x[t]; f = samp(phi, p[0]-0.5, p[1]-0.5, p[2]-0.5)
    if f < -1.3: return
    z = oz+p[2]*h; hz = wp.smoothstep(z0, z1, z)
    if hz <= 0.0: return
    c = p-wp.vec3(0.5, 0.5, 0.5); G = grd(phi, c, 1.5); N = wp.normalize(G+wp.vec3(0.0, 0.0, 1.0e-6)); a0 = samp(phi, c[0], c[1], c[2]); e = 2.0
    kap = samp(phi, c[0]+e, c[1], c[2])+samp(phi, c[0]-e, c[1], c[2])+samp(phi, c[0], c[1]+e, c[2])+samp(phi, c[0], c[1]-e, c[2])+samp(phi, c[0], c[1], c[2]+e)+samp(phi, c[0], c[1], c[2]-e)-6.0*a0
    b = c-N*4.5; thin = wp.smoothstep(-2.2, 0.6, samp(phi, b[0], b[1], b[2])); q = 1.0
    dx = vel(u, v, w, p+wp.vec3(q, 0.0, 0.0))-vel(u, v, w, p-wp.vec3(q, 0.0, 0.0)); dy = vel(u, v, w, p+wp.vec3(0.0, q, 0.0))-vel(u, v, w, p-wp.vec3(0.0, q, 0.0)); dz = vel(u, v, w, p+wp.vec3(0.0, 0.0, q))-vel(u, v, w, p-wp.vec3(0.0, 0.0, q)); sh = wp.sqrt(wp.dot(dx, dx)+wp.dot(dy, dy)+wp.dot(dz, dz))/(2.0*q*h)
    out = wp.max(wp.dot(pv[t], N), 0.0); k = 1.3*kw[0]*wp.smoothstep(1.2, 4.5, kap)+2.1*kw[1]*thin+0.55*kw[2]*wp.smoothstep(6.5, 16.0, sh)
    k = k+0.045*kw[0]*wp.smoothstep(0.80, 1.10, samp(A, p[0]*0.5-0.5, p[1]*0.5-0.5, p[2]*0.5-0.5))         # water full of air sheds spray
    if f > 0.9: k = 1.2
    hx = p[0]*0.5-0.5; hy = p[1]*0.5-0.5; hq = p[2]*0.5-0.5; uv = wp.vec3(samp(CU, hx, hy, hq), samp(CV, hx, hy, hq)*1.6, 0.7)      # it comes off in clumps that travel with the water, not evenly
    cl = wp.noise(wp.uint32(41), uv*0.085)+0.75*wp.noise(wp.uint32(42), uv*0.23)+0.5*wp.noise(wp.uint32(43), uv*0.62); cl = wp.smoothstep(-0.02, 0.42, cl); cl = 0.05+2.6*cl*cl
    k = k*hz*cl*(0.35+wp.min(out*0.08, 0.9)); r = wp.rand_init(seed, t)
    m = rate*k*dt
    if prime > 0.0: m = rate*k*prime
    cnt = int(m)
    if wp.randf(r) < m-float(cnt): cnt = cnt+1
    for j in range(wp.min(cnt, 12)):
        i = wp.atomic_add(n_out, 0, 1)+base
        if i >= cap: return
        s = wp.pow(wp.randf(r), 1.7); d = wp.vec3(wp.randn(r), wp.randn(r), wp.randn(r)); tj = (wp.randf(r)-0.5)*dt; vv = pv[t]+N*(0.4+1.8*wp.randf(r)*wp.randf(r))+curl(p*h*2.2, wp.uint32(6))*2.6+d*(0.5+1.0*(1.0-s)); P = p+(pv[t]*tj)/h+d*0.45+N*0.5; age = 0.0
        if prime > 0.0:                               # a plume that is already there at the start
            age = wp.randf(r)*prime; dr = 0.25+2.6*(1.0-s)*(1.0-s); e1 = (1.0-wp.exp(-dr*age))/dr; rel = pv[t]*0.25; P = P+(rel*e1+(wind+curl(p*h, wp.uint32(5))*4.0-pv[t]*0.75)*(age-e1)+wp.vec3(0.0, 0.0, 0.5*g*age*age*s))/h; vv = pv[t]*wp.exp(-dr*age)+(wind+curl(P*h, wp.uint32(5))*4.0)*(1.0-wp.exp(-dr*age))
        X[i] = P; V[i] = vv; S[i] = wp.vec3(age, s, 0.6+0.8*wp.randf(r)); Q[i] = wp.randu(r)
@wp.kernel
def w_move(X: V3, V: V3, S: V3, phi: A3, u: A3, v: A3, w: A3, A: A3, dt: float, h: float, g: float, wind: wp.vec3, time: float, keep: I1, life: float, nn: wp.vec3):
    t = wp.tid(); p = X[t]; s = S[t]; q = V[t]; f = samp(phi, p[0]-0.5, p[1]-0.5, p[2]-0.5); sc = s[1]
    air = wind+curl(p*h+wp.vec3(-6.0*time, 0.0, 1.0*time), wp.uint32(5))*(3.0+3.0*wp.min(s[0], 1.5)); m = 1.0-sc
    if f < 1.5:                                        # close to the water the air moves with it
        air = air*0.35+vel(u, v, w, p)*0.65
    dr = 0.22+2.6*m*m; e = wp.exp(-dr*dt); q = air+(q-air)*e; q = q+wp.vec3(0.0, 0.0, g*dt*(0.12+0.88*sc)); p = p+q*(dt/h); k = 1
    if f < -0.6:
        i = int(p[0]*0.5); j = int(p[1]*0.5); l = int(p[2]*0.5); k = 0
        if i >= 0 and j >= 0 and l >= 0 and i < A.shape[0] and j < A.shape[1] and l < A.shape[2]:
            if A[i, j, l] < 1.1: wp.atomic_add(A, i, j, l, 0.05*s[2])
    if s[0] > life*(0.5+0.8*m) or p[0] < 0.0 or p[1] < 0.0 or p[2] < 0.0 or p[0] > nn[0] or p[1] > nn[1] or p[2] > nn[2]*1.6: k = 0
    X[t] = p; V[t] = q; S[t] = wp.vec3(s[0]+dt, s[1], s[2]); keep[t] = k
@wp.kernel
def w_pack(X: V3, V: V3, S: V3, Q: wp.array(dtype=wp.uint32), keep: I1, off: I1, X2: V3, V2: V3, S2: V3, Q2: wp.array(dtype=wp.uint32)):
    t = wp.tid()
    if keep[t] > 0: i = off[t]; X2[i] = X[t]; V2[i] = V[t]; S2[i] = S[t]; Q2[i] = Q[t]
@wp.func
def order(p: wp.vec3, x0: float, x1: float):
    """when a place of the wave is torn to drops: 0 first .. 1 last; the tip of the lip goes first, in ragged pieces"""
    n = 0.5+0.55*(wp.noise(wp.uint32(31), p*0.045)+0.55*wp.noise(wp.uint32(32), p*0.13)+0.3*wp.noise(wp.uint32(33), p*0.36)); d = wp.clamp((p[0]-x0)/(x1-x0), 0.0, 1.0); return 0.5*n+0.5*(1.0-d)
@wp.kernel
def w_burst(phi: A3, u: A3, v: A3, w: A3, n_out: I1, base: int, cap: int, X: V3, V: V3, S: V3, Q: wp.array(dtype=wp.uint32), a: float, seed: int, h: float, o: wp.vec3, per: float, x0: float, x1: float, floor: float):
    i, j, k = wp.tid(); c = wp.vec3(float(i)+0.5, float(j)+0.5, float(k)+0.5); p = o+c*h
    if phi[i, j, k] > 0.5 or p[2] < floor: return
    if order(p, x0, x1) > a: return
    phi[i, j, k] = 3.0; r = wp.rand_init(seed, i*phi.shape[1]*phi.shape[2]+j*phi.shape[2]+k); m = int(per+wp.randf(r)); q = vel(u, v, w, c)
    for e in range(m):
        t = wp.atomic_add(n_out, 0, 1)+base
        if t >= cap: return
        X[t] = c+wp.vec3(wp.randf(r)-0.5, wp.randf(r)-0.5, wp.randf(r)-0.5); V[t] = q+wp.vec3(wp.randn(r), wp.randn(r), wp.randn(r))*4.0; S[t] = wp.vec3(0.05, wp.pow(wp.randf(r), 1.4), 0.8+0.8*wp.randf(r)); Q[t] = wp.randu(r)
@wp.kernel
def w_kill(x: V3, a: float, h: float, o: wp.vec3, x0: float, x1: float, floor: float, top: float):
    t = wp.tid(); p = o+x[t]*h
    if p[2] > floor and order(p, x0, x1) < a: x[t] = wp.vec3(x[t][0], x[t][1], top)
@wp.func
def strands(u: float, v: float):
    """a torn sheet: long strands along the flow with gaps between them, sizes from metres to a hand"""
    b = wp.noise(wp.uint32(54), wp.vec3(u*0.05, v*0.05, 1.0))*4.0
    return 0.62*wp.noise(wp.uint32(51), wp.vec3((u+b)*0.075, v*0.022, 0.3))+0.62*wp.noise(wp.uint32(52), wp.vec3((u+b)*0.24, v*0.045, 2.1))+0.60*wp.noise(wp.uint32(53), wp.vec3((u+b*0.6)*0.72, v*0.13, 4.7))
@wp.func
def torn(p: wp.vec3, u: float, v: float, cx: float, cz: float, R: float, lev: float, c: float):
    """how far a place lies beyond the end of the lip (> 0 = torn off)"""
    x = p[0]-cx; z = p[2]-cz; r = wp.sqrt(x*x+z*z)
    if r < 0.5*R or r > 3.6*R or p[2] < 14.0 or R < 8.0: return -1.0
    th = wp.atan2(x, z)
    if th < 0.3: return -1.0
    return (th-0.25-0.62*c)/1.3+0.95*strands(u, v)-lev
@wp.kernel
def w_shed(phi: A3, u: A3, v: A3, w: A3, CU: A3, CV: A3, n_out: I1, base: int, cap: int, X: V3, V: V3, S: V3, Q: wp.array(dtype=wp.uint32), seed: int, h: float, o: wp.vec3, per: float, cx: F1, cz: F1, R: F1, lev: float, cc: F1):
    i, j, k = wp.tid(); f = phi[i, j, k]
    if f > 0.9 or R[j] < 8.0: return
    c = wp.vec3(float(i)+0.5, float(j)+0.5, float(k)+0.5); p = o+c*h; a = float(i)*0.5-0.25; b = float(j)*0.5-0.25; d = float(k)*0.5-0.25
    if torn(p, samp(CU, a, b, d), samp(CV, a, b, d), cx[j], cz[j], R[j], lev, cc[j]) <= 0.0: return
    phi[i, j, k] = 3.0
    if f > 0.4: return
    r = wp.rand_init(seed, i*phi.shape[1]*phi.shape[2]+j*phi.shape[2]+k); U_ = samp(CU, a, b, d); V_ = samp(CV, a, b, d); g1 = wp.smoothstep(0.05, 0.40, wp.noise(wp.uint32(61), wp.vec3(U_*0.55, V_*0.10, 3.0)))*(0.35+1.3*wp.smoothstep(-0.1, 0.35, wp.noise(wp.uint32(62), wp.vec3(U_*0.11, V_*0.07, 8.0)))); m = int(per*4.5*g1+wp.randf(r)); q = vel(u, v, w, c)      # falls as strings with gaps
    for e in range(m):
        t = wp.atomic_add(n_out, 0, 1)+base
        if t >= cap: return
        s = wp.pow(wp.randf(r), 0.8); X[t] = c+wp.vec3(wp.randf(r)-0.5, wp.randf(r)-0.5, wp.randf(r)-0.5); V[t] = q+wp.vec3(wp.randn(r), wp.randn(r), wp.randn(r))*1.2+curl(p*1.4, wp.uint32(6))*2.0; S[t] = wp.vec3(0.03, s, 0.5+0.7*wp.randf(r)); Q[t] = wp.randu(r)
@wp.kernel
def w_shedk(x: V3, CU: A3, CV: A3, h: float, o: wp.vec3, cx: F1, cz: F1, R: F1, lev: float, cc: F1, top: float):
    t = wp.tid(); q = x[t]; p = o+q*h; j = wp.clamp(int(q[1]), 0, cx.shape[0]-1); a = q[0]*0.5-0.5; b = q[1]*0.5-0.5; d = q[2]*0.5-0.5
    if R[j] > 8.0:
        if torn(p, samp(CU, a, b, d), samp(CV, a, b, d), cx[j], cz[j], R[j], lev, cc[j]) > 0.0: x[t] = wp.vec3(q[0], q[1], top)
@wp.kernel
def w_trim(phi: A3, u: A3, v: A3, w: A3, p0: A3, tip: wp.array(dtype=wp.vec4), de: F1, n_out: I1, base: int, cap: int, X: V3, V: V3, S: V3, Q: wp.array(dtype=wp.uint32), seed: int, h: float, o: wp.vec3, per: float, time: float, quiet: int):
    """the water beyond the end of the lip (tip = place and direction of the end, per row) goes to strings and drops"""
    i, j, k = wp.tid(); f = phi[i, j, k]
    if f > 0.9: return
    c = wp.vec3(float(i)+0.5, float(j)+0.5, float(k)+0.5); p = o+c*h
    if beyond(p, tip[j], de[j], p0[i, j, k]*h, time) <= 0.0: return
    phi[i, j, k] = 3.0
    if f > 0.4 or quiet == 1: return
    r = wp.rand_init(seed, i*phi.shape[1]*phi.shape[2]+j*phi.shape[2]+k); g = wp.smoothstep(-0.15, 0.40, wp.noise(wp.uint32(63), wp.vec3(p[1]*0.35, time*0.5, 2.0))); m = int(per*(0.45+1.1*g)+wp.randf(r)); q = vel(u, v, w, c)
    for e in range(m):
        t = wp.atomic_add(n_out, 0, 1)+base
        if t >= cap: return
        s = wp.pow(wp.randf(r), 1.1); X[t] = c+wp.vec3(wp.randf(r)-0.5, wp.randf(r)-0.5, wp.randf(r)-0.5); V[t] = q+wp.vec3(wp.randn(r), wp.randn(r), wp.randn(r))*1.3+curl(p*1.4, wp.uint32(6))*1.6; S[t] = wp.vec3(0.03, s, 0.5+0.7*wp.randf(r)); Q[t] = wp.randu(r)
@wp.func
def ragged(y: float, time: float):
    s = wp.uint32(64); g = 0.8*wp.noise(s, wp.vec3(y*0.09, time*0.35, 1.0))+0.55*wp.noise(s, wp.vec3(y*0.24, time*0.6, 4.0)); return wp.max(1.0+0.55*g, 0.35)
@wp.func
def beyond(p: wp.vec3, tp: wp.vec4, d: float, away: float, time: float):
    if p[2] < 3.0 or away < 1.2 or d > 60.0: return -1.0
    a = p[0]-tp[0]; b = p[2]-tp[1]
    if a*tp[2]+b*tp[3] < 0.0: return -1.0
    s = wp.uint32(64); y = p[1]; return wp.sqrt(a*a+b*b)-d*ragged(y, time)
@wp.kernel
def w_trimk(x: V3, p0: A3, tip: wp.array(dtype=wp.vec4), de: F1, h: float, o: wp.vec3, top: float, time: float):
    t = wp.tid(); q = x[t]; p = o+q*h; j = wp.clamp(int(q[1]), 0, tip.shape[0]-1)
    if beyond(p, tip[j], de[j], samp(p0, q[0]-0.5, q[1]-0.5, q[2]-0.5)*h, time) > 0.0: x[t] = wp.vec3(q[0], q[1], top)
@wp.func
def mound(p: wp.vec3):
    """how far a place stands over the level the sea is cut to under the lip and in front of it"""
    x = p[0]
    if x < -9.0: return -1.0
    b = wp.where(x > 36.0, 0.4, wp.where(x > 14.0, 0.4+(36.0-x)*0.0364, 1.2+(14.0-x)*0.2))      # floor and foot of the barrel as they were meant
    l = b+0.7+0.9*wp.noise(wp.uint32(65), wp.vec3(x*0.06, p[1]*0.05, 1.0))+11.0*wp.smoothstep(-2.0, -9.0, x)
    if p[2] > wp.where(x < 12.0, 24.0, wp.where(x < 40.0, 10.5, 90.0)): return -1.0
    return p[2]-l
@wp.kernel
def w_level(phi: A3, h: float, o: wp.vec3):
    i, j, k = wp.tid(); m = mound(o+wp.vec3(float(i)+0.5, float(j)+0.5, float(k)+0.5)*h)
    if m > -2.0*h and phi[i, j, k] < m/h: phi[i, j, k] = wp.min(m/h, 3.0)
@wp.kernel
def w_levelk(x: V3, h: float, o: wp.vec3, top: float):
    t = wp.tid(); q = x[t]
    if mound(o+q*h) > 0.0: x[t] = wp.vec3(q[0], q[1], top)
@wp.func
def stillness(p: wp.vec3): return wp.smoothstep(5.0, 18.0, p[0])*(1.0-wp.smoothstep(9.0, 11.0, p[2]))
@wp.kernel
def w_calm(a: A3, c: int, U: float, h: float, o: wp.vec3):
    i, j, k = wp.tid(); d = wp.vec3(0.5, 0.5, 0.5); d[c] = 0.0; b = stillness(o+(wp.vec3(float(i), float(j), float(k))+d)*h); a[i, j, k] = a[i, j, k]*(1.0-b)+wp.where(c == 0, U, 0.0)*b
@wp.kernel
def w_calmk(x: V3, pv: V3, U: float, h: float, o: wp.vec3):
    t = wp.tid(); b = stillness(o+x[t]*h); pv[t] = pv[t]*(1.0-b)+wp.vec3(U, 0.0, 0.0)*b
class White:
    def __init__(s, sim, coat, cap=4_000_000, rate=6., z0=14., z1=40., wind=(-7., 1.5, 1.), life=3.2, oz=-20., kw=(1., 1., 1.)):
        s.sim, s.coat, s.cap = sim, coat, cap; v = lambda: wp.zeros(cap, dtype=wp.vec3, device=DEV); s.X, s.V, s.S, s.X2, s.V2, s.S2 = v(), v(), v(), v(), v(), v(); s.Q = wp.zeros(cap, dtype=wp.uint32, device=DEV); s.Q2 = wp.zeros(cap, dtype=wp.uint32, device=DEV); s.n = 0; s.k = dict(rate=rate, z0=z0, z1=z1, wind=wp.vec3(*wind), life=life, kw=wp.vec3(*kw)); s.oz = oz; s.i = 0; s.time = 0.
    def emit(s, dt, prime=0.):
        S = s.sim; c = wp.zeros(1, dtype=int, device=DEV); k = s.k; s.i += 1; wp.launch(w_emit, S.np, [S.x, S.pv, S.phi, *S.vel, c, s.n, s.cap, s.X, s.V, s.S, s.Q, k["rate"], dt, S.h, k["z0"], k["z1"], 9000+s.i, prime, k["wind"], s.oz, S.g, k["kw"], s.coat.f[2], s.coat.f[0], s.coat.f[1]], device=DEV); s.n = min(s.n+int(c.numpy()[0]), s.cap)
    def step(s, dt):
        S = s.sim; n = s.n; k = s.k; s.time += dt
        if n:
            keep = wp.zeros(n, dtype=int, device=DEV); off = wp.zeros(n, dtype=int, device=DEV); wp.launch(w_move, n, [s.X, s.V, s.S, S.phi, *S.vel, s.coat.f[2], dt, S.h, S.g, k["wind"], s.time, keep, k["life"], S.nv], device=DEV); wp.utils.array_scan(keep, off, inclusive=False); m = int(off[n-1:n].numpy()[0])+int(keep[n-1:n].numpy()[0]); wp.launch(w_pack, n, [s.X, s.V, s.S, s.Q, keep, off, s.X2, s.V2, s.S2, s.Q2], device=DEV); s.X, s.X2, s.V, s.V2, s.S, s.S2, s.Q, s.Q2 = s.X2, s.X, s.V2, s.V, s.S2, s.S, s.Q2, s.Q; s.n = m
        s.emit(dt)
    def burst(s, a, o, per=.14, x0=-75., x1=40., floor=2.5):
        """tears the wave to drops up to the stage a (0..1)"""
        S = s.sim; c = wp.zeros(1, dtype=int, device=DEV); s.i += 1; O = wp.vec3(*[float(q) for q in o]); wp.launch(w_burst, S.n, [S.phi, *S.vel, c, s.n, s.cap, s.X, s.V, s.S, s.Q, a, 7000+s.i, S.h, O, per, x0, x1, floor], device=DEV); s.n = min(s.n+int(c.numpy()[0]), s.cap); wp.launch(w_kill, S.np, [S.x, a, S.h, O, x0, x1, floor, float(S.n[2])], device=DEV); S.redist(); S.reseed()
    def shed(s, lev, o, gd, per=2.):
        """the end of the lip tears off along the strands"""
        S = s.sim; c = wp.zeros(1, dtype=int, device=DEV); s.i += 1; O = wp.vec3(*[float(q) for q in o]); G = (gd.cx, gd.cz, gd.R, lev, gd.w); C = s.coat.f; wp.launch(w_shed, S.n, [S.phi, *S.vel, C[0], C[1], c, s.n, s.cap, s.X, s.V, s.S, s.Q, 17000+s.i, S.h, O, per, *G], device=DEV); s.n = min(s.n+int(c.numpy()[0]), s.cap); wp.launch(w_shedk, S.np, [S.x, C[0], C[1], S.h, O, *G, float(S.n[2])], device=DEV); S.redist(); S.reseed()
    def level(s, o):
        S = s.sim; O = wp.vec3(*[float(q) for q in o]); wp.launch(w_level, S.n, [S.phi, S.h, O], device=DEV); wp.launch(w_levelk, S.np, [S.x, S.h, O, float(S.n[2])], device=DEV); [wp.launch(w_calm, S.fs[c], [S.vel[c], c, S.U0, S.h, O], device=DEV) for c in range(3)]; wp.launch(w_calmk, S.np, [S.x, S.pv, S.U0, S.h, O], device=DEV); S.redist(); S.reseed()      # and the splash loses its way up
    def trim(s, o, tip, de, p0, per, quiet=0):
        S = s.sim; c = wp.zeros(1, dtype=int, device=DEV); s.i += 1; O = wp.vec3(*[float(q) for q in o]); wp.launch(w_trim, S.n, [S.phi, *S.vel, p0, tip, de, c, s.n, s.cap, s.X, s.V, s.S, s.Q, 27000+s.i, S.h, O, per, s.time, quiet], device=DEV); s.n = min(s.n+int(c.numpy()[0]), s.cap); wp.launch(w_trimk, S.np, [S.x, p0, tip, de, S.h, O, float(S.n[2]), s.time], device=DEV); S.redist(); S.reseed()
    def pack(s):
        n = s.n; N = np.array(s.sim.n)*np.array([1, 1, 1.6]); S = s.S[:n].numpy(); return dict(wx=np.clip(s.X[:n].numpy()/N*65535, 0, 65535).astype(np.uint16), wv=s.V[:n].numpy().astype(np.float16), wa=np.clip(S[:, 0]*50, 0, 255).astype(np.uint8), ws=(S[:, 1]*255).astype(np.uint8), wm=np.clip(S[:, 2]*100, 0, 255).astype(np.uint8), wq=s.Q[:n].numpy())
def load(z, n, h, o):
    """metres, m/s, s"""
    N = np.array(n)*np.array([1, 1, 1.6]); return dict(X=(z["wx"]/65535.*N*h+o).astype(np.float32), V=z["wv"].astype(np.float32), age=z["wa"]/50., s=z["ws"]/255., m=z["wm"]/100., q=z["wq"])
