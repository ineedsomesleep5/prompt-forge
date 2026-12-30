"""POSE: battle poses (added to samurai.POSES). Pose space (F,L,U) metres: forward / own left / up. Pure data + small helpers, see samurai.py.
Every pose: weapon 'katana' | 'yari' | 'naginata' | None; vel = how the pose moves per second of WORLD time at the moment the arrow passes (keys = pose fields)."""
import math, copy, sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector, Matrix
import samurai as S
def fist(c, d, e, side):
    """grip frame whose fist centre is c (thumb side along d, knuckles towards e)"""
    d = Vector(d).normalized(); return dict(p=tuple(Vector(c) - d * (-.055 if side == "R" else -.20)), d=tuple(d), e=tuple(e))
def pole(front, d, zR, zL):
    """long weapon: p = point on the shaft; fists at zR / zL metres from it along d"""
    return dict(sword=dict(p=tuple(front), d=tuple(Vector(d).normalized()), e=(0, 0, -1) if abs(Vector(d).normalized().z) < .9 else (1, 0, 0)), grip_turn=dict(R=(0, zR + .055), L=(0, zL + .20)))
P = {}
# ---- 1 the great downward cut, just starting to fall
P["CUT"] = dict(pelvis=(.06, 0, .80), pelvis_r=(14, -4, 0), spine=(-6, -6, 0), chest=(-10, -10, 3), head=(2, 14, 0),
    footR=(.52, -.12, -4, 0), footL=(-.46, .18, 34, 38), kneeR=(1, -.2, 0), kneeL=(1, .35, 0),
    sword=dict(p=(.27, -.03, 1.86), d=(-.50, .16, .85), e=(.85, -.05, .50)), hands="grip", elbowR=(.3, -1, .1), elbowL=(.3, 1, .1), weapon="katana",
    vel=dict(pelvis=(.7, 0, -.4), chest=(20, 130, 0), spine=(0, 60, 0), head=(0, 20, 0), sword=dict(p=(1.6, 0, -1.6), rot=(0, 1, 0, 620))))
# ---- 2 guard thrown up: blade across, tip to own left and up, leaning away
P["GUARD"] = dict(pelvis=(-.10, 0, .74), pelvis_r=(-24, -6, -4), spine=(-4, -6, -3), chest=(-6, -8, -6), head=(14, -12, 4),
    footL=(.36, .12, 6, 0), footR=(-.50, -.24, -52, 12), kneeL=(1, .25, 0), kneeR=(1, -.7, 0),
    sword=dict(p=(.40, -.20, 1.66), d=(.10, .86, .50), e=(.55, -.45, .70)), hands="grip", elbowR=(-.1, -1, -.6), elbowL=(.3, .6, -1), weapon="katana",
    vel=dict(pelvis=(-.7, 0, -.7), chest=(40, -90, 0), head=(0, -50, 20), sword=dict(p=(-.4, 0, .9), rot=(1, 0, 0, -120))))
# ---- 3 crossing blades over the path; two different men (solved from the crossing, see fighters.py)
P["CROSS_1"] = dict(pelvis=(.02, 0, .76), pelvis_r=(20, 12, 0), spine=(-6, 8, 0), chest=(-8, 8, -3), head=(-6, 2, -4),
    footR=(.50, -.13, 0, 0), footL=(-.60, .17, 34, 40), kneeR=(1, -.20, 0), kneeL=(1, .30, 0), sword=dict(p=(.62, -.02, 1.16), d=(.72, .10, .68), e=(.60, -.5, -.6)), hands="grip", elbowR=(-.2, -.8, -1), elbowL=(-.2, .7, -1), weapon="katana",
    vel=dict(pelvis=(.8, 0, -.1), chest=(0, 30, 0), sword=dict(p=(.6, .5, .2), rot=(0, 0, 1, 60))))
