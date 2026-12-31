"""O2: everything that makes a sound, for A3 -> events.json. frame = film frame (fractional), x y z = world metres, strength 0..1 inside its kind, t = physical seconds."""
import json, numpy as np
from scipy.ndimage import gaussian_filter1d
from table import *
import motion, hero as he
T = load(); FR = np.arange(1, 720.01, .05); PH = fc.phys(FR); fof = lambda t: float(np.interp(t, PH, FR)); ev = []; r = lambda v, n=3: round(float(v), n)
def add(kind, t, s, p=(0, 0, 0), **k): ev.append(dict(frame=r(fof(t), 2), t=r(t, 5), kind=kind, strength=r(np.clip(s, 0, 1)), x=r(p[0]), y=r(p[1]), z=r(p[2]), **k))
for f, s in ((63, .5), (74, .7), (85, .8)): add("wire_parts", float(fc.phys(f)), s, (0, 0, 16.7))
add("last_wire_snaps", 0., 1, (0, 0, 16.7))
f = np.load(cdir("fall") / "fall.npz")
if "fx_t" in f.files: t = float(f["fx_t"]); p = motion.state(t)[0][int(f["fx_row"])]; add("touch", t, .8, p, note="two drops touch near the lens, one loses its corner, splinters drift along")
add("shudder", float(fc.phys(245)), .6, note="the breath of real time: strands and lamps shudder from 232 to 261, strongest at 245"); pw = np.load(cdir("power") / "power.npz"); add("power_cable_tears", float(pw["tear"]), 1, (.1, .09, 5.6))
B = np.load(cdir("burst") / "burst.npz"); M = np.load(cdir("metal") / "metal.npz"); th = fc.T_HIT
add("ball_hits_floor", th, 1, (0, 0, .11)); add("ball_shatters", th + .0004, 1, (0, 0, .05)); add("ball_bursts_sideways", th + .0045, .9)
mt, N, tier = M["t"], M["nodes"].astype(float), M["tier"]; tu = np.arange(th, mt[-1], .001); i = np.clip(np.searchsorted(mt, tu, side="right") - 1, 0, len(mt) - 2); w = ((tu - mt[i]) / (mt[i + 1] - mt[i]))[:, None]; peaks = {}
for k, nm, ms in ((0, "ring_A_and_bowl", 1.), (1, "ring_B", .7), (2, "ring_C", .5), (3, "crown_ring", .35)):
    c = N[:, tier == k].mean(1); C = c[i] * (1 - w) + c[i + 1] * w
    for a, b, sg, hit in ((th + .02, th + .24, 6, True), (th + .28, th + 2.6, 14, False)):
        V = gaussian_filter1d(np.gradient(C, .001, axis=0), sg, axis=0); A = np.linalg.norm(np.gradient(V, .001, axis=0) + np.array([0, 0, 9.81]), axis=1); A[(tu < a) | (tu > b)] = 0; got = 0
        for _ in range(1 if hit else 4):
            j = int(A.argmax()); dv = A[max(j - 2 * sg, 0):j + 2 * sg].sum() * .001
            if dv < (.5 if not hit else 0): break
            add(nm + ("_lands" if hit else "_clatters"), tu[j], ms * min(dv / (12 if hit else 6), 1), C[j], dv=r(dv, 2)); A[abs(tu - tu[j]) < .09] = 0
import metal; L_ = np.interp(tu - th, metal._t, metal.LEAN); dL = np.gradient(gaussian_filter1d(L_, 8), .001); late = tu > th + .35; j = int(np.argmin(np.where(late, np.gradient(gaussian_filter1d(dL, 8), .001), 0))); add("frame_tips_over_and_hits", tu[j], .8, (metal.TIP * 1.6).tolist() if hasattr(metal.TIP, "tolist") else (1.6, .3, .2)); add("frame_rocks", th + .287, .4)
for k, t in enumerate(B["lamp_t"]): add("lamp_dies", float(t), .5 if k < 60 else .3, motion.state(float(t))[0][int(np.flatnonzero(T["lamp"] == k)[0])], lamp=k)
# glass: how much of it breaks or lands in each half frame
L = T["loose"]; ts = B["launch"][:len(L)]; p1 = f["x"]; edges = np.arange(446, 721, .5); mass = T["mass"][L]; fl = np.interp(ts, PH, FR); b1 = np.histogram(fl, edges, weights=mass)[0]; n1 = np.histogram(fl, edges)[0]; x1 = np.histogram(fl, edges, weights=mass * p1[:, 0])[0] / np.maximum(b1, 1e-9)
E = B["ev"]; fe = np.interp(E[:, 0], PH, FR); b2 = np.histogram(fe, edges, weights=E[:, 2])[0]; n2 = np.histogram(fe, edges)[0]; x2 = np.histogram(fe, edges, weights=E[:, 1] * E[:, 2])[0] / np.maximum(b2, 1e-9)
curve = dict(frame=[r(e, 1) for e in edges[:-1]], breaking_kg=[r(v) for v in b1], breaking_n=n1.tolist(), breaking_x=[r(v, 2) for v in x1], landing_kg_m_s=[r(v) for v in b2], landing_n=n2.tolist(), landing_x=[r(v, 2) for v in x2])
o = np.argsort(-E[:, 2]); used = []
for j in o:                          # the 160 heaviest single landings, not two within 15 ms
    if len(used) >= 160: break
    if fe[j] < 640 and len(used) > 90: continue
    if all(abs(E[j, 0] - u) > .015 for u in used): used.append(E[j, 0]); add("big_crystal_lands", E[j, 0], (E[j, 2] / E[o[0], 2]) ** .5, (E[j, 1], 0, 0))
q = np.flatnonzero(fe > 688); last = []
for j in q[np.argsort(-E[q, 2])]:
    if len(last) < 4 and all(abs(E[j, 0] - u) > .12 for u in last): last.append(E[j, 0]); add("late_tick", E[j, 0], .15, (E[j, 1], 0, 0))
for k, (t, p) in enumerate(zip(he.TT, he.PP)): add("hero_bounce", float(t), [1, .7, .45, .25, .2][k], (*p, 0), n=k + 1)
add("hero_skid_and_spin_starts", float(he.TT[-1]), .4, (*he.PP[-1], 0)); add("hero_stops", float(he.T1), .3, (*he.END, 0), note="spins like a coin until here, faster and faster wobble, then still"); 
ev.sort(key=lambda e: e["t"]); json.dump(dict(made=time.strftime("%H:%M:%S"), cache=cur(), frame_rule="frame 1 = film second 0, fractional frames", events=ev, per_half_frame=curve), open(H / "events.json", "w"), indent=0)
import collections; print(len(ev), collections.Counter(e["kind"] for e in ev)); [print(e["frame"], e["kind"], e["strength"], e["x"], e.get("dv", "")) for e in ev if e["kind"] not in ("lamp_dies", "big_crystal_lands")]
