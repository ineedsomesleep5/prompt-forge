"""O3: builds seats/o3/parts.blend, layout/pieces.npz, layout/kinds.json, layout/hero.json. Run: blender -b --factory-startup --python make.py"""
import os, sys, json, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import numpy as np
from geo import *
import kinds as KM
from kinds import *

STAGE = os.path.join(HERE, "stage"); os.makedirs(STAGE, exist_ok=True)      # publish.sh copies it to layout/ and parts.blend
T0 = time.time(); rng = np.random.default_rng(1880)
TIERS = dict(A=dict(R=2.10, z=1.35, arms=8, segs=4, n=48, lamps=24, tier=1), B=dict(R=1.50, z=2.20, arms=6, segs=4, n=32, lamps=16, tier=2),
             C=dict(R=.95, z=3.00, arms=4, segs=3, n=24, lamps=12, tier=3), D=dict(R=.50, z=3.80, arms=4, segs=3, n=24, lamps=8, tier=4))

# ---------------------------------------------------------------- the lane (O1): angle and radius at a height
LANE = [(4.75, 0, -.42), (4.3, 0, -.40), (3.8, 0, -.27), (3.0, 0, -.45), (2.2, 0, -.62), (1.5, 0, -.74), (1.05, 0, -.74), (.7, 0, -.60), (.4, 0, -.42), (.11, 0, -.33), (-.4, 0, -.35)]
LANE = np.array([(x, y, z) for z, x, y in LANE])
lj = os.path.join(ROOT, "layout", "lane.json")
if os.path.exists(lj):
    try:
        j = json.load(open(lj)); q = j if isinstance(j, list) else j.get("points") or j.get("lane") or next(v for v in j.values() if isinstance(v, list) and len(v) > 2)
        q = np.array([[p["x"], p["y"], p["z"]] if isinstance(p, dict) else p[:3] for p in q], float); LANE = q; print("lane.json used", len(q))
    except Exception as e:
        print("LANE.JSON NOT READ:", e)
_i = np.argsort(LANE[:, 2])


UPN = int(np.argmax(LANE[:, 2]))                                  # up to here the camera climbs, before the snap
def densify(P): return np.concatenate([np.linspace(P[i], P[i + 1], 2, endpoint=False) for i in range(len(P) - 1)] + [P[-1:]])
LANE_ALL = densify(LANE); LANE_UP = densify(LANE[:UPN + 1])


def arm_world(P, a):
    """Points of an arm (X sideways, Y outward, Z up) for the arm at angle a."""
    P = np.atleast_2d(P); return np.stack([P[:, 0] * math.sin(a) + P[:, 1] * math.cos(a), -P[:, 0] * math.cos(a) + P[:, 1] * math.sin(a), P[:, 2]], 1)


def lane_dist(P, L=None):
    P = np.atleast_2d(P); L = LANE_ALL if L is None else L
    return np.concatenate([np.linalg.norm(P[i:i + 400, None] - L[None], axis=2).min(1) for i in range(0, len(P), 400)])


def best_phase(P, n):
    """Turn of a ring's n arms that keeps them farthest from the lane."""
    return max((float(lane_dist(np.concatenate([arm_world(P, ph + 2 * math.pi * i / n) for i in range(n)])).min()), ph) for ph in np.linspace(0, 2 * math.pi / n, 72, endpoint=False))


def lane_at(z):
    return np.array([np.interp(z, LANE[_i, 2], LANE[_i, k]) for k in (0, 1)])


# pin.json keeps the published arm angles and strand list, so that small lane changes do not move the table (RELANE=1 finds them again)
PIN = {} if os.environ.get("RELANE") or not os.path.exists(os.path.join(HERE, "pin.json")) else json.load(open(os.path.join(HERE, "pin.json")))
HERO = json.load(open(os.path.join(ROOT, "layout", "hero.json")))
# ---------------------------------------------------------------- kinds
exec(open(os.path.join(HERE, "kinds_list.py")).read())

