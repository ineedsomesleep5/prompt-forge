"""ARMY poses + solver: legs/spine from samurai.py's conventions, arms reach for two free grips on a spear / bow / sword.
Pose space (F,L,U) metres; model faces -Y, own left = +X (samurai.V). A grip = point + axis (thumb side) ; roll round the axis is searched for the straightest wrist."""
import sys, math; sys.path.insert(0, 'core')
import samurai as SM
from samurai import *
B = lambda **k: k
SP = lambda p, d, R=None, L=None, len=3.8, butt=None, **k: dict(p=p, d=d, R=R, L=L, len=len, butt=butt, **k)
# spear: p = where the shaft axis passes (F,L,U), d = direction to the head, R/L = metres along d from p of that hand; butt = metres from p to the butt end (negative), len = total length
APOSES = {
 # ---- ranks (seen from behind in B3)
 "BRACE": B(pelvis=(0, 0, .885), pelvis_r=(-12, 5, 0), spine=(3, 4, 0), chest=(5, 5, 1), head=(4, 6, 0), footR=(-.20, -.17, -32, 4), footL=(.20, .13, 6, 0), kneeR=(1, -.4, 0), kneeL=(1, .15, 0),
    spear=SP((.29, -.10, 0), (.015, -.02, 1), R=1.4, L=1.2, butt=.02), elbowR=(-0.8, -0.69, 0.43), elbowL=(0.16, 0.49, -1.01)),
 "LEAN": B(pelvis=(-.10, .02, .86), pelvis_r=(6, 13, -2), spine=(0, 12, -2), chest=(-4, 12, -3), head=(-10, 26, -6), footR=(.06, -.15, -20, 0), footL=(-.22, .15, 24, 6), kneeR=(1, -.15, 0), kneeL=(1, .3, 0),
    spear=SP((.46, -.06, 0), (-.07, .01, 1), R=1.30, L=1.44, butt=.0), elbowR=(.1, -.7, -.8), elbowL=(.1, .7, -.7)),
 "TURN": B(pelvis=(0, 0, .90), pelvis_r=(-22, 3, 1), spine=(-10, 2, 0), chest=(-16, 3, 0), head=(-66, 5, -3), footR=(-.10, -.16, -50, 0), footL=(.12, .12, -4, 0), kneeR=(1, -.5, 0), kneeL=(1, .1, 0),
    spear=SP((.16, -.36, 0), (.02, -.03, 1), R=1.22, butt=.0), freeL=B(p=(.16, .20, 1.02), d=(.2, -.9, .3)), elbowR=(-.6, -.7, -.7), elbowL=(-.3, 1, -.4)),
 "SHOUT": B(pelvis=(.02, 0, .895), pelvis_r=(14, -2, 0), spine=(5, -4, 2), chest=(8, -6, 3), head=(2, -14, 2), footR=(-.24, -.15, -30, 14), footL=(.18, .15, 4, 0), kneeR=(1, -.3, 0), kneeL=(1, .2, 0),
    spear=SP((.16, -.30, 1.0), (.06, -.05, 1), R=.80, butt=-.75), freeL=B(p=(.33, .30, 1.18), d=(.3, -.2, .9)), elbowR=(.2, -1, .2), elbowL=(-.1, .8, -.8)),
 "STEP": B(pelvis=(.08, -.01, .82), pelvis_r=(10, 16, 3), spine=(2, 10, 2), chest=(-4, 9, 3), head=(-6, 6, 4), footR=(-.48, -.12, -18, 34), footL=(.30, .10, 4, 0), kneeR=(1, -.2, 0), kneeL=(1, .1, 0),
    spear=SP((.33, -.19, .9), (.17, .04, 1), R=0.42, L=0.73, butt=-.70), elbowR=(-0.93, -1.14, -0.4), elbowL=(-0.26, 0.64, -0.56)),
 "COLD": B(pelvis=(-.02, 0, .89), pelvis_r=(4, 6, 1), spine=(-2, 9, 1), chest=(-3, 13, 2), head=(6, 24, 4), footR=(-.04, -.12, -20, 0), footL=(.06, .12, 16, 0), kneeR=(1, -.2, 0), kneeL=(1, .2, 0),
    spear=SP((.20, -.20, 0), (-.02, .035, 1), R=1.45, L=1.27, butt=.0), elbowR=(-0.16, -0.66, -0.84), elbowL=(-0.03, 0.64, -0.69)),
 "SLANT": B(pelvis=(0, 0, .80), pelvis_r=(-26, 8, 0), spine=(-3, 6, 0), chest=(-5, 6, 2), head=(24, 6, 0), footR=(-.38, -.18, -58, 0), footL=(.36, .10, 0, 0), kneeR=(1, -.7, 0), kneeL=(1, .1, 0),
    spear=SP((.05, -.20, 1.02), (.80, .10, .55), R=0.32, L=0.87, butt=-.62), elbowR=(-1.52, 0.23, -0.08), elbowL=(0.49, -0.19, 0.46)),
 "PORT": B(pelvis=(0, 0, .89), pelvis_r=(16, 3, 0), spine=(4, 3, 0), chest=(6, 3, -2), head=(38, 4, 0), footR=(-.14, -.16, -26, 0), footL=(.14, .15, 14, 0), kneeR=(1, -.2, 0), kneeL=(1, .2, 0),
    spear=SP((.30, -.02, 1.18), (.10, .32, 1), R=0.08, L=0.38, butt=-1.0), elbowR=(-0.93, -0.52, -0.24), elbowL=(-0.09, 0.76, -1.02)),
 # ---- melee
 "THRUST": B(pelvis=(.16, 0, .70), pelvis_r=(-34, 14, 0), spine=(-6, 8, 0), chest=(-8, 7, 0), head=(40, 4, 0), footR=(-.58, -.16, -62, 8), footL=(.52, .08, 0, 0), kneeR=(1, -.8, 0), kneeL=(1, .1, 0),
    spear=SP((.30, -.10, 1.10), (1, .06, .02), R=-.26, L=.34, butt=-.75), elbowR=(-1, -.4, .1), elbowL=(.2, .5, -1)),
 "BEAT": B(pelvis=(.03, 0, .80), pelvis_r=(-14, -2, 0), spine=(-4, -4, 0), chest=(-4, -6, 0), head=(14, 8, 0), footR=(-.36, -.17, -40, 10), footL=(.32, .12, 0, 0), kneeR=(1, -.5, 0), kneeL=(1, .1, 0),
    spear=SP((.16, -.06, 1.78), (-.42, .10, .90), R=-0.27, L=0.02, butt=-.5), elbowR=(0.78, -0.87, -0.12), elbowL=(0.81, 0.73, 0.49)),
 "CHARGE": B(pelvis=(.10, 0, .84), pelvis_r=(-18, 20, 0), spine=(-4, 12, 0), chest=(-4, 8, 0), head=(22, -6, 0), footR=(-.52, -.10, -10, 52), footL=(.40, .08, 0, -14), liftR=.20, liftL=.04, kneeR=(1, -.1, -.2), kneeL=(1, .1, .2),
    spear=SP((.30, -.17, 1.06), (.97, .05, .16), R=-.24, L=.34, butt=-.8), elbowR=(-1, -.5, -.1), elbowL=(.1, .6, -1)),
 "FALL": B(pelvis=(-.18, .02, .56), pelvis_r=(18, -38, 6), spine=(6, 8, 4), chest=(8, 12, 6), head=(-6, 2, 4), footR=(.30, -.18, -24, -26), footL=(.42, .22, 20, -34), liftL=.24, liftR=.02, kneeR=(1, -.4, .5), kneeL=(1, .4, .8),
    spear=SP((.144, .052, 1.10), (.25, .75, .62), R=-0.33, L=-0.01, butt=-.9), elbowR=(-0.16, -1.81, 0.54), elbowL=(-0.03, 1.14, 0.68)),
 "CUT": B(pelvis=(.06, 0, .78), pelvis_r=(-10, 4, 0), spine=(-2, 0, 0), chest=(-2, -4, 0), head=(6, 10, 0), footR=(.34, -.13, -4, 0), footL=(-.38, .15, 38, 26), kneeR=(1, -.2, 0), kneeL=(1, .4, 0),
    sword=SP((.10, 0, 1.80), (-.62, -.12, .72), R=0, L=-.16), elbowR=(.4, -1, .1), elbowL=(.4, 1, .1)),
 "BLOCK": B(pelvis=(-.05, 0, .50), pelvis_r=(12, -4, 0), spine=(2, 2, 0), chest=(4, 0, 2), head=(-2, -8, 0), footR=(.34, -.16, -8, 0), footL=(-.42, .16, 30, 62), kneeR=(1, -.2, .2), kneeL=(1, .3, -.6),
    sword=SP((.36, -.20, 1.44), (.10, .97, .16), R=0, freeR=1), freeL=B(p=(.38, .30, 1.46), d=(.2, .9, .1)), elbowR=(-.1, -1, -.6), elbowL=(-.1, 1, -.6)),
 "GUARD": B(pelvis=(0, 0, .76), pelvis_r=(20, 8, 0), spine=(-4, 6, 0), chest=(-4, 8, 0), head=(-12, 4, 0), footR=(.34, -.14, -2, 0), footL=(-.36, .18, 44, 6), kneeR=(1, -.2, 0), kneeL=(1, .6, 0),
    sword=SP((.44, -.04, 1.08), (.62, .06, .70), R=0, L=-.16), elbowR=(-.2, -.6, -1), elbowL=(-.2, .6, -1)),
 # ---- melee between the hero fighters: running, down, on one knee
 "RUN": B(pelvis=(.12, 0, .87), pelvis_r=(-10, 17, 2), spine=(6, 6, 0), chest=(10, 3, 0), head=(-4, -8, 0), footR=(-.60, -.07, -4, 64), footL=(.40, .07, 0, -16), liftR=.34, liftL=.12, kneeR=(1, -.1, -.3), kneeL=(1, .1, .3),
    spear=SP((.06, -.34, .93), (.97, .04, .14), R=0, butt=-1.45), freeL=B(p=(.36, .20, 1.14), d=(.3, -.5, .8)), elbowR=(-.9, -.5, .2), elbowL=(-.5, .7, -.7)),
 "DASH": B(pelvis=(.10, 0, .85), pelvis_r=(12, 20, -2), spine=(-4, 6, 0), chest=(-8, 4, 0), head=(2, -10, 0), footL=(-.62, .08, 4, 60), footR=(.42, -.07, 0, -12), liftL=.30, liftR=.08, kneeL=(1, .1, -.3), kneeR=(1, -.1, .3),
    sword=SP((.12, -.24, 1.42), (-.42, -.10, .90), R=0, L=-.16), elbowR=(-.3, -1, -.2), elbowL=(.2, .5, -1)),
 "KNEE": B(pelvis=(-.02, 0, .50), pelvis_r=(-10, 14, 0), spine=(-2, 12, 0), chest=(-4, 14, 2), head=(4, 26, 6), footL=(.36, .15, 6, 0), footR=(-.44, -.14, -16, 62), kneeL=(1, .3, .2), kneeR=(1, -.3, -.7),
    spear=SP((.42, -.08, 0), (-.08, .03, 1), R=1.00, L=.78, butt=0.), elbowR=(-.1, -.8, -.7), elbowL=(-.1, .7, -.8)),
 "DOWN": B(pelvis=(-.24, .02, .20), pelvis_r=(14, -48, 8), spine=(4, 10, 2), chest=(6, 14, 4), head=(-4, 22, 4), footR=(.52, -.24, -26, -20), footL=(.30, .22, 14, 0), kneeR=(.8, -.5, .7), kneeL=(.7, .3, 1),
    sword=SP((.12, -.16, .98), (.10, .90, .42), R=0), freeL=B(p=(-.66, .42, .13), d=(.8, .3, .2)), elbowR=(-.1, -1, .1), elbowL=(-.7, .6, -.1)),
 "CRAWL": B(pelvis=(-.16, 0, .48), pelvis_r=(-8, 58, 4), spine=(-3, 10, 0), chest=(-5, 6, 3), head=(6, -26, 5), footR=(-.70, -.16, -8, 74), footL=(-.50, .17, 10, 70), kneeR=(1, -.2, -1), kneeL=(1, .2, -1),
    sword=SP((.52, -.24, .10), (.62, .70, .05), R=0), freeL=B(p=(.40, .25, .10), d=(.3, -.9, .1)), elbowR=(-.4, -1, .1), elbowL=(-.4, 1, .1)),
 # ---- mounted (horse.py): seat z 1.45, feet in the stirrups
 "RIDE": B(pelvis=(-.02, 0, 1.52), pelvis_r=(0, 4, 0), spine=(4, 3, 0), chest=(6, 4, 0), head=(14, 8, 0), footR=(.13, -.355, -14, -4), footL=(.13, .355, 14, -4), liftR=.70, liftL=.70, kneeR=(1, -.55, .3), kneeL=(1, .55, .3),
    spear=SP((.16, -.44, 1.70), (.06, -.05, 1), R=0, butt=-1.25), freeL=B(p=(.31, .07, 1.68), d=(.3, -.7, .5)), elbowR=(-.4, -1, -.4), elbowL=(-.4, .9, -.6)),
 "RIDE2": B(pelvis=(-.02, 0, 1.52), pelvis_r=(6, 6, 0), spine=(-4, 5, 0), chest=(-8, 6, 0), head=(-34, 4, 0), footR=(.10, -.355, -14, -6), footL=(.15, .355, 14, -4), liftR=.70, liftL=.70, kneeR=(1, -.55, .3), kneeL=(1, .55, .3),
    spear=SP((.22, -.42, 1.62), (.42, -.10, 1), R=0, butt=-1.0), freeL=B(p=(.33, .07, 1.70), d=(.3, -.7, .5)), elbowR=(-.6, -1, -.4), elbowL=(-.4, .9, -.6)),
 # ---- archers behind B
 "DRAW": B(pelvis=(0, 0, .88), pelvis_r=(-72, 0, 0), spine=(-3, 0, 0), chest=(-5, -3, 0), head=(76, 2, 0), footR=(-.34, -.06, -84, 0), footL=(.32, .04, -40, 0), kneeR=(.4, -1, 0), kneeL=(1, .1, 0),
    bow=SP((.56, .10, 1.56), (.10, -.06, 1), L=0), freeR=B(p=(-.17, -.02, 1.60), d=(.1, .1, 1)), elbowR=(-1, -.2, .15), elbowL=(.0, .6, -1)),
 "KBOW": B(pelvis=(-.04, 0, .50), pelvis_r=(-62, 3, 0), spine=(-3, 1, 0), chest=(-5, -3, 0), head=(66, 2, 0), footL=(.36, .06, -24, 0), footR=(-.36, -.14, -78, 60), kneeL=(1, .1, .2), kneeR=(.45, -.9, -.7),
    bow=SP((.54, .10, 1.17), (.18, -.22, 1), L=0), freeR=B(p=(-.17, -.02, 1.21), d=(.1, .1, 1)), elbowR=(-1, -.2, .15), elbowL=(.0, .6, -1)),
 "NOCK": B(pelvis=(0, 0, .89), pelvis_r=(-48, 4, 0), spine=(-3, 3, 0), chest=(-5, 6, 0), head=(48, 18, 0), footR=(-.22, -.10, -70, 0), footL=(.22, .08, -20, 0), kneeR=(.6, -1, 0), kneeL=(1, .1, 0),
    bow=SP((.40, .12, 1.16), (.25, -.40, .88), L=0), freeR=B(p=(.30, -.03, 1.15), d=(.1, .3, 1)), elbowR=(-.6, -.8, -.4), elbowL=(-.1, .8, -.7)),
}
ZC = {"R": -.066, "L": -.21}
def axis_frame(d, up=Vector((0, -1, .01))):
    z = Vector(d).normalized(); y = (up - z * up.dot(z)).normalized(); return Matrix((y.cross(z), y, z)).transposed()
