"""Spray, foam drops and mist over the linear picture of Cycles.  Runs in Blender's own python (Warp, OCIO, OpenImageIO are there) or inside Blender after the render.
python splat.py <folder with c_####.npy + .json> <frames> [water file folder or -] [k=v ...]      writes f_####.png beside them
Two passes: pass 1 = how much spray lies in every one of NS depth slices of every pixel; pass 2 = every drop is painted with exactly the light that reaches the eye from its depth. Mist = the same grid that throws the shadows, marched through the same slices."""
import sys, os, time, json, numpy as np
_W = "D:/Blender Videos/museum/worlds/hall/sim/env/Lib/site-packages"; HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(q) for q in (_W, HERE) if q not in sys.path]
_B = "D:/Blender/blender-5.2.0-windows-x64"
if sys.version_info[:2] == (3, 13) and "bpy" not in sys.modules: os.add_dll_directory(_B+"/blender.shared"); os.add_dll_directory(_B); import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import warp as wp; wp.config.quiet = True; wp.init(); (wp.set_mempool_release_threshold("cuda:0", 2**29) if wp.is_cuda_available() else None); import out
CACHE = "C:/Users/Guest/museum_water_cache/water_hall"; F3 = wp.array(dtype=float, ndim=3); V1 = wp.array(dtype=wp.vec3); F1 = wp.array(dtype=float); C4 = wp.array(dtype=wp.vec4, ndim=3); MD = "unique"
SET = dict(cav=.95, cm=1.1, ca=5., fm=10., roll=2.2, soft=1.6, lace=1., fw=1.8, fp=1.6, nr0=1., nr1=6., iso=1., i0=.02, i1=.55, aw=.18, ap=.00006, al=.5, nk=4., nmax=420., nmin=6., spr=.62, strg=3., wild=.55, gain=1.3, amb=1., mist=.025, pmist=1.2, gh=1.25, ns=160., smax=.62, glint=.02, tm=2.2, wat=.35, lift=1., slam=1.2, slams=1., teal=1., nrs=.6, ndots=1., fn=.03, fq=.06, fmc=.15, cfp=1.0, wob=.18, wot=.3, crest=1., ctear=2., late=.13, cnk=1.8, csm=.90, csp=.85, snz=1.9, torn=2., rel=1.1)
@wp.struct
class Li:
    p: wp.vec3; d: wp.vec3; c: wp.vec3; kind: int; a: float; cs: float
@wp.func
def tri(a: F3, g: wp.vec3) -> float:
    x = wp.clamp(g[0], 0.0, float(a.shape[0]-1)-0.001); y = wp.clamp(g[1], 0.0, float(a.shape[1]-1)-0.001); z = wp.clamp(g[2], 0.0, float(a.shape[2]-1)-0.001); i = int(x); j = int(y); k = int(z); u = x-float(i); v = y-float(j); w = z-float(k)
    return ((a[i, j, k]*(1.0-w)+a[i, j, k+1]*w)*(1.0-v)+(a[i, j+1, k]*(1.0-w)+a[i, j+1, k+1]*w)*v)*(1.0-u)+((a[i+1, j, k]*(1.0-w)+a[i+1, j, k+1]*w)*(1.0-v)+(a[i+1, j+1, k]*(1.0-w)+a[i+1, j+1, k+1]*w)*v)*u
@wp.func
def tri4(a: C4, g: wp.vec3) -> wp.vec4:
    x = wp.clamp(g[0], 0.0, float(a.shape[0]-1)-0.001); y = wp.clamp(g[1], 0.0, float(a.shape[1]-1)-0.001); z = wp.clamp(g[2], 0.0, float(a.shape[2]-1)-0.001); i = int(x); j = int(y); k = int(z); u = x-float(i); v = y-float(j); w = z-float(k)
    return ((a[i, j, k]*(1.0-w)+a[i, j, k+1]*w)*(1.0-v)+(a[i, j+1, k]*(1.0-w)+a[i, j+1, k+1]*w)*v)*(1.0-u)+((a[i+1, j, k]*(1.0-w)+a[i+1, j, k+1]*w)*(1.0-v)+(a[i+1, j+1, k]*(1.0-w)+a[i+1, j+1, k+1]*w)*v)*u
@wp.func
def inside(g: wp.vec3, a: F3) -> bool: return g[0] > 0.0 and g[1] > 0.0 and g[2] > 0.0 and g[0] < float(a.shape[0]-1) and g[1] < float(a.shape[1]-1) and g[2] < float(a.shape[2]-1)
@wp.func
def thread(q: wp.vec3) -> float:
    """torn lace 0..: bright threads round holes, three sizes"""
    s = wp.uint32(71); p = q+wp.vec3(wp.noise(s, q*1.7), wp.noise(s, q*1.7+wp.vec3(9.0, 0.0, 0.0)), wp.noise(s, q*1.7+wp.vec3(0.0, 13.0, 0.0)))*.35
    a = 1.0-wp.min(1.0, wp.abs(wp.noise(s, p*1.3))*3.2); b = 1.0-wp.min(1.0, wp.abs(wp.noise(s, p*3.1+wp.vec3(3.0, 3.0, 3.0)))*3.0); c = 1.0-wp.min(1.0, wp.abs(wp.noise(s, p*7.0+wp.vec3(5.0, 1.0, 3.0)))*2.6); return .45*a*a+.60*b*b+.45*c*c
