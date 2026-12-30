"""t_set.py SET coarse [t]: quick look at one set"""
import sys, time, cv2, numpy as np; sys.path.insert(0, "work/FIRE"); import sim, march, sets
nm, k = sys.argv[1], float(sys.argv[2]); D = sets.SETS[nm]; q = D["dx"] * k; s = D["sim"]; t0 = time.time()
S = sim.Sim(**{**dict(n=tuple(int(round(a / q / 16)) * 16 for a in D["size"]), dx=q, org=D["org"], caps=D["caps"]), **s, "hz": s["hz"] / min(k, 1.6)}); V = march.State(S, **{**D["st"], "ks": D["st"]["ks"] * k}); T = []
for t in (D["spin"] * .7, D["spin"], D["spin"] + .4 * D["spin"] / 1.5):
    while S.t < t: S.step()
    V.grab(); S.step(); V.grab(); a, b, c = D["size"]; cy = D["org"][1] + b / 2; cz = D["org"][2] + c / 2; di = (145, 2.6 * c)[nm != "GREAT"]
    T.append(march.tone(V.image(S.t, [(-di, 0, (-8., .3 * c)[nm != "GREAT"])], [(0, cy + b / 2, cz + c / 2)], [(0, -b, 0)], [(0, 0, -c)], int(800 * b / c), 800, ss=2, thick=.45), 8)); print(nm, S.n, round(S.t, 2), round(time.time() - t0, 1), "s w", round(float(S.w.numpy().max()), 1), flush=True)
cv2.imwrite(f"stills/FIRE/set_{nm}.png", np.hstack(T))
