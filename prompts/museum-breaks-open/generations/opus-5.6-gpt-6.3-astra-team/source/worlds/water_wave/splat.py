"""spray and mist over the picture of Cycles. python splat.py <sim> <frames> <ren folder> <out folder> [scale]: needs c_####.npy (linear RGB + depth); writes o_####.png (AgX, same look as the film)
every particle of white.py = a small cloud: sharp drops (0.5 to 4 px) + soft mist; sun through the spray's own shadow and through the water; 40 depth slices put together from front to back"""
import hull
import sys, os, time, numpy as np; os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"; sys.path.insert(0, r"D:\Blender Videos\museum\worlds\water_wave")
from skin import *; import store, white, cv2, mk
CACHE = r"C:\Users\Guest\museum_water_cache\water_wave"; NS = 40; FOC = 24.; PLATE = "plate" in sys.argv
@wp.kernel
def s_dep(X: V3, S: V3, G: A3, o: wp.vec3, h: float, sig: float):
    t = wp.tid(); p = (X[t]-o)/h-wp.vec3(0.5, 0.5, 0.5); i = int(wp.floor(p[0])); j = int(wp.floor(p[1])); k = int(wp.floor(p[2])); fx = p[0]-float(i); fy = p[1]-float(j); fz = p[2]-float(k); m = S[t][2]*sig/(h*h*h)
    for c in range(8):
        a = c & 1; b = (c >> 1) & 1; d = (c >> 2) & 1; I = i+a; J = j+b; K = k+d
        if I >= 0 and J >= 0 and K >= 0 and I < G.shape[0] and J < G.shape[1] and K < G.shape[2]: wp.atomic_add(G, I, J, K, m*wp.where(a == 1, fx, 1.0-fx)*wp.where(b == 1, fy, 1.0-fy)*wp.where(d == 1, fz, 1.0-fz))
@wp.kernel
def s_march(X: V3, G: A3, phi: A3, o: wp.vec3, h: float, po: wp.vec3, ph: float, d: wp.vec3, n: int, out: F1, wat: F1):
    """optical depth of the spray and metres of water between the particle and the light"""
    t = wp.tid(); p = X[t]; w = h*0.9; s = float(0.0); m = float(0.0); a = w*0.6
    for i in range(n):
        q = p+d*a; g = (q-o)/h-wp.vec3(0.5, 0.5, 0.5)
        if g[2] > float(G.shape[2]) and q[2] > po[2]+ph*float(phi.shape[2]): break
        if g[0] >= 0.0 and g[1] >= 0.0 and g[2] >= 0.0 and g[0] < float(G.shape[0]-1) and g[1] < float(G.shape[1]-1) and g[2] < float(G.shape[2]-1): s = s+w*samp(G, g[0], g[1], g[2])
        c = (q-po)/ph-wp.vec3(0.5, 0.5, 0.5)
        if c[0] >= 0.0 and c[1] >= 0.0 and c[2] >= 0.0 and c[0] < float(phi.shape[0]-1) and c[1] < float(phi.shape[1]-1) and c[2] < float(phi.shape[2]-1): m = m+w*wp.clamp(0.4-samp(phi, c[0], c[1], c[2]), 0.0, 1.0)
        w = w*1.09; a = a+w
    out[t] = s; wat[t] = m
@wp.func
def hg(c: float, g: float): return (1.0-g*g)/wp.pow(1.0+g*g-2.0*g*c, 1.5)*0.0795775
@wp.func
def ms(c: float, tau: float):
    """light scattered many times: each order spreads wider and is dimmed less"""
    s = 0.0; a = 1.0; b = 1.0; g = 0.72
    s = s+hg(c, g)*wp.exp(-tau); s = s+0.62*hg(c, g*0.5)*wp.exp(-tau*0.45); s = s+0.36*hg(c, g*0.22)*wp.exp(-tau*0.2); s = s+0.14*0.0795775*wp.exp(-tau*0.09); return s*1.55