P["CROSS_2"] = dict(pelvis=(-.04, 0, .84), pelvis_r=(-26, 4, 3), spine=(6, 5, 2), chest=(8, 6, 3), head=(10, 0, 5),
    footL=(.44, .10, 6, 0), footR=(-.48, -.20, -50, 16), kneeL=(1, .15, 0), kneeR=(1, -.5, 0), sword=dict(p=(.58, .02, 1.20), d=(.70, .05, .70), e=(.62, -.5, -.6)), hands="grip", elbowR=(-.2, -.9, -.8), elbowL=(-.1, .7, -1), weapon="katana",
    vel=dict(pelvis=(-.5, 0, -.2), chest=(0, -30, 0), sword=dict(p=(.4, .4, 0), rot=(0, 0, 1, 60))))
# ---- 4 long spear thrust, whole body behind it
P["THRUST"] = dict(pelvis=(.14, 0, .62), pelvis_r=(-52, 14, 0), spine=(-6, 10, 0), chest=(-10, 10, 4), head=(-4, -2, 0),
    footL=(.66, .10, 4, 0), footR=(-.66, -.12, -58, 14), kneeL=(1, .12, 0), kneeR=(1, -.45, 0), **pole((.62, .10, 1.10), (.985, .0, .10), -.62, 0), hands="grip", elbowR=(-1, -.4, .1), elbowL=(-.1, .5, -1), weapon="yari",
    vel=dict(pelvis=(1.3, 0, -.3), chest=(-90, 50, 0), head=(0, 20, 0), sword=dict(p=(4.2, 0, .1), rot=(0, 1, 0, -20))))
# ---- 5 parry: twists away, sweeps the spear aside with the blade low across the body
P["PARRY"] = dict(pelvis=(-.12, .02, .70), pelvis_r=(34, 6, 8), spine=(10, 4, 6), chest=(14, 4, 6), head=(-24, 4, -4),
    footR=(.34, -.22, -10, 0), footL=(-.52, .20, 62, 0), kneeR=(1, -.35, 0), kneeL=(.7, 1, 0),
    sword=dict(p=(.44, .10, 1.10), d=(.52, .40, .74), e=(.25, .80, -.50)), hands="grip", elbowR=(.2, -.6, -1), elbowL=(-.5, 1, -.4), weapon="katana",
    vel=dict(pelvis=(-.7, .3, -.4), chest=(150, -40, 0), head=(-60, 0, 0), sword=dict(p=(-.4, 2.0, .3), rot=(0, 0, 1, 260))))
# ---- 6 front kick
P["KICK"] = dict(pelvis=(-.02, -.02, .95), pelvis_r=(16, -20, -6), spine=(-4, 4, 4), chest=(-10, 14, 2), head=(-4, 8, 0),
    footL=(-.10, .13, 38, 14), footR=(.74, -.05, 0, -78), liftR=.98, kneeL=(1, .4, 0), kneeR=(.4, -.1, 1),
    sword=dict(p=(.20, -.34, 1.22), d=(-.42, -.36, .83), e=(.75, -.55, .15)), hands="grip", elbowR=(-.6, -1, -.4), elbowL=(.4, .1, -1), weapon="katana",
    vel=dict(pelvis=(1.0, 0, .1), chest=(-90, -70, 0), head=(0, 30, 0), footR=(2.5, 0, 0, 30), liftR=.5, sword=dict(p=(-.5, -.5, .3), rot=(0, 1, 0, -120))))
# ---- 7 the man it hits: off the ground, folded round the blow, arms flung
P["THROWN"] = dict(pelvis=(-.10, 0, 1.0), pelvis_r=(12, -50, 8), spine=(4, 16, 4), chest=(8, 14, 6), head=(-6, -4, -10),
    footR=(.66, -.20, -20, -52), liftR=.86, footL=(.42, .26, 24, -30), liftL=.46, kneeR=(.5, -.2, 1), kneeL=(.7, .5, 1),
    sword=dict(p=(.02, -.72, 1.60), d=(.30, -.62, .72), e=(.80, .2, -.3)), holdL=fist((.34, .56, 1.42), (.45, .30, .84), (.5, .8, -.3), "L"), hands="grip", elbowR=(-.6, -.4, -1), elbowL=(-.5, .7, -1), weapon="katana", openL=1,
    vel=dict(pelvis=(-3.4, 0, .5), pelvis_r=(0, -70, 20), footR=(-3.0, 0, 0, 0), footL=(-3.0, 0, 0, 0), liftR=.9, liftL=.5, sword=dict(p=(-2.6, -.6, 1.0), rot=(0, 1, 0, -200)), holdL=(-2.6, .5, .8)))