@wp.kernel(module=MD)
def k_lace(r0: V1, r1: V1, w0: float, k: float, A: F1):
    t = wp.tid(); f = 0.0
    if w0 > .001: f += w0*thread(r0[t])
    if w0 < .999: f += (1.0-w0)*thread(r1[t])
    A[t] = A[t]*(1.0-k+k*wp.clamp(f*f*3.4, .04, 3.2))
@wp.kernel(module=MD)
def k_dep(X: V1, A: F1, G: F3, lo: wp.vec3, h: float):
    t = wp.tid(); g = (X[t]-lo)/h-wp.vec3(.5, .5, .5); i = int(wp.floor(g[0])); j = int(wp.floor(g[1])); k = int(wp.floor(g[2])); u = g[0]-float(i); v = g[1]-float(j); w = g[2]-float(k)
    if i < 0 or j < 0 or k < 0 or i >= G.shape[0]-1 or j >= G.shape[1]-1 or k >= G.shape[2]-1: return
    m = A[t]/(h*h*h)
    for a in range(2):
        for b in range(2):
            for c in range(2): wp.atomic_add(G, i+a, j+b, k+c, m*wp.where(a == 1, u, 1.0-u)*wp.where(b == 1, v, 1.0-v)*wp.where(c == 1, w, 1.0-w))
@wp.kernel(module=MD)
def k_blur3(a: F3, b: F3, ax: int):
    i, j, k = wp.tid(); d = wp.vec3i(1 if ax == 0 else 0, 1 if ax == 1 else 0, 1 if ax == 2 else 0); s = a[i, j, k]*.5
    s += .25*a[wp.max(i-d[0], 0), wp.max(j-d[1], 0), wp.max(k-d[2], 0)]+.25*a[wp.min(i+d[0], a.shape[0]-1), wp.min(j+d[1], a.shape[1]-1), wp.min(k+d[2], a.shape[2]-1)]; b[i, j, k] = s
@wp.func
def hg(c: float, g: float) -> float: return (1.0-g*g)/wp.pow(1.0+g*g-2.0*g*c, 1.5)*.0795775
@wp.func
def ms(c: float, t: float) -> float:
    """light scattered many times: each order spreads wider and is dimmed less"""
    return hg(c, .70)*wp.exp(-t)*.45+hg(c, .36)*wp.exp(-t*.42)*.95+hg(c, .10)*wp.exp(-t*.16)*.80+.0795775*wp.exp(-t*.055)*.22
@wp.func
def march(p: wp.vec3, d: wp.vec3, far: float, w0: float, n: int, G: F3, lo: wp.vec3, h: float, O: F3, olo: wp.vec3, oh: float) -> wp.vec2:
    """optical depth of spray and metres of water on the way to the light"""
    s = float(0.0); m = float(0.0); w = float(w0); a = float(w0*.75)
    for i in range(n):
        if a > far: break
        q = p+d*a; g = (q-lo)/h-wp.vec3(.5, .5, .5)
        if inside(g, G): s += w*tri(G, g)
        c = (q-olo)/oh-wp.vec3(.5, .5, .5)
        if inside(c, O): m += w*wp.max(0.0, tri(O, c)-.15)*1.18
        a += w*.5; w = w*1.12; a += w*.5
    return wp.vec2(s, m)
