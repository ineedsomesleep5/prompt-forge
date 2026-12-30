"""python work/ASM/flicker.py NAME=folder/F_tag_%04d.exr:f0-f1 ...   noise that CHANGES from frame to frame, after moving the previous frame onto the next one (optical flow).
Lower = calmer picture in motion. 'detail' = fine structure that is left (a denoiser that smears scores low here too). Values in 1/1000 after a filmic curve."""
import sys, os, numpy as np
import cv2, OpenEXR
def load(p):
    if p.endswith("png"): return cv2.imread(p).astype(np.float32) / 255
    with OpenEXR.File(p, separate_channels=True) as e: c = {k: v.pixels for q in e.parts for k, v in q.channels.items() if "Combined" in k and k[-1] in "RGB"}
    a = np.nan_to_num(np.stack([c[next(k for k in c if k[-1] == x)] for x in "BGR"], -1).astype(np.float32), posinf=60); return (a / (a + .25))
for a in sys.argv[1:]:
    n, r = a.split("=", 1); pat, r = r.rsplit(":", 1); lo, hi = map(int, r.split("-")); prev = None; D = []; K = []
    for f in range(lo, hi + 1):
        i = load(pat % f); g = (np.clip(i.mean(-1), 0, 1) * 255).astype(np.uint8)
        if prev is not None:
            pi, pg = prev; fl = cv2.calcOpticalFlowFarneback(g, pg, None, .5, 4, 21, 3, 7, 1.5, 0); h, w = g.shape; X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); m = cv2.remap(pi, X + fl[..., 0], Y + fl[..., 1], cv2.INTER_LINEAR)
            d = np.abs(i - m).mean(-1); d = cv2.blur(d, (5, 5)); D.append(np.median(d) * 1000); K.append(np.percentile(d, 90) * 1000)
        prev = (i, g)
    l = i.mean(-1); print(f"{n:22s} flicker median {np.mean(D):6.2f}  p90 {np.mean(K):6.2f}   detail {np.abs(l - cv2.GaussianBlur(l, (0, 0), 1.2)).mean()*1000:6.2f}")
