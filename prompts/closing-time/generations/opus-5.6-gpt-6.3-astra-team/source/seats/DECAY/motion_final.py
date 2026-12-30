"""my own parts in finished frames: contact sheet, and short lived bright specks (motes or fireflies) by difference from the median of 5 neighbours"""
import cv2, numpy as np, sys, os
F = "{{FOLDER}}/frames/final/"; T = "{{FOLDER}}/seats/DECAY/test/"; a, b = int(sys.argv[1]), int(sys.argv[2]); im = {}
g = lambda f: im.setdefault(f, cv2.imread(F + f"f{f:04d}.png")); fr = [f for f in range(a, b + 1) if os.path.exists(F + f"f{f:04d}.png")]
pick = fr[:: max(1, len(fr) // 12)][:12]; cv2.imwrite(T + f"fs_{a}.jpg", np.vstack([np.hstack([cv2.resize(g(f), (640, 360), interpolation=cv2.INTER_AREA) for f in pick[i:i + 3]]) for i in range(0, len(pick) - len(pick) % 3, 3)]), [1, 88])
m = [g(f).mean() for f in fr]; d = np.abs(np.diff(m)); print("mean level", round(min(m), 1), round(max(m), 1), "largest step", round(float(d.max()), 2), "at", fr[int(d.argmax()) + 1])
S = []
for i in range(2, len(fr) - 2, 3):
    G = [cv2.cvtColor(g(f), cv2.COLOR_BGR2GRAY).astype(np.int16) for f in fr[i - 1:i + 2]]; e = G[1] - np.maximum(G[0], G[2]); e = cv2.GaussianBlur(np.clip(e, 0, 255).astype(np.uint8), (3, 3), 0); n, lab, st, c = cv2.connectedComponentsWithStats((e > 22).astype(np.uint8)); S.append((fr[i], n - 1, int(st[1:, 4].max()) if n > 1 else 0))
print("one-frame specks (frame, number, largest px):", S)
