"""shared by banner.py and shaft.py: kernels, camera, colour, depth-sorted cards"""
import sys, os, json, math, time, numpy as np; sys.path[:0] = ["work/FIRE", "core"]
import warp as wp, sim, march, exr, path; from concurrent.futures import ThreadPoolExecutor
F = wp.float32; NS = 9; THICK, KF = .40, .34
def opt(n, d=None): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
K = float(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1][0] != "-" else 1.; fa, fb = [int(a) for a in opt("--frames", "300-524").split("-")]; step = int(opt("--step", 1)); WD = int(opt("--w", 1920)); OUTD = opt("--out", "cache/FIRE/banner2")
HIT = path.EV["banner_touch"]; T0 = path.tw(HIT); A0 = path.ta(HIT)
REL = 476.9
def tau(f): return path.tw(f) if f <= HIT else T0 + path.ta(f) - A0           # fire near the arrow lives on the arrow clock once it is hit
@wp.kernel
def normals(x: wp.array2d(dtype=wp.vec3), n: wp.array2d(dtype=wp.vec3)):
    i, j = wp.tid(); a = x[wp.min(i + 1, x.shape[0] - 1), j] - x[wp.max(i - 1, 0), j]; b = x[i, wp.min(j + 1, x.shape[1] - 1)] - x[i, wp.max(j - 1, 0)]; n[i, j] = wp.normalize(wp.cross(a, b))
@wp.kernel
def cloth_acc(x: wp.array2d(dtype=wp.vec3), n: wp.array2d(dtype=wp.vec3), vc: wp.array2d(dtype=wp.vec3), live: wp.array2d(dtype=F), org: wp.vec3, dx: F, u: wp.array3d(dtype=F), v: wp.array3d(dtype=F), w: wp.array3d(dtype=F), acc: wp.array3d(dtype=wp.vec4)):
    i, j = wp.tid()
    if live[i, j] <= 0.: return
    p = (x[i, j] - org) / dx; a = int(p[0]); b = int(p[1]); c = int(p[2])
    if a < 2 or b < 2 or c < 1 or a > acc.shape[0] - 3 or b > acc.shape[1] - 3 or c > acc.shape[2] - 3: return
    q = wp.vec3(.5 * (u[a, b, c] + u[a + 1, b, c]), .5 * (v[a, b, c] + v[a, b + 1, c]), .5 * (w[a, b, c] + w[a, b, c + 1])); d = vc[i, j] - q; e = n[i, j] * wp.dot(d, n[i, j]) + d * .12; wp.atomic_add(acc, a, b, c, wp.vec4(e[0], e[1], e[2], 1.))
@wp.kernel
def cloth_apply(acc: wp.array3d(dtype=wp.vec4), u: wp.array3d(dtype=F), v: wp.array3d(dtype=F), w: wp.array3d(dtype=F)):
    i, j, k = wp.tid(); a = acc[i, j, k]
    if a[3] > 0.:
        e = a / a[3]; wp.atomic_add(u, i, j, k, e[0] * .55); wp.atomic_add(u, i + 1, j, k, e[0] * .55); wp.atomic_add(v, i, j, k, e[1] * .55); wp.atomic_add(v, i, j + 1, k, e[1] * .55); wp.atomic_add(w, i, j, k, e[2] * .55); wp.atomic_add(w, i, j, k + 1, e[2] * .55)