@wp.kernel
def s_light(X: V3, t1: F1, t2: F1, tu: F1, w1: F1, w2: F1, d1: wp.vec3, d2: wp.vec3, E1: wp.vec3, E2: wp.vec3, sky: wp.vec3, eye: wp.vec3, a: wp.vec3, bn: wp.vec3, col: V3):
    t = wp.tid(); v = wp.normalize(X[t]-eye); m1 = ms(wp.dot(v, d1), t1[t]); m2 = ms(wp.dot(v, d2), t2[t]); c = wp.vec3(0.0, 0.0, 0.0); u = tu[t]
    q = X[t]; s = wp.uint32(5); b = 1.0+0.55*wp.noise(s, q*0.33)+0.40*wp.noise(s, q*0.95)+0.25*wp.noise(s, q*2.4); b = wp.clamp(b, 0.45, 1.6)      # billows: no two spots of a cloud are equally bright
    for i in range(3): c[i] = b*(E1[i]*m1*wp.exp(-(a[i]+0.05)*w1[t]*0.8)+E2[i]*m2*wp.exp(-(a[i]+0.05)*w2[t]*0.8)+sky[i]*u+bn[i]*(1.0-u))
    col[t] = c
@wp.func
def put(C: wp.array3d(dtype=wp.vec4), k: int, x: float, y: float, sg: float, tau: float, c: wp.vec3, amax: int):
    """soft round spot: total optical depth tau (in pixels), size sg px"""
    r = wp.min(int(wp.ceil(sg*2.6)), amax); i0 = int(wp.floor(y)); j0 = int(wp.floor(x)); s = 0.0; q = 1.0/(2.0*sg*sg)
    nrm = tau/(6.2831853*sg*sg)
    for a in range(-r, r+1):
        for b in range(-r, r+1):
            i = i0+a; j = j0+b
            if i >= 0 and j >= 0 and i < C.shape[1] and j < C.shape[2]:
                dy = float(i)+0.5-y; dx = float(j)+0.5-x; w = nrm*(wp.exp(-(dx*dx+dy*dy)*q)-0.034)
                if w > 1.0e-5: wp.atomic_add(C, k, i, j, wp.vec4(c[0]*w, c[1]*w, c[2]*w, w))
@wp.kernel
def s_draw(X: V3, V: V3, S: V3, Q: wp.array(dtype=wp.uint32), col: V3, C: wp.array3d(dtype=wp.vec4), D: A2, eye: wp.vec3, ax: wp.vec3, ay: wp.vec3, az: wp.vec3, foc: float, z0: float, z1: float, sig: float, nd: int, mist: int, wind: wp.vec3, fm: float, st: float, loose: float):
    t = wp.tid(); p = X[t]-eye; z = -wp.dot(p, az)
    if z < 0.6: return
    H = C.shape[1]; W = C.shape[2]; x = float(W)*0.5+wp.dot(p, ax)*foc/z; y = float(H)*0.5-wp.dot(p, ay)*foc/z; age = S[t][0]; sc = S[t][1]; m = S[t][2]; R = 0.22+(0.35+1.15*(1.0-sc))*wp.min(age, 2.6); pr = R*foc/z; R0 = R; R = R*wp.where(loose < 0.0, 1.0-loose*(1.0-0.6*sc), 1.0+loose*wp.smoothstep(0.010, 0.045, pr/float(C.shape[1])))      # near the lens a puff is no puff but single drops far apart
    if x < -3.0*pr-9.0 or y < -3.0*pr-9.0 or x > float(W)+3.0*pr+9.0 or y > float(H)+3.0*pr+9.0: return
    pa = z*z/(foc*foc); fade = wp.smoothstep(0.0, 0.08, age+0.03)*(1.0-wp.smoothstep(2.6, 4.2, age)); fr = (0.065-0.045*sc)*fm; k = int(wp.clamp(wp.log(z/z0)/wp.log(z1/z0)*float(NS), 0.0, float(NS)-1.0))
    if mist == 1:
        rm = wp.rand_init(int(Q[t] & wp.uint32(0x7fffffff)), 5); w0 = 0.0      # a puff is torn: seven small ones of uneven weight, never one round spot
        for q in range(7):
            P = p+wp.vec3(wp.randn(rm), wp.randn(rm), wp.randn(rm))*(R*0.62); wq = wp.pow(wp.randf(rm), 2.0)*0.43; zq = -wp.dot(P, az)
            if zq < 0.6: continue
            xq = float(W)*0.5+wp.dot(P, ax)*foc/zq; yq = float(H)*0.5-wp.dot(P, ay)*foc/zq; i = int(wp.floor(yq)); j = int(wp.floor(xq))
            if i >= 0 and j >= 0 and i < H and j < W:
                if zq < D[i, j]+R*0.4: put(C, k, xq, yq, wp.clamp(pr*(0.16+0.30*wp.randf(rm)), 0.6, 0.0075*float(H)), sig*m*fr*fade*wq/pa, col[t], 30)
        return
    r = wp.rand_init(int(Q[t] & wp.uint32(0x7fffffff))); rel = V[t]-wind*0.3; L = wp.length(rel); dv = rel/wp.max(L, 0.1); str_ = R*(1.5+2.2*sc)
    n = int(float(nd)*(1.0+sc)*wp.clamp(pr/(0.0045*float(H)), 1.0, 8.0)); ar = sig*m*(1.0-fr)*fade/float(n); lim = wp.where(loose > 0.0, 0.0020*float(H), 9.0)
    if loose > 0.0: n = int(float(n)*(1.0-0.82*wp.smoothstep(0.012, 0.050, R0*foc/z/float(H))))      # few drops near the lens, and small ones
    for q in range(n):
        g = wp.vec3(wp.randn(r), wp.randn(r), wp.randn(r)); a = (wp.randf(r)-0.5)*2.0; e = wp.randf(r)
        if e < st:                                              # torn water: five thin strings a puff, drawn out along the fall, bent, with beads on them
            rf = wp.rand_init(int(Q[t] & wp.uint32(0x7fffffff)), 40+int(wp.floor(e*6.4))); of = wp.vec3(wp.randn(rf), wp.randn(rf), wp.randn(rf)); f1 = wp.normalize(dv+wp.vec3(wp.randn(rf), wp.randn(rf), wp.randn(rf))*0.30); bd = wp.vec3(wp.randn(rf), wp.randn(rf), wp.randn(rf)); a = a*(0.35+0.65*wp.abs(a)); P = p+of*(R*0.50)+f1*(a*str_)+bd*(a*a*R*0.35)+g*(R*(0.02+0.10*a*a))
        else: P = p+g*(R*0.85)
        big = wp.pow(wp.randf(r), 7.0); s2 = 0.35+0.65*wp.randf(r)+9.0*big*(0.25+sc); zz = -wp.dot(P, az)
        if zz < 0.4: continue
        xx = float(W)*0.5+wp.dot(P, ax)*foc/zz; yy = float(H)*0.5-wp.dot(P, ay)*foc/zz; i = int(wp.floor(yy)); j = int(wp.floor(xx))
        if i < 0 or j < 0 or i >= H or j >= W: continue
        if zz > D[i, j]+0.05: continue
        A = ar*s2; rad = wp.sqrt(A*0.3183)*foc/zz; sg_ = wp.clamp(rad*0.55, 0.42, lim); put(C, k, xx, yy, sg_, wp.where(loose > 0.0, wp.min(A/pa, 19.0*sg_*sg_), A/pa), col[t]*(0.72+0.56*wp.randf(r)), 20)
