"""Pointed wave tops for the smoothed flood skin.  The smoothing that took the tubes away left round knobs.  Here every wave top is drawn together towards its ridge (the sideways part of a real wind wave: broad troughs, sharp crests),
never so far that the skin folds over itself, then it leans over in the direction in which the water runs.  Same field for skin (rig) and drops (splat)."""
import numpy as np, warp as wp
S = dict(lam=1.0, comp=.72, lift=.18, lean=.24, lo=.05, hi=.28, wide=.75, fine=.14, rag=.45, cap=.52, top=.65, press=.72); CE = .08
import os; S.update({k.split('=')[0]: float(k.split('=')[1]) for k in os.environ.get('CS', '').split(',') if '=' in k})
def blur(a, s):
    """gauss of s cells, mirrored at the border"""
    p = int(3*s)+2; p = min(p, min(a.shape)-1); b = np.pad(a, p, mode="reflect"); k = [np.fft.fftfreq(b.shape[0])[:, None], np.fft.rfftfreq(b.shape[1])[None]]; g = np.exp(-2*np.pi**2*s*s*(k[0]**2+k[1]**2)); return np.fft.irfft2(np.fft.rfft2(b)*g, s=b.shape)[p:-p, p:-p].astype(np.float32)
sm = lambda a, b, x: (lambda u: u*u*(3-2*u))(np.clip((x-a)/(b-a), 0, 1))
def field(V, vel, k=1.):
    """V: places of the skin, vel: its velocities -> grids over x, y"""
    lo = np.floor((V[:, :2].min(0)-1.)/CE)*CE; n = np.ceil((V[:, :2].max(0)+1.-lo)/CE).astype(int)+1; g = ((V[:, :2]-lo)/CE+.5).astype(np.int64); i = g[:, 0]*n[1]+g[:, 1]; T = np.full(n[0]*n[1], -99., np.float32); np.maximum.at(T, i, V[:, 2]); c = np.bincount(i, minlength=len(T)); U = [np.bincount(i, weights=vel[:, a], minlength=len(T)).reshape(n) for a in (0, 1)]; T = T.reshape(n); m = T > -50; c = c.reshape(n).astype(float)
    for s in (1.5, 5., 16., 50.):      # where nothing is seen: soft continuation
        if m.all(): break
        w = blur(m.astype(float), s); t = blur(np.where(m, T, 0.), s); q = ~m & (w > .03); T[q] = (t/np.maximum(w, 1e-6))[q]; m = m | q
    if not m.all(): T[~m] = float(np.median(T[m]))
    LIM = blur(T, 1.0/CE)+S['top']      # single spires (thin jets) are pressed down above this height: they looked like cones
    T = np.minimum(T, blur(T, 1.2/CE)+.9)      # splash in the air is no wave
    T1 = blur(T, S["fine"]/CE); B = blur(T1, S["wide"]/CE); h = T1-B; p = 24; hp = np.pad(h, p, mode="reflect"); kx = np.fft.fftfreq(hp.shape[0])[:, None]; ky = np.fft.rfftfreq(hp.shape[1])[None]; r = np.sqrt(kx*kx+ky*ky); r[0, 0] = 1.; F = np.fft.rfft2(hp); D = [np.fft.irfft2(1j*q/r*F, s=hp.shape)[p:-p, p:-p] for q in (kx, ky)]
    r_ = 1/(1+np.hypot(*D)*S['lam']/S['cap']); D = [q*r_ for q in D]      # nothing moves further than cap metres
    a, b = np.gradient(D[0], CE); c_, d = np.gradient(D[1], CE); b = (b+c_)*.5; e = np.maximum(np.sqrt((a-d)**2*.25+b*b)-(a+d)*.5, 0.); lam = np.minimum(S["lam"], S["comp"]/np.maximum(e, 1e-3)); lam = np.minimum(blur(lam, .22/CE), .96/np.maximum(e, 1e-3)); cr = sm(S["lo"], S["hi"], h)*sm(.35, .85, lam*e/S['comp']); cr = blur(cr, .7); w = blur(c, .8/CE); u = [blur(q, .8/CE)/np.maximum(w, 1e-3) for q in U]; s = np.maximum(np.hypot(*u), 1.2); u = [q/s for q in u]
    tro = sm(.034, .085, blur(T1, .15/CE)-T1)*sm(9.6, 9.0, np.abs(lo[0]+np.arange(T.shape[0])*CE))[:, None]      # creases: where one water runs under the other
    f = lambda *q: wp.array(np.ascontiguousarray(np.stack([np.broadcast_to(x, T.shape) for x in q], 2).astype(np.float32)), dtype=wp.vec4); return dict(a=f(T1, h, cr, LIM), b=f(lam*D[0]*k, lam*D[1]*k, u[0]*S["lean"]*k, u[1]*S["lean"]*k), lo=lo, k=k, tro=blur(tro, .8), T1=T1, share=float((cr > .5).mean()), most=float(np.hypot(lam*D[0], lam*D[1]).max()))
