"""numpy bakes (system python): herd, snow horse library, powder, chunks, trees, ice, crown -> work/*.npz.  python kn_sim.py [names]"""
import numpy as np, os, sys, time, kn_rig as K, kn_anim as A, kn_cam, kn_land as L, kn_hair as H
from kn_const import *
from kn_noise import noise, worley, fbm, grid_faces
OUT = os.path.join(K.HERE, "work"); HF0, HF1 = 528, 660; NRUN, NJ = 18, 16; TO = A.TK3; HIT_ = 622.5; FR = np.arange(HF0, HF1+1)
def st(*a): return np.stack(np.broadcast_arrays(*a), -1)
def runx(u): return np.where(u > 529, A.runx(np.maximum(u, 529.)), SX0-.4+(529-u)*.80)
_jf = np.arange(TO, A.TOUCH+.01); _jc = np.array([A.root(f) for f in _jf])-A.root(TO); _jz0 = A.root(TO)[2]
CAM = np.array([kn_cam.where(f)[0] for f in FR]); HERO = np.array([A.root(f) for f in FR])
# ------------------------------------------------------------------ herd
def path(y0, tau, rate, wv, wp, kx, kz):
    """-> position (T,3), local time u"""
    u = FR-(tau-rate*np.maximum(0, FR-536)*np.where(FR < TO, 1, 1)); y = y0+.6*wv*np.sin(u*.07+wp); run = u <= TO; x = np.where(run, runx(np.minimum(u, TO)), 0); z = slope(x); t = np.clip(u-TO, 0, 40); T1 = _jf[-1]-TO
    dx = np.interp(t, _jf-TO, _jc[:, 0])+np.maximum(0, t-T1)*-.5; dz = np.interp(t, _jf-TO, _jc[:, 2])-np.maximum(0, t-T1)*2.2
    return st(np.where(run, x, A.root(TO)[0]+dx*kx), y, np.where(run, z, _jz0+dz*np.where(t < 11, kz, 1)+np.where(t < 11, 0, 4.4*(kz-1)))), u
def over(fs, ts, yo, h=1.9, ta=5., cl=2.4, off=0.):
    """own arc: this horse jumps over the lens at frame fs, ts frames after its take-off"""
    c = CAM[fs-HF0]; tau = fs-TO-ts; u = FR-tau; run = u <= TO; t = np.maximum(0, u-TO); g_ = max(.03, 2*(_jz0+h-(c[2]+cl))/(ts-ta)**2); z = np.where(t < ta, _jz0+h*(1-(1-t/ta)**2), _jz0+h-g_/2*(t-ta)**2); x0 = A.root(TO)[0]
    x = np.where(run, runx(np.minimum(u, TO)), x0+(c[0]-x0)*t/ts); y = c[1]+off+(yo-c[1]-off)*(1-ss(-16, ts-2, u-TO)); return st(x, y, np.where(run, slope(x), z)), u
def herd(n=118, seed=4):
    g = np.random.default_rng(seed); G = []; pos = []; us = []; it = 0; h26 = np.array([0, 0, 2.6]); Lh = HERO+h26-CAM; Ln = np.linalg.norm(Lh, axis=1); hu = Lh/Ln[:, None]; vis = (FR >= 534) & (FR < 622); passes = []; T0 = time.time()
    def crash(p, m): return any(((np.abs(p[m]-o[m])*[1/6.0, 1/1.95, 1/4.5]).max(1) < 1).any() for o in pos)
    for fs, cl, off in ((598, 1.6, 3.6), (602, 2.6, -4.2), (606, 2.2, 3.4), (610, 3.0, -4.4), (613, 3.4, 4.6), (616, 5.0, -4.0), (619, 6.5, 6.5)):                                                       # hooves a metre above the lens
        c0 = CAM[fs-HF0][1]
        for q in range(3000):
            ts, yo = g.uniform(10, 26), c0+off*g.uniform(.6, 1.3); p, u = over(fs, ts, yo, g.uniform(3., 6.), 8., cl, off); d = p+h26-CAM; w = vis & (FR < fs-7); mn = np.where(np.abs(d[:, 2]) > 3.6, 99, np.hypot(d[:, 1], np.maximum(0, np.abs(d[:, 0])-3.6)))[w].min()
            if mn < 1.5 or (np.linalg.norm((p-HERO)*[.36, 1., .5], axis=1)[vis & (FR < fs+8)] < 2.3).any() or crash(p, vis & (FR < fs+8)): continue
            G.append((yo, fs-TO-ts, 0, 0, 0, 1, 1, g.random(), 1.0, 2)); pos.append(p); us.append(u); print("  jumps over the lens at", fs, "take-off", round(fs-ts, 1), "lane", round(yo, 1), "side clearance %.1f" % mn); break
    cand = [(1, (14+g.choice([-1, 1])*g.uniform(2.9, 8.), g.uniform(1, 36), g.uniform(.08, .75), g.uniform(-1, 1), g.uniform(0, 6.28))) for _ in range(12000)]
    for y_ in np.arange(-13, 41.1, 2.25):                                          # lanes: a dense herd
        t_ = g.uniform(-4, 2)
        while t_ < 40: cand += [(0, (y_+g.uniform(-.3, .3), t_+g.uniform(-1.2, 1.2), 0. if j else g.uniform(0, .12), g.uniform(-.5, .5), g.uniform(0, 6.28))) for j in range(5)]; t_ += 5.9+g.exponential(.9)
    for near, q in cand:
        it += 1
        p, u = path(*q, 1., 1.); d = p+h26-CAM
        if (np.linalg.norm((p-HERO)*[.36, 1., .5], axis=1)[vis] < 2.45).any(): continue
        side = np.where(np.abs(d[:, 2]) > 3.4, 99, np.hypot(d[:, 1], np.maximum(0, np.abs(d[:, 0])-3.6))); mn = side[vis].min()
        if mn < 1.6: continue
        a = (d*hu).sum(1); r = np.linalg.norm(d-a[:, None]*hu, axis=1)
        if ((a > 0) & (a < Ln-1) & (r < (1.40 if near else 1.95)) & vis & ((FR < 598) | (FR > 613))).any(): continue
        f_ = FR[vis][np.argmin(side[vis])]
        if near and (mn > 3.4 or not 538 < f_ < 590 or any(abs(f_-b) < 4 for b in passes)): continue
        if crash(p, vis): continue
        if near: passes.append(f_); print("  passes the lens at", f_, "%.1f units" % mn)
        G.append((*q, 1., 1., g.random(), g.uniform(.88, 1.06), int(near))); pos.append(p); us.append(u)
    n = len(G); G = np.array(G); T = len(FR); P = np.zeros((T, n, 3)); R = np.zeros((T, n, 3)); S_ = np.zeros((T, n)); I = np.zeros((T, n)); D = np.zeros((T, n)); print("herd", n, "tries", it, "%.0fs" % (time.time()-T0))
    for k in range(n):
        y0, tau, rate, wv, wp, kx, kz, ph, sz, kind = G[k]; p, u = pos[k], us[k]; b0 = 531+max(0, tau)*.36+abs(y0-14)*.26+2*wv; born = ss(b0, b0+11, FR); t = u-TO; run = t <= 0
        P[:, k] = p-np.array([0, 0, 3.4])*(1-born)[:, None]*run[:, None]; us_ = np.where(run, u, TO+t*.62); I[:, k] = np.floor((us_-545+round(ph*NRUN)) % NRUN); hd = np.pi/2+.05*wv*np.cos(u*.07+wp); R[:, k] = st(np.where(run, -np.arctan(SG), -np.arctan(SG)+np.radians(16)*ss(-2, 3, t)-np.radians(26+10*ph)*ss(4, 15, t)), np.radians(7)*np.sin(ph*9), hd+.10*np.sin(ph*20)*ss(0, 8, t))
        e0 = 31 if kind == 2 else 13+5*ph; dis = np.maximum(np.where(run, 1-born, ss(e0, e0+9, t)), ss(640, 653, FR)); D[:, k] = dis; S_[:, k] = Q*sz*(born > .02)*(dis < .985)
    return dict(P=P.astype(np.float32), R=R.astype(np.float32), S=S_.astype(np.float32), I=I.astype(np.float32), D=D.astype(np.float32), G=G)