# ---------------------------------------------------------------- rows
ROW = dict(kind=[], pos=[], quat=[], scale=[], strand=[], idx=[], tier=[], lamp=[], parent=[])
names = list(K); KI = {n: i for i, n in enumerate(names)}
STR = dict(top=[], bot=[], a=[], b=[], tier=[], what=[])
UP = np.array([0, 0, 1.0])


def er(a):
    return np.array([math.cos(a), math.sin(a), 0.0])


def frame(a, tilt=0.0):
    """Y = radial at angle a, Z = up; tilt leans the top outward."""
    y = er(a); z = UP * math.cos(tilt) + y * math.sin(tilt); y2 = y * math.cos(tilt) - UP * math.sin(tilt)
    return np.stack([np.cross(y2, z), y2, z], 1)


def add(k, pos, m, scale=1.0, strand=-1, idx=0, tier=0, lamp=-1, parent=-1):
    r = ROW; r["kind"].append(KI[k]); r["pos"].append(np.asarray(pos, float)); r["quat"].append(quat(m[:, 0], m[:, 1], m[:, 2]))
    r["scale"].append(scale); r["strand"].append(strand); r["idx"].append(idx); r["tier"].append(tier); r["lamp"].append(lamp); r["parent"].append(parent)
    return len(r["kind"]) - 1


def pitch(k):
    return K[k]["top"] - K[k]["bot"]


def lay(p0, p1, seq, tier, what, twist=.22, a=0, b=0, L=None):
    """One strand. seq = [(kind, scale)] from the top. p1 None = hangs free. L = exact length: beads are scaled a hair to fit."""
    if not seq:
        return
    tot = sum(pitch(k) * s for k, s in seq); f = 1.0 if L is None else L / tot
    sid = len(STR["top"]); STR["top"].append(1); STR["bot"].append(0 if p1 is None else 1); STR["a"].append(a); STR["b"].append(b)
    STR["tier"].append(tier); STR["what"].append(what)
    p0 = np.asarray(p0, float)
    c = Catenary(p0, p0 - UP * tot * f if p1 is None else p1, tot * f); s = 0.0
    for i, (k, sc) in enumerate(seq):
        sc *= f; h = K[k]["top"] * sc; q, t = c.at(s + h); s += pitch(k) * sc
        out = np.array([q[0], q[1], 0.0]); out = out / max(np.linalg.norm(out), 1e-9)
        z = -t; y = out - z * (out @ z); y /= np.linalg.norm(y); w = rng.normal(0, twist)
        x = np.cross(y, z); y = y * math.cos(w) + x * math.sin(w); x = np.cross(y, z)
        add(k, q, np.stack([x, y, z], 1), sc, sid, i, tier)
    return sid


def fill(L, fn):
    """Beads for a strand of length L. fn(u, i) = (kind, scale) at the fraction u, bead number i."""
    out, s = [], 0.0
    while s < L:
        k, sc = fn(min(s / L, 1), len(out)); d = pitch(k) * sc
        if s + d / 2 > L:
            break
        out.append((k, sc)); s += d
    return out


def swag(p0, p1, slack, fn, tier, what, **kw):
    L = float(np.linalg.norm(np.asarray(p1) - np.asarray(p0))) * (1 + slack)
    return lay(p0, p1, fill(L, fn), tier, what, L=L, **kw)