# ---- 8 on one knee, blade held across with both hands, left palm on the back of the blade
P["KNEEL"] = dict(pelvis=(-.04, 0, .47), pelvis_r=(-12, -4, 4), spine=(2, -8, 3), chest=(4, -10, 4), head=(6, -26, 4),
    footL=(.42, .16, 8, 0), footR=(-.44, -.16, -12, 62), kneeL=(1, .3, .4), kneeR=(.6, -.35, -1),
    sword=dict(p=(.40, -.36, 1.16), d=(.10, .60, .79), e=(.86, -.32, .30)), holdL=fist((.45, -.06, 1.53), (.50, .20, .84), (.80, .1, -.5), "L"), hands="grip", elbowR=(-.1, -1, -.7), elbowL=(-.1, 1, -.6), weapon="katana", openL=1, touch=("L", .46, .018),
    vel=dict(pelvis=(-.4, 0, -.7), chest=(30, -110, 20), head=(0, -60, 30), sword=dict(p=(-.4, 0, -1.6), rot=(1, 0, 0, 60)), holdL=(-.4, 0, -1.4)))
# ---- 9 the one above him: naginata whirled down, one leg swinging through
P["SMASH"] = dict(pelvis=(.08, 0, .86), pelvis_r=(24, 3, 0), spine=(-8, 3, -3), chest=(-14, 3, -5), head=(-2, 14, 0),
    footR=(.44, -.14, -6, 0), footL=(-.44, .16, 30, 52), kneeR=(1, -.15, 0), kneeL=(1, .25, 0), **pole((.50, -.26, 1.72), (.12, -.56, .80), .02, -.48), hands="grip", elbowR=(.1, -1, -.3), elbowL=(.1, 1, -.9), weapon="naginata",
    vel=dict(pelvis=(.9, 0, -.5), chest=(-110, 110, 0), head=(0, 30, 0), sword=dict(p=(1.2, 0, -1.4), rot=(0, 1, 0, 300))))
# ---- 10 leaps in and tears the blade up over his helmet for the cut that comes next; his eyes find the arrow
P["CHARGE"] = dict(pelvis=(.10, 0, .90), pelvis_r=(-16, 12, 0), spine=(6, -4, 0), chest=(8, -10, 3), head=(-14, 0, -4),
    footL=(.56, .10, 2, -20), liftL=.20, footR=(-.54, -.10, -10, 58), liftR=.02, kneeL=(1, .1, .5), kneeR=(1, -.1, 0),
    sword=dict(p=(.24, -.06, 1.86), d=(-.42, .16, .89), e=(.89, -.05, .42)), hands="grip", elbowR=(.3, -1, .1), elbowL=(.3, 1, .1), weapon="katana",
    vel=dict(pelvis=(2.6, 0, .3), footL=(3.0, 0, 0, 40), liftL=-.8, footR=(1.6, 0, 0, 30), liftR=.7, spine=(0, -50, 0), chest=(0, -110, 0), head=(200, 0, 0), sword=dict(p=(2.3, 0, 1.9), rot=(0, 1, 0, -430))))