def herd_seen(h):
    """horses that come into the picture (with a margin for their shadows) in at least one frame"""
    w = np.array(WARP); v = np.zeros(h["S"].shape[1], bool); KF = [k[0] for k in kn_cam.KEYS]; KL = [k[3] for k in kn_cam.KEYS]
    for f in range(530, 662):
        i = int(min(HF1-HF0-1, round((f if f < 600 else np.interp(f, w[:, 0], w[:, 1]))-HF0))); c, l = kn_cam.where(f); D = l-c; D /= np.linalg.norm(D); R = np.cross(D, [0, 0, 1]); R /= np.linalg.norm(R); U = np.cross(R, D); d = h["P"][i]+[0, 0, 3]-c; z = d@D; q = 1/np.maximum(z, .5)*np.interp(f, KF, KL)/36; r = 5*q; x, y = .5+d@R*q*1.25, .5-d@U*q; v |= (z > -5) & (x > -r) & (x < 1+r) & (y > -r) & (y < 1+r) & (h["S"][i] > 0)
    return v
def library():
    """snow horses = the phases of the hero, belly and rear boil away into powder. body and hair in one mesh"""
    hb = np.load(os.path.join(OUT, "hero.npy"), mmap_mode="r"); hh = np.load(os.path.join(OUT, "hero_hair.npy"), mmap_mode="r"); S = H.spec(); tl = np.repeat(S["tail"], H.KN*H.RING); sn = np.tile(np.repeat(np.linspace(0, 1, H.KN), H.RING), len(S["l"])); rest = K.V; hr = H.rest_attr(S); F = K.F; n = len(rest)
    fr = [545+k for k in range(NRUN)]+[TO+(k+.5)/NJ*22 for k in range(NJ)]; out = []; y, z = rest[:, 1], rest[:, 2]; torso = ss(.62, .78, z)*ss(.34, .10, y) if False else np.clip((z-.62)/.16, 0, 1)*np.clip((.34-y)/.24, 0, 1); rear = np.clip((-.02-y)/.55, 0, 1)*torso; belly = np.clip((1.08-z)/.25, 0, 1)*torso; fl = np.clip((.30-z)/.25, 0, 1)
    for i, f in enumerate(fr):
        f = int(round(f)); r = A.root(f); M = K.rz(A.yaw(f))@K.rx(A.pitch(f)); v = (hb[f-A.F0]-r)@M/Q; h = (hh[f-A.F0]-r)@M/Q; fn = np.cross(v[F[:, 1]]-v[F[:, 0]], v[F[:, 2]]-v[F[:, 0]]); N = np.zeros_like(v); [np.add.at(N, F[:, c], fn) for c in range(3)]; N /= np.maximum(1e-9, np.linalg.norm(N, axis=1))[:, None]
        a = i/NRUN*2*np.pi; q = rest+.22*np.array([np.cos(a), np.sin(a), 0]); b = lambda s, sd: np.maximum(0, 1-worley(q*s, sd))**1.3
        d = .004+.016*(b(16., 1)-.3)+rear*(.01+.09*b(6.2, 2)+.06*b(13., 3))+belly*(.01+.05*b(7., 4)+.04*b(15, 5))+fl*.022*b(13, 6); v = v+N*d[:, None]; v[:, 1] -= rear**1.6*(.05+.30*np.maximum(0, noise(q*3.1, 7)))*(1 if i < NRUN else .3)
        ctr = h.reshape(len(S["l"]), H.KN, H.RING, 3).mean(2, keepdims=True); h = (ctr+(h.reshape(ctr.shape[0], H.KN, H.RING, 3)-ctr)*(1.15+1.5*np.linspace(0, 1, H.KN)[None, :, None, None]*(1-np.linspace(0, 1, H.KN)[None, :, None, None]**4))).reshape(-1, 3); h = h+.05*sn[:, None]*np.stack([noise(hr*9+a*0, k) for k in range(3)], -1); out.append(np.concatenate([v, h]))
    F2 = np.concatenate([F, H.faces(len(S["l"]))[:, [0, 1, 2]]+n, H.faces(len(S["l"]))[:, [0, 2, 3]]+n]); fade = np.concatenate([np.maximum(rear*.85, belly*.35), np.where(tl, .25+.65*sn, .10+.75*sn)])
    return dict(V=np.array(out, np.float32), F=F2, rest=np.concatenate([rest, hr]).astype(np.float32), fade=fade.astype(np.float32))
