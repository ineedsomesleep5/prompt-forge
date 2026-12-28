r"""GPU liquid for the water of the film, version 2 (AFLIP on a MAC grid, NVIDIA Warp).  Started from worlds/hall/sim/flip.py.  Owner: water_hall
What is new: affine transfer (smooth skin, real eddies), a rest place carried by every particle (texture runs and stretches with the water), aeration, anisotropic skin
(thin sheets stay thin sheets), mesh made on the card, spray / foam / bubbles with their own life, a coarse mist grid.   Units: metres, seconds, Z up."""
import os, sys, time, math, zlib, struct
B = r"D:\Blender\blender-5.2.0-windows-x64"
if sys.version_info[:2] == (3, 13): os.add_dll_directory(B+r"\blender.shared"); os.add_dll_directory(B)
sys.path.append(r"D:\Blender Videos\museum\worlds\hall\sim\env\Lib\site-packages")
import ctypes
if sys.platform == "win32": k_ = ctypes.windll.kernel32; k_.SetPriorityClass(k_.GetCurrentProcess(), 0x4000)
import numpy as np, warp as wp
wp.config.quiet = True; wp.init(); wp.set_device("cuda:0"); wp.set_mempool_release_threshold("cuda:0", 2**29)      # give memory back: others work on this card
F3 = wp.array(dtype=float, ndim=3); I3 = wp.array(dtype=wp.int32, ndim=3); U3 = wp.array(dtype=wp.uint8, ndim=3); V1 = wp.array(dtype=wp.vec3); H1 = wp.array(dtype=wp.vec3h); F1 = wp.array(dtype=float); I1 = wp.array(dtype=wp.int32); M1 = wp.array(dtype=wp.mat33h)

# ------------------------------------------------------------- grid <-> particle
@wp.func
def gc(x: wp.vec3, lo: wp.vec3, idx: float, n: wp.vec3) -> wp.vec3:
    g = (x-lo)*idx; return wp.vec3(wp.clamp(g[0], 1.0, n[0]-2.01), wp.clamp(g[1], 1.0, n[1]-2.01), wp.clamp(g[2], 1.0, n[2]-2.01))
@wp.func
def splat(a: F3, w: F3, g: wp.vec3, val: float, gr: wp.vec3):
    """gr = gradient of the value per cell"""
    i = int(wp.floor(g[0])); j = int(wp.floor(g[1])); k = int(wp.floor(g[2])); fx = g[0]-float(i); fy = g[1]-float(j); fz = g[2]-float(k)
    for a0 in range(2):
        for b0 in range(2):
            for c0 in range(2):
                q = (fx if a0 == 1 else 1.0-fx)*(fy if b0 == 1 else 1.0-fy)*(fz if c0 == 1 else 1.0-fz)
                wp.atomic_add(a, i+a0, j+b0, k+c0, q*(val+gr[0]*(float(a0)-fx)+gr[1]*(float(b0)-fy)+gr[2]*(float(c0)-fz))); wp.atomic_add(w, i+a0, j+b0, k+c0, q)
@wp.func
def samp(a: F3, w: F3, g: wp.vec3) -> float:
    i = int(wp.floor(g[0])); j = int(wp.floor(g[1])); k = int(wp.floor(g[2])); fx = g[0]-float(i); fy = g[1]-float(j); fz = g[2]-float(k); s = float(0.0); t = float(0.0)
    for a0 in range(2):
        for b0 in range(2):
            for c0 in range(2):
                if w[i+a0, j+b0, k+c0] > 0.0:
                    q = (fx if a0 == 1 else 1.0-fx)*(fy if b0 == 1 else 1.0-fy)*(fz if c0 == 1 else 1.0-fz); s += q*a[i+a0, j+b0, k+c0]; t += q
    return s/t if t > 1.0e-6 else 0.0
@wp.func
def grad(a: F3, w: F3, g: wp.vec3, v: float) -> wp.vec3:
    """gradient per cell; places without water count as the value itself"""
    i = int(wp.floor(g[0])); j = int(wp.floor(g[1])); k = int(wp.floor(g[2])); fx = g[0]-float(i); fy = g[1]-float(j); fz = g[2]-float(k); s = wp.vec3(0.0, 0.0, 0.0)
    for a0 in range(2):
        for b0 in range(2):
            for c0 in range(2):
                if w[i+a0, j+b0, k+c0] > 0.0:
                    wx = fx if a0 == 1 else 1.0-fx; wy = fy if b0 == 1 else 1.0-fy; wz = fz if c0 == 1 else 1.0-fz; d = a[i+a0, j+b0, k+c0]-v
                    s += wp.vec3((1.0 if a0 == 1 else -1.0)*wy*wz, wx*(1.0 if b0 == 1 else -1.0)*wz, wx*wy*(1.0 if c0 == 1 else -1.0))*d
    return s
@wp.func
def tri(a: F3, g: wp.vec3) -> float:
    i = int(wp.floor(g[0])); j = int(wp.floor(g[1])); k = int(wp.floor(g[2])); fx = g[0]-float(i); fy = g[1]-float(j); fz = g[2]-float(k); s = float(0.0)
    for a0 in range(2):
        for b0 in range(2):
            for c0 in range(2): s += (fx if a0 == 1 else 1.0-fx)*(fy if b0 == 1 else 1.0-fy)*(fz if c0 == 1 else 1.0-fz)*a[i+a0, j+b0, k+c0]
    return s
@wp.func
def vel_at(x: wp.vec3, u: F3, v: F3, w: F3, wu: F3, wv: F3, ww: F3, lo: wp.vec3, idx: float, n: wp.vec3) -> wp.vec3:
    g = gc(x, lo, idx, n); return wp.vec3(samp(u, wu, g-wp.vec3(0.0, .5, .5)), samp(v, wv, g-wp.vec3(.5, 0.0, .5)), samp(w, ww, g-wp.vec3(.5, .5, 0.0)))
@wp.kernel(module="unique")
def k_p2g(x: V1, v: V1, C: M1, u: F3, vv: F3, w: F3, wu: F3, wv: F3, ww: F3, cnt: F3, lo: wp.vec3, idx: float, n: wp.vec3):
    p = wp.tid(); g = gc(x[p], lo, idx, n); q = v[p]; c = C[p]
    splat(u, wu, g-wp.vec3(0.0, .5, .5), q[0], wp.vec3(float(c[0, 0]), float(c[0, 1]), float(c[0, 2])))
    splat(vv, wv, g-wp.vec3(.5, 0.0, .5), q[1], wp.vec3(float(c[1, 0]), float(c[1, 1]), float(c[1, 2])))
    splat(w, ww, g-wp.vec3(.5, .5, 0.0), q[2], wp.vec3(float(c[2, 0]), float(c[2, 1]), float(c[2, 2])))
    wp.atomic_add(cnt, int(g[0]), int(g[1]), int(g[2]), 1.0)
@wp.kernel(module="unique")
def k_cnt(x: V1, cnt: F3, lo: wp.vec3, idx: float, n: wp.vec3): g = gc(x[wp.tid()], lo, idx, n); wp.atomic_add(cnt, int(g[0]), int(g[1]), int(g[2]), 1.0)
@wp.kernel(module="unique")
def k_norm(u: F3, w: F3, old: F3):
    i, j, k = wp.tid()
    if w[i, j, k] > 0.0: u[i, j, k] = u[i, j, k]/w[i, j, k]
    old[i, j, k] = u[i, j, k]
@wp.kernel(module="unique")
def k_mark(cnt: F3, solid: U3, par: int, m: I3):
    i, j, k = wp.tid(); m[i, j, k] = 1 if (solid[i, j, k] == wp.uint8(0) and cnt[i, j, k] > 0.0 and (i+j+k) % 2 == par) else 0
@wp.kernel(module="unique")
def k_list(m: I1, off: I1, out: I1):
    t = wp.tid()
    if m[t] == 1: out[off[t]] = t

# ------------------------------------------------------------- forces
@wp.func
def body(x: wp.vec3, v: wp.vec3, mode: int, t: float, A: wp.vec3, Bp: wp.vec3, C: wp.vec3) -> wp.vec3:
    if mode == 0: return A
    # mode 2, the storm: water is pressed on walls, floor and vault alike (4-norm), runs round, and in two rotating sectors it is thrown inwards as a breaking crest.  A = (0, unused, zc), B = (pull, speed, drive), C = (gravity, crest strength, sector speed)
    qx = (x[0]-A[0])/9.85; qz = (x[2]-A[2])/9.3; gx = qx*qx*qx/9.85; gz = qz*qz*qz/9.3; gl = wp.sqrt(gx*gx+gz*gz)+1.0e-5; gx = gx/gl; gz = gz/gl; rr = wp.sqrt(wp.sqrt(qx*qx*qx*qx+qz*qz*qz*qz)); th = wp.atan2(qz, qx); vq = v[0]*(-gz)+v[2]*gx
    ph = 2.0*(th-C[2]*t)-x[1]*.085+.9*wp.sin(x[1]*.21+t*.7); se = wp.max(0.0, wp.sin(ph)-.45)/.55; se = se*se*(3.0-2.0*se); fade = wp.clamp(rr*2.2-.2, 0.0, 1.0); inn = wp.clamp((rr-.50)*5.0, -1.0, 1.0)
    pl = Bp[0]*fade*(1.0-se*C[1]*inn); dr = Bp[2]*(Bp[1]*(1.0+.35*se)-vq)*fade; al = 2.2*wp.sin(x[1]*.19+t*1.3+th*2.0)
    return wp.vec3(gx*pl-gz*dr, al*fade, gz*pl+gx*dr-C[0])
@wp.kernel(module="unique")
def k_force(u: F3, vv: F3, w: F3, wu: F3, wv: F3, ww: F3, solid: U3, svel: F3, lo: wp.vec3, dx: float, dt: float, mode: int, t: float, A: wp.vec3, Bp: wp.vec3, C: wp.vec3):
    i, j, k = wp.tid(); s0 = solid[i, j, k] != wp.uint8(0); q0 = wu[i, j, k]; q1 = wv[i, j, k]; q2 = ww[i, j, k]
    if q0+q1+q2 > 0.0:
        c = lo+wp.vec3(float(i)+.5, float(j)+.5, float(k)+.5)*dx; h = .5*dx; vc = wp.vec3(u[i, j, k], vv[i, j, k], w[i, j, k])
        if q0 > 0.0: u[i, j, k] = u[i, j, k]+dt*body(c-wp.vec3(h, 0.0, 0.0), vc, mode, t, A, Bp, C)[0]
        if q1 > 0.0: vv[i, j, k] = vv[i, j, k]+dt*body(c-wp.vec3(0.0, h, 0.0), vc, mode, t, A, Bp, C)[1]
        if q2 > 0.0: w[i, j, k] = w[i, j, k]+dt*body(c-wp.vec3(0.0, 0.0, h), vc, mode, t, A, Bp, C)[2]
    if s0 or (i > 0 and solid[i-1, j, k] != wp.uint8(0)): u[i, j, k] = 0.0
    if s0 or (k > 0 and solid[i, j, k-1] != wp.uint8(0)): w[i, j, k] = 0.0
    if svel.shape[0] == 1:
        if s0 or (j > 0 and solid[i, j-1, k] != wp.uint8(0)): vv[i, j, k] = 0.0
    elif s0: vv[i, j, k] = -svel[i, j, k]
    elif j > 0 and solid[i, j-1, k] != wp.uint8(0): vv[i, j, k] = -svel[i, j-1, k]

