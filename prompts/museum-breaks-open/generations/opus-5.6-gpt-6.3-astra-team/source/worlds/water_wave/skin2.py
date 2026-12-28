"""foam, lumps and small waves on coordinates that are renewed all the time (recoat.py). Every vertex has two sets ra, rb = (y, x of the drifting sea, z) at the last renewal; w = how steep the skin was then.
A pattern is laid on from above (y, x) and from the side (y, z) and mixed by w, so it is never drawn out more than about 2 to 1; fw = share of set b"""
from skin import *
G4 = wp.array3d(dtype=wp.vec4)
from white import order
@wp.kernel
def k_rest(P: V3, A: G4, sh: float, old: int, r: V3, w: F1):
    t = wp.tid(); p = P[t]; x = wp.clamp((p[0]-0.5)*0.5, 0.0, float(A.shape[0])-1.001); y = wp.clamp((p[1]-0.5)*0.5, 0.0, float(A.shape[1])-1.001); z = wp.clamp((p[2]-0.5)*0.5, 0.0, float(A.shape[2])-1.001); i = int(x); j = int(y); k = int(z); f = x-float(i); g = y-float(j); h = z-float(k); q = wp.vec4(0.0, 0.0, 0.0, 0.0)
    for c in range(8): a = c & 1; b = (c >> 1) & 1; d = c >> 2; q = q+A[i+a, j+b, k+d]*(wp.where(a == 1, f, 1.0-f)*wp.where(b == 1, g, 1.0-g)*wp.where(d == 1, h, 1.0-h))
    r[t] = wp.vec3(q[0], q[1]+sh*q[0], wp.where(old == 1, 0.0, q[2])); w[t] = wp.where(old == 1, 0.0, wp.clamp(q[3], 0.0, 1.0))
@wp.func
def cov(u: float, v: float, c0: float, st: float):
    s = wp.uint32(91); n = 1.25*wp.noise(s, wp.vec3(u*0.040, v*0.030, 0.5))+0.95*wp.noise(s, wp.vec3(u*0.12, v*0.085, 3.5))+0.60*wp.noise(s, wp.vec3(u*0.36, v*0.27, 7.5)); mid = 1.0-wp.smoothstep(0.75, 1.05, c0); c = c0+mid*(n*(0.30+0.55*c0)-0.03)
    if st > 0.0: b = u+3.0*wp.noise(s, wp.vec3(u*0.06, v*0.018, 11.5)); r1 = 1.0-wp.abs(wp.noise(s, wp.vec3(b*0.13, v*0.007, 21.5)))*2.0; r2 = 1.0-wp.abs(wp.noise(s, wp.vec3(b*0.37, v*0.016, 31.5)))*2.0; m = wp.smoothstep(-0.15, 0.35, wp.noise(s, wp.vec3(b*0.05, v*0.030, 41.5))); c = wp.max(c*(1.0-0.45*st), st*m*(0.62*wp.pow(wp.max(r1, 0.0), 14.0)+0.50*wp.pow(wp.max(r2, 0.0), 10.0)))
    return wp.max(c, 0.0)
@wp.func
def su(q: wp.vec3):
    """width of the side projection: y + x, so that skin which faces the lens (normal along y) is not squashed to lines"""
    return q[0]*0.45+q[1]
@wp.func
def cov3(q: wp.vec3, w: float, c0: float, st: float):
    a = 0.0
    if w < 0.999: a = a+(1.0-w)*cov(q[0], q[1], c0, st)
    if w > 0.001: a = a+w*cov(su(q), q[2], c0, st)
    return a
@wp.kernel
def k_foam3(uv: wp.array(dtype=wp.vec2), ra: V3, wa: F1, rb: V3, wb: F1, fw: float, P: V3, N: V3, f0: A2, L0: float, foam: F1, k: float, base: float, lines: float, h: float, eye: wp.vec3, d0: float, d1: float):
    t = wp.tid(); q = uv[t]; fl = wp.smoothstep(0.6, 0.95, N[t][2]); a = tile(f0, q[1]/L0, q[0]/L0)*k*fl; st = (1.0-wp.smoothstep(0.50, 0.90, N[t][2]))*lines; c = wp.max(foam[t], a)+base; r = 0.0
    if fw < 0.999: r = r+(1.0-fw)*cov3(ra[t], wa[t], c, st)
    if fw > 0.001: r = r+fw*cov3(rb[t], wb[t], c, st)
    foam[t] = r*wp.smoothstep(d0, d1, wp.length(P[t]-eye)*h)                    # close to the lens water is clear, not painted