V1 = wp.array(dtype=wp.vec3); G4 = wp.array(dtype=wp.vec4, ndim=2)
@wp.func
def bi(a: G4, x: float, y: float) -> wp.vec4: i = int(wp.floor(x)); j = int(wp.floor(y)); u = x-float(i); v = y-float(j); return (a[i, j]*(1.0-u)+a[i+1, j]*u)*(1.0-v)+(a[i, j+1]*(1.0-u)+a[i+1, j+1]*u)*v
@wp.kernel(module="unique")
def k_move(P: V1, q0: V1, q1: V1, w0: float, rag: float, lift: float, press: float, a: G4, b: G4, lx: float, ly: float, ce: float, o: V1, oc: wp.array(dtype=float)):
    i = wp.tid(); p = P[i]; x = wp.clamp((p[0]-lx)/ce, 0.0, float(a.shape[0])-1.01); y = wp.clamp((p[1]-ly)/ce, 0.0, float(a.shape[1])-1.01); A = bi(a, x, y); B = bi(b, x, y); dp = .45+1.5*wp.max(A[1], 0.0); t = wp.smoothstep(0.0, 1.0, (p[2]-(A[0]-dp))/dp); wl = wp.smoothstep(9.93, 9.45, wp.abs(p[0])); n = 0.0
    if rag > 0.0: s = wp.uint32(77); n = w0*(wp.noise(s, q0[i]*2.6)+.6*wp.noise(s, q0[i]*6.5))+(1.0-w0)*(wp.noise(s, q1[i]*2.6)+.6*wp.noise(s, q1[i]*6.5)); n = n/wp.sqrt(w0*w0+(1.0-w0)*(1.0-w0))
    g = A[2]*t; l = g*t*(1.0+rag*2.2*n); ex = p[2]-A[3]
    if press > 0.0 and ex > 0.0: p = wp.vec3(p[0], p[1], p[2]-press*wl*ex*ex/(ex+.15))
    o[i] = p+wp.vec3((B[0]*t+B[2]*l)*wl, B[1]*t+B[3]*l, lift*A[1]*l); oc[i] = g
def trough(P, F):
    """0..1 how much a place of the skin lies in a crease (there real water is white)"""
    g = (P[:, :2]-F["lo"])/CE; i = np.clip(np.floor(g).astype(np.int64), 0, np.array(F["tro"].shape)-2); u, v = np.clip(g-i, 0, 1).T; at = lambda q: (q[i[:, 0], i[:, 1]]*(1-u)+q[i[:, 0]+1, i[:, 1]]*u)*(1-v)+(q[i[:, 0], i[:, 1]+1]*(1-u)+q[i[:, 0]+1, i[:, 1]+1]*u)*v
    return (at(F["tro"])*np.clip(1-(at(F["T1"])-.18-P[:, 2])/.25, 0, 1)*F["k"]).astype(np.float32)
def move(P, F, q0=None, q1=None, w0=1.):
    """-> new places, 0..1 how much crest"""
    if len(P) == 0: return P, np.zeros(0, np.float32)
    v = lambda a: wp.array(np.ascontiguousarray(a, np.float32), dtype=wp.vec3); p = v(P); o = wp.zeros(len(P), dtype=wp.vec3); c = wp.zeros(len(P), dtype=float); a = v(q0) if q0 is not None else p; b = v(q1) if q1 is not None else p; wp.launch(k_move, len(P), [p, a, b, float(w0), S["rag"] if q0 is not None else 0., S["lift"]*F["k"], S["press"]*float(F["k"] > 0) if q0 is not None else 0., F["a"], F["b"], float(F["lo"][0]), float(F["lo"][1]), CE, o, c]); return o.numpy(), c.numpy()