@wp.kernel
def s_high(X: V3, phi: A3, o: wp.vec3, h: float, out: F1):
    """metres from a drop down to the water below it (6 = far above)"""
    t = wp.tid(); p = (X[t]-o)/h-wp.vec3(0.5, 0.5, 0.5); r = float(6.0)
    for i in range(16):
        d = 0.4*float(i); g = samp(phi, p[0], p[1], p[2]-d/h)
        if g < 0.6: r = wp.max(d+wp.max(g, 0.0)*h, 0.0); break
    out[t] = r
@wp.func
def disc(C: wp.array3d(dtype=wp.vec4), k: int, x: float, y: float, r: float, tau: float, c: wp.vec3):
    """a drop that is bigger than a pixel: sharp edge, half transparent, lighter at its upper side"""
    n = wp.min(int(wp.ceil(r+1.0)), 16); i0 = int(wp.floor(y)); j0 = int(wp.floor(x))
    for a in range(-n, n+1):
        for b in range(-n, n+1):
            i = i0+a; j = j0+b
            if i >= 0 and j >= 0 and i < C.shape[1] and j < C.shape[2]:
                dy = float(i)+0.5-y; dx = float(j)+0.5-x; w = tau*wp.clamp(r+0.5-wp.sqrt(dx*dx+dy*dy), 0.0, 1.0)
                if w > 1.0e-5: e = w*(0.95-0.45*dy/r); wp.atomic_add(C, k, i, j, wp.vec4(c[0]*e, c[1]*e, c[2]*e, w))