# ---- 11/12 grapple: one drives in low with an arm round the other's waist, the other bends back, fist raised with a dagger grip
P["GRAP_1"] = dict(pelvis=(.06, 0, .66), pelvis_r=(18, 30, 0), spine=(-4, 14, 0), chest=(-10, 12, -6), head=(18, -20, 8),
    footR=(.42, -.20, -8, 0), footL=(-.66, .16, 30, 48), kneeR=(1, -.3, 0), kneeL=(1, .3, 0),
    holdR=fist((.66, -.24, 1.12), (.1, .75, .65), (.9, -.1, .1), "R"), holdL=fist((.62, .26, 1.34), (.2, -.3, .93), (.9, .2, .1), "L"), hands="grip", elbowR=(-.2, -1, -.6), elbowL=(-.1, 1, -.3), weapon=None,
    vel=dict(pelvis=(1.2, 0, .3), chest=(-60, 70, 0), head=(60, 0, 0), holdR=(1.2, 0, .3), holdL=(1.2, 0, .3)))
P["GRAP_2"] = dict(pelvis=(-.08, 0, .84), pelvis_r=(-14, -16, 6), spine=(-4, -8, 6), chest=(-10, -6, 6), head=(-8, 8, 6),
    footL=(.34, .20, 20, 0), footR=(-.42, -.18, -40, 30), kneeL=(1, .4, 0), kneeR=(1, -.4, 0),
    sword=dict(p=(.06, -.40, 1.80), d=(.30, .35, .89), e=(.90, -.2, -.2)), holdL=fist((.44, .30, 1.36), (-.1, -.4, .9), (.9, .3, 0), "L"), hands="grip", elbowR=(-.3, -1, .1), elbowL=(-.1, 1, -.6), weapon="katana",
    vel=dict(pelvis=(-1.2, 0, -.3), chest=(60, -110, 20), head=(-60, -40, 0), sword=dict(p=(-1.0, 0, .5), rot=(0, 1, 0, 160)), holdL=(-1.2, 0, .1)))
# ---- 13 reels back from the raised blade: bent over backwards, front foot off the ground, forearm before his face, the spear falls back over his shoulder; his eyes follow the arrow
P["STAGGER"] = dict(pelvis=(-.16, 0, .76), pelvis_r=(-14, -20, -5), spine=(-4, -11, -3), chest=(-6, -11, -4), head=(30, 4, 8),
    footR=(.44, -.14, -8, -32), liftR=.22, footL=(-.34, .16, 30, 8), kneeR=(1, -.1, .5), kneeL=(1, .5, 0),
    sword=dict(p=(.14, -.44, 1.24), d=(-.42, -.20, .89), e=(.85, -.2, .40)), grip_turn=dict(R=(0, .055), L=(0, 0.)), holdL=fist((.30, .12, 1.60), (.05, -.45, .89), (.94, .25, .05), "L"), hands="grip", elbowR=(-.5, -.6, -1), elbowL=(.3, .9, -.7), weapon="yari", openL=1,
    vel=dict(pelvis=(-1.8, 0, -.7), pelvis_r=(0, -70, -10), chest=(-40, -120, -10), head=(-330, 30, 0), footR=(-.5, 0, 0, -90), liftR=1.1, sword=dict(p=(-1.9, -.1, -.2), rot=(0, 1, 0, -190)), holdL=(-1.5, 0, .4)))
# ---- 14 fallen on his face, one arm under him, one flung forward, a knee drawn up; the arrow passes over his back
P["FALLEN"] = dict(pelvis=(-.02, 0, .20), pelvis_r=(6, 84, 10), spine=(4, -4, 4), chest=(6, 4, 6), head=(52, 84, 0),
    footR=(-.86, -.20, -24, 84), footL=(-.56, .42, 50, 78), kneeR=(.3, -.5, -.6), kneeL=(.8, 1, -.2),
    holdR=fist((.98, -.30, .09), (.2, .95, .1), (.95, -.2, -.1), "R"), holdL=fist((.52, .46, .09), (.75, -.6, .1), (.6, .75, -.1), "L"), hands="grip", elbowR=(.2, -1, .3), elbowL=(-.3, 1, .3), weapon=None, openL=1, wear="snow",
    vel=dict(pelvis=(.05, 0, .05), spine=(0, -40, 0), chest=(20, -110, 10), head=(70, -90, 0), holdL=(.15, 0, 0)))
