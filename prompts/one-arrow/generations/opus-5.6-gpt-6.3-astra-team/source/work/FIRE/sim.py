"""GPU flame simulation (warp). Mixture fraction Z on a MAC grid, MacCormack advection, multigrid pressure; the flame is the thin sheet Z = Zst,
rendered as a surface of constant thickness with analytic integration = thin glassy folded sheets, like in slow-motion film."""
import warp as wp, numpy as np, math, time
wp.config.quiet = True; wp.init()
F = wp.float32; A3 = wp.array3d(dtype=wp.float32); T4 = wp.Texture3D
@wp.func
def tri(a: wp.array3d(dtype=wp.float32), x: F, y: F, z: F):
    nx = a.shape[0]; ny = a.shape[1]; nz = a.shape[2]
    x = wp.clamp(x, 0., float(nx) - 1.001); y = wp.clamp(y, 0., float(ny) - 1.001); z = wp.clamp(z, 0., float(nz) - 1.001)
    i = int(x); j = int(y); k = int(z); u = x - float(i); v = y - float(j); w = z - float(k)
    c0 = wp.lerp(wp.lerp(a[i, j, k], a[i, j, k + 1], w), wp.lerp(a[i, j + 1, k], a[i, j + 1, k + 1], w), v)
    c1 = wp.lerp(wp.lerp(a[i + 1, j, k], a[i + 1, j, k + 1], w), wp.lerp(a[i + 1, j + 1, k], a[i + 1, j + 1, k + 1], w), v)
    return wp.lerp(c0, c1, u)
@wp.func
def mm(a: wp.array3d(dtype=wp.float32), x: F, y: F, z: F):
    nx = a.shape[0]; ny = a.shape[1]; nz = a.shape[2]
    i = int(wp.clamp(x, 0., float(nx) - 1.001)); j = int(wp.clamp(y, 0., float(ny) - 1.001)); k = int(wp.clamp(z, 0., float(nz) - 1.001))
    a0 = a[i, j, k]; a1 = a[i + 1, j, k]; a2 = a[i, j + 1, k]; a3 = a[i, j, k + 1]; a4 = a[i + 1, j + 1, k]; a5 = a[i + 1, j, k + 1]; a6 = a[i, j + 1, k + 1]; a7 = a[i + 1, j + 1, k + 1]
    return wp.vec2(wp.min(wp.min(wp.min(a0, a1), wp.min(a2, a3)), wp.min(wp.min(a4, a5), wp.min(a6, a7))), wp.max(wp.max(wp.max(a0, a1), wp.max(a2, a3)), wp.max(wp.max(a4, a5), wp.max(a6, a7))))
@wp.func
def vel(u: wp.array3d(dtype=wp.float32), v: wp.array3d(dtype=wp.float32), w: wp.array3d(dtype=wp.float32), p: wp.vec3):
    return wp.vec3(tri(u, p[0], p[1] - .5, p[2] - .5), tri(v, p[0] - .5, p[1], p[2] - .5), tri(w, p[0] - .5, p[1] - .5, p[2]))
@wp.kernel
def adv(a: wp.array3d(dtype=wp.float32), u: wp.array3d(dtype=wp.float32), v: wp.array3d(dtype=wp.float32), w: wp.array3d(dtype=wp.float32), o: wp.vec3, dt: F, out: wp.array3d(dtype=wp.float32)):
    i, j, k = wp.tid(); p = wp.vec3(float(i), float(j), float(k)) + o
    q = p - vel(u, v, w, p) * (.5 * dt); b = p - vel(u, v, w, q) * dt - o
    out[i, j, k] = tri(a, b[0], b[1], b[2])
@wp.kernel
def corr(a: wp.array3d(dtype=wp.float32), a1: wp.array3d(dtype=wp.float32), a2: wp.array3d(dtype=wp.float32), u: wp.array3d(dtype=wp.float32), v: wp.array3d(dtype=wp.float32), w: wp.array3d(dtype=wp.float32), o: wp.vec3, dt: F, out: wp.array3d(dtype=wp.float32)):
    i, j, k = wp.tid(); p = wp.vec3(float(i), float(j), float(k)) + o
    q = p - vel(u, v, w, p) * (.5 * dt); b = p - vel(u, v, w, q) * dt - o; m = mm(a, b[0], b[1], b[2]); r = a1[i, j, k] + .5 * (a[i, j, k] - a2[i, j, k])
    out[i, j, k] = wp.clamp(r, m[0], m[1])