# ------------------------------------------------------------- pressure
@wp.func
def unpack(t: int, ny: int, nz: int) -> wp.vec3i: return wp.vec3i(t//(ny*nz), (t//nz) % ny, t % nz)
@wp.kernel(module="unique")
def k_rhs(lst: I1, u: F3, v: F3, w: F3, solid: U3, cnt: F3, rhs: F3, diag: F3, kd: float, ppc: float, cap: float, ny: int, nz: int):
    c = unpack(lst[wp.tid()], ny, nz); i = c[0]; j = c[1]; k = c[2]
    d = u[i+1, j, k]-u[i, j, k]+v[i, j+1, k]-v[i, j, k]+w[i, j, k+1]-w[i, j, k]; z = wp.uint8(0); n = 0.0
    if solid[i-1, j, k] == z: n += 1.0
    if solid[i+1, j, k] == z: n += 1.0
    if solid[i, j-1, k] == z: n += 1.0
    if solid[i, j+1, k] == z: n += 1.0
    if solid[i, j, k-1] == z: n += 1.0
    if solid[i, j, k+1] == z: n += 1.0
    q = (cnt[i, j, k]*2.0+cnt[i-1, j, k]+cnt[i+1, j, k]+cnt[i, j-1, k]+cnt[i, j+1, k]+cnt[i, j, k-1]+cnt[i, j, k+1])/((2.0+n)*ppc)
    rhs[i, j, k] = d-wp.min(cap, kd*wp.max(0.0, q-1.0)); diag[i, j, k] = 1.0/wp.max(n, 1.0)
@wp.kernel(module="unique")
def k_sor(lst: I1, p: F3, rhs: F3, diag: F3, solid: U3, om: float, ny: int, nz: int):
    c = unpack(lst[wp.tid()], ny, nz); i = c[0]; j = c[1]; k = c[2]; s = 0.0; z = wp.uint8(0)
    if solid[i-1, j, k] == z: s += p[i-1, j, k]
    if solid[i+1, j, k] == z: s += p[i+1, j, k]
    if solid[i, j-1, k] == z: s += p[i, j-1, k]
    if solid[i, j+1, k] == z: s += p[i, j+1, k]
    if solid[i, j, k-1] == z: s += p[i, j, k-1]
    if solid[i, j, k+1] == z: s += p[i, j, k+1]
    p[i, j, k] = (1.0-om)*p[i, j, k]+om*(s-rhs[i, j, k])*diag[i, j, k]
@wp.kernel(module="unique")
def k_clearp(p: F3, cnt: F3, solid: U3):
    i, j, k = wp.tid()
    if cnt[i, j, k] <= 0.0 or solid[i, j, k] != wp.uint8(0): p[i, j, k] = 0.0
@wp.kernel(module="unique")
def k_grad(p: F3, cnt: F3, solid: U3, u: F3, v: F3, w: F3):
    i, j, k = wp.tid(); z = wp.uint8(0)
    if i == 0 or j == 0 or k == 0 or solid[i, j, k] != z: return
    f = cnt[i, j, k]
    if solid[i-1, j, k] == z and f+cnt[i-1, j, k] > 0.0: u[i, j, k] = u[i, j, k]-(p[i, j, k]-p[i-1, j, k])
    if solid[i, j-1, k] == z and f+cnt[i, j-1, k] > 0.0: v[i, j, k] = v[i, j, k]-(p[i, j, k]-p[i, j-1, k])
    if solid[i, j, k-1] == z and f+cnt[i, j, k-1] > 0.0: w[i, j, k] = w[i, j, k]-(p[i, j, k]-p[i, j, k-1])
@wp.kernel(module="unique")
def k_g2p(x: V1, pv: V1, C: M1, turb: F1, aer: F1, u: F3, v: F3, w: F3, u0: F3, v0: F3, w0: F3, wu: F3, wv: F3, ww: F3, cnt: F3, solid: U3, lo: wp.vec3, idx: float, n: wp.vec3, dt: float, flip: float, vmax: float, gdt: wp.vec3, aff: float, ag: wp.vec3):
    p = wp.tid(); a = x[p]; g0 = gc(a, lo, idx, n); gu = g0-wp.vec3(0.0, .5, .5); gv = g0-wp.vec3(.5, 0.0, .5); gw = g0-wp.vec3(.5, .5, 0.0)
    pic = wp.vec3(samp(u, wu, gu), samp(v, wv, gv), samp(w, ww, gw)); old = wp.vec3(samp(u0, wu, gu), samp(v0, wv, gv), samp(w0, ww, gw)); q = pv[p]
    cu = grad(u, wu, gu, pic[0])*aff; cv = grad(v, wv, gv, pic[1])*aff; cw = grad(w, ww, gw, pic[2])*aff; c = cnt[int(g0[0]), int(g0[1]), int(g0[2])]
    if c < 2.5: cu = cu*.5; cv = cv*.5; cw = cw*.5
    C[p] = wp.mat33h(wp.float16(cu[0]), wp.float16(cu[1]), wp.float16(cu[2]), wp.float16(cv[0]), wp.float16(cv[1]), wp.float16(cv[2]), wp.float16(cw[0]), wp.float16(cw[1]), wp.float16(cw[2]))
    fl = flip if c >= 3.5 else 1.0-(1.0-flip)*.25
    nv = fl*(q+(pic-old))+(1.0-fl)*pic
    # strain of the flow at the size of a cell and the knocks of the pressure: that is where air is beaten in
    st = wp.sqrt(cu[1]*cu[1]+cu[2]*cu[2]+cv[0]*cv[0]+cv[2]*cv[2]+cw[0]*cw[0]+cw[1]*cw[1])
    turb[p] = turb[p]*wp.exp(-2.5*dt)+wp.max(0.0, wp.length(pic-old-gdt)-1.7*wp.length(gdt)-.10*wp.length(old)*dt)+wp.length(q-old)*dt*4.0
    k = wp.clamp((turb[p]-1.6)/6.0, 0.0, 1.0)+wp.clamp((st*idx-26.0)/70.0, 0.0, 1.0)*.5; air = 1.0 if c < 3.0 else 0.0
    aer[p] = wp.clamp(aer[p]+dt*(k*ag[0]+air*ag[1]-aer[p]*ag[2]), 0.0, 1.0)
    m = vel_at(a+pic*(.5*dt), u, v, w, wu, wv, ww, lo, idx, n)
    if wp.length(m) < 1.0e-5: m = pic
    if c < 2.5: m = nv
    l = wp.length(nv)
    if l > vmax: nv = nv*(vmax/l)
    l = wp.length(m)
    if l > vmax: m = m*(vmax/l)
    b = a; z = wp.uint8(0)
    for ax in range(3):
        c1 = b; c1[ax] = b[ax]+m[ax]*dt; g = gc(c1, lo, idx, n)
        if solid[int(g[0]), int(g[1]), int(g[2])] == z: b = c1
        else: nv[ax] = nv[ax]*-0.05
    x[p] = b; pv[p] = nv
@wp.kernel(module="unique")
def k_guard(x: V1, cam: wp.vec3, R: float, tg: wp.array(dtype=float, ndim=2), use: int, lo: wp.vec3, idx: float, bad: wp.vec3):
    p = wp.tid(); a = x[p]
    if wp.length(a-cam) < R: x[p] = bad; return
    if use == 1:
        i = wp.clamp(int((a[0]-lo[0])*idx), 0, tg.shape[0]-1); j = wp.clamp(int((a[1]-lo[1])*idx), 0, tg.shape[1]-1)
        if a[2] > tg[i, j]: x[p] = bad
@wp.kernel(module="unique")
def k_guardf(x: V1, fl: wp.array(dtype=wp.vec2), cam: wp.vec3, R: float, tg: wp.array(dtype=float, ndim=2), use: int, lo: wp.vec3, idx: float):
    p = wp.tid(); a = x[p]
    if wp.length(a-cam) < R: fl[p] = wp.vec2(-1.0, 0.0); return
    if use == 1:
        i = wp.clamp(int((a[0]-lo[0])*idx), 0, tg.shape[0]-1); j = wp.clamp(int((a[1]-lo[1])*idx), 0, tg.shape[1]-1)
        if a[2] > tg[i, j]+.15 and wp.mod(fl[p][1]*977.0, 1.0) > .06: fl[p] = wp.vec2(-1.0, 0.0)
@wp.kernel(module="unique")
def k_top(cnt: F3, top: wp.array(dtype=float, ndim=2), z0: float, dx: float):
    i, j, k = wp.tid()
    if cnt[i, j, k] > 3.0: wp.atomic_max(top, i, j, z0+float(k+1)*dx)
@wp.kernel(module="unique")
def k_alive(x: V1, lo: wp.vec3, hi: wp.vec3, m: I1):
    p = wp.tid(); a = x[p]; m[p] = 1 if (a[0] > lo[0] and a[1] > lo[1] and a[2] > lo[2] and a[0] < hi[0] and a[1] < hi[1] and a[2] < hi[2]) else 0
@wp.kernel(module="unique")
def g_v(a: V1, l: I1, b: V1): p = wp.tid(); b[p] = a[l[p]]
@wp.kernel(module="unique")
def g_h(a: H1, l: I1, b: H1): p = wp.tid(); b[p] = a[l[p]]
@wp.kernel(module="unique")
def g_f(a: F1, l: I1, b: F1): p = wp.tid(); b[p] = a[l[p]]
@wp.kernel(module="unique")
def g_m(a: M1, l: I1, b: M1): p = wp.tid(); b[p] = a[l[p]]
@wp.kernel(module="unique")
def k_key(x: V1, lo: wp.vec3, idx: float, n: wp.vec3, key: I1, val: I1):
    p = wp.tid(); g = gc(x[p], lo, idx, n); key[p] = (int(g[0])*int(n[1])+int(g[1]))*int(n[2])+int(g[2]); val[p] = p
@wp.kernel(module="unique")
def k_maxv(v: V1, m: F1): wp.atomic_max(m, 0, wp.length(v[wp.tid()]))
@wp.kernel(module="unique")
def k_rest(x: V1, r: V1): p = wp.tid(); r[p] = x[p]

# ------------------------------------------------------------- spray, foam, bubbles:  fl = (life, own number 0..1)
@wp.kernel(module="unique")
def k_smooth(a: F3, b: F3, s: float):
    i, j, k = wp.tid(); n0 = a.shape[0]; n1 = a.shape[1]; n2 = a.shape[2]
    if i < 1 or j < 1 or k < 1 or i >= n0-1 or j >= n1-1 or k >= n2-1: b[i, j, k] = a[i, j, k]*s; return
    b[i, j, k] = s*(a[i, j, k]*.25+(a[i-1, j, k]+a[i+1, j, k]+a[i, j-1, k]+a[i, j+1, k]+a[i, j, k-1]+a[i, j, k+1])*.125)
@wp.kernel(module="unique")
def k_floor(a: F3, solid: U3):
    """walls count as water for the density: foam doesn't collect along the stone"""
    i, j, k = wp.tid()
    if solid[i, j, k] != wp.uint8(0): a[i, j, k] = 0.0
@wp.func
def gradf(a: F3, g: wp.vec3) -> wp.vec3:
    e = .75; return wp.vec3(tri(a, g+wp.vec3(e, 0.0, 0.0))-tri(a, g-wp.vec3(e, 0.0, 0.0)), tri(a, g+wp.vec3(0.0, e, 0.0))-tri(a, g-wp.vec3(0.0, e, 0.0)), tri(a, g+wp.vec3(0.0, 0.0, e))-tri(a, g-wp.vec3(0.0, 0.0, e)))/(2.0*e)
@wp.func
def lapl(a: F3, g: wp.vec3) -> float:
    e = 1.5; c = tri(a, g); return (tri(a, g+wp.vec3(e, 0.0, 0.0))+tri(a, g-wp.vec3(e, 0.0, 0.0))+tri(a, g+wp.vec3(0.0, e, 0.0))+tri(a, g-wp.vec3(0.0, e, 0.0))+tri(a, g+wp.vec3(0.0, 0.0, e))+tri(a, g-wp.vec3(0.0, 0.0, e))-6.0*c)
@wp.kernel(module="unique")
def k_emit(x: V1, v: V1, turb: F1, aer: F1, den: F3, lo: wp.vec3, idx: float, n: wp.vec3, dt: float, rate: float, tlo: float, thi: float, vlo: float, vhi: float, crest: float, seed: int, cap: int, head: I1, fx: V1, fv: V1, fl: wp.array(dtype=wp.vec2), maxper: int, t: float, wfoam: float):
    p = wp.tid(); a = x[p]; g = gc(a, lo, idx, n)-wp.vec3(.5, .5, .5); d = tri(den, g)
    if d > .92 or d < .04: return
    s = wp.rand_init(seed, p); vv = v[p]; sp = wp.length(vv); K = wp.clamp((sp-vlo)/(vhi-vlo), 0.0, 1.0); T = wp.clamp((turb[p]-tlo)/(thi-tlo), 0.0, 1.0); gr = gradf(den, g); gl = wp.length(gr)+1.0e-5; nn = -gr/gl
    cr = wp.clamp(-lapl(den, g)*.55-.10, 0.0, 1.0)*wp.clamp(wp.dot(nn, vv)/(sp+.01)*1.6-.25, 0.0, 1.0)      # sharp edge that runs ahead: that is where a wave throws spray
    near = wp.clamp(1.4-d*1.1, 0.0, 1.0); e = rate*dt*near*(T*(.2+.8*K)+cr*K*crest+wp.max(0.0, aer[p]-.12)*(.35+K)*wfoam)
    if e <= 0.0: return
    m = int(e)
    if wp.randf(s) < e-float(m): m += 1
    m = wp.min(m, maxper)
    if m == 0: return
    h = wp.atomic_add(head, 0, m); w1 = wp.rand_init(77)
    cn = wp.vec3(wp.noise(w1, wp.vec4(a[0]*2.6, a[1]*2.6, a[2]*2.6, t*3.0)), wp.noise(w1, wp.vec4(a[0]*2.6+31.0, a[1]*2.6, a[2]*2.6, t*3.0)), wp.noise(w1, wp.vec4(a[0]*2.6, a[1]*2.6+47.0, a[2]*2.6, t*3.0)))      # neighbours fly together: strings and veils, not snow
    for q in range(m):
        z = (h+q) % cap; jx = wp.vec3(wp.randn(s), wp.randn(s), wp.randn(s)); jv = wp.vec3(wp.randn(s), wp.randn(s), wp.randn(s)); u = wp.randf(s)
        fx[z] = a+jx*(.35/idx)-vv*(dt*wp.randf(s)); fv[z] = vv*(1.0+.05*wp.randn(s))+cn*(.16*sp+.3)+jv*(.020*sp+.05)+nn*(sp*.05*wp.randf(s)); fl[z] = wp.vec2(.5+3.0*wp.randf(s)*wp.randf(s)+2.0*T, u)
@wp.kernel(module="unique")
def k_foam(fx: V1, fv: V1, fl: wp.array(dtype=wp.vec2), u: F3, v: F3, w: F3, wu: F3, wv: F3, ww: F3, den: F3, solid: U3, lo: wp.vec3, idx: float, n: wp.vec3, dt: float, mode: int, t: float, A: wp.vec3, Bp: wp.vec3, C: wp.vec3, drag: float, wd: wp.vec3):
    p = wp.tid(); L = fl[p]
    if L[0] <= 0.0: return
    a = fx[p]; q = fv[p]; g = gc(a, lo, idx, n); gd = g-wp.vec3(.5, .5, .5); d = tri(den, gd); acc = body(a, q, mode, t, A, Bp, C); life = L[0]; b = a; z = wp.uint8(0); push = wp.vec3(0.0, 0.0, 0.0)
    if d < .16:                                                        # spray in the air: big drops fly on, small ones hang and drift as mist
        s = wp.rand_init(5); k = drag*(.25+9.0*(1.0-L[1])*(1.0-L[1])*(1.0-L[1])); wind = wp.vec3(wp.noise(s, wp.vec4(a[0]*.7, a[1]*.7, a[2]*.7, t*.9)), wp.noise(s, wp.vec4(a[0]*.7+19.0, a[1]*.7, a[2]*.7, t*.9)), wp.noise(s, wp.vec4(a[0]*.7, a[1]*.7+23.0, a[2]*.7, t*.9)))*1.6+wd
        q = q+dt*(acc-(q-wind)*k); life = life-dt*.30
    else:
        f = vel_at(a, u, v, w, wu, wv, ww, lo, idx, n); q = q+(f-q)*wp.min(1.0, dt*22.0); gr = gradf(den, gd); gl = wp.length(gr)
        if d > .62:                                                    # bubble under the skin: rises, lives longer
            q = q-acc*(dt*1.1); life = life-dt*.35
        else:                                                          # foam: stays on the skin
            if gl > .03: push = gr*((.42-d)/(gl*gl))*wp.min(1.0, dt*9.0)/idx
            lp = wp.length(push)
            if lp > .4/idx: push = push*(.4/idx/lp)
            life = life-dt*.62
    mv = q*dt+push
    for ax in range(3):
        c1 = b; c1[ax] = b[ax]+mv[ax]; g1 = gc(c1, lo, idx, n)
        if solid[int(g1[0]), int(g1[1]), int(g1[2])] == z: b = c1
        else:
            q[ax] = -.10*q[ax]; q = q*.7
            if d < .16: life = life-.10
    fx[p] = b; fv[p] = q; fl[p] = wp.vec2(life, L[1])

# ------------------------------------------------------------- inflow through the picture
@wp.kernel(module="unique")
def k_drive(u: F3, vv: F3, w: F3, wu: F3, wv: F3, ww: F3, tm: F3, tx: F3, ty: F3, tz: F3, j0: int, dt: float, k: float):
    """inside the opening the water is pulled to the wanted velocity (three slices tx, ty, tz over x and z, first index 0)"""
    i, jj, l = wp.tid(); j = j0+jj
    if tm[0, i, l] <= 0.0: return
    e = 1.0-wp.exp(-dt*k)
    if wu[i, j, l] > 0.0: u[i, j, l] = u[i, j, l]+(tx[0, i, l]-u[i, j, l])*e
    if wv[i, j, l] > 0.0: vv[i, j, l] = vv[i, j, l]+(ty[0, i, l]-vv[i, j, l])*e
    if ww[i, j, l] > 0.0: w[i, j, l] = w[i, j, l]+(tz[0, i, l]-w[i, j, l])*e
@wp.kernel(module="unique")
def k_push(sv: F3, tm: F3, ty: F3, j0: int):
    i, jj, l = wp.tid(); sv[i, j0+jj, l] = -ty[0, i, l] if tm[0, i, l] > 0.0 else 0.0
@wp.kernel(module="unique")
def k_inject(cnt: F3, tm: F3, tx: F3, ty: F3, tz: F3, j0: int, lo: wp.vec3, dx: float, seed: int, cap: int, head: I1, x: V1, pv: V1, tb: F1, ae: F1, C: M1, r0: V1, r1: V1):
    i, jj, k = wp.tid(); j = j0+jj; m = tm[0, i, k]
    if m <= 0.0 or cnt[i, j, k] > 0.5: return
    s = wp.rand_init(seed, (i*4096+jj)*4096+k)
    if wp.randf(s) > m: return
    h = wp.atomic_add(head, 0, 8)
    if h+8 > cap: return
    for q in range(8):
        a = float(q % 2)*.5+.25+wp.randf(s, -.22, .22); b = float((q//2) % 2)*.5+.25+wp.randf(s, -.22, .22); c = float(q//4)*.5+.25+wp.randf(s, -.22, .22)
        y = lo+wp.vec3(float(i)+a, float(j)+b, float(k)+c)*dx; x[h+q] = y; pv[h+q] = wp.vec3(tx[0, i, k], ty[0, i, k], tz[0, i, k]); tb[h+q] = 0.0; ae[h+q] = 0.0; C[h+q] = wp.mat33h()

# ------------------------------------------------------------- skin: anisotropic kernels from grid moments, then surface nets
@wp.func
def bsp(f: float) -> wp.vec3: return wp.vec3(.5*(1.5-f)*(1.5-f), .75-(f-1.0)*(f-1.0), .5*(f-.5)*(f-.5))
@wp.kernel(module="unique")
def k_mom(x: V1, lo: wp.vec3, idx: float, n: wp.vec3, m0: F3, a1: F3, a2: F3, a3: F3):
    p = wp.tid(); g = gc(x[p], lo, idx, n)-wp.vec3(.5, .5, .5); i = int(wp.floor(g[0]-.5)); j = int(wp.floor(g[1]-.5)); k = int(wp.floor(g[2]-.5)); bx = bsp(g[0]-float(i)); by = bsp(g[1]-float(j)); bz = bsp(g[2]-float(k))
    if i < 0 or j < 0 or k < 0: return
    for a in range(3):
        for b in range(3):
            for c in range(3):
                w = bx[a]*by[b]*bz[c]; I = i+a; J = j+b; K = k+c
                wp.atomic_add(m0, I, J, K, w); wp.atomic_add(a1, I, J, K, w*(g[0]-float(I))); wp.atomic_add(a2, I, J, K, w*(g[1]-float(J))); wp.atomic_add(a3, I, J, K, w*(g[2]-float(K)))
@wp.kernel(module="unique")
def k_mom2(x: V1, lo: wp.vec3, idx: float, n: wp.vec3, a1: F3, a2: F3, a3: F3, a4: F3, a5: F3, a6: F3):
    p = wp.tid(); g = gc(x[p], lo, idx, n)-wp.vec3(.5, .5, .5); i = int(wp.floor(g[0]-.5)); j = int(wp.floor(g[1]-.5)); k = int(wp.floor(g[2]-.5)); bx = bsp(g[0]-float(i)); by = bsp(g[1]-float(j)); bz = bsp(g[2]-float(k))
    if i < 0 or j < 0 or k < 0: return
    for a in range(3):
        for b in range(3):
            for c in range(3):
                w = bx[a]*by[b]*bz[c]; I = i+a; J = j+b; K = k+c; d = wp.vec3(g[0]-float(I), g[1]-float(J), g[2]-float(K))
                wp.atomic_add(a1, I, J, K, w*d[0]*d[0]); wp.atomic_add(a2, I, J, K, w*d[1]*d[1]); wp.atomic_add(a3, I, J, K, w*d[2]*d[2]); wp.atomic_add(a4, I, J, K, w*d[0]*d[1]); wp.atomic_add(a5, I, J, K, w*d[0]*d[2]); wp.atomic_add(a6, I, J, K, w*d[1]*d[2])
@wp.kernel(module="unique")
def k_surfel(x: V1, lo: wp.vec3, idx: float, n: wp.vec3, m0: F3, a1: F3, a2: F3, a3: F3, s1: F3, s2: F3, s3: F3, s4: F3, s5: F3, s6: F3, den: F3, ppc: float, ph: F3, plo: wp.vec3, rat: float, pn: wp.vec3i, R: float, lam: float, ae: F1, r0: V1, shr: float):
    """one particle near the skin -> flat ellipsoid in the fine field ph (cell = dx/rat)"""
    p = wp.tid(); g = gc(x[p], lo, idx, n)-wp.vec3(.5, .5, .5); d0 = tri(den, g)
    if d0 > .97: return
    i = int(wp.floor(g[0]-.5)); j = int(wp.floor(g[1]-.5)); k = int(wp.floor(g[2]-.5))
    if i < 0 or j < 0 or k < 0: return
    bx = bsp(g[0]-float(i)); by = bsp(g[1]-float(j)); bz = bsp(g[2]-float(k)); M = float(0.0); mu = wp.vec3(0.0, 0.0, 0.0); q0 = float(0.0); q1 = float(0.0); q2 = float(0.0); q3 = float(0.0); q4 = float(0.0); q5 = float(0.0)
    for a in range(3):
        for b in range(3):
            for c in range(3):
                w = bx[a]*by[b]*bz[c]; I = i+a; J = j+b; K = k+c; m = m0[I, J, K]; e = wp.vec3(float(I)-g[0], float(J)-g[1], float(K)-g[2]); f = wp.vec3(a1[I, J, K], a2[I, J, K], a3[I, J, K])
                M += w*m; mu += (f+e*m)*w
                q0 += w*(s1[I, J, K]+2.0*e[0]*f[0]+e[0]*e[0]*m); q1 += w*(s2[I, J, K]+2.0*e[1]*f[1]+e[1]*e[1]*m); q2 += w*(s3[I, J, K]+2.0*e[2]*f[2]+e[2]*e[2]*m)
                q3 += w*(s4[I, J, K]+e[0]*f[1]+e[1]*f[0]+e[0]*e[1]*m); q4 += w*(s5[I, J, K]+e[0]*f[2]+e[2]*f[0]+e[0]*e[2]*m); q5 += w*(s6[I, J, K]+e[1]*f[2]+e[2]*f[1]+e[1]*e[2]*m)
    if M <= 1.0e-6: return
    mu = mu/M; S = wp.mat33(q0/M-mu[0]*mu[0], q3/M-mu[0]*mu[1], q4/M-mu[0]*mu[2], q3/M-mu[0]*mu[1], q1/M-mu[1]*mu[1], q5/M-mu[1]*mu[2], q4/M-mu[0]*mu[2], q5/M-mu[1]*mu[2], q2/M-mu[2]*mu[2])
    Q = wp.mat33(); ev = wp.vec3(); wp.eig3(S, Q, ev); big = wp.max(ev[0], wp.max(ev[1], ev[2]))
    if big <= 1.0e-6: return
    # lone drops stay small and round, sheets become flat
    lone = wp.clamp(M/(ppc*.16), 0.0, 1.0); r = wp.vec3(0.0, 0.0, 0.0)
    for a in range(3): r[a] = R*wp.clamp(wp.sqrt(wp.max(ev[a], 0.0)/big), .40, 1.0)*(.45+.55*lone)
    c0 = g+mu*lam*lone; cc = ((lo+(c0+wp.vec3(.5, .5, .5))/idx)-plo)*(idx*rat); vol = (rat*rat*rat/ppc)/(r[0]*r[1]*r[2]*rat*rat*rat)*(315.0/(64.0*3.14159265)); rm = wp.max(r[0], wp.max(r[1], r[2]))*rat
    if shr > 0.0 and ae[p] > .08: q_ = r0[p]*3.1; vol = vol*(1.0-shr*wp.smoothstep(.22, .55, ae[p]+.30*wp.noise(wp.rand_init(91), q_)+.16*wp.noise(wp.rand_init(92), q_*2.7)))
    G = wp.mul(Q, wp.mul(wp.diag(wp.vec3(1.0/(r[0]*rat), 1.0/(r[1]*rat), 1.0/(r[2]*rat))), wp.transpose(Q))); ex = wp.vec3(0.0, 0.0, 0.0)
    for a in range(3): ex[a] = wp.sqrt(Q[a, 0]*Q[a, 0]*r[0]*r[0]+Q[a, 1]*Q[a, 1]*r[1]*r[1]+Q[a, 2]*Q[a, 2]*r[2]*r[2])*rat
    for I in range(int(wp.ceil(cc[0]-ex[0])), int(wp.floor(cc[0]+ex[0]))+1):
        for J in range(int(wp.ceil(cc[1]-ex[1])), int(wp.floor(cc[1]+ex[1]))+1):
            for K in range(int(wp.ceil(cc[2]-ex[2])), int(wp.floor(cc[2]+ex[2]))+1):
                if I >= 0 and J >= 0 and K >= 0 and I < pn[0] and J < pn[1] and K < pn[2]:
                    y = wp.mul(G, wp.vec3(float(I)-cc[0], float(J)-cc[1], float(K)-cc[2])); q = 1.0-wp.dot(y, y)
                    if q > 0.0: wp.atomic_add(ph, I, J, K, vol*q*q*q)
@wp.kernel(module="unique")
def k_inner(ph: F3, den: F3, lo: wp.vec3, idx: float, n: wp.vec3, plo: wp.vec3, h: float, solid: U3):
    """deep water is full; floor and walls: the water goes a little into the stone, no gap"""
    I, J, K = wp.tid(); x = plo+wp.vec3(float(I), float(J), float(K))*h; g = gc(x, lo, idx, n); d = tri(den, g-wp.vec3(.5, .5, .5))
    if d > .90: ph[I, J, K] = wp.max(ph[I, J, K], wp.min(1.0, .75+(d-.90)*4.0))
    ph[I, J, K] = wp.min(ph[I, J, K], 1.25)
@wp.kernel(module="unique")
def k_blur(a: F3, b: F3, ax: int, s: float):
    i, j, k = wp.tid(); d = wp.vec3i(1 if ax == 0 else 0, 1 if ax == 1 else 0, 1 if ax == 2 else 0)
    if i < 1 or j < 1 or k < 1 or i >= a.shape[0]-1 or j >= a.shape[1]-1 or k >= a.shape[2]-1: b[i, j, k] = 0.0; return
    b[i, j, k] = (1.0-s)*a[i, j, k]+.5*s*(a[i-d[0], j-d[1], k-d[2]]+a[i+d[0], j+d[1], k+d[2]])
@wp.kernel(module="unique")
def k_down(ph: F3, solid: U3, r: int, off: wp.vec3i, a: F3, b: F3):
    """fine field -> grid of the solver: mean amount of water in a cell, and where water may be at all"""
    i, j, k = wp.tid(); a[i, j, k] = 0.0; b[i, j, k] = 0.0
    if solid[i, j, k] != wp.uint8(0): return
    b[i, j, k] = 1.0; I = (i-off[0])*r; J = (j-off[1])*r; K = (k-off[2])*r; s = float(0.0)
    if I < 0 or J < 0 or K < 0 or I+r > ph.shape[0] or J+r > ph.shape[1] or K+r > ph.shape[2]: return
    for x in range(r):
        for y in range(r):
            for z in range(r): s += wp.clamp(ph[I+x, J+y, K+z]*1.0, 0.0, 1.0)
    a[i, j, k] = s/float(r*r*r)
@wp.kernel(module="unique")
def k_col(a: F3, dx: float, o: wp.array(dtype=float, ndim=2)): i, j, k = wp.tid(); wp.atomic_add(o, i//4, j//4, a[i, j, k]*dx*.0625)
@wp.kernel(module="unique")
def k_fill(a: F3, b: F3, L: wp.array(dtype=float, ndim=2), z0: float, dx: float):
    """narrow pits are full of water up to the level L"""
    i, j, k = wp.tid()
    if b[i, j, k] < .5: return
    x = wp.clamp((float(i)-1.5)*.25, 0.0, float(L.shape[0])-1.001); y = wp.clamp((float(j)-1.5)*.25, 0.0, float(L.shape[1])-1.001); m = int(x); n = int(y); u = x-float(m); v = y-float(n); l = (L[m, n]*(1.0-u)+L[m+1, n]*u)*(1.0-v)+(L[m, n+1]*(1.0-u)+L[m+1, n+1]*u)*v
    a[i, j, k] = wp.max(a[i, j, k], wp.clamp((l-(z0+(float(k)+.5)*dx))/dx+.5, 0.0, 1.0))
def closing(V, r):
    """grey closing with a disc of r cells (plain numpy), then a soft blur"""
    P = np.pad(V, r+1, mode="edge"); D = [(a, b) for a in range(-r, r+1) for b in range(-r, r+1) if a*a+b*b <= r*r+.5]; M = np.max([np.roll(P, q, (0, 1)) for q in D], 0); C = np.min([np.roll(M, q, (0, 1)) for q in D], 0)
    for _ in range(3): C = (C+np.roll(C, 1, 0)+np.roll(C, -1, 0))/3; C = (C+np.roll(C, 1, 1)+np.roll(C, -1, 1))/3
    return C[r+1:-r-1, r+1:-r-1]
@wp.kernel(module="unique")
def k_gauss(a: F3, b: F3, ax: int, sg: float):
    i, j, k = wp.tid(); d = wp.vec3i(1 if ax == 0 else 0, 1 if ax == 1 else 0, 1 if ax == 2 else 0); r = int(sg*2.7+1.0); s = float(0.0); w = float(0.0)
    for q in range(-r, r+1):
        x = i+d[0]*q; y = j+d[1]*q; z = k+d[2]*q; g = wp.exp(-.5*float(q*q)/(sg*sg)); w += g
        if x >= 0 and y >= 0 and z >= 0 and x < a.shape[0] and y < a.shape[1] and z < a.shape[2]: s += g*a[x, y, z]
    b[i, j, k] = s/w
@wp.kernel(module="unique")
def k_ratio(a: F3, b: F3): i, j, k = wp.tid(); a[i, j, k] = a[i, j, k]/b[i, j, k] if b[i, j, k] > .02 else 0.0
@wp.kernel(module="unique")
def k_up(g: F3, lo: wp.vec3, idx: float, plo: wp.vec3, h: float, ph: F3, keep: float, L: wp.array(dtype=float, ndim=2), use: int, x0: float, x1: float, y0: float, y1: float):
    """the calm field back to the fine grid; keep = how much of the wild shape stays"""
    i, j, k = wp.tid(); p = plo+wp.vec3(float(i), float(j), float(k))*h; q = (p-lo)*idx-wp.vec3(.5, .5, .5); kp = keep
    if use == 1:      # the splash on the wall is thin water in the air: its sheets stay as they are
        if p[0] > x0 and p[1] > y0 and p[1] < y1: a = wp.clamp((p[0]-lo[0])*idx*.25-.5, 0.0, float(L.shape[0])-1.0); b = wp.clamp((p[1]-lo[1])*idx*.25-.5, 0.0, float(L.shape[1])-1.0); c = L[int(a), int(b)]; kp = wp.max(kp, wp.smoothstep(x0, x1, p[0])*wp.smoothstep(y0, y0+.8, p[1])*wp.smoothstep(y1, y1-.8, p[1])*wp.smoothstep(c+.45, c+.95, p[2]))
    ph[i, j, k] = tri(g, q)*(1.0-kp)+wp.min(ph[i, j, k], 1.0)*kp
@wp.kernel(module="unique")
def k_at_d(x: V1, a: V1, ax: int, lo: wp.vec3, idx: float, n: wp.vec3, g: F3, w: F3):
    p = wp.tid(); q = gc(x[p], lo, idx, n)-wp.vec3(.5, .5, .5); splat(g, w, q, float(x[p][ax])-float(a[p][ax]), wp.vec3(0.0, 0.0, 0.0))
@wp.kernel(module="unique")
def k_cell(ph: F3, iso: float, j0: int, m: I3):
    """1 = the skin goes through this cell"""
    i, j, k = wp.tid(); J = j+j0; c = 0
    if i >= ph.shape[0]-1 or J >= ph.shape[1]-1 or k >= ph.shape[2]-1: m[i, j, k] = 0; return
    for a in range(2):
        for b in range(2):
            for d in range(2): c += 1 if ph[i+a, J+b, k+d] > iso else 0
    m[i, j, k] = 1 if (c > 0 and c < 8) else 0
@wp.kernel(module="unique")
def k_verts(lst: I1, ph: F3, iso: float, ny: int, nz: int, j0: int, base: int, plo: wp.vec3, h: float, V: V1, N: V1, cell: I1, cid: wp.array(dtype=wp.int64)):
    t = wp.tid(); c = unpack(lst[t], ny, nz); i = c[0]; j = c[1]+j0; k = c[2]; s = wp.vec3(0.0, 0.0, 0.0); q = 0.0
    for ax in range(3):
        for a in range(2):
            for b in range(2):
                o = wp.vec3i(0 if ax == 0 else a, a if ax == 0 else (0 if ax == 1 else b), b if ax < 2 else 0); e = wp.vec3i(1 if ax == 0 else 0, 1 if ax == 1 else 0, 1 if ax == 2 else 0)
                f0 = ph[i+o[0], j+o[1], k+o[2]]-iso; f1 = ph[i+o[0]+e[0], j+o[1]+e[1], k+o[2]+e[2]]-iso
                if (f0 > 0.0) != (f1 > 0.0): u = f0/(f0-f1); s += wp.vec3(float(o[0])+u*float(e[0]), float(o[1])+u*float(e[1]), float(o[2])+u*float(e[2])); q += 1.0
    s = s/wp.max(q, 1.0); V[base+t] = plo+(wp.vec3(float(i), float(j), float(k))+s)*h; cid[base+t] = (wp.int64(i)*wp.int64(ph.shape[1])+wp.int64(j))*wp.int64(ph.shape[2])+wp.int64(k)
    g = wp.vec3(ph[i+1, j, k]-ph[i, j, k]+ph[i+1, j+1, k+1]-ph[i, j+1, k+1], ph[i, j+1, k]-ph[i, j, k]+ph[i+1, j+1, k+1]-ph[i+1, j, k+1], ph[i, j, k+1]-ph[i, j, k]+ph[i+1, j+1, k+1]-ph[i+1, j+1, k]); N[base+t] = -wp.normalize(g)
@wp.kernel(module="unique")
def k_face(cid: wp.array(dtype=wp.int64), ph: F3, iso: float, ax: int, out: wp.array(dtype=wp.vec4i), ok: I1, n: int):
    """the quad round the edge that starts at the lower corner of a cell"""
    t = wp.tid(); c = cid[t]; n1 = wp.int64(ph.shape[1]); n2 = wp.int64(ph.shape[2]); i = int(c//(n1*n2)); j = int((c//n2) % n1); k = int(c % n2); ok[t] = 0
    if i < 1 or j < 1 or k < 1: return
    f0 = ph[i, j, k] > iso; f1 = ph[i+(1 if ax == 0 else 0), j+(1 if ax == 1 else 0), k+(1 if ax == 2 else 0)] > iso
    if f0 == f1: return
    da = wp.int64(1) if ax != 2 else n2; db = n2 if ax == 0 else n1*n2; q = wp.vec4i(t, 0, 0, 0)
    for r in range(3):
        w = c-(da if r == 0 else (da+db if r == 1 else db)); a = int(0); b = int(n-1)
        while a < b:
            m = (a+b)//2
            if cid[m] < w: a = m+1
            else: b = m
        if cid[a] != w: return
        q[r+1] = a
    fl = f0 != (ax == 1); out[t] = q if fl else wp.vec4i(q[0], q[3], q[2], q[1]); ok[t] = 1
@wp.kernel(module="unique")
def k_fcomp(a: wp.array(dtype=wp.vec4i), ok: I1, off: I1, out: wp.array(dtype=wp.vec4i), base: int):
    t = wp.tid()
    if ok[t] == 1: out[base+off[t]] = a[t]
@wp.kernel(module="unique")
def k_at_p(x: V1, a: F1, lo: wp.vec3, idx: float, n: wp.vec3, g: F3, w: F3):
    p = wp.tid(); q = gc(x[p], lo, idx, n)-wp.vec3(.5, .5, .5); splat(g, w, q, a[p], wp.vec3(0.0, 0.0, 0.0))
@wp.kernel(module="unique")
def k_at_h(x: V1, a: V1, ax: int, lo: wp.vec3, idx: float, n: wp.vec3, g: F3, w: F3):
    p = wp.tid(); q = gc(x[p], lo, idx, n)-wp.vec3(.5, .5, .5); splat(g, w, q, float(a[p][ax]), wp.vec3(0.0, 0.0, 0.0))
@wp.kernel(module="unique")
def k_get(V: V1, g: F3, w: F3, lo: wp.vec3, idx: float, n: wp.vec3, out: F1):
    # g holds weight times value (not divided), so both are read and divided here: mean value of the particles round the place
    p = wp.tid(); q = gc(V[p], lo, idx, n)-wp.vec3(.5, .5, .5); t = tri(w, q); out[p] = tri(g, q)/t if t > 1.0e-6 else 0.0
@wp.kernel(module="unique")
def k_getv(V: V1, u: F3, v: F3, w: F3, wu: F3, wv: F3, ww: F3, lo: wp.vec3, idx: float, n: wp.vec3, out: V1): p = wp.tid(); out[p] = vel_at(V[p], u, v, w, wu, wv, ww, lo, idx, n)
@wp.kernel(module="unique")
def k_thick(V: V1, N: V1, ph: F3, plo: wp.vec3, h: float, out: F1, far: float):
    """how much water lies behind the skin (metres, up to far), straight inwards"""
    p = wp.tid(); a = V[p]; d = -N[p]; s = float(0.0); st = h*1.5; t = st
    for q in range(48):
        g = (a+d*t-plo)/h
        if g[0] < 1.0 or g[1] < 1.0 or g[2] < 1.0 or g[0] > float(ph.shape[0]-3) or g[1] > float(ph.shape[1]-3) or g[2] > float(ph.shape[2]-3): break
        if tri(ph, g) > .5: s += st
        t += st; st = st*1.06
        if s > far: break
    out[p] = wp.min(s, far)
@wp.kernel(module="unique")
def k_onskin(fx: V1, ph: F3, plo: wp.vec3, h: float, out: V1, kind: F1):
    """foam that floats close to the skin is laid exactly on it;  kind: field value (0 = air, 1 = deep)"""
    p = wp.tid(); a = fx[p]; g = (a-plo)/h
    if g[0] < 2.0 or g[1] < 2.0 or g[2] < 2.0 or g[0] > float(ph.shape[0]-4) or g[1] > float(ph.shape[1]-4) or g[2] > float(ph.shape[2]-4): out[p] = a; kind[p] = 0.0; return
    d = tri(ph, g); kind[p] = d; b = g
    if d > .03:
        for q in range(4):
            gr = gradf(ph, b); l = wp.length(gr)
            if l < .02: break
            s = wp.clamp((.47-tri(ph, b))/l, -1.2, 1.2); b = b+gr/l*s
        if wp.length(b-g) < 4.5 and wp.abs(tri(ph, b)-.47) < .15: kind[p] = .5; g = b
    out[p] = plo+g*h
@wp.kernel(module="unique")
def k_mist(fx: V1, fl: wp.array(dtype=wp.vec2), a: F3, lo: wp.vec3, idx: float, n: wp.vec3, kind: F1):
    p = wp.tid()
    if fl[p][0] <= 0.0 or kind[p] > .3: return
    g = gc(fx[p], lo, idx, n)-wp.vec3(.5, .5, .5); i = int(wp.floor(g[0])); j = int(wp.floor(g[1])); k = int(wp.floor(g[2])); f0 = g[0]-float(i); f1 = g[1]-float(j); f2 = g[2]-float(k); s = wp.min(1.0, fl[p][0]*2.0)*(.25+fl[p][1])
    for a0 in range(2):
        for b0 in range(2):
            for c0 in range(2): wp.atomic_add(a, i+a0, j+b0, k+c0, s*(f0 if a0 == 1 else 1.0-f0)*(f1 if b0 == 1 else 1.0-f1)*(f2 if c0 == 1 else 1.0-f2))
@wp.kernel(module="unique")
def k_lone(x: V1, v: V1, ph: F3, plo: wp.vec3, h: float, m: I1, ae: F1, lim: float):
    """water particles that no skin covers: they are drawn as drops"""
    p = wp.tid(); g = (x[p]-plo)/h; m[p] = 0
    if g[0] < 1.0 or g[1] < 1.0 or g[2] < 1.0 or g[0] > float(ph.shape[0]-3) or g[1] > float(ph.shape[1]-3) or g[2] > float(ph.shape[2]-3): m[p] = 1; return
    m[p] = 1 if tri(ph, g) < lim and ae[p] < .2 else 0
@wp.kernel(module="unique")
def k_fluff(x: V1, ae: F1, ph: F3, plo: wp.vec3, h: float, m: I1, lim: float):
    """aerated particles outside the skin or just under it: white water"""
    p = wp.tid(); g = (x[p]-plo)/h; m[p] = 0
    if ae[p] < .14 or g[0] < 1.0 or g[1] < 1.0 or g[2] < 1.0 or g[0] > float(ph.shape[0]-3) or g[1] > float(ph.shape[1]-3) or g[2] > float(ph.shape[2]-3): return
    if tri(ph, g) < lim: m[p] = 1

@wp.kernel(module="unique")
def k_sel(fl: wp.array(dtype=wp.vec2), k: float, m: I1):
    p = wp.tid(); u = fl[p][1]; h = u*7919.0+u*u*3571.0; h = h-wp.floor(h); m[p] = 1 if (fl[p][0] > 0.0 and h < k) else 0
@wp.kernel(module="unique")
def g_2(a: wp.array(dtype=wp.vec2), l: I1, b: wp.array(dtype=wp.vec2)): p = wp.tid(); b[p] = a[l[p]]
# ------------------------------------------------------------- quick look without Blender
@wp.kernel(module="unique")
def k_zb(P: V1, cam: wp.mat44, f: float, w: int, h: int, zb: wp.array(dtype=wp.int32, ndim=2), sz: int):
    p = wp.tid(); q = wp.transform_point(cam, P[p]); z = -q[2]
    if z < .15: return
    u = int(float(w)*.5+q[0]/z*f); v = int(float(h)*.5-q[1]/z*f); d = int(z*4096.0)
    for a in range(-sz, sz+1):
        for b in range(-sz, sz+1):
            if u+a >= 0 and v+b >= 0 and u+a < w and v+b < h: wp.atomic_min(zb, v+b, u+a, d)
@wp.kernel(module="unique")
def k_shade(P: V1, N: V1, ae: F1, th: F1, cam: wp.mat44, eye: wp.vec3, f: float, w: int, h: int, zb: wp.array(dtype=wp.int32, ndim=2), im: wp.array(dtype=wp.vec3, ndim=2), sz: int):
    p = wp.tid(); q = wp.transform_point(cam, P[p]); z = -q[2]
    if z < .15: return
    u = int(float(w)*.5+q[0]/z*f); v = int(float(h)*.5-q[1]/z*f); d = int(z*4096.0); n = N[p]; e = wp.normalize(eye-P[p]); c = wp.abs(wp.dot(n, e)); fr = .03+.97*wp.pow(1.0-c, 5.0); r = n*(2.0*wp.dot(n, e))-e; sky = .25+.75*wp.clamp(r[2]*.5+.5, 0.0, 1.0); sp = wp.pow(wp.max(0.0, wp.dot(r, wp.normalize(wp.vec3(.2, .3, .9)))), 60.0)
    t = wp.exp(-th[p]*.9); if_ = 1.0 if wp.dot(n, e) > 0.0 else -1.0; m_ = n*if_; dl = wp.max(0.0, wp.dot(m_, wp.normalize(wp.vec3(.45, -.55, .70)))); dk = wp.max(0.0, wp.dot(m_, wp.normalize(wp.vec3(-.7, -.4, .1))))
    col = (wp.vec3(.02, .13, .17)*(1.0-t)+wp.vec3(.06, .42, .42)*t)*(.25+1.0*dl+.25*dk)+wp.vec3(.40, .50, .55)*(wp.max(0.0, ae[p]-.55)*.8*(.3+dl))+wp.vec3(.45, .55, .65)*(fr*sky*.6)+wp.vec3(1.0, 1.0, 1.0)*(sp*.5)
    for a in range(-sz, sz+1):
        for b in range(-sz, sz+1):
            if u+a >= 0 and v+b >= 0 and u+a < w and v+b < h:
                if d <= zb[v+b, u+a]+160: im[v+b, u+a] = col
@wp.kernel(module="unique")
def k_dots(P: V1, cam: wp.mat44, f: float, w: int, h: int, zb: wp.array(dtype=wp.int32, ndim=2), im: wp.array(dtype=float, ndim=2), r: float):
    p = wp.tid(); q = wp.transform_point(cam, P[p]); z = -q[2]
    if z < .3: return
    u = int(float(w)*.5+q[0]/z*f); v = int(float(h)*.5-q[1]/z*f)
    if u >= 0 and v >= 0 and u < w and v < h:
        if int(z*4096.0) <= zb[v, u]+400: wp.atomic_add(im, v, u, wp.min(1.0, (r*f/z)*(r*f/z)*3.14))

class Liq:
    def __init__(s, lo, hi, dx, cap=9_000_000, fcap=4_000_000, ppc=8, mode=0, A=(0, 0, -9.81), Bp=(0, 0, 0), C=(0, 0, 0)):
        s.dx = dx; s.lo = np.array(lo, float)-2*dx; s.n = np.ceil((np.array(hi, float)-np.array(lo, float))/dx).astype(int)+4; n = s.nn = tuple(int(v) for v in s.n); s.ppc = ppc
        s.vlo = wp.vec3(*[float(v) for v in s.lo]); s.idx = 1/dx; s.vn = wp.vec3(*[float(v) for v in n]); z = lambda: wp.zeros(n, dtype=float)
        s.u, s.v, s.w, s.u0, s.v0, s.w0, s.wu, s.wv, s.ww, s.cnt, s.p, s.rhs, s.diag, s.den, s.tmp = [z() for _ in range(15)]; s.svel = wp.zeros((1, 1, 1), dtype=float)
        s.msk = wp.zeros(n, dtype=wp.int32); s.off = wp.zeros(int(np.prod(n)), dtype=wp.int32)
        s.solid_np = np.zeros(n, np.uint8); q = s.solid_np; q[:2] = q[-2:] = 1; q[:, :2] = q[:, -2:] = 1; q[:, :, :2] = q[:, :, -2:] = 1; s.solid = None
        s.cap = cap; s.N = 0; s.x, s.pv, s.sv3 = [wp.zeros(cap, dtype=wp.vec3) for _ in range(3)]; s.tb, s.ae, s.sf = [wp.zeros(cap, dtype=float) for _ in range(3)]; s.C, s.sm = [wp.zeros(cap, dtype=wp.mat33h) for _ in range(2)]; s.r0, s.r1 = [wp.zeros(cap, dtype=wp.vec3) for _ in range(2)]; s.sd = wp.zeros(cap, dtype=float); s.shr = 0.
        s.key = wp.zeros(2*cap, dtype=wp.int32); s.val = wp.zeros(2*cap, dtype=wp.int32); s.kill_lo = s.lo+2.2*dx; s.kill_hi = s.lo+(s.n-2.2)*dx
        s.fcap = fcap; s.fx = wp.zeros(fcap, dtype=wp.vec3); s.fv = wp.zeros(fcap, dtype=wp.vec3); s.flf = wp.zeros(fcap, dtype=wp.vec2); s.head = wp.zeros(1, dtype=wp.int32); s.F = 0
        s.t = 0.; s.steps = 0; s.mode = mode; s.A, s.B, s.Cc = (wp.vec3(*map(float, q)) for q in (A, Bp, C)); s.iters = 70; s.flip = .92; s.aff = .95; s.vmax = 40.; s.cfl = 2.2; s.kd = .10; s.emit = dict(rate=0., tlo=1.5, thi=7., vlo=2., vhi=9., crest=1., maxper=4); s.drag = .55; s.air = (5., 2.2, .42); s.wind = (0., 0., 0.); s.rng = np.random.default_rng(3); s.last_cells = 0
        print("GRID", n, "%.1f M cells" % (np.prod(n)/1e6), "cap %.1f M" % (cap/1e6), flush=True)
    def cells(s): return [(s.lo[a]+(np.arange(s.nn[a])+.5)*s.dx).reshape([-1 if b == a else 1 for b in range(3)]) for a in range(3)]
    def commit(s): s.solid = wp.array(s.solid_np, dtype=wp.uint8)
    def add(s, pos, vel, turb=0., aer=0.):
        k = min(len(pos), s.cap-s.N)
        if k < len(pos): print("CAP reached", flush=True)
        if k <= 0: return
        P = wp.array(pos[:k].astype(np.float32), dtype=wp.vec3); wp.copy(s.x, P, s.N, 0, k); v = np.broadcast_to(np.asarray(vel, np.float32), (len(pos), 3))[:k]; wp.copy(s.pv, wp.array(np.ascontiguousarray(v), dtype=wp.vec3), s.N, 0, k)
        for a, q in ((s.tb, turb), (s.ae, aer)): wp.copy(a, wp.array(np.full(k, q, np.float32), dtype=float), s.N, 0, k)
        wp.copy(s.C, wp.zeros(k, dtype=wp.mat33h), s.N, 0, k); r = wp.zeros(k, dtype=wp.vec3); wp.launch(k_rest, k, [P, r]); wp.copy(s.r0, r, s.N, 0, k); wp.copy(s.r1, r, s.N, 0, k); wp.copy(s.sd, wp.array(s.rng.random(k).astype(np.float32), dtype=float), s.N, 0, k); s.N += k
    def fill(s, mask, vel=(0, 0, 0)):
        c = np.argwhere(mask & (s.solid_np == 0)); o = np.array([(a, b, d) for a in (.25, .75) for b in (.25, .75) for d in (.25, .75)]); m = 0
        for part in np.array_split(c, max(1, len(c)//400000)): p = (part[:, None]+o[None]).reshape(-1, 3)+s.rng.uniform(-.22, .22, (len(part)*8, 3)); s.add(s.lo+p*s.dx, vel); m += len(p)
        return m
    def _order(s, idx, m):
        for nm, k, b in (("x", g_v, "sv3"), ("pv", g_v, "sv3"), ("tb", g_f, "sf"), ("ae", g_f, "sf"), ("sd", g_f, "sf"), ("C", g_m, "sm"), ("r0", g_v, "sv3"), ("r1", g_v, "sv3")):
            a, q = getattr(s, nm), getattr(s, b); wp.launch(k, m, [a, idx, q]); setattr(s, nm, q); setattr(s, b, a)
    def sort(s):
        if s.N == 0: return
        N = s.N; wp.launch(k_alive, N, [s.x, wp.vec3(*map(float, s.kill_lo)), wp.vec3(*map(float, s.kill_hi)), s.val]); wp.utils.array_scan(s.val[:N], s.key[:N], inclusive=False); m = int(s.val[N-1:N].numpy()[0]+s.key[N-1:N].numpy()[0])
        if m < N: l = wp.zeros(max(1, m), dtype=wp.int32); wp.launch(k_list, N, [s.val, s.key, l]); s._order(l, m); s.N = N = m; del l
        if N == 0: return
        wp.launch(k_key, N, [s.x, s.vlo, s.idx, s.vn, s.key, s.val]); wp.utils.radix_sort_pairs(s.key, s.val, N); s._order(s.val, N)
    def count(s): s.cnt.zero_(); wp.launch(k_cnt, s.N, [s.x, s.cnt, s.vlo, s.idx, s.vn])
    def density(s):
        """smooth filling 0..1 in s.den"""
        wp.launch(k_smooth, s.nn, [s.cnt, s.tmp, 1./s.ppc]); wp.launch(k_smooth, s.nn, [s.tmp, s.den, 1.])
    def step(s, dt, drive=None):
        if s.N == 0: s.t += dt; return
        if s.steps % 4 == 0: s.sort()
        N = s.N; n = s.nn
        for a in (s.u, s.v, s.w, s.wu, s.wv, s.ww, s.cnt): a.zero_()
        wp.launch(k_p2g, N, [s.x, s.pv, s.C, s.u, s.v, s.w, s.wu, s.wv, s.ww, s.cnt, s.vlo, s.idx, s.vn])
        for a, b, c in ((s.u, s.wu, s.u0), (s.v, s.wv, s.v0), (s.w, s.ww, s.w0)): wp.launch(k_norm, n, [a, b, c])
        L = []
        for par in (0, 1):
            wp.launch(k_mark, n, [s.cnt, s.solid, par, s.msk]); f = s.msk.flatten(); wp.utils.array_scan(f, s.off, inclusive=False); c = int(s.off[-1:].numpy()[0]); l = wp.zeros(max(1, c), dtype=wp.int32); wp.launch(k_list, f.shape[0], [f, s.off, l]); L.append((l, c))
        wp.launch(k_force, n, [s.u, s.v, s.w, s.wu, s.wv, s.ww, s.solid, s.svel, s.vlo, s.dx, dt, s.mode, s.t, s.A, s.B, s.Cc])
        if drive: drive(s, dt)
        for l, c in L: wp.launch(k_rhs, c, [l, s.u, s.v, s.w, s.solid, s.cnt, s.rhs, s.diag, s.kd*s.dx/dt, float(s.ppc), 3.0, n[1], n[2]])
        wp.launch(k_clearp, n, [s.p, s.cnt, s.solid]); s.last_cells = L[0][1]+L[1][1]
        for it in range(s.iters):
            om = 1.0 if it < 2 else 1.88
            for l, c in L: wp.launch(k_sor, c, [l, s.p, s.rhs, s.diag, s.solid, om, n[1], n[2]])
        wp.launch(k_grad, n, [s.p, s.cnt, s.solid, s.u, s.v, s.w]); s.density()
        s.spray(dt)
        wp.launch(k_g2p, N, [s.x, s.pv, s.C, s.tb, s.ae, s.u, s.v, s.w, s.u0, s.v0, s.w0, s.wu, s.wv, s.ww, s.cnt, s.solid, s.vlo, s.idx, s.vn, dt, s.flip, s.vmax, wp.vec3(*[float(q)*dt for q in s.A]) if s.mode == 0 else wp.vec3(0., 0., 0.), s.aff, wp.vec3(*map(float, s.air))])
        s.t += dt; s.steps += 1
    def ghost(s, dt):
        """the particles are moved from outside (known paths): only the grid, the air and the spray are worked out"""
        s.sort(); N = s.N
        for a in (s.u, s.v, s.w, s.wu, s.wv, s.ww, s.cnt): a.zero_()
        wp.launch(k_p2g, N, [s.x, s.pv, s.C, s.u, s.v, s.w, s.wu, s.wv, s.ww, s.cnt, s.vlo, s.idx, s.vn])
        for a, b, c in ((s.u, s.wu, s.u0), (s.v, s.wv, s.v0), (s.w, s.ww, s.w0)): wp.launch(k_norm, s.nn, [a, b, c])
        s.density(); s.spray(dt); s.steps += 1
    def spray(s, dt):
        if s.emit["rate"] > 0:
            e = s.emit; wp.launch(k_emit, s.N, [s.x, s.pv, s.tb, s.ae, s.den, s.vlo, s.idx, s.vn, dt, e["rate"], e["tlo"], e["thi"], e["vlo"], e["vhi"], e["crest"], s.steps*7919+13, s.fcap, s.head, s.fx, s.fv, s.flf, e["maxper"], s.t, e.get("wfoam", 1.)])
        s.F = F = min(s.fcap, int(s.head.numpy()[0]))
        if F: wp.launch(k_foam, F, [s.fx, s.fv, s.flf, s.u, s.v, s.w, s.wu, s.wv, s.ww, s.den, s.solid, s.vlo, s.idx, s.vn, dt, s.mode, s.t, s.A, s.B, s.Cc, s.drag, wp.vec3(*map(float, s.wind))])
    def maxv(s):
        if s.N == 0: return 0.
        m = wp.zeros(1, dtype=float); wp.launch(k_maxv, s.N, [s.pv, m]); return float(m.numpy()[0])
    def advance(s, T, hook=None, drive=None):
        left = T
        while left > 1e-7:
            v = max(3., s.maxv()); dt = min(left, s.cfl*s.dx/v, 1/45.)
            if left-dt < .25*dt: dt = left
            if hook: hook(s, dt)
            s.step(dt, drive); left -= dt
    def inflow(s, y0, y1, ypist, fn, k=25.):
        """water comes through an opening: between y0 and y1 it is filled up and driven, behind ypist stands a wall that pushes.  fn(X, Z, t) -> mask 0..1, vx, vy, vz (arrays x by z).  returns hook, drive"""
        X, _, Z = s.cells(); X = X[:, 0, :]; Z = Z[0, 0, :][None]; j0 = int((y0-s.lo[1])/s.dx); j1 = int((y1-s.lo[1])/s.dx); jp = int((ypist-s.lo[1])/s.dx); T = [None]*4; s.svel = wp.zeros(s.nn, dtype=float)
        def hook(q, dt):
            a = fn(X+0*Z, Z+0*X, q.t)
            for i in range(4): T[i] = wp.array(np.ascontiguousarray(a[i]).astype(np.float32)[None], dtype=float)
            wp.launch(k_push, (q.nn[0], q.nn[1]-jp, q.nn[2]), [q.svel, T[0], T[2], jp]); h = wp.array([q.N], dtype=wp.int32); N0 = q.N
            wp.launch(k_inject, (q.nn[0], jp-j0, q.nn[2]), [q.cnt, T[0], T[1], T[2], T[3], j0, q.vlo, q.dx, q.steps*31+7, q.cap, h, q.x, q.pv, q.tb, q.ae, q.C, q.r0, q.r1]); q.N = min(q.cap, int(h.numpy()[0]))
            if q.N > N0: wp.launch(k_rest, q.N-N0, [q.x[N0:q.N], q.r0[N0:q.N]]); wp.launch(k_rest, q.N-N0, [q.x[N0:q.N], q.r1[N0:q.N]])
        def drive(q, dt): wp.launch(k_drive, (q.nn[0], j1-j0, q.nn[2]), [q.u, q.v, q.w, q.wu, q.wv, q.ww, T[0], T[1], T[2], T[3], j0, dt, k])
        return hook, drive
    def guard(s, cam, R, tg=None):
        t = wp.array(np.zeros((s.nn[0], s.nn[1]), np.float32) if tg is None else tg.astype(np.float32), dtype=float, ndim=2); u = 0 if tg is None else 1; bad = wp.vec3(0., 0., -1000.)
        if s.N: wp.launch(k_guard, s.N, [s.x, wp.vec3(*map(float, cam)), R, t, u, s.vlo, s.idx, bad]); s.sort()
        if s.F: wp.launch(k_guardf, s.F, [s.fx, s.flf, wp.vec3(*map(float, cam)), R, t, u, s.vlo, s.idx])
    def top(s):
        a = wp.zeros((s.nn[0], s.nn[1]), dtype=float); wp.launch(k_top, s.nn, [s.cnt, a, float(s.lo[2]), s.dx]); return a.numpy()
    def rest(s, which): wp.launch(k_rest, s.N, [s.x, s.r0 if which == 0 else s.r1])
    # -------- skin
    def skin(s, lo=None, hi=None, rat=2, R=1.9, lam=.85, blur=1, iso=.5, slab=160, calm=0., keep=0., texs=0., pit=0., air=None):
        """-> dict of arrays on the card: V, N, Q (quads), ae, th, vel, r0, r1; the fine field stays in s.ph.  lo, hi: box (metres) outside of which nothing is needed"""
        N = s.N; h = s.dx/rat; s.count(); m_ = (s.cnt.numpy() > 0) if s.nn[0]*s.nn[1]*s.nn[2] < 3e8 else None; b_ = [np.nonzero(m_.any(axis=tuple(q for q in range(3) if q != a)))[0] for a in range(3)]; bl, bh = np.array([q[0] for q in b_])-4, np.array([q[-1] for q in b_])+5; del m_; bl, bh = s.lo+np.maximum(bl, 0)*s.dx, s.lo+np.minimum(bh, s.n)*s.dx; lo = bl if lo is None else np.maximum(bl, lo); hi = bh if hi is None else np.minimum(bh, hi); lo = np.maximum(s.lo, s.lo if lo is None else np.array(lo, float)); hi = np.minimum(s.lo+s.n*s.dx, s.lo+s.n*s.dx if hi is None else np.array(hi, float)); lo = s.lo+np.floor((lo-s.lo)/s.dx)*s.dx; pn = tuple(int(v) for v in np.ceil((hi-lo)/h)); plo = wp.vec3(*[float(v) for v in lo]); s.density()
        g = (s.u0, s.v0, s.w0, s.rhs, s.diag, s.tmp); m0, a1, a2, a3 = [wp.zeros(s.nn, dtype=float) for _ in range(4)]; [q.zero_() for q in g]
        wp.launch(k_mom, N, [s.x, s.vlo, s.idx, s.vn, m0, a1, a2, a3]); wp.launch(k_mom2, N, [s.x, s.vlo, s.idx, s.vn, *g]); s.ph = None; ph = wp.zeros(pn, dtype=float)
        wp.launch(k_surfel, N, [s.x, s.vlo, s.idx, s.vn, m0, a1, a2, a3, *g, s.den, float(s.ppc), ph, plo, float(rat), wp.vec3i(*pn), R, lam, s.ae, s.r0, float(s.shr)]); del m0, a1, a2, a3
        wp.launch(k_inner, pn, [ph, s.den, s.vlo, s.idx, s.vn, plo, h, s.solid])
        if blur:
            b = wp.zeros(pn, dtype=float)
            for _ in range(blur):
                for ax in range(3): wp.launch(k_blur, pn, [ph, b, ax, .5]); ph, b = b, ph
            del b
        s.calm = calm
        if calm > 0:      # rolls and thin folds smaller than this (metres) go: what they were made of is drawn as spray
            ca, cb, cc = s.u0, s.v0, s.w0; of = wp.vec3i(*[int(round((lo[q]-s.lo[q])/s.dx)) for q in range(3)]); wp.launch(k_down, s.nn, [ph, s.solid, rat, of, ca, cb])
            if pit > 0: n2 = tuple(-(-q//4) for q in s.nn[:2]); co = wp.zeros(n2, dtype=float); wp.launch(k_col, s.nn, [ca, s.dx, co]); C_ = co.numpy(); L_ = closing(C_, int(round(pit/(4*s.dx))))-.35-4.*(1-min(1., calm/.2)); print("PITS filled: %.2f m2 deeper than 60 cm" % (float((L_-C_ > .6).sum())*(4*s.dx)**2), flush=True); wp.launch(k_fill, s.nn, [ca, cb, wp.array(L_.astype(np.float32), dtype=float), float(s.lo[2]), s.dx])
            LC_ = wp.zeros((1, 1), dtype=float)
            if air: n2 = tuple(-(-q//4) for q in s.nn[:2]); LC_ = wp.zeros(n2, dtype=float); wp.launch(k_col, s.nn, [ca, s.dx, LC_])
            for A_ in (0, 1):
                q = (ca, cb)[A_]
                for ax in range(3): wp.launch(k_gauss, s.nn, [q, cc, ax, calm/s.dx]); wp.copy(q, cc)
            wp.launch(k_ratio, s.nn, [ca, cb]); wp.launch(k_up, pn, [ca, s.vlo, s.idx, plo, h, ph, float(keep), LC_, 1 if air else 0, *[float(q) for q in (air or (0, 0, 0, 0))]]); b = wp.zeros(pn, dtype=float)
            for _ in range(2):
                for ax in range(3): wp.launch(k_blur, pn, [ph, b, ax, .5]); ph, b = b, ph
            del b
        s.ph, s.plo, s.h, s.pn = ph, plo, h, pn; parts = []
        for j0 in range(0, pn[1], slab):
            ny = min(slab, pn[1]-j0); m = wp.zeros((pn[0], ny, pn[2]), dtype=wp.int32); wp.launch(k_cell, m.shape, [ph, iso, j0, m]); f = m.flatten(); off = wp.zeros(f.shape[0], dtype=wp.int32); wp.utils.array_scan(f, off, inclusive=False); c = int(off[-1:].numpy()[0]+f[-1:].numpy()[0])
            if c: l = wp.zeros(c, dtype=wp.int32); wp.launch(k_list, f.shape[0], [f, off, l]); parts.append((l, c, ny, j0))
            del m, f, off
        n = sum(p[1] for p in parts); V = wp.zeros(max(1, n), dtype=wp.vec3); Nn = wp.zeros(max(1, n), dtype=wp.vec3); cid = wp.zeros(max(1, n), dtype=wp.int64); b = 0
        for l, c, ny, j0 in parts: wp.launch(k_verts, c, [l, ph, iso, ny, pn[2], j0, b, plo, h, V, Nn, l, cid]); b += c
        del parts
        if n == 0: return None
        # order by cell number (binary search for the quads)
        cn = cid.numpy(); o = np.argsort(cn, kind="stable"); oi = wp.array(o.astype(np.int32), dtype=wp.int32); V2 = wp.zeros(n, dtype=wp.vec3); N2 = wp.zeros(n, dtype=wp.vec3); wp.launch(g_v, n, [V, oi, V2]); wp.launch(g_v, n, [Nn, oi, N2]); V, Nn = V2, N2; cid = wp.array(cn[o], dtype=wp.int64)
        Q = []; tq = wp.zeros(n, dtype=wp.vec4i); ok = wp.zeros(n, dtype=wp.int32); of = wp.zeros(n, dtype=wp.int32)
        for ax in range(3):
            wp.launch(k_face, n, [cid, ph, iso, ax, tq, ok, n]); wp.utils.array_scan(ok, of, inclusive=False); c = int(of[-1:].numpy()[0]+ok[-1:].numpy()[0])
            if c: q = wp.zeros(c, dtype=wp.vec4i); wp.launch(k_fcomp, n, [tq, ok, of, q, 0]); Q.append(q.numpy())
        s.V, s.Nn = V, Nn; D = dict(V=V, N=Nn, Q=np.concatenate(Q)); f = lambda: wp.zeros(n, dtype=float); ga, gw = s.u0, s.v0; ga.zero_(); gw.zero_(); wp.launch(k_at_p, N, [s.x, s.ae, s.vlo, s.idx, s.vn, ga, gw]); [(wp.launch(k_gauss, s.nn, [u_, s.w0, a_, texs*.4/s.dx]), wp.copy(u_, s.w0)) for u_ in (ga, gw) for a_ in range(3)] if texs > 0 else None; D["ae"] = f(); wp.launch(k_get, n, [V, ga, gw, s.vlo, s.idx, s.vn, D["ae"]]); D["th"] = f(); wp.launch(k_thick, n, [V, Nn, ph, plo, h, D["th"], 6.]); D["vel"] = wp.zeros(n, dtype=wp.vec3); wp.launch(k_getv, n, [V, s.u, s.v, s.w, s.wu, s.wv, s.ww, s.vlo, s.idx, s.vn, D["vel"]])
        for nm in ("r0", "r1"):
            q = []
            for ax in range(3):
                ga.zero_(); gw.zero_(); wp.launch(k_at_d if texs > 0 else k_at_h, N, [s.x, getattr(s, nm), ax, s.vlo, s.idx, s.vn, ga, gw])
                if texs > 0:
                    for u_ in (ga, gw):
                        for a_ in range(3): wp.launch(k_gauss, s.nn, [u_, s.w0, a_, texs/s.dx]); wp.copy(u_, s.w0)
                e = f(); wp.launch(k_get, n, [V, ga, gw, s.vlo, s.idx, s.vn, e]); q.append(e.numpy())
            D[nm] = np.stack(q, 1) if texs <= 0 else V.numpy()-np.stack(q, 1)
        return D
    def white(s, share=1.):
        """foam laid on the skin: places, field value, life + number, velocity (numpy);  after skin()"""
        F = s.F
        if F == 0: return np.zeros((0, 3), np.float32), np.zeros(0, np.float32), np.zeros((0, 2), np.float32), np.zeros((0, 3), np.float32)
        o = wp.zeros(F, dtype=wp.vec3); s.kind = wp.zeros(F, dtype=float); wp.launch(k_onskin, F, [s.fx, s.ph, s.plo, s.h, o, s.kind])
        if share < 1.:      # only those that can be chosen at all come off the card (out.save takes a particle when its number h < its weight <= share)
            m, f = [wp.zeros(F, dtype=wp.int32) for _ in range(2)]; wp.launch(k_sel, F, [s.flf, float(share), m]); wp.utils.array_scan(m, f, inclusive=False); n = int(f[-1:].numpy()[0]+m[-1:].numpy()[0]); i = wp.zeros(max(1, n), dtype=wp.int32); wp.launch(k_list, F, [m, f, i]); a, d = wp.zeros(n, dtype=wp.vec3), wp.zeros(n, dtype=wp.vec3); b = wp.zeros(n, dtype=float); c = wp.zeros(n, dtype=wp.vec2); wp.launch(g_v, n, [o, i, a]); wp.launch(g_v, n, [s.fv, i, d]); wp.launch(g_f, n, [s.kind, i, b]); wp.launch(g_2, n, [s.flf, i, c]); return a.numpy(), b.numpy(), c.numpy(), d.numpy()
        l = s.flf[:F].numpy(); k = l[:, 0] > 0; return o.numpy()[k], s.kind.numpy()[k], l[k], s.fv[:F].numpy()[k]
    def lone(s):
        N = s.N; m = wp.zeros(N, dtype=wp.int32); wp.launch(k_lone, N, [s.x, s.pv, s.ph, s.plo, s.h, m, s.ae, .10+.30*min(1., getattr(s, 'calm', 0.)/.2)]); k = np.nonzero(m.numpy())[0]; return s.x[:N].numpy()[k], s.pv[:N].numpy()[k], s.sd[:N].numpy()[k]
    def fluff(s):
        """white water as points: places, number for life, air, velocity;  after skin()"""
        N = s.N; m = wp.zeros(N, dtype=wp.int32); wp.launch(k_fluff, N, [s.x, s.ae, s.ph, s.plo, s.h, m, .80-.20*min(1., getattr(s, 'calm', 0.)/.2)]); k = np.nonzero(m.numpy())[0]; return s.x[:N].numpy()[k], s.sd[:N].numpy()[k], s.ae[:N].numpy()[k], s.pv[:N].numpy()[k], s.r0[:N].numpy()[k], s.r1[:N].numpy()[k]
    def mist(s, h=.16):
        """density of drops in the air, drops per litre-ish, coarse grid"""
        n = tuple(int(v) for v in np.ceil(s.n*s.dx/h)); a = wp.zeros(n, dtype=float)
        if s.F: wp.launch(k_mist, s.F, [s.fx, s.flf, a, s.vlo, 1/h, wp.vec3(*[float(v) for v in n]), s.kind])
        return a.numpy(), s.lo, h
    def look(s, D, cam, w=540, h=675, path=None, white=None, extra=None):
        """quick picture. cam = (matrix_world 4x4, lens)"""
        M = np.array(cam[0]); Mi = np.linalg.inv(M); mat = wp.mat44(*[float(v) for v in Mi.ravel()]); f = cam[1]/36.*h; eye = wp.vec3(*[float(v) for v in M[:3, 3]]); zb = wp.array(np.full((h, w), 2**30, np.int32), dtype=wp.int32); im = wp.array(np.full((h, w, 3), .09, np.float32), dtype=wp.vec3); n = len(D["V"]); wp.launch(k_zb, n, [D["V"], mat, f, w, h, zb, 1]); wp.launch(k_shade, n, [D["V"], D["N"], D["ae"], D["th"], mat, eye, f, w, h, zb, im, 1]); a = wp.zeros((h, w), dtype=float)
        for P, r in ((white, .010), (extra, .02)):
            if P is not None and len(P): wp.launch(k_dots, len(P), [wp.array(P.astype(np.float32), dtype=wp.vec3), mat, f, w, h, zb, a, r])
        k = 1-np.exp(-a.numpy()*.7); I = im.numpy()*(1-k[..., None])+np.array([.88, .92, .95])*k[..., None]
        if path: png(path, (np.clip(I, 0, 1)**(1/1.6)*255).astype(np.uint8))
        return I
    # -------- save and go on
    def save(s, path, f):
        F = s.F; l = s.flf[:F].numpy(); k = l[:, 0] > 0; N = s.N; np.savez(path+".tmp.npz", x=s.x[:N].numpy(), v=s.pv[:N].numpy(), tb=s.tb[:N].numpy().astype(np.float16), ae=s.ae[:N].numpy().astype(np.float16), r0=s.r0[:N].numpy(), r1=s.r1[:N].numpy(), sd=s.sd[:N].numpy(), C=s.C[:N].numpy(), fx=s.fx[:F].numpy()[k], fl=l[k], fv=s.fv[:F].numpy()[k], t=s.t, steps=s.steps, f=f); os.replace(path+".tmp.npz", path); print("STATE saved at", f, "%.0f MB" % (os.path.getsize(path)/2**20), flush=True)
    def load(s, path):
        z = np.load(path); N = s.N = len(z["x"]); c = lambda a, b, t: wp.copy(a, wp.array(b, dtype=t), 0, 0, len(b)); c(s.x, z["x"], wp.vec3); c(s.pv, z["v"], wp.vec3); c(s.tb, z["tb"].astype(np.float32), float); c(s.ae, z["ae"].astype(np.float32), float); c(s.r0, z["r0"], wp.vec3); c(s.r1, z["r1"], wp.vec3); c(s.sd, z["sd"], float); c(s.C, z["C"], wp.mat33h)
        F = len(z["fx"]);
        if F: c(s.fx, z["fx"], wp.vec3); c(s.fv, z["fv"], wp.vec3); c(s.flf, z["fl"], wp.vec2)
        s.head.fill_(F); s.F = F; s.t = float(z["t"]); s.steps = int(z["steps"]); f = int(z["f"]); z.close(); print("RESUME after", f, "%.1f M" % (N/1e6), flush=True); return f
    def compact(s):
        """dead spray out of the list"""
        F = s.F
        if F < .6*s.fcap: return
        l = s.flf[:F].numpy(); k = np.nonzero(l[:, 0] > 0)[0]
        if len(k) > .97*s.fcap: k = np.sort(np.random.default_rng(s.steps).choice(k, int(.9*s.fcap), replace=False))
        for a, t in ((s.fx, wp.vec3), (s.fv, wp.vec3)): b = a[:F].numpy()[k]; wp.copy(a, wp.array(b, dtype=t), 0, 0, len(k))
        s.flf.zero_(); wp.copy(s.flf, wp.array(l[k], dtype=wp.vec2), 0, 0, len(k)); s.head.fill_(len(k)); s.F = len(k)
def png(path, a):
    a = np.ascontiguousarray(a); h, w = a.shape[:2]; raw = np.concatenate([np.zeros((h, 1), np.uint8), a.reshape(h, -1)], 1).tobytes(); c = lambda t, d: struct.pack(">I", len(d))+t+d+struct.pack(">I", zlib.crc32(t+d))
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n"+c(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))+c(b"IDAT", zlib.compress(raw, 3))+c(b"IEND", b""))