# ---- 15 crawling away on one elbow and both knees
P["CRAWL"] = dict(pelvis=(-.04, 0, .47), pelvis_r=(10, 64, 6), spine=(4, 8, 2), chest=(4, 8, 0), head=(-14, 34, -4),
    footR=(-.62, -.16, -6, 82), footL=(-.30, .20, 10, 78), kneeR=(.5, -.2, -1), kneeL=(1, .3, -.6),
    holdR=fist((.98, -.24, .10), (.25, .95, .1), (.95, -.2, -.15), "R"), holdL=fist((.62, .26, .10), (.55, -.80, .1), (.8, .5, -.1), "L"), hands="grip", elbowR=(-.3, -1, .4), elbowL=(-.6, 1, .2), weapon=None, openL=1,
    vel=dict(pelvis=(.7, 0, .15), chest=(50, -40, 20), head=(140, -40, 0), holdR=(1.2, 0, .5), footL=(1.4, 0, 0, 0)))
# ---- 16 running through, bent low, spear carried level at the hip
P["RUN"] = dict(pelvis=(.08, 0, .84), pelvis_r=(-18, 30, 0), spine=(4, 8, 0), chest=(6, 8, 0), head=(4, 6, 0),
    footR=(.42, -.10, -4, -12), liftR=.10, footL=(-.62, .10, 6, 70), liftL=.06, kneeR=(1, -.1, .5), kneeL=(1, .1, -.1), **pole((.40, -.10, 1.00), (.96, .20, .12), -.50, .12), hands="grip", elbowR=(-1, -.6, .1), elbowL=(-.1, .8, -1), weapon="yari",
    vel=dict(pelvis=(4.2, 0, .2), footR=(2.6, 0, 0, 20), liftR=-.8, footL=(5.4, 0, 0, 20), liftL=1.2, sword=dict(p=(4.2, 0, .3), rot=(0, 1, 0, 30))))
for k, p in P.items(): p.setdefault("place", (0, 0, 0)); S.POSES["S_" + k] = p
# the crossing pair on its own clock (s = seconds, 0 = the arrow over the blades). HIT: edges meet, the sparks "_X" start (film f334). BITE: they grind and catch again ("_Y", f367)
HIT, BITE = -.0453, -.0126
def _sm(a, b, x): u = max(0., min(1., (x - a) / (b - a))); return u * u * (3 - 2 * u)
def ring(s, hz, tau):
    """shiver of steel after the two blows"""
    return sum(a * math.exp(-(s - t) / tau) * math.sin(2 * math.pi * hz * (s - t)) for a, t in ((1., HIT), (1.1, BITE)) if s > t)
def clash(p, s):
    """both swords come from ONE contact point, so edge stays on edge while the men drive into each other"""
    q = copy.deepcopy(p); c = q["contact"]; sd = p["clash"]; a = s - HIT; press = _sm(HIT - .01, .0, s); late = _sm(.0, .07, s); q.pop("vel", None)
    x, y, z = c["p"]; c["p"] = (x + .0035 * ring(s, 95, .022), y + .010 * (1 - press) - .022 * late, z + .010 * (1 - press) - .006 * late + .0015 * ring(s, 60, .03))
    c["spread"] += 5. * (1 - press) - 2.5 * late + .7 * ring(s, 45, .03); c["along"] += .030 * (1 - press) - .022 * late
    if a < 0:       # still swinging in: tip behind, whole sword drawn back against its edge
        q["sword_back"] = q.get("sword_back", 0) + math.radians(-720 * a); q["sword_in"] = q.get("sword_in", 0) + 1.6 * a
    jolt = ring(s, 11, .035) if a > 0 else 0.
    add = lambda k, d: q.__setitem__(k, tuple(u + w for u, w in zip(q[k], d)))
    add("pelvis", (-.060 * (1 - press) + .030 * late, 0, .018 * (1 - press) - .012 * late)); add("pelvis_r", (0, -5 * (1 - press) + 2 * late, 0)); add("spine", (0, -3 * (1 - press) - 1.2 * jolt, 0)); add("chest", (sd * 4 * (1 - press) + 2.0 * jolt, -5 * (1 - press) + 3 * late - 2.2 * jolt, 1.5 * jolt)); add("head", (4 * late * sd, 5 * (1 - press) - 3 * late + 3.0 * jolt, -4 * (1 - press) + 3 * late))
    return q