@wp.kernel
def cloth_fuel(x: wp.array2d(dtype=wp.vec3), n: wp.array2d(dtype=wp.vec3), burn: wp.array2d(dtype=F), org: wp.vec3, dx: F, t: F, off: F, Z: wp.array3d(dtype=F), Q: wp.array3d(dtype=F), w: wp.array3d(dtype=F), jet: F, front: F, thr: F):
    i, j = wp.tid(); s = burn[i, j]
    if s <= 0.: return
    r = wp.rand_init(9); q = x[i, j]; nn = wp.noise(r, wp.vec4(q[0] / .07, q[1] / .07, q[2] / .07 - t * 3., t * 5.)) + .5 * wp.noise(r, wp.vec4(q[0] / .028, q[1] / .028, q[2] / .028, t * 9.)); g = s * wp.smoothstep(thr, thr + .27, nn)
    if g <= .02: return
    for sd in range(2):
        p = (q + n[i, j] * (off * (float(sd) * 2. - 1.)) - org) / dx; a = int(p[0]); b = int(p[1]); c = int(p[2])
        if a < 2 or b < 2 or c < 1 or a > Z.shape[0] - 3 or b > Z.shape[1] - 3 or c > Z.shape[2] - 3: continue
        h = g
        if n[i, j][0] * (float(sd) * 2. - 1.) < 0.: h = g * front
        wp.atomic_max(Z, a, b, c, h); Q[a, b, c] = Q[a, b, c] * .5; wp.atomic_max(w, a, b, c + 1, jet * g)
@wp.kernel
def wake(u: wp.array3d(dtype=F), v: wp.array3d(dtype=F), w: wp.array3d(dtype=F), org: wp.vec3, dx: F, tip: wp.vec3, va: F, k: F, wide: F):
    """boundary layer of the shaft drags the flame along, the point pushes it aside"""
    i, j, c = wp.tid(); p = org + wp.vec3(float(i), float(j) + .5, float(c) + .5) * dx; s = tip[0] - p[0]; r = wp.sqrt((p[1] - tip[1]) * (p[1] - tip[1]) + (p[2] - tip[2]) * (p[2] - tip[2]))
    if s > -.03 and s < 2.2:
        d = .013 + .030 * wp.sqrt(wp.max(s, 0.)); g = wp.exp(-(r / d) * (r / d) * .5); e = 1.
        if s > .9: e = wp.exp(-(s - .9) * 1.6)
        u[i, j, c] = wp.lerp(u[i, j, c], va * .62 * e, g * k); g2 = wp.exp(-(r / .17) * (r / .17)) * wide * wp.smoothstep(-.03, .12, s) * wp.exp(-wp.max(s - .5, 0.) * 2.5); u[i, j, c] = wp.lerp(u[i, j, c], va * .66, g2)
        if s < .05 and r < .06 and r > .002: v[i, j, c] = v[i, j, c] + (p[1] - tip[1]) / r * 6. * k * wp.exp(-r / .03); w[i, j, c] = w[i, j, c] + (p[2] - tip[2]) / r * 6. * k * wp.exp(-r / .03)
@wp.kernel
def shaft_fire(Z: wp.array3d(dtype=F), Q: wp.array3d(dtype=F), org: wp.vec3, dx: F, tip: wp.vec3, t: F, k: F):
    """burning rags and pitch carried along: patches of flame that sit on the shaft and stream back"""
    i, j, c = wp.tid(); p = org + wp.vec3(float(i) + .5, float(j) + .5, float(c) + .5) * dx; s = tip[0] - p[0]
    if s < .05 or s > 1.0: return
    a = p[1] - tip[1]; b = p[2] - tip[2]; r = wp.sqrt(a * a + b * b)
    if r > .017: return
    q = wp.rand_init(21); n = wp.noise(q, wp.vec4(s / .075, a / .012, b / .012, t * 22.)) + .6 * wp.noise(q, wp.vec4(s / .028, a / .009 + 5., b / .009, t * 60.)); g = wp.smoothstep(.05, .30, n + .42 * k - .22) * wp.min(1., k * 1.6)
    if g > .03: Z[i, j, c] = wp.max(Z[i, j, c], g * .85); Q[i, j, c] = Q[i, j, c] * .4
@wp.kernel
def emit_list(c: wp.array3d(dtype=wp.vec2), org: wp.vec3, dx: F, cnt: wp.array(dtype=int), out: wp.array(dtype=wp.vec4)):
    i, j, k = wp.tid(); e = c[i, j, k][1]
    if e > .01:
        n = wp.atomic_add(cnt, 0, 1)
        if n < out.shape[0]: out[n] = wp.vec4(org[0] + (float(i) + .5) * dx, org[1] + (float(j) + .5) * dx, org[2] + (float(k) + .5) * dx, e * dx * dx * dx)