@wp.kernel
def s_fine(X: V3, V: V3, S: V3, Q: wp.array(dtype=wp.uint32), col: V3, C: wp.array3d(dtype=wp.vec4), D: A2, eye: wp.vec3, ax: wp.vec3, ay: wp.vec3, az: wp.vec3, foc: float, z0: float, z1: float, sig: float, wind: wp.vec3, fr: float, st: float, nmax: int, mb: float):
    """spray of the barrel: real drops from 5 mm to 6 cm (many small, few big), most of them smaller than a pixel and so half transparent, in strings along the fall; the rest is torn mist"""
    t = wp.tid(); p = X[t]-eye; z = -wp.dot(p, az)
    if z < 1.5: return
    H = C.shape[1]; W = C.shape[2]; x = float(W)*0.5+wp.dot(p, ax)*foc/z; y = float(H)*0.5-wp.dot(p, ay)*foc/z; age = S[t][0]; sc = S[t][1]; m = S[t][2]; R = 0.45+(0.6+1.3*(1.0-sc))*wp.min(age, 2.6); pr = R*foc/z
    if x < -3.0*pr-9.0 or y < -3.0*pr-9.0 or x > float(W)+3.0*pr+9.0 or y > float(H)+3.0*pr+9.0: return
    pa = z*z/(foc*foc); near = wp.smoothstep(6.0, 24.0, z); fade = near*wp.smoothstep(-0.02, 0.03, age)*(1.0-wp.smoothstep(2.4, 4.0, age)); k = int(wp.clamp(wp.log(z/z0)/wp.log(z1/z0)*float(NS), 0.0, float(NS)-1.0)); big = mb*float(H)
    if fade < 0.01: return
    rm = wp.rand_init(int(Q[t] & wp.uint32(0x7fffffff)), 5); a0 = pr*0.32/big; nm = int(wp.clamp(a0*a0*5.0, 7.0, 70.0))
    for q in range(nm):
        P = p+wp.vec3(wp.randn(rm), wp.randn(rm), wp.randn(rm))*(R*0.75); wq = wp.pow(wp.randf(rm), 2.0)*3.0/float(nm); zq = -wp.dot(P, az); e = wp.randf(rm)
        if zq < 1.5: continue
        xq = float(W)*0.5+wp.dot(P, ax)*foc/zq; yq = float(H)*0.5-wp.dot(P, ay)*foc/zq; i = int(wp.floor(yq)); j = int(wp.floor(xq))
        if i >= 0 and j >= 0 and i < H and j < W:
            if zq < D[i, j]+R*0.4: put(C, k, xq, yq, wp.clamp(pr*(0.16+0.30*e), 0.6, big), sig*m*fr*fade*wp.smoothstep(8.0, 26.0, z)*wq/pa, col[t], 34)
    r = wp.rand_init(int(Q[t] & wp.uint32(0x7fffffff))); rel = V[t]-wind*0.3; L = wp.length(rel); dv = rel/wp.max(L, 0.1); str_ = R*(1.4+2.0*sc); n = wp.min(int(sig*m*(1.0-fr)*fade/7.0e-4), nmax)
    for q in range(n):
        g = wp.vec3(wp.randn(r), wp.randn(r), wp.randn(r)); a = (wp.randf(r)-0.5)*2.0; e = wp.randf(r)
        if e < st: rf = wp.rand_init(int(Q[t] & wp.uint32(0x7fffffff)), 40+int(wp.floor(e*6.4))); of = wp.vec3(wp.randn(rf), wp.randn(rf), wp.randn(rf)); f1 = wp.normalize(dv+wp.vec3(wp.randn(rf), wp.randn(rf), wp.randn(rf))*0.30); bd = wp.vec3(wp.randn(rf), wp.randn(rf), wp.randn(rf)); a = a*(0.35+0.65*wp.abs(a)); P = p+of*(R*0.55)+f1*(a*str_)+bd*(a*a*R*0.35)+g*(R*(0.03+0.14*a*a))
        else: P = p+g*R
        rad = wp.min(0.0050*wp.pow(wp.randf(r)+0.002, -0.50), 0.045); c = col[t]*(0.65+0.7*wp.randf(r)); zz = -wp.dot(P, az)
        if zz < 1.5: continue
        xx = float(W)*0.5+wp.dot(P, ax)*foc/zz; yy = float(H)*0.5-wp.dot(P, ay)*foc/zz; i = int(wp.floor(yy)); j = int(wp.floor(xx))
        if i < 0 or j < 0 or i >= H or j >= W: continue
        if zz > D[i, j]+0.05: continue
        rp = wp.min(rad*foc/zz, 0.0017*float(H)*(0.6+0.4*e))
        if rp < 0.8: put(C, k, xx, yy, 0.45, 3.1416*rp*rp*1.3, c, 3)
        else: disc(C, k, xx, yy, rp, 1.5, c)
