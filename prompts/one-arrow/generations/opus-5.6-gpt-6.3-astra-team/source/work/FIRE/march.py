"""Ray marcher for sim.py: renders the flame volume from the film camera on a card. Channels: R flame, G smoke lit by the fire, B smoke lit by the sky, A opacity."""
import warp as wp, numpy as np, math
F = wp.float32
@wp.kernel
def pack(Z: wp.array3d(dtype=wp.float32), Q: wp.array3d(dtype=wp.float32), zst: F, life: F, smk0: F, smk1: F, org: wp.vec3, dx: F, top: F, seed: int, thin: F, out: wp.array(dtype=wp.vec4h, ndim=3)):
    """-> (signed distance to the flame sheet in cells, brightness, smoke density, age)"""
    i, j, k = wp.tid(); nx = Z.shape[0]; ny = Z.shape[1]; nz = Z.shape[2]; z = Z[i, j, k]
    a = wp.max(i - 1, 0); b = wp.min(i + 1, nx - 1); c = wp.max(j - 1, 0); d = wp.min(j + 1, ny - 1); e = wp.max(k - 1, 0); f = wp.min(k + 1, nz - 1)
    g = wp.length(wp.vec3(Z[b, j, k] - Z[a, j, k], Z[i, d, k] - Z[i, c, k], Z[i, j, f] - Z[i, j, e])) * .5
    dist = wp.clamp((z - zst) / wp.max(g, zst * .035), -6., 6.); age = Q[i, j, k] / wp.max(z, zst * .02)
    p = org + wp.vec3(float(i), float(j), float(k)) * dx; r = wp.rand_init(seed); nn = wp.noise(r, p / (dx * 26.)) * .6 + wp.noise(r, p / (dx * 11.)) * .4
    br = wp.exp(-wp.pow(wp.max(age, 0.) / (life * (1. + .55 * nn)), 2.4)) * (.82 + .5 * nn)
    ps = wp.vec3(p[0] + .12 * p[2], p[1] + .5 * p[2], p[2] * .30); st = wp.noise(r, ps / (dx * 6.5)) * .7 + wp.noise(r, ps / (dx * 3.1) + wp.vec3(7., 3., 1.)) * .5; br = br * wp.clamp(.92 + 1.15 * st, .30, 1.5)      # soot streaks in the sheet
    m = float(wp.min(wp.min(i, nx - 1 - i), wp.min(wp.min(j, ny - 1 - j), nz - 1 - k))); fade = wp.smoothstep(2., top, m)
    zz = z / zst; s = wp.smoothstep(smk0, smk1, age) * wp.smoothstep(.03, .16, zz) * (.35 + wp.min(zz, 2.5)) * fade * (.75 + .5 * nn) * wp.exp(-wp.max(age - 1.2 * smk1, 0.) / thin)
    out[i, j, k] = wp.vec4h(wp.float16(dist), wp.float16(wp.clamp(br, 0., 1.6) * fade), wp.float16(s), wp.float16(wp.min(age, 100.)))
@wp.kernel
def packv(u: wp.array3d(dtype=wp.float32), v: wp.array3d(dtype=wp.float32), w: wp.array3d(dtype=wp.float32), k0: F, out: wp.array(dtype=wp.vec4h, ndim=3)):
    i, j, k = wp.tid(); a = 2 * i; b = 2 * j; c = 2 * k
    out[i, j, k] = wp.vec4h(wp.float16(u[a + 1, b, c] * k0), wp.float16(v[a, b + 1, c] * k0), wp.float16(w[a, b, c + 1] * k0), wp.float16(0.))