@wp.kernel
def irradiance(x: wp.array2d(dtype=wp.vec3), n: wp.array2d(dtype=wp.vec3), L: wp.array(dtype=wp.vec4), m: int, eps: F, out: wp.array2d(dtype=wp.vec2)):
    i, j = wp.tid(); p = x[i * 2, j * 2]; q = n[i * 2, j * 2]; f = float(0.); b = float(0.)
    if q[0] > 0.: q = -q
    for a in range(m):
        l = L[a]; d = wp.vec3(l[0], l[1], l[2]) - p; r2 = wp.dot(d, d) + eps; c = wp.dot(d, q) / wp.sqrt(r2); e = l[3] / r2
        if c > 0.: f += e * c
        else: b -= e * c
    out[i, j] = wp.vec2(f, b)
@wp.kernel
def depthmap(mesh: wp.uint64, eye: wp.vec3, P0: wp.vec3, U: wp.vec3, V: wp.vec3, W: int, H: int, out: wp.array2d(dtype=F)):
    y, x = wp.tid(); d = wp.normalize(P0 + U * ((float(x) + .5) / float(W)) + V * ((float(y) + .5) / float(H)) - eye); q = wp.mesh_query_ray(mesh, eye, d, 60.); out[y, x] = 1e6
    if q.result: out[y, x] = q.t
@wp.kernel
def marchk(t0: wp.Texture3D, t1: wp.Texture3D, tv: wp.Texture3D, tl: wp.Texture3D, lq: F, al: F, n: wp.vec3, org: wp.vec3, dx: F, eye: wp.array(dtype=wp.vec3), P0: wp.array(dtype=wp.vec3), U: wp.array(dtype=wp.vec3), V: wp.array(dtype=wp.vec3), dm: wp.array3d(dtype=F), fwd: wp.vec3, b: wp.array(dtype=F), W: int, H: int, step: F, thick: F, kf: F, ks: F, kin: F, ss: int, pad: F, near: F, out: wp.array3d(dtype=wp.vec4)):
    """b[k] = where slab k begins (depth along fwd, metres); its card hangs at b[k] + .35 of the slab. samples before the cloth go to a card before the cloth, samples behind it to a card behind it"""
    y, x = wp.tid(); NM = eye.shape[0]; N = NM * ss * ss; rng = wp.rand_init(77, y * W + x); K = b.shape[0]
    for q in range(N):
        m = q % NM; e = q // NM; fu = (float(x) + (float(e % ss) + wp.randf(rng)) / float(ss)) / float(W); fv = (float(y) + (float(e // ss) + wp.randf(rng)) / float(ss)) / float(H)
        o = (eye[m] - org) / dx; P = (P0[m] + U[m] * fu + V[m] * fv - org) / dx; d = wp.normalize(P - o); cz = wp.dot(d, fwd) * dx; ta = float(near / cz); tb = float(1e9)
        for c in range(3): iv = 1. / (d[c] + 1e-9 * wp.sign(d[c] + 1e-20)); a = (pad - o[c]) * iv; bb = (n[c] - pad - o[c]) * iv; ta = wp.max(ta, wp.min(a, bb)); tb = wp.min(tb, wp.max(a, bb))
        if tb <= ta: continue
        tc = dm[m, y, x] / dx; t = float(ta); Tr = float(1.); R = float(0.); G = float(0.); B = float(0.); f0 = march.field(t0, t1, tv, o + d * t, al); it = int(0); k = int(-1); TT = float(1.)
        while t < tb and TT > .004 and it < 3000:
            it += 1; h = float(step)
            if wp.abs(f0[0]) > 5.5 and f0[2] < .01: h = step * 3.2
            h = wp.min(h, tb - t); z = (t + .5 * h) * cz; kk = int(0)
            while kk < K - 1 and b[kk + 1] <= z: kk += 1
            zc = tc * cz; w1 = float(.5)
            if kk < K - 1: w1 = b[kk + 1] - b[kk]
            pk = b[kk] + .35 * w1
            gd = int(0)          # deep folds: walk on until the card really hangs on the right side of the cloth
            while t < tc and pk >= zc and kk > 0 and gd < 9:
                kk -= 1; pk = b[kk] + .35 * (b[kk + 1] - b[kk]); gd += 1
            while t >= tc and pk <= zc and kk < K - 1 and gd < 9:
                kk += 1; pk = b[kk] + .175; gd += 1
                if kk < K - 1: pk = b[kk] + .35 * (b[kk + 1] - b[kk])
            if kk != k:
                if k >= 0: wp.atomic_add(out, k, y, x, wp.vec4(R, G, B, 1. - Tr) / float(N))
                k = kk; R = 0.; G = 0.; B = 0.; TT *= Tr; Tr = 1.
            f1 = march.field(t0, t1, tv, o + d * (t + h), al); a = f0[0] / thick; bq = f1[0] / thick; df = bq - a; g = float(0.)
            if wp.abs(df) > .02: g = .8862 * (wp.erf(bq) - wp.erf(a)) / df
            else: g = wp.exp(-.25 * (a + bq) * (a + bq))
            br = .5 * (f0[1] + f1[1]); mid = .5 * (f0[0] + f1[0]); inn = wp.smoothstep(-.2, 1.2, mid) * wp.exp(-wp.max(mid, 0.) * .45) * kin
            xf = (g + inn) * wp.smoothstep(.02, .35, br) * h * kf; sm = .5 * (f0[2] + f1[2]); xs = float(0.); L = wp.vec4(0., 0., 0., 0.)
            if sm > .002: xs = sm * h * ks; pm = (o + d * (t + .5 * h)) / lq; L = wp.texture_sample(tl, wp.vec3(pm[2], pm[1], pm[0]), dtype=wp.vec4)
            xt = xf + xs
            if xt > 1e-6: j = Tr * (1. - wp.exp(-xt)) / xt; R += j * xf * br; G += j * xs * L[0]; B += j * xs * L[1]; Tr *= wp.exp(-xt)
            f0 = f1; t += h
        if k >= 0: wp.atomic_add(out, k, y, x, wp.vec4(R, G, B, 1. - Tr) / float(N))