# ------------------------------------------------------------------ emitters: b birth, p, v, r, l life, gr gravity, tl landing time, om spin, rot, idx
def emit(b, p, v, r, l, gr=0., k=.05, floor=None, idx=0, grow=.8, att=5., g=np.random.default_rng(9), spin=.02):
    n = len(p); b, r, l, gr, grow, att = (np.broadcast_to(np.asarray(q, float), n).astype(np.float32) for q in (b, r, l, gr, grow, att)); t = np.linspace(0, 120, 481)
    if floor is None: tl = np.full(n, 999.)
    else:
        D = (1-np.exp(-k*t))/k; tl = np.full(n, 999.); z0 = np.broadcast_to(np.asarray(floor, float), n)
        for a in range(0, n, 20000):
            q = slice(a, a+20000); z = p[q, 2:3]+v[q, 2:3]*D[None]-gr[q, None]*t[None]**2/2; hit = (z < z0[q, None]) & (t[None] > .5); tl[q] = np.where(hit.any(1), t[hit.argmax(1)], 999.)
    return dict(b=b, p=np.asarray(p, np.float32), v=np.asarray(v, np.float32), r=r, l=l, gr=gr, tl=tl.astype(np.float32), om=g.normal(0, spin, (n, 3)).astype(np.float32), rot=g.uniform(0, 6.28, (n, 3)).astype(np.float32), idx=np.broadcast_to(np.asarray(idx, np.float32), n).copy(), grow=grow, att=att)
def cat(*D): return {k: np.concatenate([d[k] for d in D]) for k in D[0]}
def front(b): return A.runx(np.clip(b, 529, TO))
def puffs(seed=5):
    """places for shared/puffs.py: many big thin puffs. groups: wall, low, trail, spill, hit, stamp, mist"""
    g = np.random.default_rng(seed); U = g.uniform; O = {}
    def put(k, pos, v, b, l, s0, s1):
        d = dict(pos=np.asarray(pos, np.float32), v=np.asarray(v, np.float32), born=b, life=l, s0=s0, s1=s1)
        for q, x in d.items(): O.setdefault(k+"_"+q, []).append(np.broadcast_to(np.asarray(x, np.float32), (len(pos), 3) if q in ("pos", "v") else (len(pos),)))
    n = 800; b = 527+73*g.random(n); y = 14+g.normal(0, 18, n); off = np.abs(y-14); lead = np.interp(off, [0, 6, 14, 26], [19, 17, 12.5, 8.]); s = 24*g.random(n)**.8; x = front(b)+lead+s; z = slope(x)+U(.2, 1.8, n)+s*np.interp(np.abs(y-8), [0, 6, 15], [.10, .20, .62])*np.interp(b, [530, 548], [.4, 1]); ok = (x < -4.) & (x > EDGE-.5)
    put("wall", st(x, y, z)[ok], st(U(-.62, -.25, n), g.normal(0, .07, n), U(.06, .34, n))[ok], b[ok], U(32, 60, n)[ok], U(2.8, 5., n)[ok], U(8., 14., n)[ok])
    n = 1200; b = 530+67*g.random(n); y = 14+U(-25, 25, n); s = U(2.0, 24, n); x = front(b)+s; ok = (x < -7.) & (x > EDGE) & ~((np.abs(y-14) < 2.6) & (s < 7)); put("low", st(x, y, slope(x)+.35)[ok], st(U(-.95, -.55, n), g.normal(0, .05, n), U(.0, .08, n))[ok], b[ok], U(14, 30, n)[ok], U(.7, 1.3, n)[ok], U(2.4, 4.4, n)[ok])
    n = 420; b = 540+62*g.random(n); y = 14+g.normal(0, 15, n); off = np.abs(y-14); x = front(b)+np.interp(off, [0, 6, 14, 26], [18, 16, 12, 8.])+U(-3, 9, n); ok = (x < -8.) & (x > EDGE-1.5); z = slope(x)+U(2.5, 5.5, n)          # powder torn off the crests of the wave
    put("spray", st(x, y, z)[ok], st(U(-.30, .15, n), g.normal(0, .10, n), U(.16, .46, n))[ok], b[ok], U(14, 26, n)[ok], U(.9, 1.8, n)[ok], U(4.5, 8., n)[ok])
    h = dict(np.load(os.path.join(OUT, "herd.npz")))                                # manes, backs, tails and hooves of the herd blow away
    for i in range(3, len(FR)-20, 2):
        on = np.nonzero((h["S"][i] > 0) & (h["D"][i] < .8) & (g.random(h["S"].shape[1]) < .62))[0]; m = len(on)
        if not m: continue
        P0 = h["P"][i, on]; vel = np.clip(h["P"][i+1, on]-h["P"][i, on], -2, 2); a = h["R"][i, on, 0]; w = g.integers(0, 4, m); ly = np.array([1.5, -.6, -2.7, .4])[w]+g.normal(0, .3, m); lz = np.array([4.9, 3.7, 3.1, .3])[w]+g.normal(0, .2, m); pos = P0+st(-(ly*np.cos(a)-lz*np.sin(a)), g.normal(0, .3, m), ly*np.sin(a)+lz*np.cos(a))
        air = pos[:, 0] < EDGE-1; sel = ~air | (g.random(m) < .5); pos, vel, m = pos[sel], vel[sel], int(sel.sum())
        put("trail", pos, vel*U(.50, .80, (m, 1))+g.normal(0, .04, (m, 3))+[0, 0, .05], FR[i]+U(0, 2, m), U(11, 22, m), U(.45, .9, m), U(1.7, 3.3, m))
    for f in range(530, 594):                                                       # spray of the marble horse
        for q in ("front_leg_foot_l", "front_leg_foot_r", "back_leg_toe_l", "back_leg_toe_r"):
            p = A.bone(f, q)
            if p[2]-slope(p[0]) < .5: m = 2; put("low", p+g.normal(0, .15, (m, 3)), st(U(-.5, .1, m), g.normal(0, .10, m), U(.05, .20, m)), f+U(0, 1, m), U(12, 22, m), U(.25, .45, m), U(1.2, 2.2, m))
    n = 270; b = 584+24*g.random(n); y = 8+g.choice([-1, 1], n)*(np.abs(g.normal(0, 16, n))+9*ss(598, 610, b)); put("spill", st(EDGE+U(-1.5, .8, n), y, slope(EDGE)+U(-.4, 1.8, n)), st(U(-.55, -.15, n), g.normal(0, .03, n), U(-.42, -.02, n)), b, U(30, 52, n), U(1.9, 3.6, n), U(7, 11.5, n))
    for f, c, m, sp, up in ((483, (0, -.3, .1), 16, .20, .05), (503.3, (0, 14.6, -.6), 26, .32, .06), (515, (-.4, 13.2, -.6), 26, .34, .10), (529.3, (SX0-1.2, 14, float(slope(SX0-1.2))+.2), 70, .60, .20)): a = U(0, 6.28, m); q = sp*U(.35, 1.2, m); put("hit", np.array(c)+st(np.cos(a)*.4, np.sin(a)*.4, .05), st(np.cos(a)*q, np.sin(a)*q, up*U(.1, 1.2, m)), f+U(0, 1.5, m), U(16, 34, m), U(.5, .9, m), U(2.6, 4.8, m))
    n = 70; a = U(0, 6.28, n); q = U(.45, 1.3, n); put("stamp", PAWN+st(np.cos(a)*1.5, np.sin(a)*1.5, .25), st(np.cos(a)*q, np.sin(a)*q, U(.02, .12, n)), 622.5+U(0, 1.5, n), U(12, 26, n), U(.4, .8, n), U(2.2, 4.2, n))
    n = 120; x, y = U(-30, 42, n), U(-18, 40, n); keep = (np.abs((x/S+.5) % 1-.5) > .30) | (np.abs((y/S+.5) % 1-.5) > .30); put("mist", st(x, y, U(-13, -8, n))[keep], (U(-.02, .02, (n, 3))*[1, 1, .1])[keep], 330, 260+0*x[keep], U(8, 13, n)[keep], U(15, 22, n)[keep])
    n = 46; put("mist", st(EDGE-U(2, 9, n), U(-28, 58, n), LAKE+U(.5, 2.5, n)), st(U(-.05, 0, n), 0*U(0, 1, n), 0*U(0, 1, n)), 590, 330, U(5, 8, n), U(12, 18, n)); r = {k: np.concatenate(v) for k, v in O.items()}
    for k, drag in (("spray", .07), ("wall", .045), ("trail", .05), ("spill", .02), ("stamp", .12), ("low", .05)): clear(r, k, drag, g)
    lonely(r); shades(r)
    print({k[:-4]: len(v) for k, v in r.items() if k.endswith("_pos")}); return r
