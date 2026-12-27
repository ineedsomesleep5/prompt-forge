"""clearance of the lens, every frame (system python): giants, black army, gown, clouds, gold crowns. Prints the nearest thing per frame range"""
import os, numpy as np, math
from scipy.spatial import cKDTree
H = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(H, "geo"); d = np.load(G+"/cam.npz"); F, P, S = d["F"], d["P"], d["S"]; hit, gal = int(d["hit"]), int(d["gal"]); SQ = 62.222; ROADS, ANSWER = 1246, 1328
def V(n): return np.load(G+"/"+n+".npz")
g1, g2, a, c, cl, jet = (V("gown")["V"], V("gown2")["V"], V("gold_a")["V"], V("gold_c")["V"], V("clouds")["P"], V("gold_b")["V"]); T = {k: cKDTree(v[::3]) for k, v in dict(gown=g1, gown2=g2, gold_a=a, gold_c=c, jet=jet).items()}; TC = cKDTree(cl[:, :2])
giants = [np.array([math.cos(math.radians(90-45*k)), math.sin(math.radians(90-45*k))])*SQ*((3 if k % 2 == 0 else 2*math.sqrt(2))) for k in range(8)]; BURST = [1259+9*k for k in range(8)]; GH, GR = 172, 40; rows = []
for i, f in enumerate(F):
    p = P[i]; r = {}
    if ROADS <= f < 1325:
        L = [math.hypot(max(0, np.linalg.norm(p[:2]-g)-GR), max(0, p[2]-GH)) for q, g in enumerate(giants) if f < BURST[q]]
        if L: r["giant"] = min(L)
    if f <= ROADS+2: r["gown"] = T["gown"].query(p)[0]
    elif f <= hit: r["gown2"] = T["gown2"].query(p)[0]
    if hit+1 <= f < gal:
        for n, k in (("gold_a", 0), ("jet", 1), ("gold_c", 2)): s, w = S[k][i]; q = np.array([p[0]*math.cos(w)+p[1]*math.sin(w), -p[0]*math.sin(w)+p[1]*math.cos(w), p[2]])/s; r[n] = T[n].query(q)[0]*s
    if np.hypot(*p[:2]) < 7000: r["cloud"] = p[2]-cl[TC.query(p[:2])[1], 2]
    if f >= gal and f < 1471: r["gate"] = p[2]
    n = min(r, key=r.get); rows.append((int(f), n, round(float(r[n]), 1)))
print("nearest per 9 frames:", " | ".join("%d %s %.0f" % min(rows[k:k+9], key=lambda x: x[2]) for k in range(0, len(rows), 9))); bad = [x for x in rows if x[2] < 5]; print("TOO NEAR (<5):", bad[:40])