@wp.func
def theta(Z: F, age: F, zst: F, cool: F): return wp.min(Z / zst, (1. - Z) / (1. - zst)) * wp.exp(-age * cool)
@wp.kernel
def forces(w: wp.array3d(dtype=wp.float32), Z: wp.array3d(dtype=wp.float32), Q: wp.array3d(dtype=wp.float32), dt: F, g: F, zst: F, cool: F):
    i, j, k = wp.tid()
    if k == 0 or k >= Z.shape[2]: return
    z = .5 * (Z[i, j, k] + Z[i, j, k - 1]); q = .5 * (Q[i, j, k] + Q[i, j, k - 1]); w[i, j, k] = w[i, j, k] + dt * g * theta(z, q / wp.max(z, 1e-4), zst, cool)
@wp.kernel
def confine1(u: wp.array3d(dtype=wp.float32), v: wp.array3d(dtype=wp.float32), w: wp.array3d(dtype=wp.float32), om: wp.array3d(dtype=wp.vec3)):
    i, j, k = wp.tid(); p = wp.vec3(float(i) + .5, float(j) + .5, float(k) + .5)
    a = vel(u, v, w, p + wp.vec3(1., 0., 0.)) - vel(u, v, w, p - wp.vec3(1., 0., 0.)); b = vel(u, v, w, p + wp.vec3(0., 1., 0.)) - vel(u, v, w, p - wp.vec3(0., 1., 0.)); c = vel(u, v, w, p + wp.vec3(0., 0., 1.)) - vel(u, v, w, p - wp.vec3(0., 0., 1.))
    om[i, j, k] = .5 * wp.vec3(b[2] - c[1], c[0] - a[2], a[1] - b[0])
@wp.kernel
def confine2(om: wp.array3d(dtype=wp.vec3), u: wp.array3d(dtype=wp.float32), v: wp.array3d(dtype=wp.float32), w: wp.array3d(dtype=wp.float32), e: F):
    i, j, k = wp.tid(); nx = om.shape[0]; ny = om.shape[1]; nz = om.shape[2]
    if i < 2 or j < 2 or k < 2 or i > nx - 3 or j > ny - 3 or k > nz - 3: return
    g = wp.vec3(wp.length(om[i + 1, j, k]) - wp.length(om[i - 1, j, k]), wp.length(om[i, j + 1, k]) - wp.length(om[i, j - 1, k]), wp.length(om[i, j, k + 1]) - wp.length(om[i, j, k - 1]))
    f = wp.cross(g / (wp.length(g) + 1e-3), om[i, j, k]) * e; u[i, j, k] = u[i, j, k] + f[0]; v[i, j, k] = v[i, j, k] + f[1]; w[i, j, k] = w[i, j, k] + f[2]
@wp.kernel
def sponge(u: wp.array3d(dtype=wp.float32), v: wp.array3d(dtype=wp.float32), w: wp.array3d(dtype=wp.float32), Z: wp.array3d(dtype=wp.float32), Q: wp.array3d(dtype=wp.float32), wind: wp.vec3, dt: F, dx: F):
    i, j, k = wp.tid(); nx = Z.shape[0]; ny = Z.shape[1]; nz = Z.shape[2]
    d = float(wp.min(wp.min(i, nx - 1 - i), wp.min(wp.min(j, ny - 1 - j), nz - 1 - k))); s = wp.clamp(1. - d / 14., 0., 1.); s = s * s * wp.min(1., dt * 40.); h = (float(k) + .5) * dx; pr = wp.min(1., .45 + .55 * wp.sqrt(h / (dx * float(nz))) * 1.3)
    if s > 0.:
        u[i, j, k] = wp.lerp(u[i, j, k], wind[0] * pr, s); v[i, j, k] = wp.lerp(v[i, j, k], wind[1] * pr, s); w[i, j, k] = wp.lerp(w[i, j, k], wp.max(w[i, j, k], 0.) * .98, s)
        sz = wp.clamp(1. - d / 5., 0., 1.)
        if k < nz - 8: Z[i, j, k] = Z[i, j, k] * (1. - sz * .3); Q[i, j, k] = Q[i, j, k] * (1. - sz * .3)
