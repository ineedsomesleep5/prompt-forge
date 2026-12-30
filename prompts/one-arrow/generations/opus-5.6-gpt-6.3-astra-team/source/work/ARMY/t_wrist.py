"""search better hand places on the shaft for straight wrists (no render)"""
import sys; sys.path[:0] = ['core', 'work/ARMY']; import apose as A, numpy as np, copy, time
t0 = time.time(); r = np.random.default_rng(4)
import re
def cost(P):
    log = []; A.asolve(P, log); v = [tuple(map(float, re.findall(r"wrist (\d+) gap ([\d.]+)", l)[0])) for l in log]; return sum(max(0, w - 22) ** 2 + (g * 25) ** 2 for w, g in v), log
for nm in sys.argv[sys.argv.index("--") + 1:]:
    P = copy.deepcopy(A.APOSES[nm]); c0, l0 = cost(P); best = (c0, P, l0); t1 = time.time()
    while time.time() - t1 < 11:
        Q = copy.deepcopy(best[1]); s = Q["spear"]; k = .6 if r.random() < .3 else 1.
        if s.get("R") is not None: s["R"] = float(np.clip(s["R"] + r.normal(0, .07 * k), -.4, 1.5))
        if s.get("L") is not None: s["L"] = float(np.clip(s["L"] + r.normal(0, .07 * k), -.3, 1.6))
        if s.get("L") is not None and s.get("R") is not None and abs(s["L"] - s["R"]) < .16: continue
        s["p"] = tuple(np.round(np.array(s["p"]) + r.normal(0, .02, 3) * [1, 1, 0], 3)); 
        for e in ("elbowR", "elbowL"): Q[e] = tuple(np.round(np.array(Q[e]) + r.normal(0, .15, 3), 2))
        d0 = np.array(A.APOSES[nm]["spear"]["p"]) - np.array(s["p"])
        if np.abs(d0).max() > .10: continue
        c, l = cost(Q); c += 300 * float(np.abs(d0).sum())
        if c < best[0]: best = (c, Q, l)
    s = best[1]["spear"]; print(nm, l0, "->", best[2], "| p=%s R=%s L=%s elbowR=%s elbowL=%s" % (tuple(map(float, s["p"])), s.get("R") and round(s["R"], 2), s.get("L") and round(s["L"], 2), best[1]["elbowR"], best[1]["elbowL"]), flush=True)
