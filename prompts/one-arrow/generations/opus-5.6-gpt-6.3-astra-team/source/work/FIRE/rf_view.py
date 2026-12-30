"""rf_view.py TAG FRAMES CROP: grade a full size crop as part of its whole frame, stack -> tmp/fire_TAG.png ; prints linear values over the roof"""
import sys, numpy as np, cv2; sys.path[:0] = ["post"]; import grade as G
tag, fr, cr = sys.argv[1], [int(x) for x in sys.argv[2].split(",")], [float(x) for x in sys.argv[3].split(",")]; out = []
for f in fr:
    rgb, m = G.read(f"stills/FIRE/F_{tag}_{f:04d}.exr"); h, w = rgb.shape[:2]; x0, y0 = round(cr[0] * 1920), round(cr[1] * 1080); A = np.zeros((1080, 1920, 3), np.float32) + np.median(rgb.reshape(-1, 3), 0); A[y0:y0 + h, x0:x0 + w] = rgb
    if m is not None: B = np.zeros((1080, 1920, *m.shape[2:]), np.float32) + np.median(m.reshape(-1, *m.shape[2:]), 0); B[y0:y0 + h, x0:x0 + w] = m
    o = G.grade(A, B if m is not None else None, f); o = (o / 257).astype(np.uint8) if o.dtype == np.uint16 else o; c = o[y0:y0 + h, x0:x0 + w].copy(); cv2.imwrite(f"stills/FIRE/F_{tag}_{f:04d}.png", c); cv2.putText(c, f"{f}", (8, h - 12), 0, .8, (0, 255, 255), 2); out.append(c)
    q = rgb.reshape(-1, 3); print(f, "p99.9", np.percentile(q, 99.9, 0).round(2), "white px", int((c.min(2) > 235).sum()))
out += [out[0] * 0] * (len(out) % 2); cv2.imwrite(f"tmp/fire_{tag}.png", np.vstack([np.hstack(out[i:i + 2]) for i in range(0, len(out), 2)]))
