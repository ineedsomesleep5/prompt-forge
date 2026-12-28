"""which water is in which frame. A frame can hold several simulations; between two of them one sinks into the open sea while the other rises out of it"""
import os, numpy as np, mk, splat, sea2
from skin import XF, cam
SIM = dict(gw="gwG", bar="barK", big="snS", whirl="whF"); SIM = {k: os.environ.get("SIM_"+k, v) for k, v in SIM.items()}
S = lambda a, b, f: float(mk.sm(a, b, f))
def S_(a, b, x): q = np.clip((x-a)/(b-a), 0, 1); return q*q*(3-2*q)
def place(f0=361, f1=169, s=9., a=.06, push=700.):
    """the giant wave: the great wave as the lens saw it at 169, s times bigger, in front of the lens of 361"""
    C, D = cam(f0)[:3, 3], cam(f1)[:3, 3]; x = XF(s, a); q = x.R @ np.array([D[0], D[1], 0.])*s; x.t = np.array([C[0]-q[0], C[1]-q[1]+push, 0.]); return x
def twin(i, s=.62):
    """the two breakers that stand still behind the drops: the great wave, smaller, left and mirrored right"""
    from wv_cam import still_pose; t, a, k = still_pose(i); x = XF(s, a, m=k[0]); p = np.array([-40., 97., 0.]); x.t = XF(1., a, t, k[0]).out(p)-x.R@p*s; return x
def parts(f):
    r = []
    if f <= 250: r.append(dict(n="gw", src=min(f, 234), ssrc=min(f, 244), ahead=max(0, f-244)/30., nomesh=f > 244, tear=None if f < 235 else float(np.interp(f, (234, 236, 238, 239, 240, 242, 244, 245), (.274, .30, .345, .385, .44, .55, .75, 1.3))), fm=.5, fine=S(185, 203, f), keep=((117, 1.), (172, 1.), (184, .7), (195, .36), (205, .18), (225, .10), (233, .075), (236, .055), (240, .080), (243, .055), (248, .008), (251, 0.)), dz=-8*S(233, 245, f), hole=7*(1-S(231, 241, f))))
    if 228 <= f <= 357: r.append(dict(n="bar", src=min(f, 322), fm=.22, keep=((228, .02), (234, .035), (242, .10), (252, .24), (261, .6), (270, .5), (322, .5)), zs=.03+.97*S(227, 246, f), dz=-8*(1-S(229, 244, f)), hole=7*S(238, 248, f)))
    if 292 <= f <= 357:
        for i, q in enumerate((171, 163)): r.append(dict(n="gw", src=q, xf=twin(i), zs=.02+.98*S(291, 309, f), dz=-1.5, cull=lambda V, f: V[:, 2] > -1.4, m=2, still=1))
    if f >= 358: r.append(dict(n="whirl", src=f, fm=.32, keep=((358, .16), (411, .16)), disc=("disc", 16., 690., 146.), zs=S(368, 393, f), hole=7.))
    if 358 <= f <= 392: r.append(dict(n="big", src=f, xf=place(), fm=.60+.2*S(361, 366, f), st=.78-.68*S(361, 366, f), bn=(.15+.19*S(361, 366, f), .40, .45), loose=-1.5*S(360, 365, f), nomesh=f > 366))      # snow.py
    return r
