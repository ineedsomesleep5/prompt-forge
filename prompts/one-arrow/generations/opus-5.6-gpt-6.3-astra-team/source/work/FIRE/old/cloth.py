"""B5 banner: explicit thread-by-thread cloth (warp) hit by the arrow on the ARROW clock, tearing along burnt weak lines.
-> cache/FIRE/banner/cloth.npz (rest, uv, faces, time each face / thread breaks, char) + pos_####.npy per film frame; work/FIRE/cloth_pub.py makes the Blender mesh + PC2."""
import sys, os, math, time, json, numpy as np; sys.path[:0] = ["core", "work/FIRE"]
import warp as wp, path; wp.config.quiet = True; wp.init()
FH = path.EV['banner_touch']; REL = next(f / 10 for f in range(FH * 10, 5200) if path.tip(f / 10)[0] > 52.17); F0, F1 = 420, 516; print('hit', FH, 'tears', REL); XC = 51.78; WL, W2 = -.66, .37; TOP, BOT = 3.35, .55; HZ = path.tip(path.EV['banner_touch'])[2]; HY = 0.
def dens(a, b, c, f, g, w):           # spacing f near c (half width w), g far away
    x = [c]
    while x[-1] < b: d = max(0, x[-1] - c - w); x.append(x[-1] + min(g, f + d * .035))
    y = [c]
    while y[-1] > a: d = max(0, c - w - y[-1]); y.append(y[-1] - min(g, f + d * .035))
    return np.array(y[:0:-1] + x)
Y = dens(WL, W2, HY - .03, .0028, .0065, .22); Z = dens(BOT, TOP, HZ, .0028, .011, .26); ny, nz = len(Y), len(Z); yy, zz = np.meshgrid(Y, Z, indexing="ij"); N = ny * nz
rng = np.random.default_rng(5)
def noise(u, v, s, seed, o=4):
    import ground; return ground.fbm(u / s + 31.7 * seed, v / s - 12.3 * seed, seed, o)
from cloth_shape import shape
# char 0 cloth .. 1 burnt away. lower edge eaten by fire, a burning hole near the middle where the point will strike, holes at the side
edge = BOT + .36 + .22 * noise(yy, zz * .3, .22, 7) + .06 * noise(yy, zz, .05, 8, 5) + .22 * np.clip((yy + .1) / .45, 0, 1); bd = zz - edge                       # metres above the burnt edge
hol = [(-.21, 1.97, .034), (.22, 1.36, .060), (-.30, 1.27, .075), (.02, 1.20, .05), (.26, 2.25, .03), (-.52, 1.62, .05), (-.44, 2.35, .035)]
for hy, hz, hr in hol: bd = np.minimum(bd, np.hypot(yy - hy, (zz - hz) * .8) - hr * (1 + .45 * noise(yy, zz, .035, 11, 4)))
char = np.clip(1 - bd / .07, 0, 1); scorch = np.clip(1 - bd / .30, 0, 1); scorch = np.maximum(scorch, .75 * np.clip(1 - np.hypot(yy - .02, zz - HZ + .02) / (.16 * (1 + .5 * noise(yy, zz, .07, 13))), 0, 1)); gone = bd < -.014
X0 = shape(yy, zz, path.tw(FH - 1)); ta0 = path.ta(FH - 1); idx = np.arange(N).reshape(ny, nz)
E = []; K = []                                # springs: warp, weft (threads), diagonals (weak shear), bending
def spr(a, b, kind): E.append(np.stack((a.ravel(), b.ravel()), 1)); K.append(np.full(a.size, kind))
spr(idx[:-1], idx[1:], 0); spr(idx[:, :-1], idx[:, 1:], 1); spr(idx[:-1, :-1], idx[1:, 1:], 2); spr(idx[1:, :-1], idx[:-1, 1:], 2); spr(idx[:-4], idx[4:], 3); spr(idx[:, :-4], idx[:, 4:], 3)
E = np.concatenate(E); K = np.concatenate(K); P = X0.reshape(-1, 3).astype(np.float32); L = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1); slack = 1.012; L0 = L * slack
u, v = yy.ravel(), zz.ravel(); m = .5 * (np.stack((u, v), 1)[E[:, 0]] + np.stack((u, v), 1)[E[:, 1]]); rr = np.hypot(m[:, 0] - HY, m[:, 1] - HZ); an = np.arctan2(m[:, 1] - HZ, m[:, 0] - HY)
ch = .5 * (char.ravel()[E[:, 0]] + char.ravel()[E[:, 1]]); sc = .5 * (scorch.ravel()[E[:, 0]] + scorch.ravel()[E[:, 1]]); lim = .42 * rng.lognormal(0, .22, len(E)) * (1 - .35 * sc) * (1 - .5 * ch)
arms = [(.45, .36), (1.70, .60), (2.80, .62), (3.80, .50), (4.75, .60), (5.75, .33)]
for q, (a0, ln) in enumerate(arms):           # weak, wandering lines from the strike point: old folds and scorched threads
    a = a0 + .30 * noise(rr * 1., rr * 0 + q * 9.1, .16, 20 + q, 4); d = np.abs((an - a + np.pi) % (2 * np.pi) - np.pi) * rr; w = (d < .0040) & (rr < ln); lim[w] = .035 * rng.lognormal(0, .5, w.sum()) * (1 + 5 * (rr[w] / ln) ** 2)