def shades(r, drag=dict(wall=.045, trail=.05, spill=.02, low=.05, spray=.07)):
    """brightness of every puff: 1 on the crest of the wave, darker towards its foot, and in the shadow behind the marble horse, so that he stands out white (594-640)"""
    w = np.array(WARP)
    for k, dr in drag.items():
        n = len(r[k+"_born"]); q_ = np.full(n, 9.); hi = np.zeros(n); m = np.zeros(n)
        for f in range(594, 642, 1):
            T = float(np.interp(f, w[:, 0], w[:, 1])); t = T-r[k+"_born"]; on = (t > 0) & (t < r[k+"_life"]); p = r[k+"_pos"]+r[k+"_v"]*((1-np.exp(-dr*np.maximum(t, 0)))/dr)[:, None]; c, l = kn_cam.where(f); H_ = A.root(f)+np.array([.3, 0, 3.]); F = H_-c; D = np.linalg.norm(F); F /= D; d = p-c; a = d@F; off = np.linalg.norm(d-a[:, None]*F, axis=1)/np.maximum(a, .1); R_ = .5*r[k+"_s1"]/np.maximum(a, .1)
            q_ = np.where(on & (a > D-.5), np.minimum(q_, np.maximum(0, off-.45*R_)/(4.2/D)), q_)
        z0 = slope(r[k+"_pos"][:, 0]); up = np.clip((r[k+"_pos"][:, 2]-z0)/5., 0, 1); r[k+"_sh"] = ((.78+.22*up)*(.56+.44*ss(.55, 2.3, q_))).astype(np.float32); print("  shade", k, "behind the hero", int((q_ < 1.2).sum()), "of", n)
def lonely(r, drag=dict(wall=.045, trail=.05, spill=.02, low=.05, hit=.08)):
    """a single puff against the sun is only a bright ring, like a soap bubble: keep trail and low puffs only where others lie over them"""
    G_ = list(drag); at = lambda k, f: (r[k+"_pos"]+r[k+"_v"]*((1-np.exp(-drag[k]*np.maximum(f-r[k+"_born"], 0)))/drag[k])[:, None], (f-r[k+"_born"])/r[k+"_life"]); cnt = {k: np.zeros(len(r[k+"_born"])) for k in ("trail", "low", "hit")}; n_ = {k: np.zeros(len(r[k+"_born"])) for k in cnt}
    for f in range(484, 646, 2):
        P, S_ = [], []
        for k in G_: p, q = at(k, f); on = (q > .04) & (q < .85); P.append(p[on]); S_.append((r[k+"_s0"]+(r[k+"_s1"]-r[k+"_s0"])*np.clip(q, 0, 1)**.45)[on])
        P, S_ = np.concatenate(P), np.concatenate(S_)
        for k in cnt:
            p, q = at(k, f); i = np.nonzero((q > .1) & (q < .8))[0]
            if len(i): s = (r[k+"_s0"]+(r[k+"_s1"]-r[k+"_s0"])*np.clip(q, 0, 1)**.45)[i]; D = np.linalg.norm(p[i][:, None]-P[None], axis=-1); cnt[k][i] += ((D < .5*(s[:, None]*.6+S_[None])) & (S_[None] > .5*s[:, None])).sum(1)-1; n_[k][i] += 1
    for k in cnt:
        keep = cnt[k]/np.maximum(n_[k], 1) >= 1.3; print("  lonely", k, (~keep).sum(), "of", len(keep))
        for q in ("pos", "v", "born", "life", "s0", "s1"): r[k+"_"+q] = r[k+"_"+q][keep]