@wp.kernel
def s_comp(C: wp.array3d(dtype=wp.vec4), img: wp.array2d(dtype=wp.vec3), al: A2):
    i, j = wp.tid(); T = float(1.0); c = wp.vec3(0.0, 0.0, 0.0)
    for k in range(C.shape[0]):
        q = C[k, i, j]
        if q[3] > 1.0e-5: a = 1.0-wp.exp(-q[3]); c = c+wp.vec3(q[0], q[1], q[2])*(T*a/q[3]); T = T*(1.0-a)
    img[i, j] = c+img[i, j]*T; al[i, j] = 1.0-T
def agx(I, ex=0., _p={}):
    if not _p:
        import PyOpenColorIO as oc; c = oc.Config.CreateFromFile(r"D:\Blender\blender-5.2.0-windows-x64\5.2\datafiles\colormanagement\config.ocio"); v = oc.LookTransform(src="Linear Rec.709", dst="AgX Base sRGB", looks="AgX - Medium High Contrast") if 0 else None; g = oc.GroupTransform(); d = oc.DisplayViewTransform(src=oc.ROLE_SCENE_LINEAR, display="sRGB", view="AgX", looksBypass=False); lv = oc.LegacyViewingPipeline(); lv.setDisplayViewTransform(d); lv.setLooksOverrideEnabled(True); lv.setLooksOverride("AgX - Medium High Contrast"); _p["p"] = lv.getProcessor(c).getDefaultCPUProcessor()
    A = np.ascontiguousarray(I*2**ex, np.float32).copy(); _p["p"].applyRGB(A); return (np.clip(A, 0, 1)*255+.5).astype(np.uint8)
def exr(a, p):
    import subprocess; t = os.path.join(CACHE, "t_%d.npy" % os.getpid()); np.save(t, a.astype(np.float32)); subprocess.run([r"D:/Blender/blender-5.2.0-windows-x64/5.2/python/bin/python.exe", os.path.join(os.path.dirname(os.path.abspath(__file__)), "exr.py"), t, p], check=True); os.remove(t)
