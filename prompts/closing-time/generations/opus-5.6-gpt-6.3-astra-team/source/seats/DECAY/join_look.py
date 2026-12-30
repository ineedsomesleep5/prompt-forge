"""Join inspector, CPU only. join_look.py <first frame of the right side> [folder] [tag]
Takes up to 3 frames before and 3 after. Every neighbour pair is aligned with dense optical flow; a pixel counts only when it lies outside the
range of the aligned other frame in a small window (so edges and grain do not count). What the join has and the pairs inside both sections do not have is a jump."""
import cv2, numpy as np, sys, os, json
cv2.setNumThreads(4); R = "{{FOLDER}}/"; n = int(sys.argv[1]); F = R + (sys.argv[2] if len(sys.argv) > 2 else "frames/final"); tag = sys.argv[3] if len(sys.argv) > 3 else "j"; out = R + "seats/DECAY/test/joins/"; os.makedirs(out, exist_ok=True)
fr = [f for f in range(n - 3, n + 3) if os.path.exists(f"{F}/f{f:04d}.png")]; assert n - 1 in fr and n in fr, fr
I = {f: cv2.imread(f"{F}/f{f:04d}.png") for f in fr}; h, w = I[n].shape[:2]; K = w / 1920; k3 = lambda s: max(3, int(round(s * K)) | 1)
L = {f: cv2.GaussianBlur(cv2.cvtColor(I[f], cv2.COLOR_BGR2LAB), (0, 0), 2.0 * K + .3).astype(np.float32) for f in fr}; g = {f: cv2.cvtColor(I[f], cv2.COLOR_BGR2GRAY) for f in fr}
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); eq = cv2.createCLAHE(3.0, (8, 8)); ker = np.ones((k3(7), k3(7)), np.uint8)
def pair(a, b):
    fl = D.calc(eq.apply(g[b]), eq.apply(g[a]), None); mx, my = xx + fl[..., 0], yy + fl[..., 1]; W = cv2.remap(L[a], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); ok = ((mx > 2) & (mx < w - 3) & (my > 2) & (my < h - 3)).astype(np.uint8); ok = cv2.erode(ok, np.ones((k3(25), k3(25)), np.uint8))
    lo, hi = cv2.erode(W, ker), cv2.dilate(W, ker); d = np.maximum(np.maximum(L[b] - hi, lo - L[b]), 0); m = d[..., 0] * 1.0 + 1.6 * (d[..., 1] + d[..., 2]); m = cv2.GaussianBlur(m, (0, 0), 3 * K + .3) * ok; q = ok > 0; return m, np.median(fl[q], 0) if q.any() else np.zeros(2), float(cv2.absdiff(L[b], W)[..., 0][q].mean())
P = {(a, b): pair(a, b) for a, b in zip(fr[:-1], fr[1:]) if b == a + 1}; J = P[(n - 1, n)]; oth = [v for k, v in P.items() if k != (n - 1, n)]
print(f"JOIN f{n-1:04d}/f{n:04d} frames {fr}");
for k, v in P.items(): print("  pair", k, "motion px (%.1f, %.1f)" % tuple(v[1]), "left over %.2f" % v[2], "level %.2f -> %.2f" % (L[k[0]][..., 0].mean(), L[k[1]][..., 0].mean()), "pixels out of range %d" % int((v[0] > 6).sum()), "<- JOIN" if k == (n - 1, n) else "")
base = np.max([cv2.dilate(v[0], np.ones((k3(61), k3(61)), np.uint8)) for v in oth], 0) if oth else np.zeros((h, w)); hot = ((J[0] > 5) & (J[0] > 1.6 * base + 1.5)).astype(np.uint8); hot = cv2.dilate(hot, np.ones((k3(21), k3(21)), np.uint8)); c, lab, st, _ = cv2.connectedComponentsWithStats(hot); S = []
for i in range(1, c): x, y, ww, hh, a = st[i]; m = lab == i; S.append((float(J[0][m].sum()), int(x), int(y), int(ww), int(hh), float(J[0][m].max()), float(base[m].max()), int((J[0][m] > 5).sum())))
S.sort(reverse=True); print("  places only the join has:", len(S)); [print("    x %d-%d y %d-%d  strongest %.0f (inside sections %.0f)  pixels %d" % (s[1], s[1] + s[3], s[2], s[2] + s[4], s[5], s[6], s[7])) for s in S[:14]]
def heat(m): return cv2.applyColorMap(np.clip(m * 10, 0, 255).astype(np.uint8), cv2.COLORMAP_INFERNO)
cv2.imwrite(out + f"{tag}{n:04d}_heat.png", cv2.resize(np.hstack([heat(J[0]), heat(np.max([v[0] for v in oth], 0) if oth else J[0] * 0)]), (1920, int(960 * h / w)), interpolation=cv2.INTER_AREA))
rows = []
for s in S[:5]:
    cx, cy = s[1] + s[3] // 2, s[2] + s[4] // 2; H = int(min(max(s[4] * .8, 90 * K), 230 * K)); Wd = int(H * 1.35); x0, y0 = int(np.clip(cx - Wd, 0, w - 2 * Wd)), int(np.clip(cy - H, 0, h - 2 * H)); mv = J[1]; cr = []
    for f in [q for q in (n - 2, n - 1, n, n + 1) if q in I]:
        t = I[f][y0:y0 + 2 * H, x0:x0 + 2 * Wd]; t = cv2.resize(t, (480, 356), interpolation=cv2.INTER_CUBIC); cv2.putText(t, f"f{f} x{x0} y{y0}", (6, 18), 0, .5, (0, 255, 255), 1); cr.append(t)
    rows.append(np.hstack(cr))
if rows: ww = max(r.shape[1] for r in rows); cv2.imwrite(out + f"{tag}{n:04d}_places.png", np.vstack(rows))
json.dump([list(s) for s in S], open(out + f"{tag}{n:04d}.json", "w"))