@wp.kernel(module=MD)
def k_light(L: wp.array(dtype=wp.int32), G: F3, lo: wp.vec3, h: float, O: F3, olo: wp.vec3, oh: float, LI: wp.array(dtype=Li), eye: wp.vec3, sky: wp.vec3, bounce: wp.vec3, dirs: V1, gain: float, tm: float, roll: float, C: C4, MG: F3, cav: float):
    t = L[wp.tid()]; ny = G.shape[1]; nz = G.shape[2]; i = t/(ny*nz); j = (t/nz) % ny; k = t % nz; p = lo+wp.vec3(float(i)+.5, float(j)+.5, float(k)+.5)*h; v = wp.normalize(p-eye); c = wp.vec3(0.0, 0.0, 0.0)
    for q in range(LI.shape[0]):
        l = LI[q]; r = l.p-p; D = wp.length(r); d = r/wp.max(D, .01); e = 1.0/(D*D+l.a*.32)
        if l.kind == 2:                      # sun and moon come in only through the glass roof
            d = -l.d; D = 60.0; u = (18.4-p[2])/wp.max(d[2], .02); e = .55*(1.0-wp.smoothstep(4.6, 5.4, wp.abs(p[0]+d[0]*u))) if p[2] < 18.4 else .55
            if d[2] < .02 or p[1]+d[1]*u > 0.0: e = 0.0
        else:
            cs = -wp.dot(d, l.d)
            if l.kind == 1: e = e*wp.max(cs, 0.0)
            if l.kind == 3: e = e*wp.smoothstep(l.cs, l.cs+.12*(1.0-l.cs)+.001, cs)
        if e*(l.c[0]+l.c[1]+l.c[2]) < 1.0e-4: continue
        o = march(p, d, D-.05, h*.9, 34, G, lo, h, O, olo, oh); f = ms(wp.dot(v, d), o[0]*tm)*gain*e; w = o[1]
        c += wp.vec3(l.c[0]*wp.exp(-w*.85), l.c[1]*wp.exp(-w*.42), l.c[2]*wp.exp(-w*.38))*f
    a = float(0.0); b = float(0.0)
    for q in range(dirs.shape[0]):
        o = march(p, dirs[q], 14.0, h*1.4, 16, G, lo, h, O, olo, oh); x = (.5*wp.exp(-.45*o[0]*tm)+.5*wp.exp(-.10*o[0]*tm)); u = .5+.5*dirs[q][2]; a += x*u*wp.exp(-o[1]*.5); b += x*(1.0-u)
    n = float(dirs.shape[0]); a = a/n*2.0; b = b/n*2.0
    c += wp.cw_mul(sky, wp.vec3(1.0, 1.0, 1.0))*(a*.92+.08)+bounce*(b*.9+.1)
    q0 = G[i, j, k]/wp.max(MG[i, j, k], .02); c = c*(1.0-cav+cav*wp.pow(wp.clamp(q0, .12, 1.7), .8))      # thin places and hollows lie darker than the lumps round them
    c = c/(1.0+wp.max(0.0, (c[0]+c[1]+c[2])*.3333)/roll)      # highlights roll off as in a camera: spray right beside a lamp does not burn out
    C[i, j, k] = wp.vec4(c[0], c[1], c[2], 1.0)
@wp.func
def slot(z: float, z0: float, zl: float, ns: int) -> float: return wp.clamp(wp.log(z/z0)/zl*float(ns), 0.0, float(ns)-.001)
@wp.func
def put(ps: int, T: F3, U: F3, I: wp.array(dtype=wp.vec4, ndim=2), ks: float, x: float, y: float, sg: float, tau: float, c: wp.vec3, amax: int):
    r = wp.min(int(wp.ceil(sg*2.6)), amax); i0 = int(wp.floor(y)); j0 = int(wp.floor(x)); q = 1.0/(2.0*sg*sg); nr = tau/(6.2831853*sg*sg); k = int(ks); fr = ks-float(k)
    for a in range(-r, r+1):
        i = i0+a
        if i < 0 or i >= T.shape[1]: continue
        for b in range(-r, r+1):
            j = j0+b
            if j < 0 or j >= T.shape[2]: continue
            dy = float(i)+.5-y; dx = float(j)+.5-x; w = nr*wp.exp(-(dx*dx+dy*dy)*q)
            if w < 2.0e-4: continue
            if ps == 0: wp.atomic_add(T, k, i, j, w)
            else:
                e = wp.exp(-(U[k, i, j]+fr*T[k, i, j]))*w
                if e > 1.0e-5: wp.atomic_add(I, i, j, wp.vec4(c[0]*e, c[1]*e, c[2]*e, e))
