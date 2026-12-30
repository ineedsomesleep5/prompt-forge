"""which flakes are big enough on the screen to show their shape: per frame and class (sharp = size > 1.2 x blur)"""
import sys, numpy as np
src = open("work/WORLD/storm_py.py", encoding="utf8").read().split('print("LENS"')[0]; exec(src)
import glob
fn = max(glob.glob("cache/WORLD/snow_*.npz"), key=os.path.getmtime); D = snow.tune(S, dict(np.load(fn)))
for f in [int(x) for x in sys.argv[1].split(",")]:
    c = S.cam_at(f); o = []
    for nm in ("near", "mid", "far"):
        v = D["near_v"] if nm == "near" else D[nm + "_gv"][D[nm + "_g"]]; X = D[nm + "_p"] + v * S.tw(f) - np.asarray(c.loc); z = X @ c.fwd; k = c.lens / 36; q = (z > .05) & (np.abs(X @ c.right) < z / k / 2) & (np.abs(X @ c.up) < z / k / 2 * 9 / 16) & D[nm + "_keep"]
        w = D[nm + "_s"] / np.maximum(z, .01) * k * 1920; coc = c.lens / 1000 / c.fstop * np.abs(z - c.focus) / np.maximum(z, .01) * (c.lens / 1000) / max(c.focus - c.lens / 1000, .01) / .036 * 1920; w, coc = w[q], coc[q]; o.append(f"{nm} {q.sum()} sharp>4px {((w > 4) & (w > 1.2 * coc)).sum()} >7px {((w > 7) & (w > 1.2 * coc)).sum()} max {w[w > 1.2 * coc].max() if (w > 1.2 * coc).any() else 0:.0f}")
    print(f, "lens %d f/%.1f focus %.2f" % (c.lens, c.fstop, c.focus), " | ".join(o))
r = D["far_s"] / D["far_d"]; print("far size/dist > .0015 .002 .003 .004:", [(int((r > a).sum())) for a in (.0015, .002, .003, .004)], "of", len(r))
