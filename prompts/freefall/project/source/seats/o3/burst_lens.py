"""O3 -> O2: which whole pieces hang near the lens in the frozen burst. No Blender needed.
from burst_lens import targets; L = targets()   -> list of dict(frame, cls, kinds, pos, quat, rho), world metres, quat wxyz of the piece at the picture time.
Every piece is placed in the picture of one moment (`frame`), at a distance from the lens: near 0.36-0.62 m, soft and huge, toward the edges; mid 0.62-1.15 m, readable; far 1.15-2.3 m, sharp (the focus lies there).
python burst_lens.py  -> counts per frame + drawing tests/burst_lens.png"""
import numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
CLS = dict(near=(24, .36, .62, .26, (("drop_l", 5), ("spear200", 3), ("drop_k", 4), ("ball50", 3))),
           mid=(34, .62, 1.15, .27, (("drop_l", 4), ("spear140", 3), ("drop_k", 3), ("ball50", 2), ("drop_m", 2), ("rosette", 1))),
           far=(34, 1.15, 2.30, .28, (("drop_l", 3), ("drop_m", 4), ("spear200", 2), ("spear140", 2), ("ball50", 2), ("ball34", 2))))
F0, F1 = 538, 612; HALF = dict(drop_l=.05, drop_k=.04, spear200=.107, spear140=.077, ball50=.035, drop_m=.032, rosette=.023, ball34=.026)


def quat(R):
    w = np.sqrt(max(0, 1 + R[0, 0] + R[1, 1] + R[2, 2])) / 2
    if w > .05: return np.array([w, (R[2, 1] - R[1, 2]) / 4 / w, (R[0, 2] - R[2, 0]) / 4 / w, (R[1, 0] - R[0, 1]) / 4 / w])
    v, U = np.linalg.eigh(R + R.T); x = U[:, -1]; return np.r_[0, x]


def targets(cam=ROOT / "seats/o1/camera.npz", seed=1880, reach=None):
    """reach(pos) -> bool: may be given by O2 to refuse places no piece can fly to in time."""
    z = np.load(cam); fr, cp, cr, le = z["frame"], z["pos"], z["rot"], z["lens"]; g = np.random.default_rng(seed); on = (fr > 500) & (fr < 625); path = cp[on]; ks = [int(np.argmin(abs(fr - f))) for f in range(F0, F1 + 6, 3)]; out = []

    def screen(P, k): q = (P - cp[k]) @ cr[k]; d = -q[2]; return (q[0] / max(d, 1e-6) * le[k] / 18, q[1] / max(d, 1e-6) * le[k] / 18, d)       # x -1..1, y -.5625...5625
    for cls, (n, r0, r1, gap, kinds) in CLS.items():
        bag = [k for k, w in kinds for _ in range(w)]; got = 0; slots = F0 + 2 + (F1 + 1 - F0) * np.linspace(0, 1, n) ** .72
        for i in range(n):
            best = None; kd = bag[(i * 7) % len(bag)]
            for _ in range(260):
                f = slots[i] + g.normal(0, 2.5); k = int(np.argmin(abs(fr - f))); rho = g.uniform(r0, r1); hl = HALF[kd]; x0, y0 = g.uniform(-.98, .98), g.uniform(-.55, .55); P = cp[k] + cr[k] @ (np.array([x0 * 18 / le[k], y0 * 18 / le[k], -1.0]) * rho)
                if P[2] < .10 + hl or P[2] > 3.4: continue
                if np.linalg.norm(path - P, axis=1).min() < .17 + hl: continue
                if any(np.linalg.norm(P - o["pos"]) < gap for o in out): continue
                if reach is not None and not reach(P): continue
                s = [screen(P, k_) for k_ in ks]; vis = [(x, y, d) for x, y, d in s if d > .14 and abs(x) < 1.02 and abs(y) < .60]
                if len(vis) < 2: continue
                mid_ = sum(1 for x, y, d in vis if hl / d > .045 and np.hypot(x, y * 1.2) < .24 + 1.15 * hl / d)                 # never big in the middle of the picture
                big = max(hl / d for x, y, d in vis); oc = 0.0                                            # keep the others visible: stay off their places on the screen
                for o in out:
                    for (x, y, d), (x2, y2, d2) in zip(s, o["s"]):
                        if min(d, d2) > .14 and abs(x) < 1.1 and abs(x2) < 1.1: oc += np.exp(-((x - x2) ** 2 + (y - y2) ** 2) / .02)
                sc = min(len(vis), 9) * .12 + min(big, .28) * 2.2 - .55 * mid_ - .10 * oc
                if best is None or sc > best[0]: best = (sc, f, P, rho, s, k)
            if best is None: continue
            _, f, P, rho, s, k = best; look = cp[k] - P; look /= np.linalg.norm(look)                       # broad face (-Y of the piece) toward the lens, then turned a little, long axis tumbled
            up = g.normal(size=3); up -= up @ look * look; up /= np.linalg.norm(up); y = -look; x = np.cross(y, up); R = np.stack([x, y, up], 1); t, u = g.normal(0, .38, 2); Rz = np.array([[np.cos(t), -np.sin(t), 0], [np.sin(t), np.cos(t), 0], [0, 0, 1]]); Rx = np.array([[1, 0, 0], [0, np.cos(u), -np.sin(u)], [0, np.sin(u), np.cos(u)]]); R = R @ Rz @ Rx
            out.append(dict(frame=float(f), cls=cls, kinds=[kd] + [q for q, _ in kinds if q != kd], pos=P, quat=quat(R), rho=float(rho), s=s))
    for o in out: o.pop("s")
    return out