BO = np.load(r"D:\Blender Videos\museum\worlds\water_wave\cam.npz"); BO = {k: BO[k] for k in ("f", "WV_boat1", "WV_boat2", "WV_boat3")}
def boats(f, res, zw=.62):
    """the water carries the boats: its level under each hull is brought to the waterline of the hull (straight fit along the keel, so waves stay waves), fading out over 9 m; no water stands inside the hull"""
    for name, a, b in (("WV_boat1", 117, 215), ("WV_boat2", 117, 265), ("WV_boat3", 266, 357)):
        if not a <= f <= b: continue
        M = BO[name][int(np.nonzero(BO["f"] == f)[0][0])]; iM = np.linalg.inv(M); N = []; c = M[:3, 3]
        for k, r in res.items():
            if k in ("_info", "sea-out") or "V" not in r: continue      # the open sea dives under the boxes
            i = np.nonzero(np.abs(r["V"]-c).max(1) < 60)[0]
            if len(i): N.append((r, i, r["V"][i].astype(np.float64)@iM[:3, :3].T+iM[:3, 3]))
        if not N: print("  boat", name, "no water near"); continue
        q = np.concatenate([n[2] for n in N]); m = (np.abs(q[:, 0]) < 12.5) & (np.abs(q[:, 1]) < 2.6) & (np.abs(q[:, 2]) < 14)
        if m.sum() < 30: print("  boat", name, "too little water", int(m.sum())); continue
        qm = q[m]; k = np.clip(((qm[:, 0]+12.5)/2.5).astype(int), 0, 9); top = np.full(10, -99.); np.maximum.at(top, k, qm[:, 2]); u = qm[:, 2] > top[k]-1.6; qm = qm[u]      # the upper skin only, not the floor of the box
        B = np.linalg.lstsq(np.stack([np.ones(len(qm)), qm[:, 0]], -1), qm[:, 2]-zw, rcond=None)[0]; print("OUT boat %s water %.2f m over the waterline, slope %.3f" % (name, B[0], B[1]), flush=True)
        for r, i, q in N:
            d = np.hypot(np.maximum(np.abs(q[:, 0])-12, 0), np.maximum(np.abs(q[:, 1])-1.5, 0)); ov = max(0, min(max(abs(B[0]+B[1]*12), abs(B[0]-B[1]*12)), 11)-2.5); k_ = dict(WV_boat2=(5., .2, 2.6, 1.1)).get(name, (2.4,)*4); ex, ey = np.maximum(np.abs(q[:, 0])-12, 0), np.maximum(np.abs(q[:, 1])-1.5, 0)      # the rear boat rides a long swell that runs out to the right; the small Fuji wave in front of it is left alone
            g = (1-S_(0, 1, np.hypot(ex/(9+ov*np.where(q[:, 0] < 0, k_[0], k_[1])), ey/(9+ov*np.where(q[:, 1] < 0, k_[2], k_[3])))))*(1-S_(13, 20, np.abs(r["V"][i, 2]-c[2]))); s = np.clip(B[0]+B[1]*np.clip(q[:, 0], -13, 13), -11, 11)*g
            z = q[:, 2]-s; ok = np.abs(z-zw) < 6; near = 1-S_(1., 6., d); s = s+np.where(ok, np.minimum(z-(zw-.08), 0)*near+np.maximum(z-(zw+.30), 0)*(1-S_(.5, 5., d)), 0)      # close to the hull no short wave leaves it in the air or runs over it
            z = q[:, 2]-s; half = .68*np.clip(1-np.clip((q[:, 0]-.5)/11.5, 0, 1)**2.3, 0, 1); inn = (np.abs(q[:, 1]) < half) & (np.abs(q[:, 0]) < 11.6) & (np.abs(z) < 3); s = s+0*inn      # the inside of the hull is cut out exactly in the material (hull.py)
            if name == "WV_boat3":                         # the hull makes short ripples of its own, so the sun beside it breaks into glints; close to the hull its dark side is mirrored
                t_ = min(f, 322)/30.; e = (1-S_(1.5, 7., d))*.030; s = s-e*(np.sin(q[:, 0]*3.1+q[:, 1]*4.6-t_*5)+.8*np.sin(-q[:, 0]*4.3+q[:, 1]*3.2+t_*6+1)+.55*np.sin(q[:, 0]*8.1-q[:, 1]*5.7-t_*8+2)+.5*np.sin(q[:, 0]*2.2+q[:, 1]*9.4+t_*8.5+4))
                if "dim" in r: r["dim"][i] = np.maximum(r["dim"][i], .85*(1-S_(.3, 3.6, d))).astype(np.float32)
            r["V"][i] = (r["V"][i]-s[:, None]*M[:3, 2]).astype(np.float32); r["foam"][i] = np.maximum(r["foam"][i], .42*(1-S_(0, 1.1, d))*(np.abs(z-zw) < 2)).astype(np.float32)