def clear(r, k, drag, g):
    """no powder between the lens and the marble horse after the stamp (622-656), little behind his head: white against the dark cliff"""
    n = len(r[k+"_born"]); bad = np.zeros(n, bool); thin = np.zeros(n, bool); w = np.array(WARP)
    for f in range(618, 657, 2):
        t = np.interp(f, w[:, 0], w[:, 1])-r[k+"_born"]; q = t/r[k+"_life"]; on = (q > 0) & (q < 1); q = np.clip(q, 0, 1); p = r[k+"_pos"]+r[k+"_v"]*((1-np.exp(-drag*np.maximum(t, 0)))/drag)[:, None]; R_ = .42*(r[k+"_s0"]+(r[k+"_s1"]-r[k+"_s0"])*q**.45)
        c, l = kn_cam.where(f); h = A.root(f)+np.array([.6, 0, 3.6]); F = h-c; D = np.linalg.norm(F); F = F/D; d = p-c; a = d@F; off = np.linalg.norm(d-a[:, None]*F, axis=1); bad |= on & (a > 0) & (a < D+.5) & (off < R_+.45*a) & (f >= 621); thin |= on & (a >= D+.5) & (off < R_*.5+.42*a) & (f >= 626) & (p[:, 2] > LAKE+2.5)
    keep = ~bad & (~thin | (g.random(n) < .22)); print("  clear", k, "in front", bad.sum(), "behind", (thin & ~bad).sum(), "of", n)
    for q in ("pos", "v", "born", "life", "s0", "s1"): r[k+"_"+q] = r[k+"_"+q][keep]
def card(d, g, a0=None):
    n = len(d["b"]); p = d["p"]; zg = np.where(p[:, 0] > EDGE, slope(np.minimum(p[:, 0], -7)), LAKE); d["sh"] = np.clip(.08+(p[:, 2]-zg)/np.where(p[:, 0] > EDGE, 8., 15.)+g.normal(0, .10, n), 0, 1).astype(np.float32); d["a0"] = np.clip(np.interp(d["r"], [.5, 1.3], [.62, .22])+g.uniform(-.06, .10, n), .1, .75).astype(np.float32); d["seed"] = g.random(n).astype(np.float32); d["roll"] = g.uniform(0, 6.28, n).astype(np.float32); d["spin"] = g.normal(0, .010, n).astype(np.float32); return d
def ring(f, c, n, r, sp, g, up=.10):
    a = g.uniform(0, 6.28, n); q = sp*g.uniform(.35, 1.2, n); return emit(f+g.uniform(0, 1.5, n), np.array(c)+st(np.cos(a)*.3, np.sin(a)*.3, .05), st(np.cos(a)*q, np.sin(a)*q, up*g.uniform(.1, 1.2, n)), r*g.uniform(.4, 1.2, n), g.uniform(18, 38, n), .002, .09, idx=g.integers(0, 6, n), grow=1.5, att=2.5, g=g, spin=.06)
def burst(f, c, n, r, out_, up, g, floor=None, gr=.045, spread=.5, k=.012, nidx=8, spin=.16, l=90):
    a = g.uniform(0, 6.28, n); q = g.random(n)**.7; R_ = r[0]+(r[1]-r[0])*g.random(n)**2.6; s = (r[1]/R_)**.25*.8; return emit(f+g.uniform(0, .6, n), np.array(c)+st(np.cos(a)*q*spread, np.sin(a)*q*spread, .0), st(np.cos(a)*out_*g.uniform(.3, 1.1, n)*s, np.sin(a)*out_*g.uniform(.3, 1.1, n)*s, up*g.uniform(.35, 1.1, n)*s), R_, l, gr, k, floor, g.integers(0, nidx, n), 0., 1., g, spin)
def chunks(seed=6):
    """broken ice and snow blocks thrown up by the hooves (not the stamp)"""
    g = np.random.default_rng(seed); out = [burst(482.5, (0, -.9, 0), 70, (.07, .42), .26, .40, g), burst(503, (0, 14.7, -.8), 110, (.08, .55), .34, .46, g), burst(515, (-.3, 13.0, -.8), 110, (.08, .60), .32, .44, g)]
    c = (SX0-1.4, 14, float(slope(SX0-1.4))); out.append(burst(529, c, 190, (.08, .70), .46, .52, g, floor=None, gr=.040, l=46))
    for f in range(531, 594, 1):
        for h in ("front_leg_foot_l", "front_leg_foot_r", "back_leg_toe_l", "back_leg_toe_r"):
            p = A.bone(f, h)
            if p[2]-slope(p[0]) < .35: m = 5; out.append(emit(f+g.uniform(0, 1, m), p+g.normal(0, .12, (m, 3)), st(g.uniform(-.75, .35, m), g.normal(0, .16, m), g.uniform(.10, .42, m)), .03+.15*g.random(m)**2.5, 34, .035, .01, idx=g.integers(0, 8, m), grow=0., att=1., g=g, spin=.25))
    n = 1500; b = 534+58*g.random(n); y = 14+g.uniform(-22, 22, n); x = front(b)+g.uniform(1, 16, n); ok = x < -9.6; out.append(emit(b[ok], st(x, y, slope(x)+.2)[ok], st(g.uniform(-1.5, -.7, n), g.normal(0, .12, n), g.uniform(.10, .55, n))[ok], (.05+.42*g.random(n)**3)[ok], 50, .030, .008, idx=g.integers(0, 8, ok.sum()), grow=0., att=1., g=g, spin=.2))
    n = 420; b = 590+44*g.random(n); y = 14+g.normal(0, 14, n); out.append(emit(b, st(np.full(n, EDGE-.3), y, slope(EDGE)+.3), st(g.uniform(-.6, -.15, n), 0*b, g.uniform(-.05, .2, n)), .08+.7*g.random(n)**3, 80, .05, .006, LAKE+.05, g.integers(0, 8, n), 0., 1., g, .14))
    d = cat(*out); keep = np.ones(len(d["b"]), bool)                    # no block in front of the horse, none on the lens
    for f in range(482, 640):
        t = f-d["b"]; on = (t > 0) & (t < d["l"]); t = np.minimum(np.maximum(t, 0), d["tl"]); D = (1-np.exp(-.010*t))/.010; p = d["p"]+d["v"]*D[:, None]; p[:, 2] -= d["gr"]*t*t/2; c = kn_cam.where(f)[0]; h = A.root(f)+np.array([0, 0, 3.])-c; L = np.linalg.norm(h); h = h/L; q = p-c; a = q@h; r = np.linalg.norm(q-a[:, None]*h, axis=1); keep &= ~(on & ((np.linalg.norm(q, axis=1) < 1.5+d["r"]*2) | ((a > 0) & (a < L-1.5) & (r < .35+a*.22) & (d["r"] > .05))))
    print("chunks kept", keep.sum(), "of", len(keep)); return {k: v[keep] for k, v in d.items()}