exec(open(os.path.join(HERE, "layout_rows.py")).read())
# ---- drop hanging strands that block the camera before the snap, or stand between the lens and the hero ----
P_ = np.array(ROW["pos"]); s_ = np.array(ROW["strand"]); hero_s = s_[ROW["kind"].index(KI["hero_drop"])]
hs_ = np.array([max(K[names[k]]["half"][:2]) for k in ROW["kind"]]) * np.array(ROW["scale"])
dl = np.array([np.linalg.norm(LANE_UP - p, axis=1).min() for p in P_]) - hs_
cam = np.array(HERO["cam_first"]); ax = np.array(HERO["hang"]) - cam; D0 = np.linalg.norm(ax); ax /= D0
al = (P_ - cam) @ ax; off = np.linalg.norm(P_ - cam - al[:, None] * ax, axis=1) - hs_
front = (al > -.05) & (al < D0 + .03) & (off < .02 + .42 * np.maximum(al, 0) * (al < D0 - .05) + .012)
right = (np.abs(P_[:, 1] - HERO["hang"][1]) < .09) & (P_[:, 0] > 0) & (P_[:, 0] - hs_ < .16) & (np.abs(P_[:, 2] - HERO["hang"][2]) < .13)
behind = (al >= D0 + .015) & (al < D0 + .16) & (np.abs(P_[:, 0] + .012) - hs_ < .026) & (P_[:, 2] < 2.9)
kill = set(s_[(s_ >= 0) & (s_ != hero_s) & ((dl < .055) | front | right | behind)].tolist())
if "kill" in PIN: print("lane would take out", len(kill), "| pinned", len(PIN["kill"]), "| new ones", len(kill - set(PIN["kill"]))); kill = set(PIN["kill"])
json.dump(dict(phase={(t if not t.startswith("off") else t): TIERS[t]["ph"] for t in TIERS}, kill=sorted(int(x) for x in kill)), open(os.path.join(STAGE, "pin.json"), "w"))
print("strands taken out for the camera:", {w: c for w, c in __import__("collections").Counter(STR["what"][s] for s in kill).items()})
still = [names[ROW["kind"][i]] for i in np.flatnonzero((s_ < 0) & front)]
if still: print("METAL OR LAMP IN FRONT OF THE HERO:", still)
if kill:
    keep = [i for i in range(len(s_)) if s_[i] not in kill]; new = -np.ones(len(s_), int); new[keep] = range(len(keep))
    left = sorted(set(range(len(STR["top"]))) - kill); sn = {s: i for i, s in enumerate(left)}
    for k in ROW: ROW[k] = [ROW[k][i] for i in keep]
    ROW["strand"] = [sn.get(s, -1) for s in ROW["strand"]]; ROW["parent"] = [int(new[p]) if p >= 0 else -1 for p in ROW["parent"]]
    for k in STR: STR[k] = [STR[k][s] for s in left]

# ---------------------------------------------------------------- save the table
A = {k: np.array(v) for k, v in ROW.items()}; N = len(A["kind"])
cls = np.array([K[n]["cls"] for n in names])[A["kind"]]
metal = np.flatnonzero((A["strand"] < 0) & ((cls == "brass") | (cls == "steel")))
S = len(STR["top"]); sa = np.array(STR["a_pos"]) if "a_pos" in STR else None
first = np.full(S, -1); last = np.full(S, -1)
for i in np.flatnonzero(A["strand"] >= 0):
    s = A["strand"][i]
    if A["idx"][i] == 0: first[s] = i
    if last[s] < 0 or A["idx"][i] > A["idx"][last[s]]: last[s] = i


def near(p, extra=None):
    d = np.linalg.norm(A["pos"][metal] - p, axis=1); return int(metal[np.argmin(d)])


pa = np.array([near(A["pos"][i]) for i in first]); pb = np.array([near(A["pos"][i]) if STR["bot"][s] else -1 for s, i in enumerate(last)])
gain = np.ones(72); gain[[17, 41]] = .62; gain *= np.random.default_rng(5).uniform(.93, 1.05, 72); gain[60:] *= .75
hero = int(np.flatnonzero(A["kind"] == KI["hero_drop"])[0])
tmp = os.path.join(STAGE, "pieces_tmp.npz")
np.savez(tmp, kind=A["kind"].astype(np.int32), pos=A["pos"].astype(np.float32), quat=A["quat"].astype(np.float32), scale=A["scale"].astype(np.float32),
         strand=A["strand"].astype(np.int32), idx=A["idx"].astype(np.int32), tier=A["tier"].astype(np.int32), lamp=A["lamp"].astype(np.int32), parent=A["parent"].astype(np.int32),
         strand_top=np.array(STR["top"], np.int32), strand_bot=np.array(STR["bot"], np.int32), strand_anchor=np.stack([pa, pb], 1).astype(np.int32),
         strand_what=np.array(STR["what"]), lamp_gain=gain.astype(np.float32), hero=np.int32(hero))