@wp.kernel
def source(Z: wp.array3d(dtype=wp.float32), Q: wp.array3d(dtype=wp.float32), u: wp.array3d(dtype=wp.float32), v: wp.array3d(dtype=wp.float32), w: wp.array3d(dtype=wp.float32), cap: wp.array(dtype=wp.vec4), cap2: wp.array(dtype=wp.vec4), org: wp.vec3, dx: F, t: F, dt: F, jet: F, ns: F, cover: F, seed: wp.uint32):
    """cap = (ax, ay, az, radius), cap2 = (bx, by, bz, strength) in metres"""
    i, j, k = wp.tid(); p = org + wp.vec3(float(i) + .5, float(j) + .5, float(k) + .5) * dx; m = float(0.); st = float(0.)
    for n in range(cap.shape[0]):
        a = wp.vec3(cap[n][0], cap[n][1], cap[n][2]); b = wp.vec3(cap2[n][0], cap2[n][1], cap2[n][2]); ab = b - a; h = wp.clamp(wp.dot(p - a, ab) / (wp.dot(ab, ab) + 1e-9), 0., 1.); d = wp.length(p - a - ab * h)
        if d < cap[n][3] and cap2[n][3] > st: m = 1.; st = cap2[n][3]
    if m > 0.:
        r = wp.rand_init(int(seed)); q = p / ns; nn = wp.noise(r, wp.vec4(q[0], q[1], q[2] - t * 1.5, t * 2.5)) * .7 + wp.noise(r, wp.vec4(q[0] * 2.3 + 7., q[1] * 2.3, q[2] * 2.3, t * 5.)) * .5
        g = wp.smoothstep(-.12, .12, nn + cover) * st
        if g > 0.:
            z0 = Z[i, j, k]; Z[i, j, k] = wp.max(z0, g); Q[i, j, k] = Q[i, j, k] * wp.clamp(1. - g * .5, 0., 1.)
            n2 = wp.noise(r, wp.vec4(q[0] * 1.7 + 3., q[1] * 1.7, q[2] * 1.7, t * 6.)); n3 = wp.noise(r, wp.vec4(q[0] * 1.7 + 13., q[1] * 1.7, q[2] * 1.7, t * 6.))
            w[i, j, k + 1] = wp.lerp(w[i, j, k + 1], jet * (1. + nn), .3 * g); u[i, j, k] = u[i, j, k] + n2 * jet * .35 * g; v[i, j, k] = v[i, j, k] + n3 * jet * .35 * g
@wp.kernel
def ageing(Z: wp.array3d(dtype=wp.float32), Q: wp.array3d(dtype=wp.float32), dt: F, mix: F, Zo: wp.array3d(dtype=wp.float32), Qo: wp.array3d(dtype=wp.float32)):
    i, j, k = wp.tid(); nx = Z.shape[0]; ny = Z.shape[1]; nz = Z.shape[2]; z = Z[i, j, k]; q = Q[i, j, k]
    if i > 0 and j > 0 and k > 0 and i < nx - 1 and j < ny - 1 and k < nz - 1:
        z = z + mix * (Z[i + 1, j, k] + Z[i - 1, j, k] + Z[i, j + 1, k] + Z[i, j - 1, k] + Z[i, j, k + 1] + Z[i, j, k - 1] - 6. * z); q = q + mix * (Q[i + 1, j, k] + Q[i - 1, j, k] + Q[i, j + 1, k] + Q[i, j - 1, k] + Q[i, j, k + 1] + Q[i, j, k - 1] - 6. * q)
    Zo[i, j, k] = z; Qo[i, j, k] = q + dt * z
@wp.kernel
def divergence(u: wp.array3d(dtype=wp.float32), v: wp.array3d(dtype=wp.float32), w: wp.array3d(dtype=wp.float32), Z: wp.array3d(dtype=wp.float32), zst: F, ex: F, d: wp.array3d(dtype=wp.float32)):
    i, j, k = wp.tid(); s = wp.exp(-wp.pow((Z[i, j, k] - zst) / (.4 * zst), 2.)) * ex
    d[i, j, k] = u[i + 1, j, k] - u[i, j, k] + v[i, j + 1, k] - v[i, j, k] + w[i, j, k + 1] - w[i, j, k] - s
