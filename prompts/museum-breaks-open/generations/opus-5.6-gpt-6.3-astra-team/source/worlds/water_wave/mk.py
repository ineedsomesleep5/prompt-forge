"""python mk.py <sim> <frames a,b,c> <out folder> [m=4]: meshes for wcyc.py"""
import sys, os, time, numpy as np; sys.path.insert(0, r"D:\Blender Videos\museum\worlds\water_wave")
from skin import *; import store, ocean, cv2
from coat import unpack
CACHE = r"C:\Users\Guest\museum_water_cache\water_wave"; HERE = r"D:\Blender Videos\museum\worlds\water_wave"
import lights
from white import ragged
SHEAR = .55; WAT = dict(a=(.44, .086, .044), b=.021, milk=6.)
T0 = ocean.Tile(620., 1024, 5., 190., 1.7, 11, peak=85., chop=1.35); T1 = ocean.Tile(64., 1024, .30, 7., .085, 12, spread=1., peak=4., chop=1.2); T2 = ocean.Tile(7.3, 1024, .03, .9, .0045, 13, spread=.6, peak=.4)
def rip():
    h = T2.at(3.)[2]; h = (h-h.min())/(h.max()-h.min()); cv2.imwrite(os.path.join(HERE, "tex_rip.png"), (h*65535).astype(np.uint16))
@wp.kernel
def k_foam2(uv: wp.array(dtype=wp.vec2), P: V3, N: V3, f0: A2, L0: float, foam: F1, k: float, base: float, lines: float, h: float):
    t = wp.tid(); q = uv[t]; fl = wp.smoothstep(0.6, 0.95, N[t][2]); a = tile(f0, q[1]/L0, q[0]/L0)*k*fl
    c = wp.max(foam[t], a)+base; u = q[0]; v = q[1]; s = wp.uint32(91)      # never an even net: thick patches, torn lace, bare water between
    n = 1.25*wp.noise(s, wp.vec3(u*0.040, v*0.030, 0.5))+0.95*wp.noise(s, wp.vec3(u*0.12, v*0.085, 3.5))+0.60*wp.noise(s, wp.vec3(u*0.36, v*0.27, 7.5)); mid = 1.0-wp.smoothstep(0.75, 1.05, c); c = c+mid*(n*(0.30+0.55*c)-0.03)
    st = (1.0-wp.smoothstep(0.50, 0.90, N[t][2]))*lines
    if st > 0.0:                                       # where water climbs, old foam is drawn to long lines
        b = u+3.0*wp.noise(s, wp.vec3(u*0.06, v*0.018, 11.5)); r1 = 1.0-wp.abs(wp.noise(s, wp.vec3(b*0.13, v*0.007, 21.5)))*2.0; r2 = 1.0-wp.abs(wp.noise(s, wp.vec3(b*0.37, v*0.016, 31.5)))*2.0; m = wp.smoothstep(-0.15, 0.35, wp.noise(s, wp.vec3(b*0.05, v*0.030, 41.5)))
        c = wp.max(c*(1.0-0.45*st), st*m*(0.62*wp.pow(wp.max(r1, 0.0), 14.0)+0.50*wp.pow(wp.max(r2, 0.0), 10.0)))
    foam[t] = wp.max(c, 0.0)
@wp.kernel
def k_hem(uv: wp.array(dtype=wp.vec2), th: F1, P: V3, z0: float, h: float, foam: F1, Lo: V3, amt: float, tint: wp.vec3, cut: F1):
    """a thin torn sheet of falling water is full of air: it goes white in strands along the fall, never a pane of glass"""
    t = wp.tid(); z = z0+P[t][2]*h
    if z < 9.0: return
    s = wp.uint32(77); u = uv[t][0]; v = uv[t][1]; k = (1.0-wp.smoothstep(0.7, 4.5, th[t]))*amt*wp.smoothstep(9.0, 16.0, z)
    b = u+1.2*wp.noise(s, wp.vec3(u*0.2, v*0.05, 1.5)); r = wp.noise(s, wp.vec3(b*0.45, v*0.030, 2.5))+0.8*wp.noise(s, wp.vec3(b*1.3, v*0.075, 5.5))+0.55*wp.noise(s, wp.vec3(b*3.4, v*0.20, 9.5))
    cut[t] = wp.where(r < (k-0.78)*1.25 and amt > 0.5, 1.0, 0.0)      # and it is torn into strings
    foam[t] = wp.max(foam[t], k*(0.30+0.78*wp.smoothstep(-0.30, 0.42, r+(k-0.6)*0.5))); Lo[t] = Lo[t]*(1.0-0.55*k)+tint*(0.55*k)
