"""Only for the hero wide and what follows: leaves, tile pieces and soaked paper in the ragged water of ground_b.exr. hide_render is keyed, visible from dk.SWAP on (no frame there sees the hall floor)."""
from soup import *
import litter as lt, paper3 as p3, decay as dk, json
MB = np.load(ct.ROOT + "/common/decay_maps/ground_b.npy", mmap_mode="r"); EB = json.load(open(ct.ROOT + "/common/decay_maps/ground_b.json"))
def fb(x, y):
    i = np.clip(((x - EB["x0"]) / (EB["x1"] - EB["x0"]) * EB["w"]).astype(int), 0, EB["w"] - 1); j = np.clip(((y - EB["y0"]) / (EB["y1"] - EB["y0"]) * EB["h"]).astype(int), 0, EB["h"] - 1); return np.asarray(MB[j, i], np.float32)
def build(zones):
    r = np.random.default_rng(793); S = {k: Soup() for k in ("CONC", "ESC", "COURT", "WEST")}
    def drift(z, n, x0, x1, y0, y1, k0=1.0, scale=1.0):
        """leaves that gathered where the water stops, and rafts of them on it"""
        x, y = r.uniform(x0, x1, n), r.uniform(y0, y1, n); d = fb(x, y)[:, 0]; shore = np.exp(-((np.where(d > 0, d / 1.6, d / 1.3)) ** 2)); raft = np.clip(lt.nz(x, y, 1.1, 21) * 6 - 1.0, 0, 1) * (d > 0); lee = np.clip(lt.nz(x, y, .8, 22) * 4 + .35, 0, 1); p = np.clip(k0 * (.75 * shore * lee + .55 * raft), 0, 1)
        q = (r.random(n) < p) & (lt.obst_dist(x, y) > .05); x, y, d = x[q], y[q], d[q]; w = d > -.2; lt.leaves(S[z], x, y, np.where(w, .0006, 0.0), flat=w, wet=w, scale=scale); return len(x)
    n = [drift("CONC", 5200, 19.5, 29.3, -4.6, -1.0), drift("CONC", 5200, 18.5, 29.3, 1.0, 4.7), drift("COURT", 5200, -1.0, 7.3, -5.4, .4, .8), drift("WEST", 1800, -15.0, -10.0, -3.4, .4, .7), drift("ESC", 1500, 30.0, 38.6, 2.2, 5.7, .8)]; print("F leaves", n)
    for k, (x, y, t, sp) in enumerate(((27.3, -2.55, 1, .42), (23.1, 2.15, 1, .40), (21.4, -2.15, 1, .34), (26.6, 2.3, 1, .30))): lt.tile_fall(S["CONC"], x, y, .0004, 700 + k, t, sp, 90)
    for k in range(34):                                                    # soaked sheets at the waterline
        for _ in range(40):
            x, y = r.uniform(19.5, 29.0), r.choice([-1, 1]) * r.uniform(1.4, 4.3); d = float(fb(np.array([x]), np.array([y]))[0, 0])
            if -1.2 < d < 1.0: break
        p3.one(S["CONC"], int(r.choice([0, 1, 2, 6, 7, 8, 11])), x, y, r, True)
    for x, y, s in ((28.3, -2.9, .40), (22.3, 2.4, .34), (25.6, -1.7, .30)): p3.board(S["CONC"], x, y, r, s, wet=True)
    p3.scraps(S["CONC"], 26.4, -2.8, 26, 1.1, r, True); p3.scraps(S["CONC"], 24.6, 2.6, 26, 1.3, r, True)
    import plants; plants.flats(S["ESC"], 4)
    import booth, props as pr; booth.build_into(S["ESC"]); json.dump(pr.REG, open(ct.ROOT + "/seats/DECAY/out/details.json", "w"), indent=0)
    o = p3.OLD.obj("DECAY_strips_old", zones["ESC"])
    if o is not None:
        o.hide_render = False; o.keyframe_insert("hide_render", frame=1); o.hide_render = True; o.keyframe_insert("hide_render", frame=dk.SWAP)
        for c in dk._fcurves(o):
            for q_ in c.keyframe_points: q_.interpolation = "CONSTANT"
    for k, s in S.items():
        o = s.obj(f"DECAY_F_only_{k}", zones[k])
        if o is None: continue
        o.hide_render = True; o.keyframe_insert("hide_render", frame=1); o.hide_render = False; o.keyframe_insert("hide_render", frame=dk.SWAP); print("F set", k, s.tris())
        for c in dk._fcurves(o):
            for p in c.keyframe_points: p.interpolation = "CONSTANT"