def mesh(f, T, m=4):
    import time; res = {}; t = time.time(); P = [p for p in parts(f) if not p.get("nomesh")]
    for i, p in enumerate(P): mk.make(SIM[p["n"]], f, T, p.get("m", m), src=p["src"], tear=p.get("tear"), xf=p.get("xf"), tag="w%d" % (i+1), res=res, write=False, sea=False, cull=p.get("cull"), zs=p.get("zs", 1.), dz=p.get("dz", 0.), disc=p.get("disc"))
    I = res["_info"]; Q = [(p, I["w%d" % (i+1)]) for i, p in enumerate(P) if "hole" in p]; k = S(229, 247, f); W = dict(gw=np.cos(k*np.pi/2), bar=np.sin(k*np.pi/2), whirl=1.); ph = [(W[p["n"]], q["x0"], q["cur"]*q["t"], q["t"], q["sim"]) for p, q in Q if W[p["n"]] > .01]
    TI = []; on = S(151, 176, f)                              # how much brighter or bluer the water of a box is than the open sea of the formula (flat, clean water 16 to 60 m from the rim)
    for i, p in enumerate(P):
        q = I["w%d" % (i+1)]
        if "hole" not in p or q["box"][0] == "disc" or W[p["n"]] < .01 or os.environ.get("NOTINT"): continue
        r = res[next(a for a in res if a.endswith("-w%d" % (i+1)))]; b, F_ = q["box"], q["flat"]; ex = np.minimum(b[1]-F_[:, 0], b[3]-F_[:, 1]); j = np.nonzero((ex > 16) & (ex < 60) & (np.abs(F_[:, 2]) < 4) & (r["foam"] < .5))[0][::7]
        if len(j) < 500: print("OUT tint", p["n"], "too few", len(j)); continue
        k_ = np.median(r["L"][j]*1.78/sea2.deep(f, r["foam"][j]), 0); TI.append((W[p["n"]]**2, b, np.clip(k_, .4, 2.5)**on)); print("OUT tint", p["n"], len(j), k_.round(3), flush=True)
    def tint(xy):
        g = np.zeros((len(xy), 3))
        for w_, b, k_ in TI: d = np.hypot(np.maximum(np.maximum(b[0]-xy[:, 0], xy[:, 0]-b[1]), 0), np.maximum(np.maximum(b[2]-xy[:, 1], xy[:, 1]-b[3]), 0)); g += w_*np.log(k_)*np.exp(-(d/260.)**1.0)[:, None]
        return np.exp(g)
    for i, p in enumerate(P):                                # the rims of the boxes run into the open sea without a step
        q = I["w%d" % (i+1)]
        if "hole" not in p or q["box"][0] == "disc" or not ph: continue
        r = res[next(a for a in res if a.endswith("-w%d" % (i+1)))]; b, F_ = q["box"], q["flat"]; ex = np.minimum.reduce([F_[:, 0]-b[0], b[1]-F_[:, 0], F_[:, 1]-b[2], b[3]-F_[:, 1]]); g = (1-S_(1, 15, ex))*(1-S_(5, 12, F_[:, 2])); j = np.nonzero(g > 0)[0]
        if len(j): Xt, ft, Lt = sea2.level(f, F_[j, :2].astype(np.float64), ph); Xt[:, 2] += p.get("dz", 0.)-.15*(1-S_(1., 6., ex[j])); k_ = g[j][:, None]; r["V"][j] = (r["V"][j]*(1-k_)+Xt*k_).astype(np.float32); r["foam"][j] = (r["foam"][j]*(1-g[j])+ft*g[j]).astype(np.float32); r["L"][j] = (r["L"][j]*(1-k_)+Lt*tint(F_[j, :2])/1.78*k_).astype(np.float32)
    wh = next(((q["t"], p["zs"]) for p, q in Q if p["n"] == "whirl"), None); sea2.outer(f, res, [(q["box"], p["hole"]) for p, q in Q], ph, wh, tint if TI else None); boats(f, res); mk.finish(res, T, f, t)
def spray(f, T, out):
    I = None; P = parts(f)
    for i, p in enumerate(P): I = splat.run(SIM[p["n"]], f, T, out, src=p.get("ssrc", p["src"]), ahead=p.get("ahead", 0.), fine=p.get("fine", 0.), xf=p.get("xf"), I=I, write=i == len(P)-1, zs=p.get("zs", 1.), dz=p.get("dz", 0.), keep=p.get("keep"), fm=p.get("fm", 1.), disc=p.get("disc"), bar=p["n"] if p["n"] in ("bar", "big") else "", st=p.get("st", .78), bn=p.get("bn", (.15, .40, .45)), loose=p.get("loose"))
