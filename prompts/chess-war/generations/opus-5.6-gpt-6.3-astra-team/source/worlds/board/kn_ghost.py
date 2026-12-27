"""changeovers: is a frame inside a changeover less sharp than its neighbours? sharpness = strength of fine detail outside the board, per frame"""
import sys, os, numpy as np
from PIL import Image
d, p, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); L = None; C = [1483, 1495, 1504, 1511, 1517, 1522, 1528]; rows = []
for f in range(a, b+1):
    q = os.path.join(d, "%s%04d.png" % (p, f))
    if not os.path.exists(q): L = None; continue
    x = np.asarray(Image.open(q).convert("RGB")).astype(float); H, W = x.shape[:2]; g = x.mean(-1); lap = np.abs(4*g[1:-1, 1:-1]-g[:-2, 1:-1]-g[2:, 1:-1]-g[1:-1, :-2]-g[1:-1, 2:]); m = np.ones(lap.shape, bool); m[int(H*.13):int(H*.88), int(W*.12):int(W*.88)] = False
    e = np.abs(x-L).mean() if L is not None else np.nan; rows.append((f, e, lap[m].mean(), x.mean())); L = x
for i, (f, e, s, br) in enumerate(rows): w = min(abs(f-c) for c in C) <= 2; print("%d %s change %5.1f  detail %5.2f  brightness %5.1f" % (f, "HANDOVER" if w else "        ", e, s, br))