@wp.kernel
def k_hembar(uv: wp.array(dtype=wp.vec2), P: V3, tip: wp.array(dtype=wp.vec4), de: F1, time: float, o: wp.vec3, h: float, foam: F1, Lo: V3, tint: wp.vec3, cut: F1, reach: float):
    """the end of the lip of the barrel (where white.trim turns it to drops): foam in strands along the fall, then strings with gaps, no cut edge"""
    t = wp.tid(); p = o+(P[t]+wp.vec3(0.5, 0.5, 0.5))*h; j = wp.clamp(int(P[t][1]+0.5), 0, tip.shape[0]-1); cut[t] = 0.0
    if p[2] < 4.0 or de[j] > 60.0: return
    q = tip[j]; a = p[0]-q[0]; b = p[2]-q[1]; l = wp.sqrt(a*a+b*b); d = de[j]*ragged(p[1], time); rem = wp.where(a*q[2]+b*q[3] >= 0.0, d-l, d+l); k = 1.0-wp.smoothstep(0.5, 16.0, rem)
    if rem < 0.0 and p[0] > 20.0: cut[t] = 1.0; return
    if k < 0.002 or rem < -2.5: return
    s = wp.uint32(77); u = uv[t][0]; v = uv[t][1]; e = u+1.2*wp.noise(s, wp.vec3(u*0.2, v*0.05, 1.5)); r = wp.noise(s, wp.vec3(e*0.45, v*0.030, 2.5))+0.8*wp.noise(s, wp.vec3(e*1.3, v*0.075, 5.5))+0.55*wp.noise(s, wp.vec3(e*3.4, v*0.20, 9.5))
    kc = 1.0-wp.smoothstep(0.5, reach, rem); cut[t] = wp.where(r < (kc-0.62)*1.9-0.12, 1.0, 0.0); foam[t] = wp.max(foam[t], k*(0.50+0.80*wp.smoothstep(-0.45, 0.30, r+(k-0.5)*0.6))); Lo[t] = Lo[t]*(1.0-0.6*k)+tint*(1.5*k*k)
@wp.kernel
def k_stretch(P: V3, N: V3, U: A3, Vf: A3, h: float, o: wp.vec3, sh: float, fall: float, amt: float, uv2: wp.array(dtype=wp.vec2), fw: F1):
    """where the flow has drawn the carried pattern out too far (or folded it) a fresh one takes over, which slides down with the water"""
    t = wp.tid(); p = P[t]; x = (p[0]-0.5)*0.5; y = (p[1]-0.5)*0.5; z = (p[2]-0.5)*0.5; e = 0.75; s = 1.0/(2.0*e*2.0*h); n = N[t]
    a = wp.vec3(samp(U, x+e, y, z)-samp(U, x-e, y, z), samp(U, x, y+e, z)-samp(U, x, y-e, z), samp(U, x, y, z+e)-samp(U, x, y, z-e))*s; b = wp.vec3(samp(Vf, x+e, y, z)-samp(Vf, x-e, y, z), samp(Vf, x, y+e, z)-samp(Vf, x, y-e, z), samp(Vf, x, y, z+e)-samp(Vf, x, y, z-e))*s+wp.vec3(0.0, sh, 0.0)
    a = a-n*wp.dot(a, n); b = b-n*wp.dot(b, n); A = wp.dot(a, a); B = wp.dot(a, b); C = wp.dot(b, b); m = (A+C)*0.5; q = wp.sqrt((A-C)*(A-C)*0.25+B*B); r = wp.sqrt((m+q)/wp.max(m-q, 1.0e-4))
    g = wp.max(wp.smoothstep(2.6, 6.0, r), 1.0-wp.smoothstep(0.10, 0.28, wp.sqrt(wp.max(m-q, 0.0)))); fw[t] = g*amt
    w = o+(p+wp.vec3(0.5, 0.5, 0.5))*h; uv2[t] = wp.vec2(w[1]+0.25*w[2], w[2]-0.6*w[0]+0.3*w[1]+fall)