@wp.kernel(module=MD)
def k_draw(ps: int, X: V1, V: V1, A: F1, S: wp.array(dtype=wp.uint32), fat: F1, T: F3, U: F3, I: wp.array(dtype=wp.vec4, ndim=2), D: wp.array(dtype=float, ndim=2), C: C4, lo: wp.vec3, h: float, eye: wp.vec3, ax: wp.vec3, ay: wp.vec3, az: wp.vec3, foc: float, z0: float, zl: float, nk: float, nmin: float, nmax: float, R: float, strg: float, wild: float, smax: float, glint: float, B: F3, iso: float, g0: float, g1: float, nr0: float, nr1: float, soft: float):
    """one particle = a handful of real drops: strings along its flight and loose ones around; sizes from fine to a few big"""
    t = wp.tid(); a = A[t]
    if a <= 0.0: return
    gb = (X[t]-lo)/h-wp.vec3(.5, .5, .5); a = a*(1.0-iso*(1.0-wp.smoothstep(g0, g1, tri(B, gb))))      # single drops far from any white water fade: no salt on the dark face
    p = X[t]-eye; z = -wp.dot(p, az); H = T.shape[1]; W = T.shape[2]
    if z < .3: return
    a = a*(.06+.94*wp.smoothstep(nr0, nr1, z))
    x = float(W)*.5+wp.dot(p, ax)*foc/z; y = float(H)*.5-wp.dot(p, ay)*foc/z; m = R*(1.5+strg)*foc/z+4.0
    if x < -m or y < -m or x > float(W)+m or y > float(H)+m: return
    pa = z*z/(foc*foc); n = int(wp.clamp(a/pa*nk, nmin, nmax)); r = wp.rand_init(int(S[t] & wp.uint32(0x7fffffff))); L = wp.length(V[t]); dv = V[t]/wp.max(L, .3); f1 = wp.normalize(dv+wp.vec3(wp.randn(r), wp.randn(r), wp.randn(r))*wild+wp.vec3(0.0, 0.0, .0001)); q4 = tri4(C, gb)
    if q4[3] < .02: return
    c0 = wp.vec3(q4[0], q4[1], q4[2])/wp.max(q4[3], .02); k0 = int(slot(z, z0, zl, T.shape[0])); i0 = int(y); j0 = int(x)
    if ps == 1 and i0 >= 0 and j0 >= 0 and i0 < H and j0 < W and k0 > 2:
        if U[k0-2, i0, j0] > 9.0: return
    big = 1.0 if z > 3.0 else 1.0+(3.0-z)*.30
    for q in range(n):
        g = wp.vec3(wp.randn(r), wp.randn(r), wp.randn(r)); u = (wp.randf(r)-.5)*2.0; e = wp.randf(r); s = wp.exp(1.0*wp.randn(r)-.5); br = .70+.60*wp.randf(r); gl = wp.randf(r); o = g*R
        if e < .6: o = f1*(u*R*strg)+g*(R*.20)
        P = p+o; zz = -wp.dot(P, az)
        if zz < .3 or P[2]+eye[2] < .003: continue
        xx = float(W)*.5+wp.dot(P, ax)*foc/zz; yy = float(H)*.5-wp.dot(P, ay)*foc/zz; i = int(wp.floor(yy)); j = int(wp.floor(xx))
        if i < 0 or j < 0 or i >= H or j >= W: continue
        if zz > D[i, j]+.04: continue
        ar = a/float(n)*s; rad = wp.sqrt(ar*.3183)*foc/zz*fat[t]
        if gl < glint: br = br*2.2
        sg = wp.clamp(rad*.55, .40, smax*big); put(ps, T, U, I, slot(zz, z0, zl, T.shape[0]), xx, yy, sg, wp.min(ar/pa, wp.where(s > 3.2, 6.0, soft)*sg*sg), c0*br, 14)
@wp.func
def fbm(p: wp.vec3) -> float: s = wp.uint32(77); return wp.noise(s, p*.9)+.6*wp.noise(s, p*2.1+wp.vec3(3.0, 7.0, 1.0))+.38*wp.noise(s, p*4.7+wp.vec3(9.0, 2.0, 5.0))
@wp.func
def rid(p: wp.vec3) -> float: a = 1.0-wp.abs(wp.noise(wp.uint32(41), p))*2.6; return wp.max(a, 0.0)*wp.max(a, 0.0)
@wp.func
def torn(p: wp.vec3, t: float) -> float:
    """white water close to the eye: threads and flakes drawn out along the fall, 0.05 .. 2.6, about 1 in the middle"""
    v = wp.vec3(0.0, -.844, -.537); q = p-v*(13.0*t); q = q-v*(wp.dot(q, v)*.18); q = q+wp.vec3(wp.noise(wp.uint32(5), q*1.7), wp.noise(wp.uint32(6), q*1.7), wp.noise(wp.uint32(7), q*1.7))*.42
    n = .50*wp.noise(wp.uint32(41), q*1.6)+.42*wp.noise(wp.uint32(42), q*3.7)+.36*wp.noise(wp.uint32(43), q*8.3)+.30*wp.noise(wp.uint32(44), q*18.0)
    return wp.clamp(1.0+2.6*n, .05, 2.6)      # crumbs and clots, no threads: threads read as hair
