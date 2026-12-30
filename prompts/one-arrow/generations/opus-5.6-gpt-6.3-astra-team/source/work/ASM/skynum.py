import glob, numpy as np, OpenEXR
for p in sorted(glob.glob("work/ASM/seam/sky_*.exr"), key=lambda p: (p.split("_")[2], p)):
    with OpenEXR.File(p, separate_channels=True) as e: q = {k: v.pixels for t in e.parts for k, v in t.channels.items() if "Combined" in k and k[-1] in "RGB"}
    i = np.minimum(np.stack([q[k] for k in sorted(q, key=lambda k: "BGR".index(k[-1]))], -1).astype("f4"), 2); h, w = i.shape[:2]; T = [i[int(h*y0):int(h*y1), int(w*x0):int(w*x1)].mean((0, 1)) for x0, y0, x1, y1 in ((.02, .8, .3, .98), (.35, .8, .65, .98), (.7, .8, .98, .98), (.3, .0, .7, .1))]
    print(f"{p[17:-4]:22s}", " | ".join(" ".join(f"{v:.4f}" for v in t) for t in T), "mean", np.round(i.mean((0, 1)), 4))