def sm(a, b, x): q = np.clip((x-a)/(b-a), 0, 1); return q*q*(3-2*q)
def shoulder(y): return .03+.97*sm(99., 121., y)          # seen from outside the barrel runs out to a low shoulder towards the lens; without it one looks at the flat side of the box
def waves(t): a = T0.at(t); b = T1.at(t); c = T2.at(t)[2]; return [warr(q, float) if 0 else wp.array(np.ascontiguousarray(q, np.float32), dtype=float, device=DEV) for q in (*a, *b, c)]
def polar(M, f, W=1500, H=1500):
    """grid of the sea: even in the picture near the lens, thinner far out"""
    C = M[:3, 3]; fw = -M[:3, 2]; yaw = np.arctan2(fw[0], fw[1]); r = np.concatenate([np.geomspace(max(C[2]*.35, 2.), 60000., H)]); W = 2400 if f >= 380 else W; a = yaw+(np.arange(W)-(W-1)/2)*(1.44/1499); R, A = np.meshgrid(r, a, indexing="ij"); V = np.stack([C[0]+R*np.sin(A), C[1]+R*np.cos(A), 0*R], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(H-1), np.arange(W-1), indexing="ij"); q = i*W+j; F = np.concatenate([np.stack([q, q+1, q+W+1], -1).reshape(-1, 3), np.stack([q, q+W+1, q+W], -1).reshape(-1, 3)]); return V, F
from white import order
@wp.kernel
def k_tear(phi: wp.array3d(dtype=float), a: float, h: float, o: wp.vec3, x0: float, x1: float, floor: float):
    i, j, k = wp.tid(); p = o+wp.vec3(float(i)+0.5, float(j)+0.5, float(k)+0.5)*h
    if p[2] < floor or phi[i, j, k] > 2.0: return
    phi[i, j, k] = wp.max(phi[i, j, k], wp.clamp((a-order(p, x0, x1))*26.0, -3.0, 3.0)*wp.smoothstep(floor, floor+3.0, p[2])-3.0*(1.0-wp.smoothstep(floor, floor+3.0, p[2])))
def splat_view(X, M):
    import splat; u, z = splat.view(X, M); return u
