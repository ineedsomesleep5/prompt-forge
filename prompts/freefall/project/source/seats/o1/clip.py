"""Clipping check (seat O1): python seats/o1/clip.py [step 0.5]
Lens = a ball of 25 mm around the near point, against every row (oriented box from kinds.json), the floor and the house limits, for every half frame.
Metal: any distance below 25 mm is a HIT, below 100 mm is listed as near. Crystals: HIT below 4 mm + 10 mm (they may float close, not through)."""
import sys, json, importlib.util
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(ROOT / "common"), str(HERE)]
import freefall_common as fc, camera as cam
st = float(sys.argv[1]) if len(sys.argv) > 1 else .5
state = None; d = None
try:
    sys.path.insert(0, str(ROOT / "seats/o2")); import motion; state = motion.state; T = motion.T; d = {k: np.asarray(T[k]) for k in ("pos", "quat", "scale", "kind")}; K = T["kinds"]
    assert len(state(.5)[0]) == len(d["kind"]); print("with O2's motion,", len(d["kind"]), "rows"); now = len(np.load(ROOT / "layout/pieces.npz")["kind"])
    if now != len(d["kind"]): print("NOTE: O3's table has", now, "rows by now, O2 has not caught up")
except Exception as e:
    print("no O2 motion yet, everything falls rigidly:", repr(e)[:120]); state = None; d = dict(np.load(ROOT / "layout/pieces.npz").items()); K = json.loads((ROOT / "layout/kinds.json").read_text()); K = K if isinstance(K, list) else K["kinds"]
half = np.array([k["half"] for k in K])[d["kind"]] * d["scale"][:, None]; metal = np.array([k["material"] in ("brass", "steel", "sleeve") for k in K])[d["kind"]]; name = np.array([k["name"] for k in K])[d["kind"]]
def dist(p, pos, q, h):
    v = p - pos; w, u = q[:, 0], -q[:, 1:]; t = 2 * np.cross(u, v); l = v + w[:, None] * t + np.cross(u, t)      # into the piece's own axes
    return np.linalg.norm(np.maximum(np.abs(l) - h, 0), axis=1)
hits = {}; n = 0; VF = HERE / "_partverts.npz"; V = dict(np.load(VF)) if VF.exists() else {}       # real shapes of the parts, made by partverts.py
def exact(P, i, pos, q):
    v = V.get(str(name[i]));
    if v is None: return None
    v = v * float(d["scale"][i]); w, u = q[0], q[1:]; t = 2 * np.cross(u, v); return float(np.linalg.norm(v + w * t + np.cross(u, t) + pos - P, axis=1).min())
for f in np.arange(1, 720.01, st):
    P, M, L, foc, _ = cam.at(f); t = float(fc.phys(f))
    if state: pos, q, s = state(t)[:3]; vis = np.asarray(s) > 0
    else:
        if f > 447: break
        pos, q, vis = d["pos"] + np.array([0, 0, float(fc.fall_z(f))]), d["quat"], np.ones(len(half), bool)
    near = np.flatnonzero((np.abs(pos - P).max(1) < .8) & vis); near = near[np.linalg.norm(pos[near] - P, axis=1) < np.linalg.norm(half[near], axis=1) + .11]
    if P[2] < .025: hits.setdefault("FLOOR", []).append((f, P[2]))
    if len(near):
        x = dist(P, pos[near], np.asarray(q)[near], half[near]); n += 1
        for i, e in zip(near, x):
            if metal[i] and e < .10: r = exact(P, i, pos[i], np.asarray(q)[i]); e = e if r is None else r
            if (metal[i] and e < .10) or (not metal[i] and e < .014 + .011): hits.setdefault((int(i), str(name[i]), "metal" if metal[i] else "crystal"), []).append((f, e))
out = []
for k, v in hits.items():
    e = min(x[1] for x in v); f = min(v, key=lambda x: x[1])[0]; lim = .025 if "metal" in k else .014
    out.append((("HIT " if e < lim else "near"), e, f, v[0][0], v[-1][0], k))
out.sort(key=lambda x: (x[0] != "HIT ", x[2]))
for o in out[:60]: print(f"{o[0]} {o[1] * 1000:6.1f} mm at {o[2]:6.1f} (frames {o[3]:.1f}-{o[4]:.1f}) {o[5]}")
print(sum(o[0] == "HIT " for o in out), "hits,", len(out), "in total")
