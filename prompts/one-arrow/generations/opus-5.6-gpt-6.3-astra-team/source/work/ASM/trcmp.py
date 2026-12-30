"""trcmp.py R01 60 32 16 12 8 : picture difference against the first value (display 0..255, 8 px blocks) + side by side crop where it differs most"""
import sys, numpy as np, cv2, OpenEXR
s, f, V = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
def rd(v):
    with OpenEXR.File(f"work/ASM/tr/{s}_{f:04d}_{v}.exr", separate_channels=True) as e: c = {k: x.pixels for q in e.parts for k, x in q.channels.items()}
    k = sorted([n for n in c if "Combined" in n and n[-2:] in (".R", ".G", ".B")], key=lambda n: "BGR".index(n[-1])); i = np.stack([c[n] for n in k], -1).astype(np.float32); return 255 * np.clip(i / (i + .25) * 1.25, 0, 1) ** .8
A = rd(V[0]); h, w = A.shape[:2]; z = lambda i: cv2.resize(i, (w // 8, h // 8), interpolation=cv2.INTER_AREA); row = []
for v in V[1:]:
    B = rd(v); d = np.abs(z(A) - z(B)).max(-1); y, x = np.unravel_index(d.argmax(), d.shape); print(f"{s} f{f} {V[0]} -> {v}: mean {d.mean():.2f}  99.9% {np.percentile(d, 99.9):.1f}  worst {d.max():.1f} at x {x/d.shape[1]:.2f} y {y/d.shape[0]:.2f}   brightness {z(B).mean()-z(A).mean():+.2f}")
    y0 = int(np.clip(y * 8 - 200, 0, h - 400)); x0 = int(np.clip(x * 8 - 200, 0, w - 400)); row.append(np.hstack([A[y0:y0 + 400, x0:x0 + 400], B[y0:y0 + 400, x0:x0 + 400]]))
cv2.imwrite(f"work/ASM/tr/cmp_{s}_{f:04d}.png", np.vstack(row).clip(0, 255).astype(np.uint8))
