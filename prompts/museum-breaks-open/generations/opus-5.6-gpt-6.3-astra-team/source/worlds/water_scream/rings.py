"""the sea of the scream, 750-830: the ring waves of version 1 (same centre, start, length 15 m, 2 m a frame, height, same end) as real breaking swells.
Every crest is uneven along its length (high and low stretches), leans forward and breaks where it is steep; white water runs with the crest, lace stays behind where it broke and thins out.
At both ends (750, 830) and outside the rings it is exactly the old sheet with its old material: attribute mx = share of the new water"""
import sys, os, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(HERE), "water_wave")]
import warp as wp, mk, ocean
from skin import tile, A2, V3, F1, DEV
C = np.load(os.path.join(HERE, "cam.npz")) if os.path.exists(os.path.join(HERE, "cam.npz")) else None
START, END, LAM, PER, HGT, SHP, FALL = 747., 835., 15., 7.5, 2.3, 2.3, .0035
def sm(a, b, x): q = np.clip((x-a)/(b-a), 0, 1); return q*q*(3-2*q)
def lin(a, b, x): return float(np.clip((x-a)/(b-a), 0, 1))
env = lambda f: float(sm(START, START+10, f)*(1-sm(END-20, END, f)))                       # as in sc_bl.rings_group
share = lambda f: float(sm(750, 757, f)*(1-sm(820, 829.5, f)))
V2 = wp.array(dtype=wp.vec2); SD = 91
@wp.func
def ns(p: wp.vec3, s: int): return wp.noise(wp.uint32(s), p)
@wp.func
def ramp(a: float, b: float, x: float): return wp.smoothstep(a, b, x)
@wp.kernel
def k_ring(X: V2, cx: float, cy: float, f: float, en: float, mxf: float, h1x: A2, h1y: A2, h1z: A2, L1: float, h2: A2, L2: float, out: V3, foam: F1, fw: F1, mx: F1, ring: F1, c1: V3, c2: V3, glow: F1, wob: A2):
    t = wp.tid(); x = X[t][0]; y = X[t][1]; dx = x-cx; dy = y-cy; r = wp.sqrt(dx*dx+dy*dy)+1.0e-3; ux = dx/r; uy = dy/r; T = f-747.0; w = 6.2831853
    # ---- version 1
    gx = wp.clamp(dx*0.5+300.0, 0.0, 598.9); gy = wp.clamp(dy*0.5+300.0, 0.0, 598.9); ig = int(gx); jg = int(gy); ga = gx-float(ig); gb = gy-float(jg); nw = (wob[ig, jg]*(1.0-ga)+wob[ig+1, jg]*ga)*(1.0-gb)+(wob[ig, jg+1]*(1.0-ga)+wob[ig+1, jg+1]*ga)*gb; ro = r+(nw-0.5)*3.0      # the old wobble, from the map of base.py
    c0 = wp.cos(w*(ro/15.0-T/7.5))*0.5+0.5; fr0 = 1.0-ramp(-1.5, 5.25, ro-T*2.0); old = wp.pow(c0, 2.3)*fr0*en*2.3/(1.0+r*0.0035)
    # ---- new: crests that are bent, uneven and lean forward
    q = r+4.2*ns(wp.vec3(x*0.022, y*0.022, 1.0), 91)+1.5*ns(wp.vec3(x*0.075, y*0.075, 5.0), 91); ph = q/15.0-T/7.5; k = wp.floor(ph+0.5); e = ph-k      # e > 0: ahead of the crest
    a = 0.80+0.85*ns(wp.vec3(x*0.040, y*0.040, k*7.7), 92)+0.45*ns(wp.vec3(x*0.12, y*0.12, k*3.1), 93); a = wp.clamp(a, 0.25, 1.55)
    hh = fr0*en*2.45/(1.0+r*0.0035)*a; es = e+0.055*wp.sin(w*e); cc = wp.cos(w*es)*0.5+0.5; p1 = wp.pow(cc, 2.6)
    br = wp.smoothstep(0.80, 1.18, a+0.35*ns(wp.vec3(x*0.30, y*0.30, k*5.3), 94))*wp.smoothstep(0.25, 0.8, fr0*en)          # this stretch breaks
    ac = wp.atan2(dy, dx)*wp.max(r, 6.0); mv = q-T*2.0                                                                  # place along the crest, place that travels with it
    roll = br*wp.smoothstep(-0.050, 0.015, e)*(1.0-wp.smoothstep(0.10, 0.25+0.06*ns(wp.vec3(ac*0.25, mv*0.2, k), 95), e))      # the white water that tumbles down the front
    lum = ns(wp.vec3(ac*0.55, mv*0.75, T*0.10), 96)+0.6*ns(wp.vec3(ac*1.3, mv*1.6, T*0.16), 97)+0.35*ns(wp.vec3(ac*3.1, mv*3.6, T*0.22), 98)
    z = hh*p1-0.10*hh+roll*(0.32+0.42*lum); dr = -1.55*wp.sin(w*es)*(hh/2.4)*(0.35+0.65*p1)+1.35*br*p1*p1*hh/2.4+roll*0.35*lum
    # ---- wind waves on top
    u = x/L1; v = y/L1; zc = tile(h1z, u, v); s1 = 0.55+0.45*(1.0-roll); X1 = wp.vec3(ux*dr+tile(h1x, u, v)*s1, uy*dr+tile(h1y, u, v)*s1, z+zc*s1+tile(h2, x/L2, y/L2)*0.8)
    m = mxf*wp.smoothstep(-9.0, 3.0, T*2.0+6.0-r); out[t] = wp.vec3(x, y, 0.0)+X1*m+wp.vec3(0.0, 0.0, old)*(1.0-m)
    # ---- foam: laid where a crest broke, thinner with every metre the crest has gone on; the lace map tears it
    bh = wp.max(-e, 0.0)+wp.where(e > 0.0, 1.0, 0.0)*(1.0-e); kb = k+wp.where(e > 0.0, 1.0, 0.0); ab = 0.80+0.85*ns(wp.vec3(x*0.040, y*0.040, kb*7.7), 92)+0.45*ns(wp.vec3(x*0.12, y*0.12, kb*3.1), 93); bb = wp.smoothstep(0.80, 1.18, ab+0.35*ns(wp.vec3(x*0.30, y*0.30, kb*5.3), 94)); pas = wp.smoothstep(3.0, 14.0, T*2.0-r)
    pt = 0.5+0.9*ns(wp.vec3(x*0.16, y*0.16, 2.0), 99)+0.5*ns(wp.vec3(x*0.45, y*0.45, 2.0), 99); tr = bb*pas*(0.80*wp.exp(-3.2*bh)+0.10)*(0.45+0.75*pt)+pas*0.16*pt; cap = 0.55*wp.smoothstep(0.80, 0.98, p1)*wp.smoothstep(0.7, 1.1, a)*fr0*en
    fo = wp.max(wp.max(tr, cap), roll*(0.86+0.30*lum)); foam[t] = wp.clamp(fo, 0.0, 1.25); fw[t] = wp.clamp(roll*1.6, 0.0, 1.0); mx[t] = m; ring[t] = old/2.3
    c1[t] = wp.vec3(x, y, 0.0); c2[t] = wp.vec3(ac, mv, 0.0); glow[t] = p1*hh/2.4*wp.smoothstep(-0.20, 0.10, e)