@wp.kernel
def coarse(f: wp.array(dtype=wp.vec4h, ndim=3), q: int, ds: F, ks: F, kf: F, out: wp.array3d(dtype=wp.vec2)):
    """-> (smoke extinction per coarse cell, flame emission)"""
    i, j, k = wp.tid(); s = float(0.); e = float(0.); h = q // 2
    for a in range(2):
        for b in range(2):
            for c in range(2): v = f[i * q + a * h, j * q + b * h, k * q + c * h]; s += float(v[2]); d = float(v[0]); e += wp.exp(-d * d * .35) * float(v[1])
    out[i, j, k] = wp.vec2(s * .125 * ks * ds, e * .125)
@wp.kernel
def diffuse(c: wp.array3d(dtype=wp.vec2), x: wp.array3d(dtype=wp.vec2), o: wp.array3d(dtype=wp.vec2), leak: F):
    """steady glow inside the smoke: x = (fire light, sky light). thin air conducts light freely, dense smoke blocks it"""
    i, j, k = wp.tid(); nx = c.shape[0]; ny = c.shape[1]; nz = c.shape[2]; s = c[i, j, k]; w = float(0.); a = wp.vec2(0., 0.)
    for n in range(6):
        ii = int(i); jj = int(j); kk = int(k); g = float(0.)
        if n == 0: ii = i - 1
        elif n == 1: ii = i + 1
        elif n == 2: jj = j - 1
        elif n == 3: jj = j + 1
        elif n == 4: kk = k - 1
        else: kk = k + 1
        if ii < 0 or jj < 0 or ii >= nx or jj >= ny or kk >= nz: g = 1. / (.35 + s[0]); w += g; a += wp.vec2(0., g)
        elif kk < 0: g = .6 / (.35 + s[0]); w += g; a += wp.vec2(0., g * .25)
        else: g = 1. / (.35 + .5 * (s[0] + c[ii, jj, kk][0])); w += g; a += x[ii, jj, kk] * g
    sig = leak + .025 * s[0]; o[i, j, k] = wp.vec2((a[0] + s[1] * 3.) / (w + sig * 3.), a[1] / (w + .10 * s[0] * 3.))
@wp.func
def cub(t: wp.Texture3D, p: wp.vec3):
    """tricubic B-spline from 8 bilinear fetches; p in cells, cell centre = +.5"""
    q = p - wp.vec3(.5, .5, .5); b = wp.vec3(wp.floor(q[0]), wp.floor(q[1]), wp.floor(q[2])); f = q - b
    g0 = wp.vec3(0., 0., 0.); h0 = wp.vec3(0., 0., 0.); h1 = wp.vec3(0., 0., 0.)
    for n in range(3):
        a = f[n]; w0 = (1. - a) * (1. - a) * (1. - a) / 6.; w1 = (4. - 6. * a * a + 3. * a * a * a) / 6.; w2 = (1. + 3. * a + 3. * a * a - 3. * a * a * a) / 6.; w3 = a * a * a / 6.
        g0[n] = w0 + w1; h0[n] = b[n] - .5 + w1 / (w0 + w1) + 0.; h1[n] = b[n] + 1.5 + w3 / (w2 + w3) + 0.
    r = wp.vec4(0., 0., 0., 0.)
    for n in range(8):
        x = float(h0[0]); y = float(h0[1]); z = float(h0[2]); wx = float(g0[0]); wy = float(g0[1]); wz = float(g0[2])
        if n & 1: x = h1[0]; wx = 1. - wx
        if n & 2: y = h1[1]; wy = 1. - wy
        if n & 4: z = h1[2]; wz = 1. - wz
        r += wp.texture_sample(t, wp.vec3(z, y, x), dtype=wp.vec4) * (wx * wy * wz)
    return r
@wp.func
def field(t0: wp.Texture3D, t1: wp.Texture3D, tv: wp.Texture3D, p: wp.vec3, al: F):
    v = wp.texture_sample(tv, wp.vec3(p[2] * .5, p[1] * .5, p[0] * .5), dtype=wp.vec4); d = wp.vec3(v[0], v[1], v[2])
    if al <= 0.: return cub(t0, p)
    return cub(t0, p - d * al) * (1. - al) + cub(t1, p + d * (1. - al)) * al