def lean(D, dn=.028, fw=.024):
    """cold men: short neck, head sunk between the shoulders and a little forward"""
    R = np.array(D["chest"])[:3, :3]; o = R @ [0, -fw, -dn]
    for b, k in (("head", 1.), ("neck", .5)):
        for j in range(3): D[b][j][3] += float(o[j] * k)
    return D
def asolve(pose, log=None, prev=None):
    """-> D (bone matrices), H = {'R': 4x4, 'L': 4x4} that move the HANDS glove (katana frame) to pose space, W = {'spear'|'sword'|'bow': (point, dir, spec)}"""
    q = dict(pose); q.update(hands="grip", sword=dict(p=(.4, -.1, 1.1), d=(0, 0, 1), e=(1, 0, 0))); q.pop("bow", 0)
    D = lean(SM.solve(q)); g = SM.grip(); G = {}; W = {}
    for k in ("spear", "sword", "bow"):
        s = pose.get(k)
        if s:
            p = V(s["p"]); d = V(s["d"]).normalized(); W[k] = (p, d, s)
            for h in "RL":
                if s.get(h) is not None: G[h] = (p + d * s[h], d)
    for h in "RL":
        f = pose.get("free" + h)
        if f and h not in G: G[h] = (V(f["p"]), V(f["d"]).normalized())
    H = {}
    for s in "RL":
        c, d = G[s]; F0 = axis_frame(d); R_ = D["chest"].to_3x3(); best = None
        b = "clav." + s; h, t, _ = J[b]; c0 = D["chest"] @ h
        uh, ut, _ = J["upperarm." + s]; fh, ft, _ = J["forearm." + s]; l1 = (ut - uh).length; l2 = (ft - fh).length; want = V(pose["elbow" + s]) if "elbow" + s in pose else None
        for i in range(40):
            M = Matrix.Translation(c) @ (F0 @ Matrix.Rotation(2 * math.pi * i / 40, 3, 'Z')).to_4x4() @ Matrix.Translation((0, 0, -ZC[s])); wp = M @ Vector(g[s]["p"]); fd = (M.to_3x3() @ Vector(g[s]["d"])).normalized()
            r = (R_ @ (t - h)).normalized(); w = wp - (c0 + R_ @ (t - h)); far = min(1, max(0, (w.length - .30) / .22)); qq = r.rotation_difference(w.normalized()); ang = min(qq.angle, rad(26) * (.35 + .65 * far)); Rk = Matrix.Rotation(ang, 3, qq.axis) @ R_ if qq.angle > 1e-4 else R_
            S = M4(Rk, c0, h) @ uh; wn = (wp - S).normalized()
            for k in range(20):
                a = wn.orthogonal().normalized(); p = a * math.cos(k * math.pi / 10) + wn.cross(a) * math.sin(k * math.pi / 10); E, W2, hg, gap = ik(S, wp, l1, l2, p); co = (math.degrees((W2 - E).angle(fd)) / 30) ** 2 + (gap * 30) ** 2
                if want is not None: z = want - wn * want.dot(wn); co += .9 * (1 - p.dot(z.normalized()))
                for x in (E, (E + W2) / 2): co += (max(0, .062 - do_clear(D, x)) * 40) ** 2
                if prev and s in prev: q0, e0 = prev[s]; co += (math.degrees(M.to_quaternion().rotation_difference(q0).angle) / 22) ** 2 + ((E - e0).length / .035) ** 2      # moving man: stay near the arm of the last key
                if best is None or co < best[0]: best = (co, M, Rk, S, wp, p, fd, gap)
        co, M, Rk, S, wp, p, fd, gap = best; D[b] = M4(Rk, c0, h); E, W2, hinge, gap = ik(S, wp, l1, l2, p); h0 = (ut - uh).cross(ft - fh)
        D["upperarm." + s] = M4(frame(E - S, hinge) @ frame(ut - uh, h0).transposed(), S, uh); Rf = frame(W2 - E, hinge) @ frame(ft - fh, h0).transposed(); D["forearm." + s] = M4(Rf, E, fh); D["hand." + s] = M4(Rf, W2, J["hand." + s][0])
        H[s] = Matrix.Translation(W2 - wp) @ M
        if prev is not None: prev[s] = (M.to_quaternion(), E.copy())
        if log is not None: log.append(f"{s}: wrist {math.degrees((W2-E).angle(fd)):.0f} gap {gap*100:.1f}")
    return D, H, W