def grid(M, lens, H=1500, W=1700):
    """sheet that is even in the picture: rays through the picture down to the sea, wide enough for corners and mirrors"""
    P = M[:3, 3]; fwd = -M[:3, 2]; yaw = np.arctan2(fwd[1], fwd[0]); r = np.geomspace(max(1.2, P[2]*.25), 9000., H); a = yaw+np.linspace(-1.25, 1.25, W); R, A = np.meshgrid(r, a, indexing="ij"); X = np.stack([P[0]+R*np.cos(A), P[1]+R*np.sin(A)], -1).reshape(-1, 2); i, j = np.meshgrid(np.arange(H-1), np.arange(W-1), indexing="ij"); q = i*W+j
    return X.astype(np.float32), np.concatenate([np.stack([q, q+W+1, q+1], -1).reshape(-1, 3), np.stack([q, q+W, q+W+1], -1).reshape(-1, 3)]).astype(np.int32)
def fill(f, NA=240, NR=70):
    """the rest of the old disc (9 km all round): behind, beside and under the lens. No camera ray meets it, but without it the warm sky shines up from below on the face and the planks"""
    M = C["M"][int(f-C["f"][0])]; P = M[:3, 3]; fwd = -M[:3, 2]; yaw = np.arctan2(fwd[1], fwd[0]); r0 = max(1.2, P[2]*.25); r = np.r_[0., np.geomspace(.6, 9000., NR-1)]; d = np.linspace(-np.pi, np.pi, NA+1); R, D = np.meshgrid(r, d, indexing="ij"); V = np.stack([P[0]+R*np.cos(yaw+D), P[1]+R*np.sin(yaw+D), np.where((np.abs(D) < 1.25) & (R > r0), -.4, 0.)], -1).reshape(-1, 3).astype(np.float32); W = NA+1; i, j = np.meshgrid(np.arange(NR-1), np.arange(NA), indexing="ij"); q = (i*W+j).ravel(); ins = ((np.abs(D) < 1.2) & (R > r0*1.3)).ravel(); q = q[~(ins[q] & ins[q+1] & ins[q+W] & ins[q+W+1])]; K = len(V); Z = np.zeros(K, np.float32); Q = V*np.float32([1, 1, 0])
    return dict(V=V, F=np.concatenate([np.stack([q, q+W+1, q+1], -1), np.stack([q, q+W, q+W+1], -1)]).astype(np.int32), foam=Z, fw=Z, mx=Z, ring=Z, fcd=Q, fcd2=Q, rcd=Q, calm=Z+.15, dim=Z, L=np.tile(LDEEP, (K, 1)).astype(np.float32))
