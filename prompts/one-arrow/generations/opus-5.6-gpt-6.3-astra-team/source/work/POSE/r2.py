import re
f='core/battle.py'; s=open(f,encoding='utf8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:80]; s=s.replace(a,b,n)
# livelier bodies
rep('vel=dict(pelvis=(.9, 0, 0), chest=(0, -30, 0), footR=(1.6, 0, 0, 0), sword=dict(p=(.5, -.2, .2), rot=(0, 1, 0, 60)))','vel=dict(pelvis=(1.0, 0, .1), chest=(-90, -70, 0), head=(0, 30, 0), footR=(2.5, 0, 0, 30), liftR=.5, sword=dict(p=(-.5, -.5, .3), rot=(0, 1, 0, -120)))')
rep('vel=dict(pelvis=(-.3, 0, -.6), chest=(0, -40, 0), sword=dict(p=(-.4, 0, -1.6)','vel=dict(pelvis=(-.4, 0, -.7), chest=(30, -110, 20), head=(0, -60, 30), sword=dict(p=(-.4, 0, -1.6)')
rep('vel=dict(pelvis=(1.0, 0, .2), holdR=(1, 0, .2), holdL=(1, 0, .2))','vel=dict(pelvis=(1.2, 0, .3), chest=(-60, 70, 0), head=(60, 0, 0), holdR=(1.2, 0, .3), holdL=(1.2, 0, .3))')
rep('vel=dict(pelvis=(-1.0, 0, -.3), sword=dict(p=(-.8, 0, .3), rot=(0, 1, 0, 90)), holdL=(-1, 0, 0))','vel=dict(pelvis=(-1.2, 0, -.3), chest=(60, -110, 20), head=(-60, -40, 0), sword=dict(p=(-1.0, 0, .5), rot=(0, 1, 0, 160)), holdL=(-1.2, 0, .1))')
rep('vel=dict(chest=(2, 6, 0), head=(4, 0, 0))','vel=dict(pelvis=(.05, 0, .05), spine=(0, -40, 0), chest=(20, -110, 10), head=(70, -90, 0), holdL=(.15, 0, 0))')
rep('vel=dict(pelvis=(.5, 0, .1), holdR=(.9, 0, .3), chest=(20, 0, 0))','vel=dict(pelvis=(.7, 0, .15), chest=(50, -40, 20), head=(140, -40, 0), holdR=(1.2, 0, .5), footL=(1.4, 0, 0, 0))')
rep('vel=dict(pelvis=(-.6, 0, -.5), chest=(0, -40, 0), sword','vel=dict(pelvis=(-.7, 0, -.7), chest=(40, -90, 0), head=(0, -50, 20), sword')
rep('vel=dict(pelvis=(-.7, .3, -.4), chest=(90, 0, 0), sword','vel=dict(pelvis=(-.7, .3, -.4), chest=(150, -40, 0), head=(-60, 0, 0), sword')
rep('vel=dict(pelvis=(1.0, 0, -.2), chest=(-40, 20, 0), sword','vel=dict(pelvis=(1.3, 0, -.3), chest=(-90, 50, 0), head=(0, 20, 0), sword')
rep('vel=dict(pelvis=(.8, 0, -.4), chest=(-50, 50, 0), sword','vel=dict(pelvis=(.9, 0, -.5), chest=(-110, 110, 0), head=(0, 30, 0), sword')
# two new men in front of the gates
i=s.index('# ---- 10 running charge'); j=s.index('# ---- 11/12 grapple')
s=s[:i]+'''# ---- 10 leaps in and tears the blade up over his helmet for the cut that comes next; his eyes find the arrow
P["CHARGE"] = dict(pelvis=(.10, 0, .90), pelvis_r=(-16, 12, 0), spine=(6, -4, 0), chest=(8, -10, 3), head=(14, 0, -4),
    footL=(.56, .10, 2, -20), liftL=.20, footR=(-.54, -.10, -10, 58), liftR=.02, kneeL=(1, .1, .5), kneeR=(1, -.1, 0),
    sword=dict(p=(.24, -.06, 1.86), d=(-.42, .16, .89), e=(.89, -.05, .42)), hands="grip", elbowR=(.3, -1, .1), elbowL=(.3, 1, .1), weapon="katana",
    vel=dict(pelvis=(2.6, 0, .3), footL=(3.0, 0, 0, 40), liftL=-.8, footR=(1.6, 0, 0, 30), liftR=.7, spine=(0, -50, 0), chest=(0, -110, 0), head=(90, 0, 0), sword=dict(p=(2.3, 0, 1.9), rot=(0, 1, 0, -430))))
'''+s[j:]
i=s.index('# ---- 13 driven back'); j=s.index('# ---- 14 fallen')
s=s[:i]+'''# ---- 13 hit and reeling: bent over backwards, one foot off the ground, spear torn away by one hand, the other clawing the air; his head follows the arrow
P["STAGGER"] = dict(pelvis=(-.16, 0, .80), pelvis_r=(16, -16, -10), spine=(4, -12, -6), chest=(10, -12, -8), head=(-30, 0, 9),
    footR=(.50, -.16, -16, -30), liftR=.20, footL=(-.44, .20, 36, 14), kneeR=(1, -.2, .4), kneeL=(1, .6, 0),
    sword=dict(p=(.02, -.60, 1.52), d=(.22, -.42, .88), e=(.95, .1, -.2)), grip_turn=dict(R=(0, .055), L=(0, 0.)), holdL=fist((.20, .62, 1.50), (.40, .25, .88), (.6, .8, -.2), "L"), hands="grip", elbowR=(-.5, -.5, -1), elbowL=(-.4, .7, -1), weapon="yari", openL=1,
    vel=dict(pelvis=(-1.9, 0, -.6), pelvis_r=(0, -60, -30), chest=(-60, -140, -20), head=(-260, -20, 0), footR=(-.6, 0, 0, -60), liftR=1.0, footL=(-.1, 0, 0, 0), sword=dict(p=(-1.9, -.6, .5), rot=(0, 1, 0, -150)), holdL=(-1.3, .5, .9)))
'''+s[j:]
rep('''    q = copy.deepcopy(p); v = p.get("vel", {}); k = s * amp
''','''    if "clash" in p: return clash(p, s)
    q = copy.deepcopy(p); v = p.get("vel", {}); k = s * amp
''')
rep('def moved(p, s, amp=1.):','''# the crossing pair on its own clock (s = seconds, 0 = the arrow over the blades). HIT: edges meet, the sparks "_X" start (film f334). BITE: they grind and catch again ("_Y", f367)
HIT, BITE = -.0453, -.0126
def _sm(a, b, x): u = max(0., min(1., (x - a) / (b - a))); return u * u * (3 - 2 * u)
def ring(s, hz, tau):
    """shiver of steel after the two blows"""
    return sum(a * math.exp(-(s - t) / tau) * math.sin(2 * math.pi * hz * (s - t)) for a, t in ((1., HIT), (.6, BITE)) if s > t)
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
def moved(p, s, amp=1.):''')
open(f,'w',encoding='utf8',newline='\n').write(s)
f='core/fighters.py'; s=open(f,encoding='utf8').read()
rep('def swing(f, seed):','''RATE = 3.         # the men's own clock runs three times as fast as the world clock of the arrow: a blow is seen to land, at about twenty-fold slow motion
_TP = {}
def moment(name):
    """world seconds at which the lens has this man right before it (his tuned pose, s = 0); path.py and the places are frozen, so this is a constant"""
    if not _TP:
        for n, m in men().items():
            x = (m["M"] @ SM.place_matrix(BT.P[m["pose"]])).translation.x - 1.55; _TP[n] = PT.tw(380) if n.startswith("cross") else PT.tw(next((f for f in range(100, 846) if PT.tip(f)[0] - .85 > x), 846))
    return _TP[name]
def own(name, t):
    """seconds of own motion of a man at world time t (absolute): fast through his moment, slower far from it, never quite still"""
    u = t - moment(name); return .10 * math.tanh(RATE * u / .10) + .0002 * u
def clock(f, name): return own(name, PT.tw(f))
def swing(f, seed):''')
rep('def keys(rig, pose, seed, frames=None):','def keys(rig, pose, seed, frames=None, name=None):'); rep('for f in frames or FKEYS: q = BT.moved(BT.P[pose], swing(f, seed))','for f in frames or FKEYS: q = BT.moved(BT.P[pose], clock(f, name) if name else swing(f, seed))')
s=s.replace('keys(rig, m["pose"], i * 1.7)','keys(rig, m["pose"], i * 1.7, name=n)').replace('keys(rig, m["pose"], SM.hash_(name))','keys(rig, m["pose"], SM.hash_(name), name=name)')
rep('list(range(312, 433, 6))','list(range(268, 313, 6))[:-1] + list(range(312, 433, 3))')
rep('list(range(109, 313, 12)) + list(range(268','list(range(109, 268, 12)) + list(range(268')
open(f,'w',encoding='utf8',newline='\n').write(s)