lim[K == 3] = 9; lim[K == 2] *= 2.2; dead = gone.ravel()[E].any(1); keep = ~dead; E, K, L0, lim = E[keep], K[keep], L0[keep], lim[keep]
# per particle neighbour lists
M = 12; cnt = np.zeros(N, int); NB = np.full((N, M), -1, np.int32); order = np.concatenate((np.stack((E[:, 0], E[:, 1], np.arange(len(E))), 1), np.stack((E[:, 1], E[:, 0], np.arange(len(E))), 1))); order = order[np.argsort(order[:, 0], kind="stable")]; first = np.searchsorted(order[:, 0], np.arange(N)); slot = np.arange(len(order)) - first[order[:, 0]]; ok = slot < M; NB[order[ok, 0], slot[ok]] = order[ok, 2]
ay = np.gradient(Y); az = np.gradient(Z); area = (ay[:, None] * az[None]).ravel(); mass = area * .17 * (1 - .5 * char.ravel())                       # 170 g/m2
pin = np.zeros(N, bool); g = pin.reshape(ny, nz); 
for z in np.arange(BOT + .05, TOP, .30): g[-2:, np.abs(Z - z) < .012] = True
for y in np.linspace(WL + .02, W2 - .02, 9): g[np.abs(Y - y) < .012, -2:] = True
wd = np.where(K == 0, az.mean(), ay.mean()); kth = {0: 2.6e4, 1: 2.6e4, 2: 2.2e3, 3: 40.}; 
wid = np.where(K == 0, az[E[:, 0] % nz], np.where(K == 1, ay[E[:, 0] // nz], .003)); k = np.array([kth[q] for q in K]) * wid / np.maximum(L0, 1e-4)                 # N/m per spring: membrane stiffness N/m * width / length
@wp.kernel
def step(x: wp.array(dtype=wp.vec3), v: wp.array(dtype=wp.vec3), E: wp.array(dtype=wp.vec2i), nb: wp.array2d(dtype=wp.int32), L: wp.array(dtype=float), k: wp.array(dtype=float), brk: wp.array(dtype=float), lim: wp.array(dtype=float), im: wp.array(dtype=float), dt: float, tip: wp.vec3, va: float, cam: wp.vec3, camr: float, camv: float, att: wp.array(dtype=wp.vec4), stuck: float, x1: wp.array(dtype=wp.vec3), v1: wp.array(dtype=wp.vec3)):
    i = wp.tid(); p = x[i]; f = wp.vec3(0., 0., 0.); vi = v[i]
    if im[i] == 0.: x1[i] = p; v1[i] = wp.vec3(0., 0., 0.); return
    if att[i][3] > 0. and stuck < 0.: vi = vi * .9985
    if att[i][3] > 0. and stuck > 0.: x1[i] = wp.vec3(tip[0] + .0025 - att[i][0], tip[1] + att[i][1], tip[2] + att[i][2]); v1[i] = wp.vec3(va, 0., 0.); return
    for n in range(12):
        e = nb[i, n]
        if e < 0: break
        if brk[e] > 0.: continue
        j = E[e][0]
        if j == i: j = E[e][1]
        d = x[j] - p; l = wp.length(d) + 1e-9; s = l - L[e]; kk = k[e]
        if s < 0.: kk = kk * .04
        f += d / l * (kk * s + 1.2e-4 * wp.dot(v[j] - vi, d) / l * wp.sqrt(kk))
    f += (wp.vec3(-1.2, .8, 0.) - vi) * (.0016 / wp.max(im[i], 1.) * 60.); a = f * im[i]
    vi = vi + a * dt; sp = wp.length(vi)
    if sp > 90.: vi = vi * (90. / sp)
    if sp > 160.: vi = vi * (160. / sp)
    q = p + vi * dt; s = tip[0] - q[0]; ry = q[1] - tip[1]; rz = q[2] - tip[2]; rho = wp.sqrt(ry * ry + rz * rz)
    if s > -.003 and s < .92:
        r = .0055
        if s < .085: r = .0045 + .0110 * wp.sin(3.14159 * wp.clamp(s / .085, 0., 1.))
        if s < .010 and rho < .0085: q = wp.vec3(tip[0] + .003, q[1], q[2]); vi = wp.vec3(va, vi[1], vi[2])
        elif rho < r + .0018:
            c = (r + .0018) / wp.max(rho, 1e-5); q = wp.vec3(q[0], tip[1] + ry * c, tip[2] + rz * c); vi = wp.vec3(wp.lerp(vi[0], va, .04), vi[1] * .9 + ry * c * 40., vi[2] * .9 + rz * c * 40.)
    d = q - cam; h = wp.sqrt(d[1] * d[1] + d[2] * d[2]); sx = wp.clamp(1.6 - wp.abs(d[0] - .30) / .5, 0., 1.); R = camr * wp.sqrt(sx)        # the lens needs room: wake of the arrow blows the flaps apart
    if h < R and h > 1e-5: pu = wp.min((R - h) * .02, camv * dt); q = q + wp.vec3(0., d[1] / h, d[2] / h) * pu; vi = vi + wp.vec3(0., d[1] / h, d[2] / h) * pu * 220.
    x1[i] = q; v1[i] = vi
@wp.kernel
def tear(x: wp.array(dtype=wp.vec3), E: wp.array(dtype=wp.vec2i), L: wp.array(dtype=float), lim: wp.array(dtype=float), brk: wp.array(dtype=float), t: float, hold: float):
    e = wp.tid()
    if brk[e] > 0.: return
    l = wp.length(x[E[e][0]] - x[E[e][1]])
    if l > L[e] * (1. + lim[e] * hold) + .0002: brk[e] = t
tp0 = np.array(path.tip(FH)); d0 = P - np.array([0, tp0[1], tp0[2]]); r0 = np.hypot(d0[:, 1], d0[:, 2]); near = r0 < .0095; A4 = np.zeros((N, 4), np.float32); A4[near, 0] = r0[near] ** 2 * 60; A4[near, 1:3] = d0[near, 1:3] * .8; A4[near, 3] = 1; print("stuck to the point:", near.sum()); lim[near[E].any(1)] *= .5
im = np.where(pin, 0, 1 / mass); dev = lambda a, t: wp.array(a, dtype=t); x, x1 = dev(P, wp.vec3), dev(P, wp.vec3); v, v1 = wp.zeros(N, dtype=wp.vec3), wp.zeros(N, dtype=wp.vec3); Ew, nb, Lw, kw, lw, imw, attw = dev(E.astype(np.int32), wp.vec2i), dev(NB, wp.int32), dev(L0.astype(np.float32), float), dev(k.astype(np.float32), float), dev(lim.astype(np.float32), float), dev(im.astype(np.float32), float), dev(A4, wp.vec4); brk = wp.zeros(len(E), dtype=float)
CAM = {int(e["n"]): e["loc"] for e in json.load(open("core/cams/FILM.json"))["f"]}; fr = np.arange(FH - 5, 560); tas = np.array([path.ta(f) for f in fr]); f_of = lambda t: float(np.interp(t, tas, fr)); cam_at = lambda f: [np.interp(f, sorted(CAM), [CAM[n][c] for n in sorted(CAM)]) for c in range(3)]
os.makedirs("cache/FIRE/banner", exist_ok=True); kmax = (k.reshape(-1) * 2 * im[E].max(1)).max(); dt = min(4e-6, .55 / math.sqrt(kmax)); print("cloth", ny, nz, N, "springs", len(E), "dt", dt, flush=True); t0 = time.time(); OUT = {}
for f in range(F0, FH): OUT[f] = shape(yy, zz, path.tw(f)).reshape(-1, 3).astype(np.float32)
t = ta0; f = FH
while f <= F1:
    te = path.ta(f); n = max(1, int(math.ceil((te - t) / dt))); h = (te - t) / n
    for q in range(n):
        tt = t + q * h; 
        if q % 16 == 0: ff = f_of(tt); tp = path.tip(ff); cm = cam_at(ff + .4); q_ = float(np.interp(ff, [REL, REL + 5], [0, .65])); cm = [cm[0], tp[1] + (cm[1] - tp[1]) * q_, tp[2] + (cm[2] - tp[2]) * q_]
        tx = tp[0] + 55. * (tt - path.ta(ff)); wp.launch(step, N, [x, v, Ew, nb, Lw, kw, brk, lw, imw, h, wp.vec3(tx, tp[1], tp[2]), 55., wp.vec3(*map(float, cm)), .37 * float(np.interp(ff, [REL, REL + 1.5, REL + 5.2], [0, .22, 1])), 90., attw, 1. if ff < REL else (-1. if ff < REL + 3 else 0.)], [x1, v1]); x, x1, v, v1 = x1, x, v1, v
        if q % 4 == 0: wp.launch(tear, len(E), [x, Ew, Lw, lw, brk, float(ff), float(np.interp(ff, [FH - 1, REL, REL + .3, REL + 2], [400, 400, 1.6, 1.]))])
    t = te; OUT[f] = x.numpy(); b = brk.numpy(); 
    if f % 4 == 0: print(f, "broken", int((b > 0).sum()), "tent x", round(float(OUT[f][:, 0].max()), 3), "tip", round(path.tip(f)[0], 3), "nan", int(np.isnan(OUT[f]).sum()), round(time.time() - t0, 1), flush=True)
    f += 1
b = brk.numpy(); np.savez_compressed("cache/FIRE/banner/cloth.npz", yy=yy, zz=zz, bd=bd, scorch=scorch, gone=gone, E=E, K=K, brk=b, L0=L0, F0=F0, F1=F1, HZ=HZ); np.save("cache/FIRE/banner/pos.npy", np.stack([OUT[f] for f in range(F0, F1 + 1)]).astype(np.float32)); print("done", round(time.time() - t0, 1))