def moved(p, s, amp=1.):
    """pose p after s seconds of its own motion (saturating, so it stays sane far from the moment the arrow passes)"""
    if "clash" in p: return clash(p, s)
    q = copy.deepcopy(p); v = p.get("vel", {}); k = s * amp
    for f, d in v.items():
        if f == "sword":
            w = q["sword"]; w["p"] = tuple(a + b * k for a, b in zip(w["p"], d["p"])); ax = Vector(d["rot"][:3])
            for z in "de": w[z] = tuple(Matrix.Rotation(math.radians(d["rot"][3] * k), 3, ax) @ Vector(w[z]))
        elif f in ("holdL", "holdR"): q[f]["p"] = tuple(a + b * k for a, b in zip(q[f]["p"], d))
        elif isinstance(d, (int, float)): q[f] = q.get(f, 0) + d * k
        else: q[f] = tuple(a + b * k for a, b in zip(q[f], d))
    return reach(q)
def reach(q):
    """no hand ever leaves its grip: what the arms cannot reach comes closer"""
    g = S.grip()
    for _ in range(5):
        D = S.solve(q); mv = Vector(); far = 0.
        for h in "RL":
            m = D["hold." + h]; d = D["hand." + h] @ S.J["hand." + h][0] - m @ Vector(g[h]["p"])
            if d.length < .002: continue
            far = max(far, d.length); d *= 1.08; d = Vector((-d.y, d.x, d.z))
            if q.get("hold" + h) is not None: q["hold" + h]["p"] = tuple(a + b for a, b in zip(q["hold" + h]["p"], d))
            elif d.length > mv.length: mv = d
        if mv.length and q.get("sword"): q["sword"]["p"] = tuple(a + b for a, b in zip(q["sword"]["p"], mv))
        if far < .002: break
    return q
def fit_grip(p):
    """round shafts: turn each fist round the pole to the angle where the wrist is straightest"""
    if p.get("weapon") not in ("yari", "naginata"): return p
    import re
    for s in "RL":
        best = None
        for a in range(-180, 180, 15):
            p["grip_turn"][s] = (a, p["grip_turn"][s][1]); r = []; S.solve(p, r); t = next(x for x in r if x.startswith("arm " + s)); b = float(t.split("wrist-bend")[1]) + 20 * float(re.search(r"gap ([\d.]+)", t)[1])
            if best is None or b < best[0]: best = (b, a)
        p["grip_turn"][s] = (best[1], p["grip_turn"][s][1])
    return p