os.replace(tmp, os.path.join(STAGE, "pieces.npz"))
json.dump([dict(id=i, name=n, object="O3_" + n, mass=round(K[n]["mass"], 6), half=[round(x, 5) for x in K[n]["half"]], material=K[n]["cls"], slots=K[n]["slots"],
                top=round(float(K[n]["top"]), 5), bot=round(float(K[n]["bot"]), 5), faces=len(K[n]["m"].f)) for i, n in enumerate(names)],
          open(os.path.join(STAGE, "kinds.json"), "w"), indent=1)
json.dump(dict(row=hero, pos=A["pos"][hero].tolist(), quat=A["quat"][hero].tolist(), scale=1.0, face="local +Y looks away from the stem; local +Z up", size=[x * 2 for x in K["hero_drop"]["half"]]),
          open(os.path.join(STAGE, "hero_row.json"), "w"), indent=1)

# ---------------------------------------------------------------- checks
dense = LANE_ALL
bad = {}
for i in np.flatnonzero((A["strand"] < 0) & (cls != "crystal")):
    k = names[A["kind"][i]]; v = K[k]["m"].verts(); w, x, y, z = A["quat"][i]
    Rm = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    v = v[::max(1, len(v) // 60)] @ Rm.T * A["scale"][i] + A["pos"][i]
    d = np.linalg.norm(v[:, None] - dense[None], axis=2).min()
    if d < .16: bad[k] = min(bad.get(k, 9), round(float(d), 3))
print("ROWS", N, "strands", S, "kinds", len(names), "metal", len(metal), "| in the lane:", bad or "nothing")
from collections import Counter
print({w: c for w, c in Counter(np.array(STR["what"])[A["strand"][A["strand"] >= 0]]).items()})
for n in names:
    m = K[n]["m"]
    if K[n]["cls"].startswith("crystal"):
        fc = [f for f, q in zip(m.f, m.m) if q == 0]; oe = open_edges(fc); vol = volume(m.verts(), fc)
        if oe or vol <= 0: print("  BAD CRYSTAL", n, "open edges", oe, "volume", vol)
    elif volume(m.verts(), m.f) <= 0: print("  INSIDE OUT", n)
print("table saved", round(time.time() - T0, 1), "s")

# ---------------------------------------------------------------- parts.blend
import bpy
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
# the chip in the hero's edge: a rippled shell-shaped bite, on the side O1's camera slides past
import solid as SO
hm = K["hero_drop"]["m"]; hv = hm.verts(); fg = [f for f, q in zip(hm.f, hm.m) if q == 0]; nb = max(max(f) for f in fg) + 1; gv = hv[:nb]
an = math.radians(212); dr = np.array([math.cos(an), 0, math.sin(an)]); org = np.array([0, .0011, gv[np.argmax(gv[:, 2]), 2] - .062 + .018])
N_ = np.array([newell(gv[f]) for f in fg]); D_n = np.array([n @ gv[f[0]] for n, f in zip(N_, fg)]); den = N_ @ dr; tt = ((D_n - N_ @ org) / np.where(den > 1e-6, den, 1e-9)); tt = tt[den > 1e-6].min()
cv, cf, cs = SO.chip(gv, fg, org + dr * tt, -dr * .80 + np.array([0, -.60, 0]), .0078, .0023)
oe = open_edges(cf); print("chip: faces", len(cf), "open edges", oe, "glass lost", round(1 - volume(cv, cf) / volume(gv, fg), 4))
if oe == 0 and volume(cv, cf) > 0:
    o_ = len(cv) - nb; hm.v = [cv, hv[nb:]]; hm.f, hm.m, hm.s = cf + [[i + o_ for i in f] for f, q in zip(hm.f, hm.m) if q], [0] * len(cf) + [q for q in hm.m if q], cs + [s for s, q in zip(hm.s, hm.m) if q]
mats = {}


def mat(n):
    if n not in mats:
        m = bpy.data.materials.new(n); mats[n] = m; m["o3_class"] = n
    return mats[n]


col = bpy.data.collections.new("O3_PARTS"); bpy.context.scene.collection.children.link(col)
from mathutils.bvhtree import BVHTree
import hashlib
AOD = os.path.join(HERE, "stage", "ao"); os.makedirs(AOD, exist_ok=True)


def cavity(m, slot, rays=24, reach=.013):
    """How open every brass vertex is (0 deep hollow, 1 free). Rays start in the middle of each brass face and only brass shades brass (glass does not); a vertex takes the mean of its faces by area, so flats stay bright."""
    v = m.verts(); key = os.path.join(AOD, "b2_" + hashlib.md5(v.tobytes() + str((len(m.f), rays, reach)).encode()).hexdigest() + ".npy")
    if os.path.exists(key): return np.load(key)
    F = [q for q, s_ in zip(m.f, m.m) if s_ == slot]; tree = BVHTree.FromPolygons([tuple(x) for x in v.tolist()], F); ln = np.array([len(q) for q in F]); own = np.repeat(np.arange(len(F)), ln); vi = np.concatenate([np.asarray(q) for q in F]); C = np.zeros((len(F), 3)); np.add.at(C, own, v[vi]); C /= ln[:, None]
    st = np.r_[0, np.cumsum(ln)[:-1]]; nx = np.arange(len(vi)) + 1; nx[st + ln - 1] = st; N = np.zeros((len(F), 3)); np.add.at(N, own, np.cross(v[vi] - C[own], v[vi[nx]] - C[own])); ar = np.linalg.norm(N, axis=1); N /= np.maximum(ar, 1e-18)[:, None]
    g = np.random.default_rng(1); d = g.normal(size=(rays, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; D = N[:, None] * 1.02 + d[None]; D /= np.linalg.norm(D, axis=2)[..., None]; O = (C + N * 1.5e-4).tolist(); D = D.tolist(); cast = tree.ray_cast; val = np.ones(len(F))
    for i, (o, ds) in enumerate(zip(O, D)):
        s_ = 0.0
        for q in ds:
            h = cast(o, q, reach)[3]; s_ += 1.0 if h is None else h / reach * .8
        val[i] = s_ / rays
    w = np.zeros(len(v)); t = np.zeros(len(v)); np.add.at(w, vi, ar[own]); np.add.at(t, vi, (ar * val)[own]); out = np.where(w > 0, t / np.maximum(w, 1e-18), 1).astype(np.float32); np.save(key, out); return out


tao = time.time()
for n in names:
    m = K[n]["m"]; me = bpy.data.meshes.new("O3_" + n); me.from_pydata(m.verts().tolist(), [], m.f); me.update()
    for s in K[n]["slots"]: me.materials.append(mat(s))
    me.polygons.foreach_set("material_index", m.m); me.polygons.foreach_set("use_smooth", m.s)
    if any(m.s): me.set_sharp_from_angle(angle=math.radians(38))
    if "brass" in K[n]["slots"] and n not in ("hero_drop",) and not n.startswith(("oct", "ball", "spear", "drop")):
        me.attributes.new("ao", "FLOAT", "POINT").data.foreach_set("value", 1 - (1 - np.clip(cavity(m, K[n]["slots"].index("brass")), 0, 1)) ** 1.5)
    if n == "hero_drop":                                        # its ring becomes a longer oval link that reaches into the bead above (it hung 2.56 mm below it)
        si = K[n]["slots"].index("brass"); vi = sorted({i for q in me.polygons if q.material_index == si for i in q.vertices}); zz = np.array([me.vertices[i].co.z for i in vi]); mid, top = (zz.min() + zz.max()) / 2, zz.max()
        for i in vi:
            c = me.vertices[i].co
            if c.z > mid: c.z += .0034 * (c.z - mid) / (top - mid)
        print("hero link: top raised from", round(float(top), 5), "to", round(float(max(me.vertices[i].co.z for i in vi)), 5))
    if n in POST: POST[n](me)
    o = bpy.data.objects.new("O3_" + n, me); col.objects.link(o)
    o["o3_class"] = K[n]["cls"]; o["mass"] = K[n]["mass"]
print("ao", round(time.time() - tao, 1), "s"); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(STAGE, "parts.blend"), compress=False)
print("parts.blend saved", round(time.time() - T0, 1), "s, faces total in scene", sum(len(K[names[k]]["m"].f) for k in A["kind"]))