@wp.kernel(module=MD)
def k_cum(T: F3, U: F3, M: F3, C: C4, lo: wp.vec3, h: float, D: wp.array(dtype=float, ndim=2), eye: wp.vec3, ax: wp.vec3, ay: wp.vec3, az: wp.vec3, foc: float, z0: float, zl: float, mist: float, I: wp.array(dtype=wp.vec4, ndim=2), n0: float, n1: float, G: F3, B: F3, teal: float, tm: float, torn_: float, rel: float):
    """adds the mist to the slices, sums them up from the eye"""
    i, j = wp.tid(); H = T.shape[1]; W = T.shape[2]; ns = T.shape[0]; d = ax*((float(j)+.5-float(W)*.5)/foc)-ay*((float(i)+.5-float(H)*.5)/foc)-az; s = float(0.0); dl = wp.length(d); za = float(z0); far = D[i, j]; rs = wp.rand_init(911, i*W+j); jt = wp.randf(rs)
    for k in range(ns):
        U[k, i, j] = s; zb = z0*wp.exp(zl*float(k+1)/float(ns)); m = 0.0; b = wp.min(zb, far)
        if b > za and mist > 0.0:
            q = eye+d*(za+(b-za)*jt); g = (q-lo)/h-wp.vec3(.5, .5, .5)
            if inside(g, M):
                m = tri(M, g)*mist*(b-za)*dl*wp.smoothstep(n0, n1, za)
                de = 1.0; sh = 1.0
                if teal > 0.0 and za < 13.0 and m > 1.0e-5:
                    ft = torn_*teal*(1.0-wp.smoothstep(7.0, 13.0, za)); pt = q; t0 = torn(pt, tm); de = 1.0+(t0-1.0)*ft; m = m*de
                    if s < 3.0: up = wp.vec3(.03, .035, .055); sh = wp.clamp(1.0+rel*ft*(t0-.6*torn(pt+up, tm)-.4*torn(pt+up*2.6, tm)), .30, 1.55)      # threads shade each other: relief
                if m > 1.0e-6:
                    c = tri4(C, g); e = wp.exp(-(s+T[k, i, j]*.5+m*.5))*m; wd = 1.0/wp.max(c[3], .02)
                    if teal > 0.0: u = teal*(1.0-wp.smoothstep(.45, 1.35, tri(G, g)/wp.max(tri(B, g), .02)*(.45+.55*de))); c = wp.vec4(c[0]*(1.0-.93*u), c[1]*(1.0-.52*u), c[2]*(1.0-.46*u), c[3])      # between the clouds of foam one looks into green water
                    wd = wd*sh; I[i, j] = I[i, j]+wp.vec4(c[0]*wd*e, c[1]*wd*e, c[2]*wd*e, e)
                else: m = 0.0
        T[k, i, j] = T[k, i, j]+m; s += T[k, i, j]; za = zb
    U[ns, i, j] = s
@wp.kernel(module=MD)
def k_slam(O: F3, olo: wp.vec3, oh: float, lo: wp.vec3, h: float, eye: wp.vec3, r0: float, r1: float, t: float, K: float, G: F3, nz: float):
    """in the slam the water round the camera is white water: foam and air all through, in clouds that fall with it"""
    i, j, k = wp.tid(); p = lo+wp.vec3(float(i)+.5, float(j)+.5, float(k)+.5)*h; g = (p-olo)/oh-wp.vec3(.5, .5, .5); d = wp.length(p-eye)
    if d < r1 and inside(g, O): q = p-wp.vec3(0.0, -11.0, -7.0)*t; n = fbm(q+wp.vec3(fbm(q*.7), fbm(q*.7+wp.vec3(4.0, 4.0, 4.0)), 0.0)*.5); G[i, j, k] = G[i, j, k]+K*wp.smoothstep(.05, .6, tri(O, g))*(1.0-wp.smoothstep(r0, r1, d))*wp.clamp(1.0+nz*n, .03, 3.4)
@wp.kernel(module=MD)
def k_out(I: wp.array(dtype=wp.vec4, ndim=2), U: F3, img: wp.array(dtype=wp.vec3, ndim=2), al: wp.array(dtype=float, ndim=2)):
    i, j = wp.tid(); q = I[i, j]; T = wp.exp(-U[U.shape[0]-1, i, j]); a = 1.0-T; al[i, j] = a
    if q[3] > 1.0e-6: img[i, j] = img[i, j]*T+wp.vec3(q[0], q[1], q[2])*(a/q[3])
def agx(I, _p={}):
    if not _p:
        import PyOpenColorIO as oc; c = oc.Config.CreateFromFile("D:/Blender/blender-5.2.0-windows-x64/5.2/datafiles/colormanagement/config.ocio"); d = oc.DisplayViewTransform(src=oc.ROLE_SCENE_LINEAR, display="sRGB", view="AgX"); lv = oc.LegacyViewingPipeline(); lv.setDisplayViewTransform(d); lv.setLooksOverrideEnabled(True); lv.setLooksOverride("AgX - Medium High Contrast"); _p["p"] = lv.getProcessor(c).getDefaultCPUProcessor()
    A = np.ascontiguousarray(I, np.float32).copy(); _p["p"].applyRGB(A); return (np.clip(A, 0, 1)*255+.5).astype(np.uint8)
def write(path, a):
    import OpenImageIO as oi
    o = oi.ImageOutput.create(path); sp = oi.ImageSpec(a.shape[1], a.shape[0], 3, "uint8"); sp.attribute("png:compressionLevel", 3); o.open(path, sp); o.write_image(np.ascontiguousarray(a)); o.close()
def lights(L, sc=1.):
    """light list of Blender -> struct. radiance of an area light = P/(4A), of a point = P/(4 pi) candela; sizes in the space of the water"""
    R = []
    for l in L:
        m = np.array(l["m"]); q = Li(); q.p = wp.vec3(*map(float, m[:3, 3])); d = -m[:3, 2]/max(1e-9, np.linalg.norm(m[:3, 2])); q.d = wp.vec3(*map(float, d)); c = np.array(l["color"])*l["energy"]; q.a = 0.; q.cs = -1.
        if l["type"] == "AREA": q.kind = 1; q.a = float(l["area"]); c = c/4
        elif l["type"] == "SUN": q.kind = 2
        elif l["type"] == "SPOT": q.kind = 3; q.cs = float(np.cos(l["spot"]/2)); c = c/(4*np.pi)
        else: q.kind = 0; c = c/(4*np.pi)
        q.c = wp.vec3(*map(float, c)); R.append(q)
    return wp.array(R, dtype=Li)