def specks(seed=7):
    """fine powder: spheres of one to four pixels, lit by the sun"""
    g = np.random.default_rng(seed); U = g.uniform; out = []; R = lambda n, a, b: a+(b-a)*g.random(n)**3
    n = 60000; b = 533+64*g.random(n); y = 14+g.normal(0, 15, n); s = U(0, 22, n); x = front(b)+s; ok = x < -9.6; out.append(emit(b[ok], st(x, y, slope(x)+U(.1, 1., n)+np.maximum(0, s-9)*U(0, .45, n))[ok], st(U(-1.25, -.3, n), g.normal(0, .12, n), U(.05, .50, n))[ok], R(n, .006, .030)[ok], U(26, 50, n)[ok], .014, .035, grow=0, att=1.5, g=g))
    for f in range(530, 594):
        for h in ("front_leg_foot_l", "front_leg_foot_r", "back_leg_toe_l", "back_leg_toe_r"):
            p = A.bone(f, h)
            if p[2]-slope(p[0]) < .45: m = 130; out.append(emit(f+U(0, 1, m), p+g.normal(0, .1, (m, 3)), st(U(-.6, .5, m), g.normal(0, .17, m), U(.03, .5, m)), R(m, .006, .024), U(14, 34, m), .022, .05, grow=0, att=1., g=g))
    n = 26000; b = 587+34*g.random(n); y = 8+g.choice([-1, 1], n)*(np.abs(g.normal(0, 14, n))+9*ss(600, 614, b)); out.append(emit(b, st(EDGE+U(-1.6, .6, n), y, slope(EDGE)+U(-.3, 1.8, n)), st(U(-.75, -.1, n), g.normal(0, .06, n), U(-.05, .3, n)), R(n, .006, .030), U(40, 70, n), .024, .03, LAKE, grow=0, att=1.5, g=g))
    for f, c, m, o, u in ((482.5, (0, -.6, .05), 3500, .30, .34), (503, (0, 14.6, -.75), 6000, .42, .40), (515, (-.3, 13.2, -.75), 4500, .36, .38), (529, (SX0-1.4, 14, float(slope(SX0-1.4))+.1), 14000, .62, .60)):
        a = U(0, 6.28, m); q = U(.05, 1.1, m); out.append(emit(f+U(0, 2, m), np.array(c)+g.normal(0, .25, (m, 3))*[1, 1, .2], st(np.cos(a)*o*q, np.sin(a)*o*q, u*U(.0, 1.1, m)), R(m, .006, .028), U(24, 46, m), .020, .05, grow=0, att=1., g=g))
    return cat(*out)
def crystals(seed=8):
    """ice needles in the air everywhere around the lens: they show the speed"""
    g = np.random.default_rng(seed); out = []; f = g.uniform(421, 690, 5200); f = np.sort(f); C = np.array([kn_cam.where(q)[0] for q in f]); d = g.normal(size=(len(f), 3)); d /= np.linalg.norm(d, axis=1)[:, None]; r = 1.6+9*g.random(len(f))**.6; out.append(emit(f-34, C+d*r[:, None], g.normal(0, .010, (len(f), 3))+[0, 0, -.012], .0035+.008*g.random(len(f))**2, 70, 0., .001, grow=0., att=10., g=g)); return out[0]
# ------------------------------------------------------------------ the stamp
WARP = [(600, 600.), (626.5, 626.5), (629, 627.6), (638, 629.2), (643, 632.4), (650, 641), (690, 690)]
def stamp_ice(seed=10):
    """splinters: long crystals and blocks, thrown up in a crown, hang in the air while time stands still"""
    g = np.random.default_rng(seed); n = 520; a = g.uniform(0, 6.28, n); r0 = g.uniform(.6, 2.6, n); q = g.uniform(.25, 1., n); size = .04+.36*g.random(n)**3; k = (.35/size)**.22; b = 621.5+r0*.5
    front_ = np.cos(a-2.80) > .55; q = np.where(front_, q*.35, q)
    A_ = emit(b, PAWN+st(np.cos(a)*r0, np.sin(a)*r0, .0), st(np.cos(a)*q*.62*k, np.sin(a)*q*.62*k, g.uniform(.35, 1.25, n)*k*np.where(front_, .35, 1.)), size, 60, .070, .02, LAKE-.4, g.integers(0, 8, n), 0., 1., g, .13); w = np.array(WARP); keep = np.ones(n, bool)
    for f in range(623, 652):                                                       # nothing between the lens and the marble horse
        c = kn_cam.where(f)[0]; F = A.root(f)+np.array([.3, 0, 3.6])-c; D = np.linalg.norm(F); F /= D; t = np.interp(f, w[:, 0], w[:, 1])-A_["b"]; ok = (t > 0) & (t < A_["l"]); t = np.minimum(np.maximum(t, 0), A_["tl"]); e = A_["p"]+A_["v"]*((1-np.exp(-.02*t))/.02)[:, None]-c; e[:, 2] -= A_["gr"]*t*t/2; b_ = e@F; keep &= ~(ok & (b_ > 0) & (b_ < D-.6) & (np.linalg.norm(e-b_[:, None]*F, axis=1) < .27*b_+A_["r"]*.5))
    print("splinters kept", keep.sum(), "of", n); return {k: v[keep] for k, v in A_.items()}
def stamp_puffs(seed=11):
    g = np.random.default_rng(seed); n = 170; a = g.uniform(0, 6.28, n); q = g.uniform(.5, 1.5, n); return card(emit(622.5+g.random(n)*1.5, PAWN+st(np.cos(a)*1.4, np.sin(a)*1.4, .15), st(np.cos(a)*q, np.sin(a)*q, g.uniform(.0, .20, n)), g.uniform(.16, .50, n), g.uniform(10, 20, n), .003, .11, idx=0, grow=1.9, att=2., g=g, spin=.06), g)