@wp.func
def lump(u: float, v: float, time: float):
    s = wp.uint32(77); q = wp.vec3(u, v, time*0.8); a = 0.0; k = 0.22; w = 1.0
    for o in range(5): e = 1.0-2.0*wp.abs(wp.noise(s, q*k+wp.vec3(float(o)*7.3, 1.7, 0.0))); a = a+w*e*e; k = k*2.1; w = w*0.52
    return a-0.75
@wp.func
def rib(u: float, v: float, time: float):
    s = wp.uint32(77); a = 0.0; k = 0.24; w = 0.10
    for o in range(5): e = wp.noise(s, wp.vec3((u+0.8*wp.noise(s, wp.vec3(u*0.05, v*0.05, 3.0)))*k, v*k*0.09, float(o)*5.1+time*0.25)); a = a+w*(0.55-wp.abs(e)*2.0); k = k*2.15; w = w*0.44
    return a
@wp.kernel
def k_churn3(P: V3, N: V3, ra: V3, wa: F1, rb: V3, wb: F1, fw: float, foam: F1, h: float, amp0: float, time: float, z0: float, amp1: float):
    t = wp.tid(); amp = amp0+(amp1-amp0)*wp.smoothstep(7.0, 15.0, z0+P[t][2]*h); f = wp.smoothstep(0.55, 1.0, foam[t]); st = (1.0-wp.smoothstep(0.55, 0.97, N[t][2]))*(1.0-0.7*f); d = 0.0
    for i in range(2):
        q = wp.where(i == 0, ra[t], rb[t]); w = wp.where(i == 0, wa[t], wb[t]); g = wp.where(i == 0, 1.0-fw, fw)
        if g < 0.001: continue
        for j in range(2):
            e = g*wp.where(j == 0, 1.0-w, w); v = wp.where(j == 0, q[1], q[2])
            if e < 0.001: continue
            uu = wp.where(j == 0, q[0], su(q))
            if f > 0.0: d = d+e*lump(uu, v, time)*amp*f
            if st > 0.0: d = d+e*rib(uu, v, time)*st
    P[t] = P[t]+N[t]*(d/h)
@wp.kernel
def k_front(P: V3, N: V3, ra: V3, wa: F1, rb: V3, wb: F1, fw: float, fk: F1, h: float, time: float):
    """the small wave in front: its crest is tumbling water, lumps from two metres down to a hand, not a smooth ridge of ice"""
    t = wp.tid(); d = 0.0
    if fk[t] < 0.01: return
    for i in range(2):
        q = wp.where(i == 0, ra[t], rb[t]); w = wp.where(i == 0, wa[t], wb[t]); g = wp.where(i == 0, 1.0-fw, fw)
        if g < 0.001: continue
        for j in range(2):
            e = g*wp.where(j == 0, 1.0-w, w); v = wp.where(j == 0, q[1], q[2])
            if e < 0.001: continue
            uu = wp.where(j == 0, q[0], su(q)); d = d+e*(0.62*lump(uu*1.7+5.0, v*1.7, time*1.4)+0.20*lump(uu*6.1, v*6.1+3.0, time*2.0))
    P[t] = P[t]+N[t]*(d*fk[t]/h)
@wp.kernel
def k_move3(P: V3, N: V3, uv: wp.array(dtype=wp.vec2), ra: V3, wa: F1, rb: V3, wb: F1, fw: float, h0x: A2, h0y: A2, h0z: A2, h1x: A2, h1y: A2, h1z: A2, h2: A2, L0: float, L1: float, L2: float, o: wp.vec3, h: float, box: wp.vec4, k1: float, k2: float, out: V3, ks: float, sv: float):
    """as k_move, but the short waves sit on the renewed coordinates (the swell stays on the carried ones)"""
    t = wp.tid(); p = o+(P[t]+wp.vec3(0.5, 0.5, 0.5))*h; n = N[t]; q = uv[t]; fl = wp.smoothstep(0.80, 0.985, n[2])*(1.0-wp.smoothstep(4.0, 16.0, p[2])); ex = wp.min(wp.min(p[0]-box[0], box[1]-p[0]), wp.min(p[1]-box[2], box[3]-p[1])); u0 = q[0]/L0; v0 = q[1]/L0
    d = wp.vec3(tile(h0x, v0, u0), tile(h0y, v0, u0), tile(h0z, v0, u0))*fl; g1 = k1+(1.0-k1)*fl
    for i in range(2):
        r = wp.where(i == 0, ra[t], rb[t]); w = wp.where(i == 0, wa[t], wb[t]); g = wp.where(i == 0, 1.0-fw, fw)
        if g < 0.001: continue
        if w < 0.999: u1 = r[0]/L1; v1 = r[1]*sv/L1; d = d+((wp.vec3(tile(h1x, v1, u1), tile(h1y, v1, u1), 0.0)*fl+n*tile(h1z, v1, u1))*g1+n*(tile(h2, r[1]*sv/L2, r[0]/L2)*k2))*(g*(1.0-w))
        if w > 0.001: u1 = su(r)/L1; v1 = r[2]*sv/L1; d = d+(n*(tile(h1z, v1, u1)*g1+tile(h2, r[2]*sv/L2, su(r)/L2)*k2))*(g*w)
    if ks > 0.0: d = d+n*(tile(h0z, v0*1.9, u0*1.9)*ks*(1.0-fl)*(1.0-wp.smoothstep(30.0, 60.0, p[2])))
    out[t] = p+d-wp.vec3(0.0, 0.0, 0.5*(1.0-wp.smoothstep(0.0, 16.0, ex)))