def colour(a, flame=9.5, gamma=2.1, smoke=.7):
    """slabs R G B A -> premultiplied linear RGB + A. brightness and colour follow the flame summed over all slabs, so slab borders cannot show"""
    tot = np.zeros(a.shape[1:3], np.float32); T = np.ones_like(tot)
    for k in range(len(a)): tot += T * a[k, ..., 0]; T *= 1 - a[k, ..., 3]
    tot = np.maximum(tot, 0); t = np.clip(tot, 0, 1)[..., None] ** .8; col = (1 - t) * np.array((1., .17, .018), np.float32) + t * np.array((1., .50, .13), np.float32); e = flame * np.power(tot + 1e-6, gamma - 1)[..., None]; o = np.empty_like(a)
    for k in range(len(a)): o[k, ..., :3] = a[k, ..., :1] * e * col + a[k, ..., 1:2] * smoke * np.array((1., .33, .085), np.float32) + a[k, ..., 2:3] * np.array((.085, .105, .135), np.float32); o[k, ..., 3] = a[k, ..., 3]
    return o
def qrot(q): w, x, y, z = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
CJ = {int(e["n"]): e for e in json.load(open("core/cams/FILM.json"))["f"]}; ks_ = sorted(CJ)
def cam(f):
    a = int(math.floor(f)); u = f - a; A, B = CJ[max(1, min(864, a))], CJ[max(1, min(864, a + 1))]; qa, qb = np.array(A["quat"]), np.array(B["quat"]); qb = qb if qa @ qb > 0 else -qb; q = qa * (1 - u) + qb * u
    return np.array(A["loc"]) * (1 - u) + np.array(B["loc"]) * u, qrot(q / np.linalg.norm(q)), (A["lens"] * (1 - u) + B["lens"] * u) / 36.
