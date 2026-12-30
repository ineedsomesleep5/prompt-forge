"""falling snow of B1/B2 without Blender: numbers and a sketch over graded stills.  b1_py.py out.jpg f,f,f"""
import sys, numpy as np
src = open("work/WORLD/storm_py.py", encoding="utf8").read().split('print("LENS"')[0]; exec(src)
import glob, cv2
OUT = sys.argv[1]; FR = [int(x) for x in sys.argv[2].split(",")]
fn = max(glob.glob("cache/WORLD/snow_*.npz"), key=os.path.getmtime); D0 = dict(np.load(fn)); D1 = snow.tune(S, D0); T = []
def pick(D, f, tuned):
    c = S.cam_at(f); o = []
    for nm in ("near", "mid", "far"):
        v = D["near_v"] if nm == "near" else D[nm + "_gv"][D[nm + "_g"]]; X = D[nm + "_p"] + v * S.tw(f) - np.asarray(c.loc); z = X @ c.fwd; k = c.lens / 36
        x = .5 + (X @ c.right) / np.maximum(z, .01) * k; y = .5 - (X @ c.up) / np.maximum(z, .01) * k * 16 / 9; q = (z > .05) & (x > -.02) & (x < 1.02) & (y > -.02) & (y < 1.02)
        if tuned: q &= D[nm + "_keep"]
        A = c.lens / 1000 / c.fstop; coc = A * np.abs(z - c.focus) / np.maximum(z, .01) * (c.lens / 1000) / max(c.focus - c.lens / 1000, .01) / .036; o.append(np.column_stack([x, y, z, D[nm + "_s"] / np.maximum(z, .01) * k, coc])[q])
    return np.concatenate(o)
for f in FR:
    c = S.cam_at(f)
    for tag, D in (("raw", D0), ("tuned", D1)):
        q = pick(D, f, tag == "tuned"); w = q[:, 3] * 1920; vis = w ** 2 / (w ** 2 + (q[:, 4] * 1920) ** 2)          # how much of its brightness is left after the blur
        print(f, tag, "focus %.2f f/%.1f lens %d" % (c.focus, c.fstop, c.lens), "all", len(q), "| >1px", (w > 1).sum(), ">3px", (w > 3).sum(), ">8px", (w > 8).sum(), ">20px", (w > 20).sum(), "| clear", ((vis > .15) & (w > 2)).sum(), "biggest", np.round(np.sort(w)[-3:]))
    P = f"stills/ASM/F_bfix_{f:04d}.png"; W, H = 960, 540; im = cv2.resize(cv2.imread(P), (W, H)).astype(np.float32) / 255 if os.path.exists(P) else np.full((H, W, 3), .08, np.float32)
    for x, y, z, s, co in q:
        if s * W < .4 and co * W > 3: continue
        r = max(.5, .5 * np.hypot(s, co) * W); a = min(1., (s * W) ** 2 / (4 * r * r)) * .8
        if a < .02: continue
        rr = int(r + 2); cx, cy = int(x * W), int(y * H); x0, x1, y0, y1 = max(0, cx - rr), min(W, cx + rr + 1), max(0, cy - rr), min(H, cy + rr + 1)
        if x1 <= x0 or y1 <= y0: continue
        gy, gx = np.mgrid[y0:y1, x0:x1]; b = np.clip(r + .5 - np.hypot(gx - x * W, gy - y * H), 0, 1)[..., None]; im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - a * b) + a * b * np.array((1.1, .9, .7), np.float32)
    T.append((np.clip(im, 0, 1) * 255).astype(np.uint8))
while len(T) % 2: T.append(T[-1] * 0)
cv2.imwrite(OUT, np.vstack([np.hstack(T[i:i + 2]) for i in range(0, len(T), 2)]), [1, 90])