def sm01(a, b, x): u = np.clip((x-a)/(b-a), 0, 1); return u*u*(3-2*u)
def churn(info):
    """1 inside the slam (hall 37..44): churning white water, no drawn foam"""
    f = info.get("f", 0); return float(sm01(34, 38, f)) if info.get("world") == "hall" and f <= 45 else 0.
def water(path, fast=False):
    """particles of one moment -> places, velocities, area of drops (m2), seeds, fatness"""
    D, M = out.unpack(path); lo, hi = np.array(M["lo"], np.float32), np.array(M["hi"], np.float32); un = lambda q: q.astype(np.float32)*((hi-lo)/65535)+lo; dx = M["dx"]; S = SET
    a = D["Wa"].astype(np.float32)/255; a = np.clip((a-.10)/.40, 0, 1); a = a*a*(3-2*a); W = (un(D["W"]), D["Wv"].astype(np.float32)/4, S["aw"]*(dx*.5)**2*a/M.get("wshare", 1.), D["Wn"].astype(np.uint32)*2654435+17, np.ones(len(a), np.float32))
    if "W0" in D and S["lace"] > 0 and len(a):
        dz_ = np.array([0, 0, M.get("dz", 0.)], np.float32); v = lambda q: wp.array(W[0]-dz_-q.astype(np.float32)/512, dtype=wp.vec3); aa = wp.array(W[2].astype(np.float32), dtype=float); wp.launch(k_lace, len(a), [v(D["W0"]), v(D["W1"]), float(M.get("w0", 1.)), float(S["lace"]), aa]); W = (W[0], W[1], aa.numpy(), W[3], W[4])
    kd = D["kind"]/200.; k = kd < .3; bg = D["big"][k]/16.; life = D["life"][k]/51.; pv = D["Pv"][k].astype(np.float32)/4 if "Pv" in D else np.zeros((k.sum(), 3), np.float32); pn = D["Pn"][k].astype(np.uint32) if "Pn" in D else D["num"][k].astype(np.uint32)*257; u = pn/65535.
    P = (un(D["P"])[k], pv, (S["ap"]*np.minimum(bg**(1/.3), 25.)*np.clip(life*3, .1, 1)*(.4+1.2*u)).astype(np.float32), pn*7919+(D["num"][k].astype(np.uint32)*3+1), np.ones(k.sum(), np.float32))
    ln = D["Ln"].astype(np.uint32) if "Ln" in D else (np.abs(D["Lv"].astype(np.int32)@np.array([91, 717, 3331]))).astype(np.uint32); L = (un(D["L"]), D["Lv"].astype(np.float32)/4, np.full(len(D["L"]), S["al"]*(dx*.5)**2, np.float32), ln*40503+5, np.ones(len(D["L"]), np.float32))
    R = [W, P, L]
    if M.get("calm", 0.) > .02 and M["t"] > 2.0:      # behind the great surge: a dark sea with some spray, no clouds
        k = 1-(1-S["late"])*float(sm01(2.0, 2.75, M["t"]))
        for q in R: q[2][:] *= k
    if M.get("calm", 0.) > .02 and S["crest"] > 0 and len(D["V"]) > 100:      # the drops go with the pointed wave tops (crest.py) and are torn off there
        import crest; F = crest.field(un(D["V"]), D["vel"].astype(np.float32)/4, S["crest"]*min(1., M["calm"]/.2)); o = []
        for i, q in enumerate(R): x, c = crest.move(q[0], F); o.append((x, q[1], (q[2]*(1+(S["ctear"], S["ctear"], S["ctear"]*.5)[i]*c)).astype(np.float32), q[3], q[4]))
        R = o
    tw = sm01(-.6, -.3, M["t"])*(1-sm01(.45, .75, M["t"])) if not M.get("sea") and M.get("fl", 0.) < .5 else 0.
    if tw > 0:      # a thin bag of spray that blows sideways in front of the gold frame: away
        u_ = max(0., M["t"]); s_ = 8.*u_      # it flies on with 8 m/s
        for q in R: q[2][:] *= 1-tw*sm01(5.55+2*u_, 5.95+2*u_, q[0][:, 0])*sm01(3.0+s_, 3.7+s_, -q[0][:, 1])*(1-sm01(6.2+s_, 6.9+s_, -q[0][:, 1]))
    return R, M, D