def stamp_drops(seed=12):
    g = np.random.default_rng(seed); n = 11000; a = g.uniform(0, 6.28, n); a = a[np.cos(a-2.80)+g.normal(0, .25, n) < .25]; n = len(a); lob = .72+.38*np.array([noise(np.array([np.cos(x)*1.9, np.sin(x)*1.9, 3.]), 3) for x in a]) if False else .72+.38*noise(st(np.cos(a)*2.4, np.sin(a)*2.4, 3.), 3); q = g.random(n)**.6; return emit(622.4+g.random(n)*2., PAWN+st(np.cos(a)*1.2, np.sin(a)*1.2, .0), st(np.cos(a)*(.12+.62*q*g.uniform(.6, 1.1, n)), np.sin(a)*(.12+.62*q*g.uniform(.6, 1.1, n)), lob*1.15*g.uniform(.2, 1.05, n)), .005+.024*g.random(n)**4, 60, .070, .02, LAKE-.3, 0, 0., 1., g)
CF0, CF1 = 621, 662; CN, CH = 420, 40
def crown():
    """the water: a thrown crown with fingers, two skins. every frame baked in warped time"""
    a = np.arange(CN)/CN*2*np.pi; h = np.linspace(0, 1, CH); H_, A_ = np.meshgrid(h, a, indexing="ij"); c, s = np.cos(A_), np.sin(A_); lob = noise(st(c*2.4, s*2.4, 3.+0*c), 3); fin = np.maximum(0, noise(st(c*7.5, s*7.5, 1.+0*c), 5)); lens = 1-.80*ss(.1, .75, np.cos(A_-2.80)); out = []; w = np.array(WARP)
    for f in range(CF0, CF1+1):
        t = max(0., float(np.interp(f, w[:, 0], w[:, 1]))-622.3); top = np.maximum(.0, (1.05*t-.078*t*t)*(.62+.42*lob)+min(t, 7.)*.60*fin)*(1-float(ss(8.5, 13.5, t)))*lens*.72; r = 1.15+.24*t*(1-.3*np.exp(-t/6))+(.42*H_**1.6)*t*.42*(1+.3*lob); z = H_*np.where(top > 0, top, 0)-.15; rip = .05*np.sqrt(t+.01)*noise(st(c*9, s*9, H_*5-t*.25), 8)+.10*H_*noise(st(c*4, s*4, H_*3-t*.12), 9)*min(t, 6)/3; th = (.11*(1-H_)+.022+.05*np.exp(-((H_-.97)/.05)**2))*min(1, t/2.5); r = r+rip; o = st(c*(r+th), s*(r+th), z); i = st(c*(r-th), s*(r-th), z-.02*0); out.append(np.concatenate([o.reshape(-1, 3), i.reshape(-1, 3)])+PAWN)
    G = grid_faces(CH, CN, True); n = CN*CH; j = np.arange(CN); top = np.stack([(CH-1)*CN+j, (CH-1)*CN+(j+1) % CN, n+(CH-1)*CN+(j+1) % CN, n+(CH-1)*CN+j], 1); return dict(P=np.array(out, np.float32), F=np.concatenate([G, G[:, ::-1]+n, top]))
TX, TY = (EDGE-60.25, EDGE-1.), (-22, 50); TF0, TF1 = 620, 690; GIJ = (-3, 1)
def euler(M): cy = np.hypot(M[..., 0, 0], M[..., 1, 0]); return st(np.arctan2(M[..., 2, 1], M[..., 2, 2]), np.arctan2(-M[..., 2, 0], cy), np.arctan2(M[..., 1, 0], M[..., 0, 0]))
def tilt_euler(a, th):
    x, y = np.sin(a), -np.cos(a); c, s = np.cos(th), np.sin(th); C = 1-c; return euler(np.stack([st(c+x*x*C, x*y*C, y*s), st(x*y*C, c+y*y*C, -x*s), st(-y*s, x*s, c+0*a)], -2))
def tiles(seed=2):
    g = np.random.default_rng(seed); ij = np.array([(i, j) for i in range(-17, 9) for j in range(-15, 16) if TX[0] < PAWN[0]+i*TILE < TX[1] and (i, j) != GIJ]); C = PAWN[:2]+ij*TILE; r = np.hypot(ij[:, 0], ij[:, 1]); a = np.arctan2(ij[:, 1], ij[:, 0]); n = len(ij); T = TF1-TF0+1
    P = np.zeros((T, n, 3)); R = np.zeros((T, n, 3)); S_ = np.zeros((T, n)); hit = HIT_+r*1.15+(r > 0)*g.uniform(-.3, .3, n); rnd = g.uniform(-1, 1, (n, 4)); w = np.array(WARP); ca = np.arctan2(kn_cam.GATE[1]-PAWN[1], kn_cam.GATE[0]-PAWN[0]); near = np.cos(a-ca); nk = 1-.62*ss(.35, .85, near)
    top = np.radians(np.interp(r, [0, 1, 1.5, 2.3, 3.2, 4.3, 6, 9, 14], [0, 16, 30, 62, 58, 42, 22, 9, 3]))*(1+.10*rnd[:, 0])*nk; lift = np.interp(r, [0, 1, 1.5, 2.3, 3.2, 4.3, 6, 9], [0, .25, .6, 1.5, 1.4, .8, .3, 0])*nk; end = np.interp(r, [0, 1.5, 2.3, 3.2, 4.3, 6, 9, 14], [0, .8, .92, .88, .8, .6, .4, .3])
    for i in range(T):
        t = np.interp(TF0+i, w[:, 0], w[:, 1])-hit; tp = np.maximum(t, 0); up = np.minimum(1.12, 1-np.exp(-tp/5.5)*np.cos(tp*.18)); se = ss(16, 44, tp); k = up*(1-se*(1-end))*np.where(near > .5, ss(4, 16, tp-3), 1.); bob = np.exp(-tp/22)*np.sin(tp*.42); th = top*k+bob*.06*(r > .5)
        P[i, :, 0] = C[:, 0]+np.cos(a)*lift*k*.7; P[i, :, 1] = C[:, 1]+np.sin(a)*lift*k*.7; P[i, :, 2] = LAKE+lift*k*1.1+bob*.34*(r > .5)+np.sin(np.abs(th))*TILE*.30; m = r < .5; P[i, m, 2] = LAKE-9.*ss(0, 5, tp[m]); R[i] = tilt_euler(a, th); S_[i] = (t > 0)
    return dict(P=P.astype(np.float32), R=R.astype(np.float32), S=S_.astype(np.float32), hit=np.interp(hit, w[:, 1], w[:, 0]).astype(np.float32), kind=((ij[:, 0]+ij[:, 1]) % 2).astype(np.float32), r=r.astype(np.float32), ij=ij)