@wp.func
def nb(p: wp.array3d(dtype=wp.float32), i: int, j: int, k: int):
    s = float(0.); nx = p.shape[0]; ny = p.shape[1]; nz = p.shape[2]
    if i > 0: s += p[i - 1, j, k]
    if i < nx - 1: s += p[i + 1, j, k]
    if j > 0: s += p[i, j - 1, k]
    if j < ny - 1: s += p[i, j + 1, k]
    if k > 0: s += p[i, j, k - 1]
    if k < nz - 1: s += p[i, j, k + 1]
    return s
@wp.func
def diag(p: wp.array3d(dtype=wp.float32), i: int, j: int, k: int):
    """closed ground, open sides and top with p = 0 exactly on the outer face: the same boundary on every multigrid level"""
    d = float(6.)
    if k == 0: d -= 1.
    if k == p.shape[2] - 1: d += 1.
    if i == 0 or i == p.shape[0] - 1: d += 1.
    if j == 0 or j == p.shape[1] - 1: d += 1.
    return d
@wp.kernel
def rb(p: wp.array3d(dtype=wp.float32), b: wp.array3d(dtype=wp.float32), col: int):
    i, j, k2 = wp.tid(); k = k2 * 2 + ((i + j + col) & 1)
    if k >= p.shape[2]: return
    dg = diag(p, i, j, k)
    p[i, j, k] = p[i, j, k] + 1.12 * ((nb(p, i, j, k) - b[i, j, k]) / dg - p[i, j, k])
@wp.kernel
def restrict(p: wp.array3d(dtype=wp.float32), b: wp.array3d(dtype=wp.float32), out: wp.array3d(dtype=wp.float32)):
    i, j, k = wp.tid(); s = float(0.)
    for a in range(2):
        for c in range(2):
            for e in range(2):
                x = 2 * i + a; y = 2 * j + c; z = 2 * k + e; dg = diag(p, x, y, z)
                s += b[x, y, z] - (nb(p, x, y, z) - dg * p[x, y, z])
    out[i, j, k] = s * .5
@wp.kernel
def prolong(c: wp.array3d(dtype=wp.float32), p: wp.array3d(dtype=wp.float32)):
    i, j, k = wp.tid(); p[i, j, k] = p[i, j, k] + tri(c, float(i) * .5 - .25, float(j) * .5 - .25, float(k) * .5 - .25)
@wp.kernel
def grad(p: wp.array3d(dtype=wp.float32), u: wp.array3d(dtype=wp.float32), v: wp.array3d(dtype=wp.float32), w: wp.array3d(dtype=wp.float32)):
    i, j, k = wp.tid(); nx = p.shape[0]; ny = p.shape[1]; nz = p.shape[2]; c = p[i, j, k]; a = float(-c); b = float(-c); d = float(c)
    if i > 0: a = p[i - 1, j, k]
    if j > 0: b = p[i, j - 1, k]
    if k > 0: d = p[i, j, k - 1]
    u[i, j, k] = u[i, j, k] - (c - a); v[i, j, k] = v[i, j, k] - (c - b); w[i, j, k] = w[i, j, k] - (c - d)
    if i == nx - 1: u[nx, j, k] = u[nx, j, k] + 2. * c
    if j == ny - 1: v[i, ny, k] = v[i, ny, k] + 2. * c
    if k == nz - 1: w[i, j, nz] = w[i, j, nz] + 2. * c
    if k == 0: w[i, j, 0] = 0.

