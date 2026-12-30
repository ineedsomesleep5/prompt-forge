"""no rendering: predicts f0793 with near_water: real proof + mirror picture resampled with rippled, rough water"""
import os, sys, json; os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
import cv2, numpy as np
f = 793; T = "seats/DECAY/test/"; b = (cv2.imread(f"board/lock/EH/f{f:04d}.png")[..., ::-1] / 255.0).astype(np.float32) ** 2.2; h, w = b.shape[:2]
def ex(p, i): a = cv2.imread(p, -1)[..., [2, 1, 0]]; return cv2.resize(a, (w, h), interpolation=i).astype(np.float32)
mir = np.nan_to_num(ex(f"{T}mirror/mir{f:04d}.exr", cv2.INTER_LINEAR)); pos = ex(f"{T}mirror/pos{f:04d}.exr", cv2.INTER_NEAREST) - 100
e = json.load(open("common/decay_maps/ground_b.json")); fl = np.isfinite(pos).all(-1) & (np.abs(pos[..., 2]) < .02) & (np.abs(pos).sum(-1) > .01)
A = np.load("common/decay_maps/ground_b.npy").astype(np.float32); u = (pos[..., 0] - e["x0"]) / (e["x1"] - e["x0"]) * e["w"] - .5; v = (pos[..., 1] - e["y0"]) / (e["y1"] - e["y0"]) * e["h"] - .5; D = cv2.remap(A, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
wet = np.clip(D[..., 0] / .1, 0, 1) * fl; ss = lambda a, c, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (c - a), 0, 1)); X, Y = pos[..., 0], pos[..., 1]
C = {c["f"]: c for c in json.load(open("common/camera.json"))["frames"]}[f]; q = C["quat"]; W_, x_, y_, z_ = q; R = np.array([[1-2*(y_*y_+z_*z_),2*(x_*y_-W_*z_),2*(x_*z_+W_*y_)],[2*(x_*y_+W_*z_),1-2*(x_*x_+z_*z_),2*(y_*z_-W_*x_)],[2*(x_*z_-W_*y_),2*(y_*z_+W_*x_),1-2*(x_*x_+y_*y_)]]); o = np.array(C["pos"]); K = C["lens"] / 36 * 1920
def fbm(s, seed, octv=2):
    r = np.random.default_rng(seed); out = 0
    for k in range(octv):
        g = r.random((256, 256)).astype(np.float32); g = cv2.GaussianBlur(g, (0, 0), .8); g = (g - g.mean()) / g.std() * .16; sc = s * 2 ** k * 1.35; out = out + cv2.remap(g, ((X * sc) % 255).astype(np.float32), ((Y * sc) % 255).astype(np.float32), cv2.INTER_CUBIC) * .5 ** k
    return out
def rm(img, px, py, bm=cv2.BORDER_REFLECT):
    n = len(px); m = -n % 4096; f = lambda a: np.pad(np.asarray(a, np.float32), (0, m)).reshape(-1, 4096); q = cv2.remap(img, f(px), f(py), cv2.INTER_LINEAR, borderMode=bm); return q.reshape((-1,) + q.shape[2:])[:n]
PURE = []
def predict(slope, blur, x0, x1, N=40):
    near = ss(x0, x1, X) * ss(29.6, 29.2, X) * ss(1.5, 2.2, np.abs(Y)) * fl * (1 - .92 * np.exp(-(((X - 24.75) / .50) ** 2 + ((Y - 3.42) / .50) ** 2) ** 2)) * (1 - .92 * np.exp(-(((X - 22.1) / .75) ** 2 + ((Y + 3.4) / .55) ** 2) ** 2)); idx = np.nonzero((near > .002) & (wet > .02)); P = pos[idx]; nr = near[idx]; vd = P - o; vd /= np.linalg.norm(vd, axis=1)[:, None]
    n1 = fbm(2.3, 1); eps = .02
    def grad():
        g = np.random.default_rng(5); G = g.random((512, 512)).astype(np.float32); G = cv2.GaussianBlur(G, (0, 0), 6); gx, gy = np.gradient(G); s = np.sqrt((gx ** 2 + gy ** 2).mean()); m = lambda a: rm((a / s).astype(np.float32), (P[:, 0] * 48) % 511, (P[:, 1] * 48) % 511); return m(gx), m(gy)
    gx, gy = grad(); un = np.clip(fbm(1.9, 3, 3)[idx] * 2.2 + .5, 0, 1); ro = .006 + nr * (blur[0] + un * (blur[1] - blur[0])); al = ro ** 2; acc = np.zeros((len(P), 3), np.float32); r = np.random.default_rng(9)
    def shot(sx, sy):
        n = np.stack([-sx, -sy, np.ones_like(sx)], 1); n /= np.linalg.norm(n, axis=1)[:, None]; d = vd - 2 * (vd * n).sum(1)[:, None] * n; d[:, 2] = np.maximum(d[:, 2], .02); t = np.minimum(8.9 / d[:, 2], np.where(d[:, 1] > 0, (7 - P[:, 1]) / np.maximum(d[:, 1], 1e-3), (-7 - P[:, 1]) / np.minimum(d[:, 1], -1e-3))); H = P + d * t[:, None]; H[:, 2] *= -1; c = (H - o) @ R; z = -c[:, 2]; px = 960 + c[:, 0] / z * K; py = 540 - c[:, 1] / z * K; return rm(mir, px, py, cv2.BORDER_REPLICATE)
    for k in range(N): u1, ph = r.random(len(P)), r.random(len(P)) * 6.283; tn = al * np.sqrt(u1 / (1 - u1 + 1e-4)); acc += np.minimum(shot(gx * slope * nr + tn * np.cos(ph), gy * slope * nr + tn * np.sin(ph)), 6)
    acc /= N; old = np.minimum(shot(gx * 0, gy * 0), 6); c = np.abs(vd[:, 2]); F = (.03 + .97 * (1 - c) ** 5)[:, None]; B = b[idx]; full = (wet[idx] > .95); a = (F * old)[full].sum(1); bb = B[full].sum(1); g = np.cov(a, bb)[0, 1] / a.var(); out = b.copy(); out[idx] = np.clip(B + g * F * (acc - old) * wet[idx][:, None], 0.0, 1); po = np.zeros_like(b); po[idx] = 3.2 * F * old * wet[idx][:, None]; pn = np.zeros_like(b); pn[idx] = 3.2 * F * acc * wet[idx][:, None]; PURE.append([(np.clip(q, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[..., ::-1] for q in (po, pn)]); print("gain", round(float(g), 2), "corr", round(float(np.corrcoef(a, bb)[0, 1]), 2), "pixels", len(P)); return (np.clip(out, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[..., ::-1]
a = (b ** (1 / 2.2) * 255).astype(np.uint8)[..., ::-1]; n = predict(.0088, (.08, .18), 21.0, 24.4); n2 = predict(.0088, (.05, .14), 21.0, 24.4); cv2.imwrite(T + "sim_full.png", n)
cr = lambda q: np.hstack([q[760:1080, 560:920], q[760:1080, 1120:1480]]); cv2.imwrite(T + "sim_near.png", cv2.resize(np.vstack([cr(a)[90:], cr(n)[90:], cr(n2)[90:]]), None, fx=1.8, fy=1.8, interpolation=3))
cv2.imwrite(T + "sim_pure.png", cv2.resize(np.vstack([cr(PURE[0][0])[60:], cr(PURE[0][1])[60:], cr(PURE[1][1])[60:]]), None, fx=1.8, fy=1.8, interpolation=3))