def light(f): d1, E1, d2, E2, k = __import__('lights').get(f); return d1, E1, d2, E2, k*.150+np.array([.10, .17, .22])*(k.sum()/7.6)
def thinned(w, f, keep, disc=None, bar="", hi=None):
    """keep = ((frame, share), ..): what share of the drops born at a frame is drawn. Every drop keeps its fate for life, so nothing pops"""
    k = np.interp(f, *zip(*keep)); r = ((w["q"].astype(np.uint64)*2654435761 >> 9) & 0xffff)/65535.; X = w["X"]; M = cam(f); g = 1.
    if disc is not None: g = 1-mk.sm(disc[3]-26, disc[3]-4, np.hypot(X[:, 0]-disc[1], X[:, 1]-disc[2]))
    elif bar == "big": g = 1-mk.sm(1.05, 1.8, w["age"])
    elif bar == "bar":                                   # inside the barrel: no old mist, and a clear mouth with Mount Fuji in it
        u, z = view(X, M); c = view(np.array([[-50., 4200., 60.]]), M)[0][0]; d = np.hypot((u[:, 0]-c[0]-60)/1.5, (u[:, 1]-c[1]+60)*1.1)/215+.22*_noise(X[:, 0]*.5, X[:, 1]*.5, X[:, 2]*.3); g = 1-mk.sm(261, 266, f)*(1-mk.sm(.8, 1.7, d))*.97; g = g*(1-mk.sm(1.6, 2.8, w["age"]))*(1-.97*mk.sm(261, 266, f)*mk.sm(24, 30, X[:, 2])*(1-mk.sm(312, 326, X[:, 1])))      # none under the roof, only at the rim and in the falling curtain
        rim = mk.sm(306, 324, X[:, 1]); n_ = _noise(X[:, 0]*.21, X[:, 1]*.16, X[:, 2]*.21)+.6*_noise(X[:, 0]*.6, X[:, 1]*.5+9, X[:, 2]*.6); g = g*(1-rim*(1-.15*mk.sm(.10, .60, n_)))      # the rim of the mouth: thin, in torn pieces
        g = g*(.06+.94*mk.sm(.8, 4.2, hi)) if hi is not None else g      # on the water lies foam (the surface has it), not a carpet of drops
        if f < 266: n = lambda s, a, b: _noise(X[:, 0]*a+s*17.3, X[:, 1]*a-s*9.1, X[:, 2]*b+s*3.7); v = n(1, .16, .025)+.6*n(2, .45, .05); e = 1-mk.sm(261, 265, f); g = g*(1-e+e*(.06+1.35*mk.sm(.0, .75, v))); e = 1-mk.sm(246, 258, f); v = _noise(X[:, 1]*.21+3, X[:, 2]*.03, 0*X[:, 1]+f*.02)+.7*_noise(X[:, 1]*.6, X[:, 2]*.07+4, 0*X[:, 1]+7+f*.02); g = g*(1-e*(1-.55*mk.sm(.02, .60, v)))      # seen from outside it falls in veils with gaps, not as a pillar of smoke
        e = float(mk.sm(262.5, 265.5, f)); g = g*(1-e*(1-mk.sm(20, 62, z))*.98)*(1+2.6*(1-mk.sm(.10, .55, w['age']))*e*(1-rim))*(1-e*(1-mk.sm(17, 29, X[:, 0]))*(1-rim*mk.sm(8, 16, X[:, 2])))      # none between the lens and the boat, none swept up the wall
    elif f > 176:
        n = lambda s, a, b: _noise(X[:, 0]*a+s*17.3, X[:, 1]*a-s*9.1, X[:, 2]*b+s*3.7); v = n(1, .16, .025)+.6*n(2, .45, .05); e = mk.sm(176, 200, f); g = (1-e+e*(.02+2.4*mk.sm(.05, .75, v)))*(1-e*.74*(1-mk.sm(8, 50, X[:, 2])))      # falls in veils with gaps
        u, z = view(X, M); c = view(np.array([[-50., 4200., 95.]]), M)[0][0]; d = np.hypot((u[:, 0]-c[0])/1.55, (u[:, 1]-c[1])*1.15)/210+.25*n(3, .5, .3); g = g*(1-e*mk.sm(196, 208, f)*(1-mk.sm(.75, 1.7, d))*.96)      # an open window round Mount Fuji
    if f > 226 and disc is None and not bar: e = mk.sm(226, 234, f); g = g*(1-e*.80*(1-mk.sm(10, 34, X[:, 2]))); e = mk.sm(233, 241, f); g = g*(1-e*mk.sm(.22, .85, w['age']))*(1+.9*mk.sm(235, 238, f)*(1-mk.sm(.14, .45, w['age']))); xa = np.interp(f, (232, 234, 236, 238, 240, 242, 244), (45, 34, 22, 7, -8, -29, -80)); g = g*(1-mk.sm(230, 234, f)*mk.sm(0, 45, X[:, 0]-xa))*(1-.96*mk.sm(227, 235.5, f)*mk.sm(17, 24, X[:, 0])*mk.sm(20, 45, X[:, 2]))      # when the great wave is gone nothing hangs in the sky: only what has just come off the breaking lip
    old = np.interp(f, (117, 188, 205, 231), (1.05, 1.05, 1.5, 1.7)) if disc is None and not bar else 9.; g = g*(1-mk.sm(old, old*1.7, w["age"]))      # old spray does not hang about in the hollow as mist
    k = k*g; a = np.clip((k-r)/(.25*k+1e-4), 0, 1)*(np.clip(k, 1, 2.2) if bar == 'bar' else 1); w = dict(w, m=w["m"]*a); m = a > .01; return {a: b[m] for a, b in w.items()}
def _noise(x, y, z, _t=np.random.default_rng(5).random((64, 64, 64)).astype(np.float32)*2-1):
    """smooth value noise"""
    P = np.stack([x, y, z]); i = np.floor(P).astype(np.int64); q = P-i; q = q*q*(3-2*q); r = 0.
    for c in range(8): a, b, d = c & 1, c >> 1 & 1, c >> 2; r = r+_t[i[0]+a & 63, i[1]+b & 63, i[2]+d & 63]*(q[0] if a else 1-q[0])*(q[1] if b else 1-q[1])*(q[2] if d else 1-q[2])
    return r