class Sim:
    """c: n=(nx,ny,nz), dx, org=(x,y,z) of the grid corner, wind m/s, caps=[(a,b,r,strength)], jet, g (m/s2 of a flame parcel), zst, cool (1/s), hz, noise (patch size m), cover, conf"""
    def __init__(s, **c):
        s.__dict__.update(dict(hz=180., zst=.12, cool=.9, g=14., jet=.6, noise=.18, cover=.1, conf=.12, mix=.02, ex=.0, wind=(0, .8, 0), seed=1, cycles=2)); s.__dict__.update(c)
        n = s.n; z = lambda *d: wp.zeros(d, dtype=wp.float32); nx, ny, nz = n; s.dt = 1 / s.hz; s.t = 0.
        s.u, s.v, s.w = z(nx + 1, ny, nz), z(nx, ny + 1, nz), z(nx, ny, nz + 1); s.Z, s.Q = z(*n), z(*n); s.t1, s.t2, s.t3 = z(nx + 1, ny + 1, nz + 1), z(nx + 1, ny + 1, nz + 1), None
        s.nu, s.nv, s.nw = z(nx + 1, ny, nz), z(nx, ny + 1, nz), z(nx, ny, nz + 1); s.nZ, s.nQ = z(*n), z(*n)
        s.lv = []; m = n
        while True:
            s.lv.append((z(*m), z(*m)))
            if min(m) <= 8 or len(s.lv) >= 6 or any(q % 2 for q in m): break
            m = tuple(q // 2 for q in m)
        s.om = wp.zeros(n, dtype=wp.vec3) if s.conf else None
        s.u.fill_(s.wind[0] * .7); s.v.fill_(s.wind[1] * .7)
        s.c1 = wp.array([(*a, r) for a, b, r, st in s.caps], dtype=wp.vec4); s.c2 = wp.array([(*b, st) for a, b, r, st in s.caps], dtype=wp.vec4)
        s.O = dict(u=wp.vec3(0., .5, .5), v=wp.vec3(.5, 0., .5), w=wp.vec3(.5, .5, 0.), c=wp.vec3(.5, .5, .5))
    def _adv(s, a, out, o, dt):
        sh = a.shape; t1 = s.t1[:sh[0], :sh[1], :sh[2]]; t2 = s.t2[:sh[0], :sh[1], :sh[2]]; V = [s.u, s.v, s.w]
        wp.launch(adv, sh, [a, *V, o, dt], [t1]); wp.launch(adv, sh, [t1, *V, o, -dt], [t2]); wp.launch(corr, sh, [a, t1, t2, *V, o, dt], [out])
    def mg(s, l):
        p, b = s.lv[l]; d = (p.shape[0], p.shape[1], (p.shape[2] + 1) // 2); last = l == len(s.lv) - 1
        for _ in range(24 if last else 2):
            for c in (0, 1): wp.launch(rb, d, [p, b, c])
        if last: return
        P, B = s.lv[l + 1]; P.zero_(); wp.launch(restrict, B.shape, [p, b], [B]); s.mg(l + 1); wp.launch(prolong, p.shape, [P, p])
        for _ in range(2):
            for c in (1, 0): wp.launch(rb, d, [p, b, c])
    def step(s, dt=None):
        dt = dt or s.dt; h = dt / s.dx; V = [s.u, s.v, s.w]; k = 1.
        # velocities are stored in m/s; advection works in cells
        for a, o, q in ((s.u, s.nu, "u"), (s.v, s.nv, "v"), (s.w, s.nw, "w"), (s.Z, s.nZ, "c"), (s.Q, s.nQ, "c")): s._adv(a, o, s.O[q], h)
        s.u, s.nu, s.v, s.nv, s.w, s.nw = s.nu, s.u, s.nv, s.v, s.nw, s.w
        wp.launch(ageing, s.n, [s.nZ, s.nQ, dt, s.mix], [s.Z, s.Q])
        V = [s.u, s.v, s.w]; wp.launch(forces, s.n, [s.w, s.Z, s.Q, dt, s.g, s.zst, s.cool])
        if s.conf: wp.launch(confine1, s.n, V, [s.om]); wp.launch(confine2, s.n, [s.om, *V, s.conf * dt / s.dx * .1])
        wp.launch(source, (s.n[0], s.n[1], s.kmax()), [s.Z, s.Q, *V, s.c1, s.c2, wp.vec3(*s.org), s.dx, s.t, dt, s.jet, s.noise, s.cover, s.seed]); wp.launch(sponge, s.n, [*V, s.Z, s.Q, wp.vec3(*s.wind), dt, s.dx])
        p, b = s.lv[0]; wp.launch(divergence, s.n, [*V, s.Z, s.zst, s.ex * dt], [b]); [s.mg(0) for _ in range(s.cycles)]; wp.launch(grad, s.n, [p, *V]); s.t += dt
    def kmax(s): return min(s.n[2] - 1, int((max(max(a[2], b[2]) + r for a, b, r, st in s.caps) - s.org[2]) / s.dx) + 2)