@wp.func
def strand(u: float, v: float):
    s = wp.uint32(77); b = u+1.2*wp.noise(s, wp.vec3(u*0.2, v*0.05, 1.5)); return wp.noise(s, wp.vec3(b*0.45, v*0.030, 2.5))+0.8*wp.noise(s, wp.vec3(b*1.3, v*0.075, 5.5))+0.55*wp.noise(s, wp.vec3(b*3.4, v*0.20, 9.5))
@wp.func
def strandf(u: float, v: float):
    """strings that fray: every length is bent and shifted by its own noise, so no string ends in a straight cut"""
    s = wp.uint32(77); y = v+7.0*wp.noise(s, wp.vec3(u*0.55, v*0.05, 4.5))+3.0*wp.noise(s, wp.vec3(u*2.3, v*0.16, 6.5)); b = u+1.2*wp.noise(s, wp.vec3(u*0.2, v*0.05, 1.5))+0.50*wp.noise(s, wp.vec3(u*0.8, v*0.35, 8.5))
    return 0.42*wp.noise(s, wp.vec3(b*0.45, y*0.045, 2.5))+0.80*wp.noise(s, wp.vec3(b*1.3, y*0.085, 5.5))+0.80*wp.noise(s, wp.vec3(b*3.1, y*0.19, 9.5))+0.50*wp.noise(s, wp.vec3(b*6.3, y*0.55, 12.5))+0.28*wp.noise(s, wp.vec3(b*12.0, v*1.9, 15.5))
@wp.func
def strandw(p: wp.vec3):
    """the same strings on fixed places in space: for the great wave after 234, which stands still and only comes apart; the renewed coordinates have breaks there that would show as cut paper"""
    return strandf(p[0]+0.8*p[1], p[2]+0.35*p[0]-0.2*p[1])
@wp.kernel
def k_torn3(ra: V3, wa: F1, rb: V3, wb: F1, fw: float, P: V3, o: wp.vec3, h: float, x0: float, x1: float, a: float, w: float, foam: F1, Lo: V3, tint: wp.vec3, cut: F1):
    """what is left of the great wave: the nearer a place is to its end, the more it is white strings with air between them, never a pane with a cut edge"""
    t = wp.tid(); p = o+(P[t]+wp.vec3(0.5, 0.5, 0.5))*h; k = (1.0-wp.smoothstep(0.0, w, order(p, x0, x1)-a))*wp.smoothstep(2.5, 6.0, p[2]); r = 0.0
    if k < 0.002: return
    r = strandw(p)
    if r < (k-0.62)*1.5: cut[t] = 1.0
    foam[t] = wp.max(foam[t], k*(0.35+0.80*wp.smoothstep(-0.35, 0.30, r+(k-0.6)*0.5))); Lo[t] = Lo[t]*(1.0-0.6*k)+tint*(0.6*k)
@wp.func
def rim(phi: wp.array3d(dtype=float), q: wp.vec3, h: float):
    """is this underside the end of a thin sheet (air on both sides just above it), not the roof of the hollow"""
    u = q+wp.vec3(0.0, 0.0, 1.4/h); s = 2.2/h
    return (samp(phi, u[0]-0.5+s, u[1]-0.5, u[2]-0.5) > 0.4 and samp(phi, u[0]-0.5-s, u[1]-0.5, u[2]-0.5) > 0.4) or (samp(phi, u[0]-0.5, u[1]-0.5+s, u[2]-0.5) > 0.4 and samp(phi, u[0]-0.5, u[1]-0.5-s, u[2]-0.5) > 0.4)