@wp.kernel
def march(t0: wp.Texture3D, t1: wp.Texture3D, tv: wp.Texture3D, tl: wp.Texture3D, lq: F, al: F, n: wp.vec3, org: wp.vec3, dx: F, eye: wp.array(dtype=wp.vec3), P0: wp.array(dtype=wp.vec3), U: wp.array(dtype=wp.vec3), V: wp.array(dtype=wp.vec3), nrm: wp.vec3, ref: wp.vec3, s0: F, s1: F, W: int, H: int, step: F, thick: F, kf: F, ks: F, kin: F, ss: int, pad: wp.vec3, out: wp.array2d(dtype=wp.vec4)):
    """eye/P0/U/V per sub-frame (motion blur): pixel = P0 + U*u + V*v. slice: s0 <= dot(p - ref, nrm) < s1 (metres)"""
    y, x = wp.tid(); acc = wp.vec4(0., 0., 0., 0.); N = eye.shape[0] * ss * ss; rng = wp.rand_init(77, y * W + x)
    for q in range(N):
        m = q % eye.shape[0]; e = q // eye.shape[0]; fu = (float(x) + (float(e % ss) + .5) / float(ss)) / float(W); fv = (float(y) + (float(e // ss) + .5) / float(ss)) / float(H)
        o = (eye[m] - org) / dx; P = (P0[m] + U[m] * fu + V[m] * fv - org) / dx; d = wp.normalize(P - o)
        ta = float(0.); tb = float(1e9)
        for c in range(3):
            iv = 1. / (d[c] + 1e-9 * wp.sign(d[c] + 1e-20)); a = (pad[c] - o[c]) * iv; b = (n[c] - pad[c] - o[c]) * iv; ta = wp.max(ta, wp.min(a, b)); tb = wp.min(tb, wp.max(a, b))
        dn = wp.dot(d, nrm); r0 = wp.dot(o - (ref - org) / dx, nrm)
        if wp.abs(dn) > 1e-4: a = (s0 / dx - r0) / dn; b = (s1 / dx - r0) / dn; ta = wp.max(ta, wp.min(a, b)); tb = wp.min(tb, wp.max(a, b))
        if tb <= ta: continue
        t = float(ta); Tr = float(1.); R = float(0.); G = float(0.); B = float(0.); f0 = field(t0, t1, tv, o + d * t, al); it = int(0)
        while t < tb and Tr > .004 and it < 4000:
            it += 1; h = float(step)
            if wp.abs(f0[0]) > 5.5 and f0[2] < .01: h = step * 3.2
            h = wp.min(h, tb - t); f1 = field(t0, t1, tv, o + d * (t + h), al); a = f0[0] / thick; b = f1[0] / thick; df = b - a; g = float(0.)
            if wp.abs(df) > .02: g = .8862 * (wp.erf(b) - wp.erf(a)) / df
            else: g = wp.exp(-.25 * (a + b) * (a + b))
            br = .5 * (f0[1] + f1[1]); mid = .5 * (f0[0] + f1[0]); inn = wp.smoothstep(-.2, 1.2, mid) * wp.exp(-wp.max(mid, 0.) * .45) * kin
            xf = (g + inn) * wp.smoothstep(.02, .35, br) * h * kf; sm = .5 * (f0[2] + f1[2]); xs = float(0.); L = wp.vec4(0., 0., 0., 0.)
            if sm > .002: xs = sm * h * ks; pm = (o + d * (t + .5 * h)) / lq; L = wp.texture_sample(tl, wp.vec3(pm[2], pm[1], pm[0]), dtype=wp.vec4)
            xt = xf + xs
            if xt > 1e-6: k = Tr * (1. - wp.exp(-xt)) / xt; R += k * xf * br; G += k * xs * L[0]; B += k * xs * L[1]; Tr *= wp.exp(-xt)
            f0 = f1; t += h
        acc += wp.vec4(R, G, B, 1. - Tr)
    out[y, x] = acc / float(N)