# ------------------------------------------------------------------ the forest
def trees(seed=13):
    g = np.random.default_rng(seed); n = 9000; x = g.uniform(EDGE+1.2, -12, n); y = g.uniform(-34, 62, n); d = fbm(st(x*.07, y*.07, 0*x), 3, seed=21); off = np.abs(y-14); ok = d > np.interp(off, [0, 4, 9, 30], [.42, .24, -.02, -.32]); x, y = x[ok], y[ok]; n = len(x); off = np.abs(y-14); h = g.uniform(.7, 1.9, n)*(1+.75*g.random(n)**4)*(1+.35*ss(14, 30, off))
    c = np.array([kn_cam.where(f)[0] for f in range(512, 597)]); m = np.min(np.hypot(x[:, None]-c[None, :, 0], y[:, None]-c[None, :, 1])-(h[:, None]*.36+.35)+99*(np.interp(x, [EDGE, 0], [0, 0])[:, None]+c[None, :, 2]-slope(x)[:, None] > h[:, None]+.35), 1); ok = m > 0; x, y, h = x[ok], y[ok], h[ok]; n = len(x)
    z, _ = L.vz(x, y); steep = z-slope(x); ok = steep < 26; x, y, z, h = x[ok], y[ok], z[ok], h[ok]; n = len(x); off = np.abs(y-14); ff = np.arange(520, 620, .5); rx_ = np.where(ff < TO, runx(np.minimum(ff, TO)), EDGE+(TO-ff)); hit = np.interp(-(x+1.2+np.interp(off, [0, 3, 10, 24, 40], [0, 0, -3.5, -7, -22])), -rx_, ff)+g.normal(0, .8, n); hit = np.where(off > 34, 9999, hit)
    F0_, F1_ = 526, 606; T = F1_-F0_+1; P = np.zeros((T, n, 3)); R = np.zeros((T, n, 3)); S_ = np.zeros((T, n)); yw = g.uniform(0, 6.28, n); da = np.pi+g.normal(0, .45, n)
    for i in range(T):
        t = np.maximum(0, F0_+i-hit); th = np.radians(np.minimum(6*t+1.1*t*t, 97)); f = tilt_euler(da, th); P[i] = st(x-.10*t*t*0-.55*np.maximum(0, t-6), y, z-.10-.12*np.maximum(0, t-7)); R[i] = f; S_[i] = h*np.clip((22-t)/6, 0, 1)
    k = hit < 9000; far = {"P": np.concatenate([P[:1, ~k]]), "R": np.stack([0*x[~k], 0*x[~k], yw[~k]], -1)[None].astype(np.float32), "S": S_[:1, ~k].astype(np.float32), "I": g.integers(0, 4, (~k).sum())[None].astype(np.float32)}
    # more firs on the far walls and around the lake
    m = 9000; X = g.uniform(EDGE-70, EDGE+4, m); Y = g.uniform(-60, 90, m); W = np.abs(Y-14-3*np.sin(X*.05)); zz, _ = L.vz(X, Y); dz = np.hypot(L.vz(X+.6, Y)[0]-zz, L.vz(X, Y+.6)[0]-zz)/.6; ok = (W > 31) & (zz > LAKE+.4) & (dz < 1.15) & (X < EDGE-2) & (fbm(st(X*.06, Y*.06, 0*X), 3, seed=22) > -.12); q = ok.sum()
    far = {"P": np.concatenate([far["P"], st(X, Y, zz-.12)[ok][None]], 1).astype(np.float32), "R": np.concatenate([far["R"], np.stack([0*X[ok], 0*X[ok], g.uniform(0, 6.28, q)], -1)[None]], 1).astype(np.float32), "S": np.concatenate([far["S"], g.uniform(1., 2.3, q)[None]], 1).astype(np.float32), "I": np.concatenate([far["I"], g.integers(0, 4, q)[None]], 1).astype(np.float32)}
    I = np.tile(g.integers(0, 4, k.sum()), (T, 1)).astype(np.float32); print("trees", k.sum(), "static", far["P"].shape[1]); return dict(P=P[:, k].astype(np.float32), R=R[:, k].astype(np.float32), S=S_[:, k].astype(np.float32), I=I, fP=far["P"], fR=far["R"], fS=far["S"], fI=far["I"])
def guards(seed=15):
    g = np.random.default_rng(seed); L_ = []; fs = np.arange(512, 597, .25); C = np.array([kn_cam.where(f)[0] for f in fs]); kinds = ["pawn", "rook", "pawn", "bishop", "pawn", "knight", "pawn", "rook", "pawn", "bishop", "pawn", "pawn"]; X = np.linspace(-22.5, EDGE+4.5, len(kinds))
    for k, x in enumerate(X):
        i = np.argmin(np.abs(C[:, 0]-x)); cy = C[i, 1]; s = (1 if cy > 14 else -1) if abs(cy-14) > 1.6 else (1 if k % 2 else -1); sc = PK*(.80+.12*g.random()); y = cy+s*(sc*.17+1.05+.5*g.random()); y = y if abs(y-14) > 3.5 else 14+s*3.7; hit = float(np.interp(-(x+1.0), -runx(np.arange(529, 595.)), np.arange(529, 595.))); L_.append((k, x, y, float(slope(x))-.25, sc, hit+abs(y-14)*.35, g.uniform(-.5, .5)))
    print([(kinds[int(q[0])], round(q[1], 1), round(q[2], 1), round(q[5], 1)) for q in L_]); return dict(G=np.array(L_), kinds=np.array(kinds))
JOBS = dict(guards=guards, herd=herd, lib=library, puffs=puffs, chunks=chunks, specks=specks, crystals=crystals, s_ice=stamp_ice, s_drops=stamp_drops, crown=crown, tiles=tiles, trees=trees)
if __name__ == "__main__":
    for n in sys.argv[1:] or JOBS:
        t = time.time(); d = JOBS[n](); np.savez(os.path.join(OUT, n+".npz"), **d); print(n, {k: v.shape for k, v in d.items() if k in ("P", "p", "V", "S", "fP")}, "nan", sum(int(np.isnan(v).sum()) for v in d.values() if v.dtype.kind == "f"), "%.1fs" % (time.time()-t), flush=True)
