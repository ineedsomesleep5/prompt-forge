"""B5: the fire ON the banner. Flame sim that feels the moving cloth and the arrow's wake; renders depth-sorted cards that hang in front of the film camera, plus the fire light on the cloth.
banner.py [coarse] [--frames a-b] [--step n] [--w 1920] -> cache/FIRE/banner2/f<k>_####.exr (R flame G fire smoke B sky smoke A), light_####.exr (R front, G back), cards.json (depth of every card, rectangle)"""
import sys; sys.path[:0] = ["work/FIRE", "core"]
from bk import *; import cloth_shape
D = np.load("cache/FIRE/banner2/cloth.npz"); POS = np.load("cache/FIRE/banner2/pos.npy", mmap_mode="r"); F0, F1 = int(D["F0"]), int(D["F1"]); ny, nz = D["yy"].shape; gone = D["gone"]; bd = D["bd"]; E, KD, BR = D["E"], D["K"], D["brk"]
_P = {}
def pose(f):
    if f < F0:
        if _P.get("f") != f: _P["p"] = cloth_shape.shape(D["yy"], D["zz"], path.tw(f)).astype(np.float32); _P["f"] = f
        return _P["p"]
    f = min(f, F1 - 1e-3); a = int(f); u = f - a; return (np.asarray(POS[a - F0]) * (1 - u) + np.asarray(POS[a - F0 + 1]) * u).reshape(ny, nz, 3).astype(np.float32)
idx = np.arange(ny * nz).reshape(ny, nz); g = ~gone.ravel(); QD = np.stack((idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]), -1).reshape(-1, 4); QD = QD[g[QD].all(1)]; bt = np.full((2, ny * nz), 9999.)
for d in (0, 1): m = (KD == d) & (BR > 0); bt[d, E[m, 0]] = BR[m]
TF = np.minimum.reduce((bt[0][QD[:, 0]], bt[0][QD[:, 3]], bt[1][QD[:, 0]], bt[1][QD[:, 1]])); torn = np.full(ny * nz, 9999.); m = (KD < 2) & (BR > 0); np.minimum.at(torn, E[m].ravel(), np.repeat(BR[m], 2)); torn = torn.reshape(ny, nz)
edge = np.clip(1 - np.abs(bd) / .026, 0, 1) * ~gone * np.clip((D["zz"] - .3) / .2, 0, 1); pyro = np.clip(1 - bd / .12, 0, 1) ** 2 * .5 * (bd > 0) * ~gone; small = np.minimum.reduce([np.hypot(D['yy'] - a, D['zz'] - b) for a, b in ((-.24, 2.02), (-.02, 1.13), (.385, 1.52), (-.655, 2.42))]) < .11; burn0 = np.where(small, .45, 1.) * np.maximum(np.where(edge > .1, .45 + .55 * edge, 0), np.where(pyro > .2, pyro, 0)).astype(np.float32)
q = .0095 * K; size = (2.5, 2.9, 3.9); org = (50.85, -1.15, .35); n = tuple(int(round(a / q / 16)) * 16 for a in size); hz = 190 / min(K, 1.5)
S = sim.Sim(n=n, dx=q, org=org, caps=[((0, 0, -9), (0, 0, -9), .01, 0.)], g=30, wind=(-.25, .9, 0), cover=0., noise=.1, conf=.6, zst=.19, cool=1.35, jet=0., hz=hz, seed=3, mix=.02); S.kmax = lambda: 1
V = march.State(S, life=.38, smk=(.55, 1.5), ks=.016 * K); wx, wn, wv = [wp.zeros((ny, nz), dtype=wp.vec3) for _ in range(3)]; live = wp.array((~gone).astype(np.float32), dtype=F); acc = wp.zeros(n, dtype=wp.vec4); print("grid", n, "Mcells", round(np.prod(n) / 1e6, 1), flush=True); base = S.step
def advance(dt, fr, dfr):
    """one sim step that ends at film frame fr (dfr frames long)"""
    p1, p0 = pose(fr), pose(max(1, fr - dfr)); vc = (p1 - p0) / dt; wx.assign(p1); wv.assign(vc.astype(np.float32)); wp.launch(normals, (ny, nz), [wx, wn])
    b = np.maximum(burn0, np.where((torn <= fr) & ~gone, np.clip((fr - torn) / 1., 0, 1) * float(np.clip((fr - REL) / 1.5, 0, 1)), 0)).astype(np.float32); wb = wp.array(b, dtype=F)
    S.step(dt); o = wp.vec3(*org); wp.launch(cloth_fuel, (ny, nz), [wx, wn, wb, o, S.dx, S.t, 1.1 * S.dx, S.Z, S.Q, S.w, .9, float(np.interp(fr, [REL - 1, REL + 2], [.30, .9])), float(np.interp(fr, [REL - 1.5, REL + 1], [-.13, -.5]))])
    for _ in range(2): acc.zero_(); wp.launch(cloth_acc, (ny, nz), [wx, wn, wv, live, o, S.dx, S.u, S.v, S.w, acc]); wp.launch(cloth_apply, n, [acc, S.u, S.v, S.w])
    if fr > HIT - 14: wp.launch(wake, (n[0], n[1], n[2]), [S.u, S.v, S.w, o, S.dx, wp.vec3(*map(float, path.tip(fr))), 55. if fr > HIT else 20., 1. if fr > HIT else .5, float(np.interp(fr, [REL - 1, REL + 1, REL + 10, REL + 16], [0, .30, .22, 0]))])
    if False: wp.launch(shaft_fire, n, [S.Z, S.Q, o, S.dx, wp.vec3(*map(float, path.tip(fr))), S.t, float(np.interp(fr, [REL - .5, REL + 2, REL + 14, REL + 30], [0, 1, .75, 0]))])