if __name__ == "__main__":
    import time
    from PIL import Image, ImageDraw
    t = time.time(); L = targets(); print(len(L), "pieces", {c: sum(o["cls"] == c for o in L) for c in CLS}, round(time.time() - t, 1), "s"); z = np.load(ROOT / "seats/o1/camera.npz"); fr = z["frame"]; P = np.array([o["pos"] for o in L]); path = z["pos"][(fr > 470) & (fr < 625)]
    print("nearest to the lens path", np.linalg.norm(path[:, None] - P[None], axis=2).min().round(3), "| height", P[:, 2].min().round(2), P[:, 2].max().round(2), "| radius", np.hypot(P[:, 0], P[:, 1]).min().round(2), np.hypot(P[:, 0], P[:, 1]).max().round(2))
    W, H = 640, 360; S = Image.new("RGB", (W * 3, H * 3)); COL = dict(near=(255, 190, 90), mid=(200, 230, 255), far=(120, 150, 190))
    for j, f in enumerate((542, 552, 560, 568, 576, 584, 592, 600, 608)):
        k = int(np.argmin(abs(fr - f))); q = (P - z["pos"][k]) @ z["rot"][k]; d = -q[:, 2]; F = z["lens"][k] / 36 * W; im = Image.new("RGB", (W, H), (14, 10, 12)); D = ImageDraw.Draw(im); c = np.zeros(3); c[2] = .9; e = (c - z["pos"][k]) @ z["rot"][k]; D.ellipse([W / 2 + e[0] / -e[2] * F - 4, H / 2 - e[1] / -e[2] * F - 4, W / 2 + e[0] / -e[2] * F + 4, H / 2 - e[1] / -e[2] * F + 4], outline=(255, 60, 60)); cnt = {}
        for i in np.argsort(-d):
            if d[i] < .1: continue
            x, y = W / 2 + q[i, 0] / d[i] * F, H / 2 - q[i, 1] / d[i] * F; r = HALF[L[i]["kinds"][0]] * F / d[i]
            if -r < x < W + r and -r < y < H + r: D.ellipse((x - r, y - r, x + r, y + r), outline=COL[L[i]["cls"]], width=2); cnt[L[i]["cls"]] = cnt.get(L[i]["cls"], 0) + 1
        D.text((6, 4), f"f{f} {cnt}", fill=(255, 255, 255)); S.paste(im, (W * (j % 3), H * (j // 3)))
    S.save(Path(__file__).parent / "tests/burst_lens.png")