class State:
    """two neighbouring sim states on the GPU; image() renders any moment between them"""
    def __init__(s, sim, life=.55, smk=(.5, 1.4), top=20., q=4, ks=.02, light=60, nseed=5, thin=1e6):
        s.thin = thin
        s.sim = sim; s.life = life; s.smk = smk; s.top = top; s.q = q; s.ks = ks; s.light = light; s.nseed = nseed; n = sim.n; s.buf = wp.zeros(n, dtype=wp.vec4h); s.bv = wp.zeros(tuple(k // 2 for k in n), dtype=wp.vec4h)
        s.c = wp.zeros(tuple(k // q for k in n), dtype=wp.vec2); s.x = [wp.zeros(s.c.shape, dtype=wp.vec2) for _ in range(2)]; s.a = s.b = None; s.ta = s.tb = -1; s.first = True
    def _tex(s, arr, ch=4): return wp.Texture3D(arr, normalized_coords=False, filter_mode=wp.TextureFilterMode.LINEAR)
    def grab(s):
        m = s.sim; wp.launch(pack, m.n, [m.Z, m.Q, m.zst, s.life, s.smk[0], s.smk[1], wp.vec3(*m.org), m.dx, s.top, s.nseed, s.thin], [s.buf]); s.a, s.ta = s.b, s.tb; s.b, s.tb = s._tex(s.buf), m.t
        wp.launch(packv, s.bv.shape, [m.u, m.v, m.w, m.dt / m.dx], [s.bv]); s.v = s._tex(s.bv)
        wp.launch(coarse, s.c.shape, [s.buf, s.q, float(s.q), s.ks, 1.], [s.c])
        for _ in range(s.light * (6 if s.first else 1)): wp.launch(diffuse, s.c.shape, [s.c, s.x[0], s.x[1], .005]); s.x.reverse()
        s.first = False; h = s.x[0].numpy(); s.l = wp.Texture3D(np.concatenate((h, h * 0), -1).astype(np.float32), normalized_coords=False, filter_mode=wp.TextureFilterMode.LINEAR)
    def image(s, t, eye, P0, U, V, W, H, ref=(0, 0, 0), nrm=(1, 0, 0), s0=-1e6, s1=1e6, step=.6, thick=.5, kf=.25, kin=.06, ss=1, pad=1.):
        """eye.. = lists (one per motion-blur sub-frame) in SIM space"""
        m = s.sim; al = min(1., max(0., (t - s.ta) / max(1e-9, s.tb - s.ta))) if s.a else 1.; v = lambda q: wp.array([tuple(map(float, z)) for z in q], dtype=wp.vec3); out = wp.zeros((H, W), dtype=wp.vec4)
        wp.launch(march, (H, W), [s.a or s.b, s.b, s.v, s.l, float(s.q), al, wp.vec3(*map(float, m.n)), wp.vec3(*m.org), m.dx, v(eye), v(P0), v(U), v(V), wp.vec3(*map(float, nrm)), wp.vec3(*map(float, ref)), float(s0), float(s1), W, H, step, thick, kf, s.ks, kin, ss, wp.vec3(pad, pad, pad)], [out]); return out.numpy()
def tone(a, k=6., bg=(.02, .03, .045)):
    """quick look: linear picture of the card over a flat background -> 8 bit BGR"""
    R, G, B, A = [a[..., i:i + 1] for i in range(4)]; t = np.clip(R * 1.6, 0, 1); col = (1 - t) * np.array((1, .30, .05)) + t * np.array((1, .47, .13))
    c = R * k * col + G * np.array((1, .36, .10)) * .5 + B * np.array(bg) * 1.1 + (1 - A) * np.array(bg); c = c / (1 + c * .55) * 1.0; m = c.max(-1, keepdims=True); c = c + np.clip(m - .75, 0, 1) * .55 * (m - c); return (np.clip(c, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[..., ::-1]