def run(sim, f, ren, out, sig=.21, nd=30, sub=1, src=None, xf=None, I=None, write=True, zs=1., dz=0., keep=None, fm=1., disc=None, bar="", st=.78, bn=(.15, .40, .45), loose=None, ahead=0., fine=0.):
    t0 = time.time(); src = f if src is None else src; q = np.load(os.path.join(CACHE, sim, "s_%04d.npz" % src)); d = store.load(os.path.join(CACHE, sim, "s_%04d.npz" % src)); n, h, o = d["n"], d["h"], d["o"]; I = np.load(os.path.join(ren, "c_%04d.npy" % f)) if I is None else I; I0 = I; I = I if xf is None else np.concatenate([I[..., :3], I[..., 3:]/xf.s], -1); H, W = I.shape[:2]; M = cam(f) if xf is None else xf.cam(cam(f)); w = white.load(q, n, h, o); hi = None
    if ahead: w = dict(w, X=w['X'].copy(), V=w['V'].copy(), age=w['age']+ahead); w['X'] += (w['V']*ahead).astype(np.float32); w['X'][:, 2] -= 2.25*ahead**2; w['V'][:, 2] -= 4.5*ahead      # the simulation has ended, the drops fly on
    if bar == "bar": hi = wp.zeros(len(w["X"]), dtype=float, device=DEV); wp.launch(s_high, len(w["X"]), [wp.array(w["X"], dtype=wp.vec3, device=DEV), warr(d["phi"].astype(np.float32)/31.), wp.vec3(*[float(x) for x in o]), float(h), hi], device=DEV); hi = hi.numpy()
    if keep is not None and bar == '' and disc is None and len(w['X']): import lone; q_ = mk.sm(2.5, 14, lone.around(w['X'].astype(float))).astype(np.float32); w = dict(w, m=w['m']*q_); w = {a: b[q_ > .01] for a, b in w.items()}      # a puff all by itself in the sky looked like a cross of dots
    w = w if keep is None else thinned(w, f if ahead else src, keep, disc, bar, hi)
    if xf is None and (hu := hull.spray(w["X"], f)).any(): w = {a: b[~hu] for a, b in w.items()}
    e_ = 1-float(mk.sm(244, 258, f)) if bar == 'bar' else 0.
    if e_ > 0:                                           # drops leave the lip each on its own way, not as one straight curtain
        X_ = w['X'].copy(); u1, u2 = ((w['q'].astype(np.uint64)*k_ >> 7 & 0xffff)/65535. for k_ in (2246822519, 3266489917)); a_ = np.minimum(w['age'], 2.); n_ = _noise(X_[:, 1]*.13, X_[:, 2]*.05, 0*X_[:, 1]+5)+.6*_noise(X_[:, 1]*.37, X_[:, 2]*.11, 0*X_[:, 1]+9); X_[:, 0] += e_*(a_*(5.5*u1**2-1.2)+2.6*n_*mk.sm(.05, .8, a_)); X_[:, 1] += e_*a_*(u2-.5)*3; w = dict(w, X=X_.astype(np.float32))
    K = len(w["X"]); v3 = lambda a: wp.vec3(*[float(x) for x in a]); L = lambda k, dim, *a: wp.launch(k, dim, list(a), device=DEV); foc = FOC/36*H; nd = int(nd*max(1, H/900)**1.4); sig = sig*(h/.5)**2
    X = wp.array(w["X"], dtype=wp.vec3, device=DEV); V = wp.array(w["V"], dtype=wp.vec3, device=DEV); S = wp.array(np.stack([w["age"], w["s"], w["m"]], -1).astype(np.float32), dtype=wp.vec3, device=DEV); Q = wp.array(w["q"], dtype=wp.uint32, device=DEV); phi = warr(d["phi"].astype(np.float32)/31.); lo = np.percentile(w["X"], .1, 0)-3; hi = np.percentile(w["X"], 99.9, 0)+3; gh = .7; gn = tuple(int(x) for x in np.clip(np.ceil((hi-lo)/gh), 8, 460)); G = wp.zeros(gn, dtype=float, device=DEV); G2 = wp.zeros(gn, dtype=float, device=DEV); L(s_dep, K, X, S, G, v3(lo), gh, sig*2.6)
    d1, E1, d2, E2, sky = light(f); d1, d2 = (d1, d2) if xf is None else (xf.dir(d1), xf.dir(d2)); F = lambda: wp.zeros(K, dtype=float, device=DEV); t1, w1, t2, w2, tu, wu = F(), F(), F(), F(), F(), F(); L(s_march, K, X, G, phi, v3(lo), gh, v3(o), h, v3(d1), 40, t1, w1); L(s_march, K, X, G, phi, v3(lo), gh, v3(o), h, v3(d2), 40, t2, w2); amb = 0
    for dv in ((0, 0, 1), (.8, 0, .6), (-.8, 0, .6), (0, .8, .6), (0, -.8, .6), (.97, 0, .24), (-.97, 0, .24)): L(s_march, K, X, G, phi, v3(lo), gh, v3(o), h, v3(dv), 22, tu, wu); amb = amb+(.55*np.exp(-.5*tu.numpy())+.45*np.exp(-.09*tu.numpy()))*np.exp(-.05*wu.numpy())
    u_ = .27+.73*amb/7; tu.assign(u_.astype(np.float32)); S.assign(np.stack([w['age'], w['s'], w['m']*(.22+.78*np.clip((u_-.30)/.30, 0, 1))], -1).astype(np.float32)); col = wp.zeros(K, dtype=wp.vec3, device=DEV); L(s_light, K, X, t1, t2, tu, w1, w2, v3(d1), v3(d2), v3(E1), v3(E2), v3(sky), v3(M[:3, 3]), v3((.42, .085, .05)), v3(np.array(bn)*sky.sum()/1.6), col)
    C = wp.zeros((NS, H, W), dtype=wp.vec4, device=DEV); D = wp.array(np.ascontiguousarray(I[..., 3], np.float32), dtype=float, device=DEV); z = view(w["X"], M)[1]; z = z[z > 1]; z = z if len(z) else np.array([1., 100.]); z0, z1 = float(np.percentile(z, 1)), float(np.percentile(z, 99))*1.02
    if zs != 1 or dz or (bar == 'bar' and f < 266): Xd = w['X'].copy(); Xd[:, 2] = Xd[:, 2]*zs*(mk.shoulder(Xd[:, 1]) if bar == 'bar' and f < 266 else 1.)+dz; X = wp.array(Xd.astype(np.float32), dtype=wp.vec3, device=DEV)
    if bar == "bar":
     for a_ in range(0, K, 30000): b_ = min(K, a_+30000); L(s_fine, b_-a_, X[a_:b_], V[a_:b_], S[a_:b_], Q[a_:b_], col[a_:b_], C, D, v3(M[:3, 3]), v3(M[:3, 0]), v3(M[:3, 1]), v3(M[:3, 2]), foc, z0, z1, sig, v3((5, 6, 2)), float(np.interp(f, (250, 258), (.07, .5))), st, 330, float(np.interp(f, (250, 258), (.0022, .0075)))); wp.synchronize()
    else:
     if fine > 0:
      Sf = wp.array(S.numpy()*np.array([1, 1, fine], np.float32), dtype=wp.vec3, device=DEV); S = wp.array(S.numpy()*np.array([1, 1, 1-fine], np.float32), dtype=wp.vec3, device=DEV)
      for a_ in range(0, K, 30000): b_ = min(K, a_+30000); L(s_fine, b_-a_, X[a_:b_], V[a_:b_], Sf[a_:b_], Q[a_:b_], col[a_:b_], C, D, v3(M[:3, 3]), v3(M[:3, 0]), v3(M[:3, 1]), v3(M[:3, 2]), foc, z0, z1, sig, v3((-7, 1.5, 1)), .06, st, 330, .0020); wp.synchronize()
     for m in (1, 0) if fine < 1 else ():
      for a_ in range(0, K, 100000): b_ = min(K, a_+100000); L(s_draw, b_-a_, X[a_:b_], V[a_:b_], S[a_:b_], Q[a_:b_], col[a_:b_], C, D, v3(M[:3, 3]), v3(M[:3, 0]), v3(M[:3, 1]), v3(M[:3, 2]), foc, z0, z1, sig, nd, m, v3((-7, 1.5, 1)), fm, st, loose if loose is not None else 2.2 if bar == 'bar' else 0.); wp.synchronize()
    img = wp.array(np.ascontiguousarray(I[..., :3], np.float32), dtype=wp.vec3, device=DEV); al = wp.zeros((H, W), dtype=float, device=DEV); L(s_comp, (H, W), C, img, al); r = img.numpy(); R3 = np.concatenate([r, I0[..., 3:]], -1)
    if not write: return R3
    os.makedirs(out, exist_ok=True); px = "p" if PLATE else "o"; cv2.imwrite(os.path.join(out, px+"_%04d.png" % f), agx(r)[..., ::-1]); PLATE and exr(r, os.path.join(out, "p_%04d.exr" % f)); print("SPLAT", f, "%d particles, %.1fs, cover %.3f, col %s, tau %s" % (K, time.time()-t0, float(al.numpy().mean()), np.percentile(col.numpy()[:, 1], [5, 50, 95]).round(2), np.percentile(t1.numpy(), [5, 50, 95]).round(1)), flush=True); return R3
if __name__ == "__main__":
    for f in sys.argv[2].split(","): run(sys.argv[1], int(f), sys.argv[3], sys.argv[4])