# ------------------------------------------------------------------ tuning: small changes until every limb reaches, wrists are straight and nothing goes through the head
def _seg(p, a, b): ab = b - a; t = max(0., min(1., (p - a).dot(ab) / max(1e-9, ab.dot(ab)))); return (p - a - ab * t).length
def cost(q, p, dx, scale, full=False):
    import re
    r = []; D = S.solve(q, r); c = 0.; info = []
    for x in r:
        g = float(re.search(r"gap ([\d.]+)", x)[1]); re_ = float(re.search(r"reach ([\d.]+)", x)[1]); c += (g * 1.2) ** 2; c += (max(0, re_ - (.97 if x[0] == "l" else .95)) * 40) ** 2
        if x[0] == "a": b = float(x.split("wrist-bend")[1]); c += (max(0, b - 14) / 9) ** 2; info.append("%s %.2f %.0f" % (x[4], re_, b))
        else: info.append("%s %.2f" % (x[4], re_))
        if g > .3: info[-1] += " GAP%.1f" % g
    hc = D["head"] @ Vector((0, -.02, 1.70)); neck = D["head"] @ Vector((0, -.03, 1.58)); M = D["sword"]; L = {"katana": .71, "yari": 2.1, "naginata": 1.7}.get(q.get("weapon"), 0); L0 = {"katana": -.26, "yari": -1.5, "naginata": -1.}.get(q.get("weapon"), 0)
    if q.get("sword") or "clash" in q:
        for i in range(13):
            w = M @ Vector((0, 0, L0 + (L - L0) * i / 12)); d = min((w - hc).length - .20, (w - neck).length - .21); c += (max(0, -d) * 45) ** 2; c += (max(0, .03 - S.do_clear(D, w)) * 40) ** 2
        lo = min((M @ Vector((0, 0, z))).z for z in (L0, L)); c += (max(0, .02 - lo) * 40) ** 2
    for s in "RL":
        a, b, e = (D["forearm." + s] @ S.J["forearm." + s][0]), (D["forearm." + s] @ S.J["forearm." + s][1]), D["upperarm." + s] @ S.J["upperarm." + s][0]
        c += (max(0, .235 - _seg(hc, a, b)) * 40) ** 2 + (max(0, .20 - _seg(neck, a, b)) * 30) ** 2; f = D["hold." + s] @ Vector((0, 0, -.055 if s == "R" else -.20)); c += (max(0, .05 - S.do_clear(D, f)) * 50) ** 2
    if "touch" in q: s, z, o = q["touch"]; f = D["hold." + s] @ Vector((0, 0, -.055 if s == "R" else -.20)); c += ((f - M @ Vector((0, 0, z))).length * 100 - o * 100) ** 2 * 3 + (max(0, (f - M @ Vector((0, 0, z))).z * 100 + .5)) ** 2
    c += float((dx / 1.0 @ (dx / 1.0)) * .30)
    return (c, info) if full else c