T1 = ocean.Tile(48., 1024, .30, 9., .075, 21, wind=(.4, 1.), spread=1., peak=5., chop=1.2); T2 = mk.T2
def sea(f, centre):
    i = int(f-C["f"][0]); M = C["M"][i]; X, F = grid(M, C["lens"][i][0]); K = len(X); wa = lambda q: wp.array(np.ascontiguousarray(q, np.float32), dtype=float, device=DEV); A = T1.at((f-700)/30.); h2 = T2.at((f-700)/30.)[2]; Z = lambda: wp.zeros(K, dtype=float, device=DEV); Y = lambda: wp.zeros(K, dtype=wp.vec3, device=DEV); o, c1, c2 = Y(), Y(), Y(); foam, fw, mx, ring, glow = Z(), Z(), Z(), Z(), Z()
    wp.launch(k_ring, K, [wp.array(X, dtype=wp.vec2, device=DEV), float(centre[0]), float(centre[1]), float(f), env(f), share(f), wa(A[0]), wa(A[1]), wa(A[2]), T1.L, wa(h2), T2.L, o, foam, fw, mx, ring, c1, c2, glow, wa(C["wob"])], device=DEV); g = glow.numpy()[:, None]; fm = foam.numpy()
    L = LDEEP*(1-.8*g)+LGLOW*g; return dict(V=o.numpy(), F=F, foam=fm, fw=fw.numpy(), mx=mx.numpy(), ring=ring.numpy(), fcd=c1.numpy(), fcd2=c2.numpy(), rcd=c1.numpy(), calm=np.zeros(K, np.float32)+.15, dim=np.zeros(K, np.float32), L=L.astype(np.float32))
LDEEP = np.array([.0035, .013, .030])*1.45; LGLOW = np.array([.020, .125, .135])*1.9
