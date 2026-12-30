"""the roof of TURRET2 (left of the keep, against dark sky) caves in: fountain of sparks, burning rafters sinking through the roof. Event clock = 12 x world time over f505-600 (free cheat: true world time would show 5 hundredths of a second), then slower. -> cache/FIRE/fall/fall.npz + .pc2 (f498..800)"""
import sys, os, json, math, struct, numpy as np; sys.path[:0] = ["core", "work/FIRE"]
import path, fort, ground
F0, F1 = 498, 800; rng = np.random.default_rng(88); X, Y = 141., 25.; Z0 = float(ground.ground_z(X, Y))
def te(f): a = path.tw(min(f, 600)) - path.tw(505); return max(0., 12 * a) + (5 * (path.tw(min(f, 780)) - path.tw(600)) if f > 600 else 0.)
if __name__ == "__main__":
    n = 3000; born = np.concatenate((rng.uniform(-.02, .10, n // 2), rng.gamma(1.6, .16, n - n // 2))); hot = rng.normal(0, 1, (n, 2)); p0 = np.stack((X + rng.normal(0, 1.1, n), Y + np.clip(hot[:, 0], -2, 2) * 1.3 + rng.normal(0, .6, n), Z0 + 7.0 + rng.uniform(-.8, .8, n)), 1); up = rng.lognormal(math.log(15.5), .40, n) * np.exp(-((p0[:, 1] - Y) / 5.) ** 2); v0 = np.stack((rng.normal(-1., 2.4, n), (p0[:, 1] - Y) * 1.7 + rng.normal(0, 2.3, n), np.clip(up, 1.5, 30)), 1); td = rng.uniform(.45, 1.5, n); vt = np.stack((rng.normal(-.6, .5, n), 2.4 + rng.normal(0, .8, n), rng.uniform(-1., 5., n)), 1); sz = np.clip(rng.lognormal(math.log(.085), .5, n), .04, .28); heat = np.clip(rng.uniform(.70, 1.02, n), 0, 1)
    fr = range(F0, F1 + 1); m = 14; tilt = rng.normal(0, .5, (n, 3)); A = np.zeros((len(fr), n * 4 + m * 8, 3), np.float32)
    # rafters: charred, 3-6 m, hinge at the eaves and go down in the middle
    ry = Y + np.linspace(-2.6, 2.6, m) + rng.normal(0, .3, m); ln = rng.uniform(2.2, 3.4, m); wd = rng.uniform(.10, .19, m); sgn = np.where(np.arange(m) % 2 == 0, -1., 1.); lag = rng.uniform(0, .22, m) + .05 * np.abs(ry - Y); w1 = rng.uniform(.8, 2.2, m); yaw = rng.normal(0, .16, m)
    for k, f in enumerate(fr):
        T = te(f); t = np.maximum(T - born, 0); e = (1 - np.exp(-t / td))[:, None] * td[:, None]; p = p0 + vt * t[:, None] + (v0 - vt) * e + np.stack((t * 0, np.sin(t * 5 + p0[:, 0] * 9) * .18 * t, t * 0), 1); v = vt + (v0 - vt) * np.exp(-t / td)[:, None]; d = v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-6); s = np.cross(d, np.array((1., 0, 0)) + tilt * .3); s /= np.linalg.norm(s, axis=1, keepdims=True) + 1e-6; on = (T > born)[:, None] * np.minimum(1, t / .02)[:, None] * np.clip(1.25 - t / (1.1 + td), .15, 1)[:, None]; a = d * (sz * 1.5)[:, None] * on; b = s * (sz * .5)[:, None] * on
        A[k, :n * 4] = np.stack((p - a - b, p + a - b, p + a + b, p - a + b), 1).reshape(-1, 3)
        for i in range(m):
            q = max(0., T - lag[i]); an = .62 - min(1.35, .5 * 9.81 / ln[i] * 1.5 * q * q * .8); dr = min(4.5, .5 * 9.81 * q * q * .55); h = np.array((X + sgn[i] * 2.6, ry[i], Z0 + 6.4 - .25 * dr)); di = np.array((-sgn[i] * math.cos(an) * math.cos(yaw[i]), math.sin(yaw[i]), math.sin(an))); up_ = np.array((sgn[i] * math.sin(an), 0, math.cos(an))); si = np.cross(di, up_); c = []
            for u in (0, ln[i]):
                for (g, j) in ((-1, -1), (1, -1), (1, 1), (-1, 1)): c.append(h + di * u + si * g * wd[i] * .5 + up_ * j * wd[i] * .6)
            A[k, n * 4 + i * 8:n * 4 + i * 8 + 8] = c
    C0 = np.array((60., 0., 1.7), np.float32); A = C0 + (A - C0) * .92          # in front of the castle's flame cards (x 137-144), same place in the picture
    Q = np.arange(n * 4).reshape(-1, 4); b = np.array([(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]); Q = np.concatenate((Q, (np.arange(m)[:, None, None] * 8 + n * 4 + b[None]).reshape(-1, 4))); lc = np.concatenate((np.repeat(rng.uniform(0, 50, (n, 3)), 4, 0), A[0, n * 4:] * 1.7)); os.makedirs("cache/FIRE/fall", exist_ok=True)
    np.savez("cache/FIRE/fall/fall.npz", faces=Q.astype(np.int32), rest=A[-1], heat=np.r_[np.repeat(heat, 4), np.full(m * 8, .62)].astype(np.float32), rim=np.r_[np.ones(n * 4), np.tile([.1] * 4 + [1.] * 4, m)].astype(np.float32), lco=lc.astype(np.float32), F0=F0)
    with open("cache/FIRE/fall/fall.pc2", "wb") as fh: fh.write(b"POINTCACHE2\0" + struct.pack("<iiffi", 1, A.shape[1], float(F0), 1., len(A))); fh.write(A.tobytes())
    print("sparks", n, "te", [round(te(f), 3) for f in (505, 530, 560, 590, 600, 700, 780)], "top z", [round(float(A[f - F0, :n * 4, 2].max() - Z0), 1) for f in (530, 560, 590)], "MB", A.nbytes >> 20)