def tune(name, gens=70, lam=18, seed=3):
    import numpy as np
    p = S.POSES["S_" + name]; clash = "clash" in p; F = [("pelvis", 3, .04), ("pelvis_r", 3, 8.), ("spine", 3, 5.), ("chest", 3, 6.), ("head", 3, 4.)]
    if clash: F += [("place", 3, None)]
    elif p.get("sword"): F += [("sword.p", 3, .05), ("sword.rot", 3, 10.)]
    for h in ("holdL", "holdR"):
        if isinstance(p.get(h), dict): F += [(h + ".p", 3, .05), (h + ".rot", 3, 25.)]
    n = sum(k for _, k, _ in F) + (2 if p.get("weapon") in ("yari", "naginata") else 0)
    def make(x):
        q = copy.deepcopy(p); i = 0
        for f, k, sc in F:
            d = x[i:i + k]; i += k
            if f == "place": q["place"] = (p["place"][0] + d[0] * .06, p["place"][1] + d[1] * .06, p["place"][2] + d[2] * 8.) + tuple(p["place"][3:])
            elif f.endswith(".p"): h = f[:-2]; q[h]["p"] = tuple(a + b * sc for a, b in zip(p[h]["p"], d))
            elif f.endswith(".rot"):
                h = f[:-4]; v = Vector([a * sc for a in d]); R = Matrix.Rotation(math.radians(v.length), 3, v.normalized()) if v.length > 1e-6 else Matrix.Identity(3)
                for z in "de": q[h][z] = tuple(R @ Vector(p[h][z]))
            else: q[f] = tuple(a + b * sc for a, b in zip(p[f], d))
        if i < n:
            for s, a in zip("RL", x[i:i + 2]): q["grip_turn"][s] = (p["grip_turn"][s][0] + a * 25, p["grip_turn"][s][1])
        return q
    r = np.random.default_rng(seed); m = np.zeros(n); sg = .6; C = np.eye(n); mu = lam // 2; w = np.log(mu + .5) - np.log(np.arange(1, mu + 1)); w /= w.sum(); me = 1 / (w ** 2).sum(); cc = 4 / (n + 4); cs = (me + 2) / (n + me + 5); c1 = 2 / ((n + 1.3) ** 2 + me); cm = min(1 - c1, 2 * (me - 2 + 1 / me) / ((n + 2) ** 2 + me)); pc = np.zeros(n); ps = np.zeros(n); chi = n ** .5 * (1 - 1 / (4 * n) + 1 / (21 * n * n)); best = (cost(p, p, m, 1), m.copy()); c0 = best[0]
    for g in range(gens):
        d, Bm = np.linalg.eigh(C); d = np.sqrt(np.maximum(d, 1e-12)); Z = r.standard_normal((lam, n)); Y = (Z * d) @ Bm.T; X = m + sg * Y; f = np.array([cost(make(x), p, x, 1) for x in X]); o = np.argsort(f)[:mu]
        if f[o[0]] < best[0]: best = (float(f[o[0]]), X[o[0]].copy())
        y = w @ Y[o]; m = m + sg * y; ps = (1 - cs) * ps + math.sqrt(cs * (2 - cs) * me) * (Bm @ ((Bm.T @ y) / d)); hs = np.linalg.norm(ps) / math.sqrt(1 - (1 - cs) ** (2 * g + 2)) < (1.4 + 2 / (n + 1)) * chi; pc = (1 - cc) * pc + hs * math.sqrt(cc * (2 - cc) * me) * y; C = (1 - c1 - cm) * C + c1 * np.outer(pc, pc) + cm * (Y[o].T * w) @ Y[o]; sg *= math.exp((np.linalg.norm(ps) / chi - 1) * cs / (1 + cs))
    q = make(best[1]); c, info = cost(q, p, best[1], 1, True); print("TUNE %s %.1f -> %.1f  %s" % (name, c0, best[0], "  ".join(info)), flush=True)
    return {k: v for k, v in q.items() if k in ("pelvis", "pelvis_r", "spine", "chest", "head", "sword", "holdL", "holdR", "grip_turn", "place") and (k != "place" or clash)}
# ------------------------------------------------------------------ the crossing over the path (group C, origin on the path at x = 38). V opens upwards, the arrow goes through 9 cm above the crossing
CROSS = dict(p=(0, 0, 1.43), n=(1, .10, 0), spread=45, along=.30, bite=.0004)
for k, sd, pl in (("CROSS_1", 1, (-.08, .98, -86, 0)), ("CROSS_2", -1, (.08, -.98, 94, 0))): P[k].update(clash=sd, contact=CROSS, place=pl); P[k].pop("sword")
P["CROSS_1"]["vel"] = dict(pelvis=(.8, 0, -.1), chest=(0, 30, 0), head=(0, 10, 0)); P["CROSS_2"]["vel"] = dict(pelvis=(-.5, 0, -.2), chest=(0, -30, 0), head=(0, 0, 20))
import json, os
TF = S.P("core", "battle_tuned.json")
def load_tuned():
    if os.path.exists(TF):
        for k, v in json.load(open(TF)).items():
            if k in P: P[k].update({a: (tuple(b) if isinstance(b, list) else b) for a, b in v.items()})
if __name__ == "__main__":
    a = S.args(); names = a[1:] if len(a) > 1 else list(P)
    if a and a[0] == "tune":
        for k in names:
            if P[k].get("weapon") in ("yari", "naginata"): fit_grip(P[k])
            v = tune(k); lk = TF + ".lock"
            import time as T_
            for _ in range(200):
                try: h = os.open(lk, os.O_CREAT | os.O_EXCL); break
                except OSError: T_.sleep(.05)
            d = json.load(open(TF)) if os.path.exists(TF) else {}; d[k] = v; json.dump(d, open(TF, "w"), indent=1); os.close(h); os.remove(lk)
else: load_tuned()
