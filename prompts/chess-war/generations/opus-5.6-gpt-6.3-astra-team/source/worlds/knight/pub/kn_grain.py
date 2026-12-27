"""no grain of powder may become a ball in front of the lens: radius in the picture (1080x1350) over all frames, too big ones are taken out (r = 0). kn_grain.py [write]"""
import numpy as np, sys, os
WR = "write" in sys.argv; sys.argv = sys.argv[:1]
import kn_cam, kn_sim
w = np.array(kn_sim.WARP); KF = [k[0] for k in kn_cam.KEYS]; KL = [k[3] for k in kn_cam.KEYS]
for n, k, warp, lim, a, b in (("specks", .045, True, 5.5, 480, 690), ("s_drops", .02, True, 7., 621, 690), ("crystals", .001, False, 5.5, 421, 690)):
    path = os.path.join("work", n+".npz"); D = dict(np.load(path)); big = np.zeros(len(D["b"])); at = np.zeros(len(big))
    for f in np.arange(a, b+1):
        c, l = kn_cam.where(f); F = l-c; F /= np.linalg.norm(F); R = np.cross(F, [0, 0, 1]); R /= np.linalg.norm(R); U = np.cross(R, F); ln = np.interp(f, KF, KL); T = f if (not warp or f < 600) else np.interp(f, w[:, 0], w[:, 1])
        age = T-D["b"]; on = np.nonzero((age > 0) & (age < D["l"]) & (D["r"] > 0))[0]; t = np.minimum(np.maximum(age[on], 0), D["tl"][on]); d = (1-np.exp(-k*t))/k; p = D["p"][on]+D["v"][on]*d[:, None]; p[:, 2] -= .5*D["gr"][on]*t*t; q = p-c; z = q@F; ok = z > .02; px = np.where(ok, D["r"][on]/np.maximum(z, .02)*ln/36*1350, 0); x, y = q@R/np.maximum(z, .02)*ln/36*1350, q@U/np.maximum(z, .02)*ln/36*1350; inn = ok & (np.abs(x) < 540+px) & (np.abs(y) < 675+px); px = np.where(inn, px, 0); up = px > big[on]; big[on[up]] = px[up]; at[on[up]] = f
    bad = big > lim; print(n, "of", len(big), "seen", int((big > 0).sum()), "too big", int(bad.sum()), "radius px percentiles 50/90/99/max", np.percentile(big[big > 0], [50, 90, 99, 100]).round(1), "worst at frames", sorted(set(at[bad].astype(int)))[:60])
    if WR: D["r"] = np.where(bad, 0, D["r"]).astype(D["r"].dtype); np.savez(path, **D)