@wp.kernel
def k_end3(ra: V3, wa: F1, rb: V3, wb: F1, fw: float, P: V3, N: V3, phi: wp.array3d(dtype=float), oo: wp.vec3, wo: float, h: float, amt: float, foam: F1, Lo: V3, tint: wp.vec3, cut: F1):
    """walks down the falling sheet to its end: the last five metres are strings that grow thinner, no clean hem"""
    t = wp.tid(); z = oo[2]+P[t][2]*h; half = wp.vec3(0.5, 0.5, 0.5)
    if z < 5.0: return
    q = P[t]+half; n = N[t]; l = float(0.0); hit = int(0)
    if n[2] < -0.72:
        if rim(phi, q, h): hit = 1
    else:
        for i in range(13):
            d = wp.vec3(0.0, 0.0, -1.0)+n*n[2]; m = wp.length(d)
            if m < 0.15: break
            q = q+d*(0.4/(h*m)); c = q-half; g = samp(phi, c[0], c[1], c[2]); n = wp.normalize(grd(phi, c, 1.0)+wp.vec3(0.0, 0.0, 1.0e-6)); q = q-n*(g*0.9); l = l+0.4
            if n[2] < -0.72:
                if rim(phi, q, h): hit = 1
                break
    if hit == 0: return
    k = wp.clamp(1.0-l/5.4, 0.0, 1.0)*amt*wp.smoothstep(5.0, 8.0, z); r = 0.0
    if k < 0.01: return
    for i in range(2):
        a = wp.where(i == 0, ra[t], rb[t]); e = wp.where(i == 0, wa[t], wb[t]); w = wp.where(i == 0, 1.0-fw, fw)
        if w > 0.001 and wo < 0.999: r = r+(1.0-wo)*w*strandf(a[0]*(1.0-e)+su(a)*e, a[1]*(1.0-e)+a[2]*e)
    if wo > 0.001: r = r+wo*strandw(oo+(P[t]+half)*h)
    if r < (k-0.45)*1.3: cut[t] = 1.0
    foam[t] = wp.max(foam[t], k*(0.40+0.75*wp.smoothstep(-0.35, 0.30, r+(k-0.5)*0.5))); Lo[t] = Lo[t]*(1.0-0.5*k)+tint*(0.5*k)
@wp.kernel
def k_hem3(ra: V3, wa: F1, rb: V3, wb: F1, fw: float, th: F1, P: V3, oo: wp.vec3, wo: float, h: float, foam: F1, Lo: V3, amt: float, tint: wp.vec3, cut: F1, fe: float):
    t = wp.tid(); z = oo[2]+P[t][2]*h
    if z < 9.0: return
    k = (1.0-wp.smoothstep(0.7, 4.5, th[t]))*amt*wp.smoothstep(9.0, 16.0, z); r = 0.0
    if k < 0.002: return
    for i in range(2):
        q = wp.where(i == 0, ra[t], rb[t]); w = wp.where(i == 0, wa[t], wb[t]); g = wp.where(i == 0, 1.0-fw, fw)
        if g > 0.001 and fe < 0.999: r = r+(1.0-fe)*g*strand(q[0]*(1.0-w)+su(q)*w, q[1]*(1.0-w)+q[2]*w)
        if g > 0.001 and fe > 0.001 and wo < 0.999: r = r+(1.0-wo)*fe*g*strandf(q[0]*(1.0-w)+su(q)*w, q[1]*(1.0-w)+q[2]*w)
    if wo > 0.001: r = r+wo*fe*strandw(oo+(P[t]+wp.vec3(0.5, 0.5, 0.5))*h)
    cut[t] = wp.where(r < (k-0.78+0.10*fe)*1.25 and amt > 0.5, 1.0, 0.0)
    foam[t] = wp.max(foam[t], k*(0.30+0.78*wp.smoothstep(-0.30, 0.42, r+(k-0.6)*0.5))); Lo[t] = Lo[t]*(1.0-0.55*k)+tint*(0.55*k)
def unband(z, r, n):
    """r_####.npz -> the two sets as grids"""
    m = tuple(q//2 for q in n); b = np.unpackbits(z["cm"])[:int(np.prod(m))].astype(bool).reshape(m); G = []
    for a in "ab": g = np.zeros((*m, 4), np.float32); g[b, :3] = r[a]; g[b, 3] = r["w"+a]; G.append(wp.array(g, dtype=wp.vec4, device=DEV))
    return G