tm = time.time(); spin = 1.7; frames = list(range(fa, fb + 1, step)); f_spin = frames[0]
for i in range(int(spin * hz)): advance(S.dt, f_spin, 0)
print("spin", round(time.time() - tm, 1), "s  umax", round(float(np.abs(S.w.numpy()).max()), 1), flush=True); V.grab(); pool = ThreadPoolExecutor(8); fut = []; meta = json.load(open(OUTD + "/cards.json")) if os.path.exists(OUTD + "/cards.json") and (fa, fb) != (300, 524) else {}; os.makedirs(OUTD, exist_ok=True); fr = float(frames[0]); mx = 0; LM = wp.zeros((200000,), dtype=wp.vec4); EI = wp.zeros(((ny + 1) // 2, (nz + 1) // 2), dtype=wp.vec2)
for f in frames:
    while fr < f - 1e-6:                    # small steps: never more than ~5 mm of cloth or 1/hz per step
        h = .25 if fr >= HIT + 5 else (.5 if fr >= HIT - 1 else 1.)
        h = min(h, f - fr); dt = tau(fr + h) - tau(fr)
        while dt > S.dt and h > .12: h *= .5; dt = tau(fr + h) - tau(fr)
        if fr + h >= f - 1e-6: V.grab()
        advance(dt, fr + h, h); fr += h; V.sdt = dt
    V.grab(); x = pose(f); wx.assign(x); wp.launch(normals, (ny, nz), [wx, wn])
    # light on the cloth
    cnt = wp.zeros(1, dtype=int); wp.launch(emit_list, V.c.shape, [V.c, wp.vec3(*org), S.dx * V.q, cnt, LM]); ne = min(int(cnt.numpy()[0]), LM.shape[0]); wp.launch(irradiance, EI.shape, [wx, wn, LM, ne, (S.dx * V.q * .8) ** 2, EI]); li = EI.numpy(); a4 = np.zeros((li.shape[1], li.shape[0], 4), np.float32); a4[..., 0] = li[..., 0].T[::-1]; a4[..., 1] = li[..., 1].T[::-1]; a4[..., 3] = 1; fut.append(pool.submit(exr.write, f"{OUTD}/light_{f:04d}.exr", a4, "RGBA"))
    # cards
    E0, M0, L0 = cam(f); fwd = -M0[:, 2]; dc = float((np.array((51.78, 0, 1.7)) - E0) @ fwd); lo, hi = np.array(org) + 2 * q, np.array(org) + (np.array(n) - 2) * q
    if dc > 1.3: b = [max(.05, dc - 1.4), dc - .55, dc - .34, dc - .02, dc + .22, dc + .6]
    else: b = [.045, .11, .19, .30, .45, .65, .95, 1.4]
    b += [b[-1] + 1. * (i + 1) for i in range(NS - len(b))]; cor = np.array([[(lo, hi)[i][0], (lo, hi)[j][1], (lo, hi)[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)]); c = (cor - E0) @ M0; asp = 9 / 16
    if (-c[:, 2]).min() > .1: sx, sy = L0 * c[:, 0] / -c[:, 2], L0 * c[:, 1] / -c[:, 2]; r = [max(-.52, sx.min()), min(.52, sx.max()), max(-.52 * asp, sy.min()), min(.52 * asp, sy.max())]
    else: r = [-.52, .52, -.52 * asp, .52 * asp]
    if r[1] - r[0] < .002 or r[3] - r[2] < .002: continue
    r = [math.floor(r[0] * 480) / 480, math.ceil(r[1] * 480) / 480, math.floor(r[2] * 480) / 480, math.ceil(r[3] * 480) / 480]; wd = WD if dc > 1.3 else WD * 2 // 3; W = max(16, int((r[1] - r[0]) * wd)); H = max(16, int((r[3] - r[2]) * wd)); ey, p0, U, VV, dms = [], [], [], [], []; nb = 1 if dc > 6 else 7
    t3 = QD[TF > f]; tri = np.concatenate((t3[:, [0, 1, 2]], t3[:, [0, 2, 3]])).astype(np.int32); mesh = wp.Mesh(points=wp.array(x.reshape(-1, 3), dtype=wp.vec3), indices=wp.array(tri.ravel(), dtype=int)); dm = wp.zeros((nb, H, W), dtype=F); v3 = lambda a: wp.vec3(*map(float, a))
    SH = CJ[f].get("shutter", .45)
    for s in range(nb):
        E1, M1, L1 = cam(f + ((s + .5) / nb - .5) * SH); P = lambda a, b_: E1 + (M1[:, 0] * a + M1[:, 1] * b_) / L1 - M1[:, 2]; A = P(r[0], r[3]); ey.append(E1); p0.append(A); U.append(P(r[1], r[3]) - A); VV.append(P(r[0], r[2]) - A); (wp.launch(depthmap, (H, W), [mesh.id, v3(E1), v3(A), v3(U[-1]), v3(VV[-1]), W, H, dm[s]]) if f < 483 else dm.fill_(1e6))
    va = lambda a: wp.array([tuple(map(float, z)) for z in a], dtype=wp.vec3); out = wp.zeros((NS, H, W), dtype=wp.vec4); wp.launch(march.packv, V.bv.shape, [S.u, S.v, S.w, getattr(V, "sdt", S.dt) / S.dx, V.bv])
    wp.launch(marchk, (H, W), [V.b, V.b, V.v, V.l, float(V.q), 0., v3(n), v3(org), S.dx, va(ey), va(p0), va(U), va(VV), dm, v3(fwd), wp.array(b, dtype=F), W, H, .6 * max(1, .8 / K), THICK, KF, V.ks, .0, 2 if nb == 1 else 1, 1., .035, out]); a = out.numpy(); mx = max(mx, float(a[..., 0].max())); a = colour(a); used = []
    for k in range(NS):
        if a[k, ..., 3].max() > .003: used.append(k); fut.append(pool.submit(exr.write, f"{OUTD}/f{k}_{f:04d}.exr", a[k], "RGBA"))
        else: fut.append(pool.submit(exr.write, f"{OUTD}/f{k}_{f:04d}.exr", np.zeros((4, 4, 4), np.float32), "RGBA"))
    d = [b[k] + .35 * ((b[k + 1] if k < NS - 1 else b[k] + .5) - b[k]) for k in range(NS)]; meta[str(f)] = dict(d=[round(z, 4) for z in d], r=[round(z, 5) for z in r], used=used)
    if f % 10 == 0 or step > 1: print(f, "dist", round(dc, 2), "card", W, H, "used", used, "fire", round(float(a[..., 0].sum(0).max()), 2), "light", li.max(0).max(0).round(2), "cells lit", ne, "wmax", round(float(np.abs(S.w.numpy()).max()), 1), round(time.time() - tm), "s", flush=True)
    while len([1 for z in fut[-80:] if not z.done()]) > 50: time.sleep(.01)
for k in range(NS): fut.append(pool.submit(exr.write, f"{OUTD}/f{k}_{fa - 1:04d}.exr", np.zeros((4, 4, 4), np.float32), "RGBA"))
[z.result() for z in fut]; json.dump(meta, open(OUTD + "/cards.json", "w")); print("brightest", round(mx, 2), "done", round(time.time() - tm), "s")