def run(I, info, waters, log=True):
    """I: H x W x 4 linear RGB + depth, info: camera, lights; waters: [(file, size in the scene)] -> linear RGB"""
    t0 = time.time(); S = SET; ch = churn(info); H, W = I.shape[:2]; m = np.array(info["m"], float); foc = info["lens"]/36.*H; v3 = lambda a: wp.vec3(*[float(q) for q in a]); eye, ax, ay, az = v3(m[:3, 3]), v3(m[:3, 0]), v3(m[:3, 1]), v3(m[:3, 2]); PT = []; OC = []; dxm = 9.; FL = 0.; CALM = 0.; LATE = 1.
    for path, x in waters:
        q, M, D0 = water(path); fl = float(M.get('fl', 0.)); FL = max(FL, fl if len(q[0][0]) else 0.); LATE = min(LATE, 1-(1-S["late"])*float(sm01(2.0, 2.75, M["t"])) if M.get("calm", 0.) > .02 else 1.); CALM = max(CALM, min(1., M.get('calm', 0.)/.2)); PT += [(a*x, b*x, c*x*x*(1+fl*(1-ch)*((S['fp'] if i == 1 else S['fw'])+min(1., M.get('calm', 0.)/.2)*((S['cfp'], S['fn'], S['fq'])[(i-1) % 3]-(S['fp'] if i == 1 else S['fw']))-1))*(1+ch*(S["ca"]-1)), d, e, M["dx"]*x, i == 1) for i, (a, b, c, d, e) in enumerate(q) if len(a)]; dxm = min(dxm, M["dx"]*x)
        if "occ" in D0: OC.append((D0["occ"].reshape(M["odim"]).astype(np.float32)/255, np.array(M.get("olo", M["lo"]))*x, M["oh"]*x))
    if ch > 0 and S["wob"] > 0:      # in the slam no drops in drawn lines along the edges of the sheets: pushed about by a soft field, torn into tufts
        def wob(p):
            q = p[0].astype(np.float32); x, y, z = q.T; s = np.sin; w = 1+0*x
            o = np.stack([s(3.1*y+1.7*s(2.3*z+.9*x))+.5*s(8.3*z+2.1*s(5.9*y)), s(2.7*z+1.9*s(2.9*x+1.1*y))+.5*s(7.7*x+1.8*s(6.7*z)), s(3.5*x+1.6*s(2.1*y+1.3*z))+.5*s(9.1*y+2.2*s(6.1*x))], 1)
            u = np.clip((s(2.9*x+2.0*s(3.3*y))+s(3.7*z+1.8*s(2.7*x+2.2*y))+.8*s(6.9*y+5.1*z+2.*s(4.3*x))+.9)/1.8, 0, 1); return (q+o*(S["wob"]*ch), p[1], p[2]*(1-S["wot"]*ch*(1-u*u*(3-2*u))), *p[3:])
        PT = [wob(p) for p in PT]
    LC = lambda a, b: S[a]+CALM*(S[b]-S[a])      # calm flood: fewer, clearer drops
    if not PT: return I[..., :3]      # a calm sea without any spray
    X = np.concatenate([p[0][::max(1, len(p[0])//100000)] for p in PT]); lo = np.percentile(X, .05, 0)-.6; hi = np.percentile(X, 99.95, 0)+.6; h = max(S["gh"]*dxm, float(((hi-lo).prod()/5e7)**(1/3))); h = float(1.1**np.ceil(np.log(h)/np.log(1.1)-1e-6)); lo = np.floor(lo/h)*h; gn = tuple(int(q) for q in np.ceil((hi-lo)/h)+1); G = wp.zeros(gn, dtype=float); lo_ = v3(lo); ar = []
    for q in PT: a = [wp.array(np.ascontiguousarray(q[0], np.float32), dtype=wp.vec3), wp.array(np.ascontiguousarray(q[1], np.float32), dtype=wp.vec3), wp.array(q[2].astype(np.float32), dtype=float), wp.array(q[3].astype(np.uint32), dtype=wp.uint32), wp.array(q[4], dtype=float)]; ar.append((a, q[5], q[6])); wp.launch(k_dep, len(q[0]), [a[0], a[2], G, lo_, h])
    G2 = wp.zeros(gn, dtype=float); Gs = wp.zeros(gn, dtype=float)
    wp.launch(k_blur3, gn, [G, G2, 0]); wp.launch(k_blur3, gn, [G2, Gs, 1]); wp.launch(k_blur3, gn, [Gs, G2, 2]); Gs = G2; mg = wp.clone(Gs); t_ = wp.zeros(gn, dtype=float); del G
    for _ in range(2):
        for ax_ in range(3): wp.launch(k_blur3, gn, [mg, t_, ax_]); mg, t_ = t_, mg
    if len(OC) == 1: o_, ol, oh = OC[0]
    elif OC:
        oh = min(q[2] for q in OC); ol = np.min([q[1] for q in OC], 0); oe = np.max([q[1]+np.array(q[0].shape)*q[2] for q in OC], 0); n_ = np.ceil((oe-ol)/oh).astype(int); o_ = np.zeros(n_, np.float32)
        for a, l_, h_ in OC: ix = [((ol[c]+(np.arange(n_[c])+.5)*oh-l_[c])/h_).astype(int) for c in range(3)]; ok = [(q >= 0) & (q < a.shape[c]) for c, q in enumerate(ix)]; b = a[np.ix_(*[np.clip(q, 0, a.shape[c]-1) for c, q in enumerate(ix)])]*ok[0][:, None, None]*ok[1][None, :, None]*ok[2][None, None, :]; o_ = np.maximum(o_, b)
    else: o_, ol, oh = np.zeros((4, 4, 4), np.float32), (-99, -99, -99), 1.
    mi_ = S["mist"]*LATE*(1+FL*((S["fm"]+CALM*(S["fmc"]-S["fm"]))-1))*(1+ch*(S["cm"]-1)); O = wp.array(np.ascontiguousarray(o_), dtype=float)
    mc = mg
    if ch > 0:
        r_ = 2.2+6.3*ch; mc = wp.clone(mg)
        for K_, g_, nz in ((S["slam"]/mi_, mg, S["snz"]), (S["slams"], Gs, S["snz"]), (S["slams"], mc, 0.)): wp.launch(k_slam, gn, [O, v3(ol), float(oh), lo_, h, eye, r_, r_+3., float(info["f"])/30., K_*ch, g_, nz])
        O = wp.array(np.ascontiguousarray(o_*(1-.85*ch)), dtype=float)
    L = np.nonzero(mg.numpy().ravel() > 1e-3)[0].astype(np.int32); C = wp.zeros(gn, dtype=wp.vec4); dr = np.array([(0, 0, 1), (.75, 0, .66), (-.75, 0, .66), (0, .75, .66), (0, -.75, .66), (.95, .2, -.2), (-.95, -.2, -.2), (.2, -.95, -.2), (-.2, .95, -.2), (0, 0, -1)], np.float32); dr /= np.linalg.norm(dr, axis=1)[:, None]
    sky = np.array(info.get("sky", (.115, .135, .155)))*S["amb"]; bn = np.array(info.get("bounce", (.034, .054, .058)))*S["amb"]; wp.launch(k_light, len(L), [wp.array(L, dtype=wp.int32), Gs, lo_, h, O, v3(ol), float(oh), lights(info["lights"]), eye, v3(sky), v3(bn), wp.array(dr, dtype=wp.vec3), S["gain"], S["tm"], S["roll"], C, mc, S["cav"]]); wp.synchronize(); t1 = time.time()
    ns = int(S["ns"]); z0 = .3; zl = float(np.log(90./z0)); T = wp.zeros((ns, H, W), dtype=float); U = wp.zeros((ns+1, H, W), dtype=float); A = wp.zeros((H, W), dtype=wp.vec4); Dp = wp.array(np.ascontiguousarray(np.minimum(I[..., 3], 1e5), np.float32), dtype=float)
    for ps in (0, 1):
        for a, dx, sp in ar: wp.launch(k_draw, len(a[0]), [ps, *a, T, U, A, Dp, C, lo_, h, eye, ax, ay, az, foc, z0, zl, LC("nk", "cnk"), 2. if sp else S["nmin"], S["nmax"], LC("spr", "csp")*dx, S["strg"], S["wild"], LC("smax", "csm"), S["glint"], mg, S["iso"], S["i0"], S["i1"], S["nr0"]*(1-.6*ch), S["nr1"]*(1-S["nrs"]*ch), S["soft"]])
        if ps == 0: wp.launch(k_cum, (H, W), [T, U, mg, C, lo_, h, Dp, eye, ax, ay, az, foc, z0, zl, mi_, A, 1.-.8*ch, 9.-6.5*ch, Gs, mc, S["teal"]*ch, float(info.get("f", 0))/30., S["torn"], S["rel"]])
    img = wp.array(np.ascontiguousarray(I[..., :3], np.float32), dtype=wp.vec3); al = wp.zeros((H, W), dtype=float); wp.launch(k_out, (H, W), [A, U, img, al]); r = img.numpy(); a_ = al.numpy()
    if log and not len(L): print("SPLAT no spray in this picture", flush=True)
    elif log: c = C.numpy().reshape(-1, 4)[L, 1]; print("SPLAT %s  %s particles, grid %s h %.3f, light cells %.2fM, cover %.3f, light %s, prep %.1fs, all %.1fs, card %.1f GB" % ([os.path.basename(p) for p, _ in waters], "+".join("%.2fM" % (len(a[0])/1e6) for a, _, _ in ar), gn, h, len(L)/1e6, a_.mean(), np.percentile(c, [5, 50, 95]).round(3), t1-t0, time.time()-t0, wp.get_mempool_used_mem_high("cuda:0")/2**30), flush=True)
    return r
if __name__ == "__main__":
    A = sys.argv[1:]; d = A[0]; suf = ""
    for q in A[2:]:
        k, v = q.split("=")
        if k == "suf": suf = v
        else: assert k in SET, k; SET[k] = float(v)
    for f in A[1].split(","): f = int(f); I = np.load("%s/c_%04d.npy" % (d, f)); J = json.load(open("%s/c_%04d.json" % (d, f))); write("%s/f_%04d%s.png" % (d, f, suf), agx(run(I, J, J["waters"])))