def make(sim, f, out, m=4, cur=17., t00=117, src=None, xf=None, sea=True, tag="w1", res=None, write=True, cull=None, zs=1., dz=0., disc=None, tear=None):
    tt = time.time(); src = f if src is None else src; d = store.load(os.path.join(CACHE, sim, "s_%04d.npz" % src)); z = np.load(os.path.join(CACHE, sim, "s_%04d.npz" % src)); n, h, o = d["n"], d["h"], d["o"]; M = cam(f) if xf is None else xf.cam(cam(f)); L = lambda k, dim, *a: wp.launch(k, dim, list(a), device=DEV); cur, t00 = (float(z["m_cur"]), float(z["m_t00"])) if "m_cur" in z else (cur, t00); t = float(z["m_time"]) if "m_time" in z else (src-t00)/30.; t += (f-src)/30. if tear is not None else 0.; res = {} if res is None else res
    phi = smooth_field(d); tear is None or L(k_tear, n, phi, float(tear), h, wp.vec3(*[float(q) for q in o]), -75., 40., 2.5); mc = wp.MarchingCubes(*n); V, F = mc.extract(phi, 0.)[:2] if hasattr(mc, "extract") else mc.extract_surface_marching_cubes(phi, 0.); V = V.numpy(); F = F.numpy().reshape(-1, 3); del mc
    s = 1.; print("  mc", len(V), len(F), V.min(0), V.max(0), "%.1fs" % (time.time()-tt), flush=True)
    P = wp.array(V.astype(np.float32), dtype=wp.vec3, device=DEV); N = wp.zeros(len(V), dtype=wp.vec3, device=DEV); L(k_newton, len(V), P, phi, N, 0); V2, F2 = fine(V, F, N.numpy(), M, o, h, m); P = wp.array(V2.astype(np.float32), dtype=wp.vec3, device=DEV); K = len(V2); N = wp.zeros(K, dtype=wp.vec3, device=DEV); L(k_newton, K, P, phi, N, 2); print("  fine", K, len(F2), "%.1fs" % (time.time()-tt), flush=True)
    TM = lambda k: (wp.synchronize(), print('   %s %.1fs' % (k, time.time()-tt), flush=True)); TM('light newton'); uv = wp.zeros(K, dtype=wp.vec2, device=DEV); foam = wp.zeros(K, dtype=float, device=DEV); rp = os.path.join(CACHE, sim, "r_%04d.npz" % src); RC = os.path.exists(rp)
    if "cm" in z: (cu, cv, ca), _ = unpack(z, n); L(k_attr, K, P, *[wp.array(q, dtype=float, device=DEV) for q in (cu, cv, ca)], uv, foam)
    else: w = o+(P.numpy()+.5)*h; uv = wp.array(np.stack([w[:, 1], w[:, 0]-w[:, 2]+cur*t], -1).astype(np.float32), dtype=wp.vec2, device=DEV); foam.fill_(.22)
    if "m_whirl" not in z: q = uv.numpy().copy(); q[:, 1] += SHEAR*(o[1]+(P.numpy()[:, 1]+.5)*h); uv = wp.array(q.astype(np.float32), dtype=wp.vec2, device=DEV)      # where the flow folds the coordinates the lace would mirror itself like an ink blot: a slant along the crest breaks that
    if RC:                                               # renewed coordinates (recoat.py)
        import skin2; rz = np.load(rp); GA, GB = skin2.unband(z, rz, n); FW = float(rz["fw"]); OLD = int(rz["old"]); ra, rb = (wp.zeros(K, dtype=wp.vec3, device=DEV) for _ in "ab"); wa, wb = (wp.zeros(K, dtype=float, device=DEV) for _ in "ab"); L(skin2.k_rest, K, P, GA, SHEAR, OLD, ra, wa); L(skin2.k_rest, K, P, GB, SHEAR, 0, rb, wb); LY = (ra, wa, rb, wb, FW); del GA, GB; LAND = None
        if OLD and "m_bar" not in z: q = ra.numpy().copy(); q[:, 1] += SHEAR*(o[1]+(P.numpy()[:, 1]+.5)*h-q[:, 0]); ra.assign(q)      # the first set is the one of the frames before the renewal: it keeps their slant (by place, not by carried y), otherwise the whole lace jumps at 176
        if "m_bar" in z:                                 # the wall of the barrel keeps its long carried flow lines; only the churned water (much foam) stands on renewed coordinates, and it is lace, never a white field
            q = uv.numpy(); c_ = foam.numpy(); LAND = c_ > .66; pw = o+(P.numpy()+.5)*h; xb = 9+2.5*np.sin(pw[:, 1]*.13)+1.5*np.sin(pw[:, 1]*.31+2); LAND |= (f >= 266) & (pw[:, 0] > xb) & (pw[:, 2] < 9) | (f < 266); seam = np.exp(-((pw[:, 0]-xb)/.8)**2)*(f >= 266)*(pw[:, 2] < 9); u3 = np.stack([q[:, 0], q[:, 1], 0*q[:, 0]], -1); na, nb, ka, kb = ra.numpy().copy(), rb.numpy().copy(), wa.numpy().copy(), wb.numpy().copy(); na[~LAND] = u3[~LAND]; nb[~LAND] = u3[~LAND]; ka[~LAND] = 0; kb[~LAND] = 0; ra.assign(na); rb.assign(nb); wa.assign(ka); wb.assign(kb); foam.assign(np.where(c_ > .45, .45+.42*(c_-.45), c_).astype(np.float32)*((1-.6*np.exp(-((c_-.66)/.035)**2)*(1-np.clip((pw[:, 0]-xb)/2, 0, 1))*(f >= 266))*(1-.6*seam)).astype(np.float32))
    if "m_bar" in z and xf is None and f < 240: foam.assign((foam.numpy()*float(np.interp(f, (229, 240), (.50, 1.)))).astype(np.float32))      # the barrel wave comes up as water with lace, not as a white field that switches on
    FRONT = float(sm(184.5, 190, f)) if RC and xf is None and "m_bar" not in z and "m_whirl" not in z else 0.; FINE = float(sm(194, 208, f)) if FRONT else 0.
    if FRONT: c_ = foam.numpy(); zw_ = o[2]+P.numpy()[:, 2]*h; fk = FRONT*(1-sm(24, 36, zw_)); foam.assign((c_-fk*np.where(c_ > .42, .47*(c_-.42), 0)).astype(np.float32)); fk = (fk*sm(.45, .85, c_)).astype(np.float32)      # the small wave in front is broken water with holes, not a block of ice
    d1, E1, d2, E2, SKY = lights.get(f); d1, d2 = (d1, d2) if xf is None else (xf.dir(d1), xf.dir(d2)); hm = tuple(q//2 for q in n); s1 = wp.zeros(hm, dtype=float, device=DEV); s2 = wp.zeros(hm, dtype=float, device=DEV); L(k_sundepth, hm, phi, s1, wp.vec3(*d1), h, 60, 1., 0.); L(k_sundepth, hm, phi, s2, wp.vec3(*d2), h, 60, 1., 0.)
    HEM = 0. if "m_bar" in z or "m_whirl" in z or xf is not None else float(np.interp(f, (165, 172, 198), (.35, .35, 1.))); uv2 = wp.zeros(K, dtype=wp.vec2, device=DEV); fw = wp.zeros(K, dtype=float, device=DEV); FR = 0. if HEM == 0 or RC else float(sm(174, 192, f)); torn = wp.zeros(K, dtype=float, device=DEV)
    if FR and "cm" in z: L(k_stretch, K, P, N, *[wp.array(q, dtype=float, device=DEV) for q in (cu, cv)], h, wp.vec3(*[float(q) for q in o]), SHEAR, 6.*t, FR, uv2, fw)
    eye = (M[:3, 3]-o)/h-.5; Lo = wp.zeros(K, dtype=wp.vec3, device=DEV); th = wp.zeros(K, dtype=float, device=DEV); v3 = lambda q: wp.vec3(*[float(x) for x in q]); TM('light sundepth'); T_ = waves(t); TM('light waves'); f0 = __import__('sea2').foam_tile(t, sim); near = float(sm(176, 190, f)) if xf is None and "m_bar" not in z else 0.
    suv = uv                                             # coordinates of the long swell
    if "m_bar" in z: w = o+(P.numpy()+.5)*h; suv = wp.array(np.stack([w[:, 1], w[:, 0]-(o[0]+n[0]*h+60)+cur*t+SHEAR*w[:, 1]], -1).astype(np.float32), dtype=wp.vec2, device=DEV)      # where the lip fell in the carried ones are torn: neighbours got swells metres apart (the 'ice block' of 268). It drifts evenly with the stream, as the open sea outside
    if RC: L(skin2.k_foam3, K, suv, *LY, P, N, f0, T0.L, foam, .9, -.03*near, 1., h, v3(eye), 7.*near-1., 16.*near)
    else: L(k_foam2, K, suv, P, N, f0, T0.L, foam, .9, -.09 if "m_whirl" in z else 0., 1., h)
    CLR = np.asarray(sm(-4., 4.5, np.linalg.norm(P.numpy()-eye, axis=1)*h), np.float32) if "m_bar" in z and xf is None and 262 <= f <= 264 else None; CLR is None or foam.assign(foam.numpy()*CLR)      # the lens dives through the wall at 264: a streak 0.3 m in front of it filled the picture white for one frame
    TM('light foam')
    for a_ in range(0, K, 500000): b_ = min(K, a_+500000); L(k_light, b_-a_, P[a_:b_], N[a_:b_], foam[a_:b_], phi, s1, s2, v3(d1), v3(d2), v3(E1), v3(E2), v3(SKY), v3(eye), h, v3(WAT["a"]), WAT["b"], Lo[a_:b_], th[a_:b_], WAT["milk"], *[v3(q) for q in lights.skycol(f)], 1 if "m_bar" in z or os.environ.get("SOFT") else 0); wp.synchronize()      # short orders for the card
    TM("light rays"); WO_ = float(sm(231, 238, f)) if xf is None and "m_bar" not in z else 0.; tint = v3(np.array([.115, .165, .175])*float(SKY.sum())/3*1.78); HEM and (L(skin2.k_hem3, K, *LY, th, P, v3(o), WO_, h, foam, Lo, HEM, tint, torn, FINE) if RC else L(k_hem, K, uv, th, P, float(o[2]), h, foam, Lo, HEM, tint, torn)); RC and FINE > 0 and L(skin2.k_end3, K, *LY, P, N, phi, v3(o), WO_, h, FINE, foam, Lo, tint, torn); RC and tear is not None and f > 234 and L(skin2.k_torn3, K, *LY, P, v3(o), h, -75., 40., float(tear), float(np.interp(f, (234, 238, 242), (.03, .12, .17))), foam, Lo, tint, torn); BH = "m_bar" in z and "m_tip" in z and xf is None; BH and L(k_hembar, K, uv, P, wp.array(z["m_tip"].astype(np.float32), dtype=wp.vec4, device=DEV), wp.array((z["m_de"] if f < 266 else np.minimum(z["m_de"], np.interp(o[1]+(np.arange(n[1])+.5)*h, (185, 222), (3., 16.)))).astype(np.float32), dtype=float, device=DEV), t, v3(o), h, foam, Lo, tint, torn, 4.5+7.*float(1-sm(244, 258, f)) if f < 266 else 16.); (HEM > .5 or BH) and (cu_ := torn.numpy() > .5).any() and (F2 := F2[~cu_[F2].all(1)]) is None; BAR = "m_bar" in z; WHr = "m_whirl" in z; nz_ = N.numpy()[:, 2]; calm = ((.45-.35*float(sm(288, 304, f))*sm(.85, .97, nz_)+.35*(1-sm(.3, .85, nz_))) if f >= 266 else .05+0*nz_) if BAR else 0*nz_; GW = float(np.interp(f, (0, 200, 226, 227, 420), (1, 1, .25, 0, 0))) if xf is None and not BAR else 0.; zw = o[2]+P.numpy()[:, 2]*h; dim = .95*GW*(1-sm(.25, .85, nz_))*(.25+.75*sm(22, 45, zw))+((.35*(1-sm(.3, .85, nz_)) if f < 266 else .72*(1-sm(-.45, -.08, nz_))) if BAR else 0); box = (o[0], o[0]+n[0]*h, o[1], o[1]+n[1]*h); L(skin2.k_churn3, K, P, N, *LY, foam, h, .6 if BAR else 1.1, t, float(o[2]), .6 if BAR else 1.1-.85*FINE) if RC else L(k_churn, K, P, N, uv, foam, h, 1.1, t); FRONT and L(skin2.k_front, K, P, N, *LY, wp.array(np.clip(fk*1.3, 0, 1).astype(np.float32), dtype=float, device=DEV), h, t); X = wp.zeros(K, dtype=wp.vec3, device=DEV); L(skin2.k_move3 if RC else k_move, K, P, N, suv if RC else uv, *(LY if RC else ()), *T_, T0.L, T1.L, T2.L, v3(o), h, wp.vec4(*[float(q) for q in box]), .30 if BAR else 1.7, .5 if BAR else 1., X, .42*GW, .28 if BAR else 1.)
    if FRONT > 0 and len(F2):           # loose scraps of the torn wave look like cut paper: what hangs together over less than about 4 m is left to the spray
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc_; lb = cc_(coo_matrix((np.ones(2*len(F2), np.int8), (np.r_[F2[:, 0], F2[:, 0]], np.r_[F2[:, 1], F2[:, 2]])), shape=(K, K)), directed=False)[1]; ar_ = np.bincount(lb[F2[:, 0]], np.linalg.norm(np.cross(P.numpy()[F2[:, 1]]-P.numpy()[F2[:, 0]], P.numpy()[F2[:, 2]]-P.numpy()[F2[:, 0]]), axis=1)*.5*h*h, lb.max()+1); k_ = ar_[lb[F2[:, 0]]] > float(np.interp(f, (184.5, 188, 194, 208, 234, 236), (0, 1.5, 2.5, 5, 6, 18))); print('OUT scraps gone', f, len(F2)-int(k_.sum()), 'of', len(F2), '%.1fs' % (time.time()-tt), flush=True); F2 = F2[k_]
    if BAR and xf is None and f >= 286 and len(F2):      # behind the mouth the torn top of the wave left strips that hung loose in the sky
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc_; Pw = o+(P.numpy()+.5)*h; n0_ = len(F2); F2 = F2[~((Pw[F2, 1].min(1) > 392) & (Pw[F2, 2].min(1) > 26) & (Pw[F2, 0].max(1) < -35))]; print('OUT barrel rim gone', f, n0_-len(F2), flush=True); i_ = (Pw[F2, 2] > 3).any(1); G_ = F2[i_]; lb = cc_(coo_matrix((np.ones(2*len(G_), np.int8), (np.r_[G_[:, 0], G_[:, 0]], np.r_[G_[:, 1], G_[:, 2]])), shape=(K, K)), directed=False)[1]; lf = lb[G_[:, 0]]; nl = lb.max()+1; ar_ = np.bincount(lf, np.linalg.norm(np.cross(Pw[G_[:, 1]]-Pw[G_[:, 0]], Pw[G_[:, 2]]-Pw[G_[:, 0]]), axis=1)*.5, nl); zl = np.full(nl, 999.); np.minimum.at(zl, lf, Pw[G_[:, 0], 2]); yl = np.full(nl, 999.); np.minimum.at(yl, lf, Pw[G_[:, 0], 1]); bad = (zl > 7) & (yl > 326) & (ar_ < 900)
        if os.environ.get("LOOSE"):
            lf0 = lf; c_ = np.argsort(-np.where(zl > 4, ar_, 0))[:30]
            with open("lo_scr.txt", "a") as q_:
                for c in c_: w_ = Pw[np.unique(G_[lf == c])]; u_ = splat_view(w_, M); q_.write("%d area %.1f x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f picture x %.0f..%.0f y %.0f..%.0f %s\n" % (f, ar_[c], *np.stack([w_.min(0), w_.max(0)], 1).ravel(), *np.stack([u_.min(0), u_.max(0)], 1).ravel(), "BAD" if bad[c] else ""))
        k_ = np.ones(len(F2), bool); k_[np.nonzero(i_)[0][bad[lf]]] = False; print("OUT barrel loose gone", f, int((~k_).sum()), "of", len(F2), "%.1fs" % (time.time()-tt), flush=True); F2 = F2[k_]
    Xn = X.numpy(); Xn[:, 2] = Xn[:, 2]*zs*(shoulder(Xn[:, 1]) if BAR and xf is None and f < 266 else 1.)+dz
    Lon = Lo.numpy()
    if FRONT: Lon = Lon*(1-.42*fk)[:, None]
    if disc is not None:                                 # only the middle of the simulation counts: its rim is led into the open sea, what piles up at the walls is cut off
        import sea2; w = P.numpy().astype(np.float64)*h+o+.5*h; R_ = np.hypot(w[:, 0]-disc[1], w[:, 1]-disc[2]); g = sm(disc[3]-34, disc[3]-3, R_); i = np.nonzero(g > 0)[0]; Xr, fr_, Lr = sea2.ring(f, w[i, :2], t, sim, (t, zs)); q = g[i][:, None]; Xn = Xn.astype(np.float64); Xn[i] = Xn[i]*(1-q)+Xr*q; Xn = Xn.astype(np.float32); fo_ = foam.numpy().copy(); fo_[i] = fo_[i]*(1-g[i])+fr_*g[i]; foam.assign(fo_); Lon = Lon.copy(); Lon[i] = Lon[i]*(1-q)+Lr*q; F2 = F2[(R_[F2] < disc[3]).all(1)]
    CLR is None or foam.assign(foam.numpy()*CLR)
    if cull is not None: F2 = F2[(cull(Xn, f)[F2]).any(1)]
    if xf is not None: Xn = xf.out(Xn)
    q = uv.numpy(); res["water-"+tag] = dict(V=Xn, F=F2[:, ::1], fcd=np.stack([q[:, 0], q[:, 1], 0*q[:, 0]], -1), rcd=np.stack([q[:, 0], q[:, 1]*(.28 if BAR else 1.), 0*q[:, 0]], -1), calm=calm.astype(np.float32), foam=foam.numpy(), dim=dim.astype(np.float32), L=(Lon/1.78).astype(np.float32)); wp.synchronize(); print("  light", "%.1fs" % (time.time()-tt), flush=True)
    if RC: w_ = res.pop('water-'+tag); w_.update(fcd=ra.numpy(), fcd2=rb.numpy(), tw=wa.numpy(), tw2=wb.numpy(), fw=np.full(K, FW, np.float32), rs=np.where(LAND, 1., .28).astype(np.float32) if BAR else np.full(K, 1., np.float32)); BAR and w_.update(rip3=np.ones(K, np.float32), adv=np.full(K, cur*t, np.float32)); w_.pop("rcd"); res['wat2-'+tag] = w_
    if FR: q = uv2.numpy(); res['water-'+tag].update(fcd2=np.stack([q[:, 0], q[:, 1], 0*q[:, 0]], -1), fw=fw.numpy())
    if WHr: res['water-'+tag]['L'] *= np.exp(-np.maximum(0, -(o[2]+P.numpy()[:, 2]*h)-58)/22.)[:, None].astype(np.float32)      # little light finds its way into the throat
    res.setdefault("_info", {})[tag] = dict(box=box if disc is None else disc, cur=cur, t=t, x0=o[0]+n[0]*h+60, sim=sim, flat=(o+(P.numpy()+.5)*h).astype(np.float32))
    if sea: import sea2; sea2.outer(f, res, [(box, 7.)], [(1., o[0]+n[0]*h+60, cur*t, t, sim)])
    return finish(res, out, f, tt) if write else res
def finish(res, out, f, tt):
    os.makedirs(out, exist_ok=True); res.pop("_info", None); tmp = os.path.join(out, "t_%04d.npz" % f); np.savez(tmp, **{a+"/"+b: c for a, q in res.items() for b, c in q.items()}); os.replace(tmp, os.path.join(out, "m_%04d.npz" % f)); print("MESH", f, "%.1fs" % (time.time()-tt), "%.0f MB" % (os.path.getsize(os.path.join(out, "m_%04d.npz" % f))/1e6), flush=True)
if __name__ == "__main__":
    if not os.path.exists(os.path.join(HERE, "tex_rip.png")): rip()
    for f in sys.argv[2].split(","): make(sys.argv[1], int(f), sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 4)
