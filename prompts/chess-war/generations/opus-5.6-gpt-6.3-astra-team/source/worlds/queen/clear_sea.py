"""distance lens to the new cloud skins (near tiles, towers, heads), every frame. Same numbers and random sequence as cloudsea() in qn_kit.py"""
import os, math, random, numpy as np
from scipy.spatial import cKDTree
H = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(H, "geo"); d = np.load(G+"/cam.npz"); F, C = d["F"], d["P"]; TAU = 2*math.pi
K = {s: np.load(G+"/sk_%s.npz" % s)["P"] for s in ("sea", "tower_a", "tower_b", "bank")}; TR = {s: cKDTree(p) for s, p in K.items()}; best = np.full(len(F), 1e9); who = [""]*len(F)
def test(n, s, x, y, z, k, mir=False, sz=1.):
    global best
    q = (C-np.array([x, y, z]))/np.array([-k if mir else k, k, k*sz]); r = TR[s].query(q)[0]*k*min(1, sz)
    for i in np.nonzero(r < best)[0]: best[i] = r[i]; who[i] = n
drop = lambda x, y: -(math.hypot(x, y)/7600)**2*520; g = random.Random(4); t = 430.
for i in range(-3, 4):
    for j in range(-3, 4):
        x, y = i*t+60, j*t-40
        if math.hypot(x, y) < 1330: test("sea", "sea", x, y, -27-t*.105, t)
for q, (x, y, s, sd) in enumerate([(-1500, 1750, 760, 1), (1750, 1500, 900, 2), (2700, 2500, 1300, 1), (-2900, 2300, 1400, 2), (-1900, -300, 800, 1), (1700, -900, 900, 2), (400, -2300, 1000, 1), (-1300, -1900, 900, 2)]): test("tower%d" % q, ("tower_a", "tower_b")[sd-1], x, y, -90+drop(x, y), s, q % 3 == 0)
for q in range(44):
    while True:
        a = g.uniform(0, TAU); r = g.uniform(330, 1500); d8 = abs((math.degrees(a) % 45)-22.5)
        if d8 < 13.5 and abs(((math.degrees(a)-90+180) % 360)-180) > 26: break
    s = g.uniform(90, 230)*(.55+r/1100); r = r*1.35 if q == 24 else r; z = -44-s*g.uniform(.10, .26); m = g.random() < .5; sz = g.uniform(.6, .95) if q % 2 == 0 else .75; test("head%d" % q, ("bank", "tower_b", "bank", "tower_a")[q % 4], r*math.cos(a), r*math.sin(a), z, s*(1.5 if q % 2 == 0 else .8), m, sz)
print("nearest cloud per 12 frames:", " | ".join("%d %s %.0f" % (F[k+int(np.argmin(best[k:k+12]))], who[k+int(np.argmin(best[k:k+12]))], best[k:k+12].min()) for k in range(0, len(F), 12))); print("TOO NEAR (<8):", [(int(F[i]), who[i], round(float(best[i]), 1)) for i in np.nonzero(best < 8)[0]][:40])
