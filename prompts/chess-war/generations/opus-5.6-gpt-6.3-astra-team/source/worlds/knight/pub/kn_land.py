"""the land as numpy meshes: every function returns (V, F quads, dict of point attributes)"""
import numpy as np
from kn_const import *
from kn_noise import *
def st(*a): return np.stack(np.broadcast_arrays(*a), -1)
def summit(seed, kind, N=176, M=110, depth=26.):
    """a mountain top cut into one chess square. kind 0 = snow (light), 1 = black rock (dark)"""
    a = (np.arange(N)+.5)/N*2*np.pi; c, s = np.cos(a), np.sin(a); sq = 1/np.maximum(np.abs(c), np.abs(s)); h = TOP/2
    rows = []; tag = []
    for t in np.linspace(0, 1, 16)[1:]: rows.append(st(c*sq*h*t*.975, s*sq*h*t*.975, 0*a)); tag.append(0.)              # top face
    for dx, dz, g in ((.99, -.035, .1), (1., -.09, .2), (1.002, -.30, .3), (1.0, -.46, .4), (.985, -.52, .5)): rows.append(st(c*sq*h*dx, s*sq*h*dx, 0*a+dz)); tag.append(g)
    d = np.linspace(0, 1, M)**1.35*depth
    for k, z in enumerate(d):
        u = z/depth; r = sq*(1-min(1, z/9)*.75)+1.06*min(1, z/9)*.75; w = h*(.95+.055*z+.0035*z*z); rows.append(st(c*r*w, s*r*w, 0*a-.56-z)); tag.append(1.)
    V = np.array(rows); T = np.repeat(np.array(tag)[:, None], N, 1); wall = T >= 1; z = V[..., 2]; dn = st(c, s, 0*a); dn = np.broadcast_to(dn, V.shape); k = np.clip((-z-.56)/2.2, 0, 1)
    p = V*np.array([1, 1, .42])+seed*31.7; fl = ridged(p*.42, 6, seed=seed)-.45; big = noise(V*.13+seed*9.1, 3); fine = fbm(V*1.7+seed, 4)
    disp = k*(fl*2.4*(.35+.65*np.clip(-z/8, 0, 1))+big*1.6*np.clip(-z/10, 0, 1))+.10*fine*np.clip(k*3, 0, 1)
    led = np.sin((z+.5*noise(V*.5+seed, 5))*3.1); disp = disp+k*.16*np.sign(led)*np.abs(led)**.35
    V = V+dn*(disp*wall)[..., None]; V[..., 2] += (wall*k*.35*noise(V*.9, 8))
    top = T < .05; V[..., 2] += top*(.012*fbm(V*1.3+seed, 4) if kind else .035*fbm(V*.55+seed, 4))
    V = V.reshape(-1, 3); ctr = len(V); V = np.concatenate([V, [[0, 0, 0]]]); F = grid_faces(len(rows), N, True)[:, ::-1]; j = np.arange(N); fan = np.stack([np.full(N, ctr), j, (j+1) % N], 1)
    return V, F, fan, dict(tag=np.concatenate([T.ravel(), [0.]]).astype(np.float32))
def vz(X, Y):
    """height of the valley: slope, rims, far wall, lake bed"""
    W = np.abs(Y-14-3*np.sin(X*.05)); P = st(X, Y, 0*X); base = np.where(X > EDGE, slope(X), LAKE-1.2); rim = ss(20, 60, W)*ss(-10, -30, X); r = ridged(P*.035, 8, seed=3); r2 = ridged(P*.11, 6, seed=9)
    side = rim*(26*r+10+7*r2)+ss(13, 30, W)*3.0
    z = base+side*np.where(X > EDGE, 1., 1.25); far = ss(-108+DX, -142+DX, X); z = z+far*(34*ridged(P*.03+5, 8, seed=5)+6*r2+4)
    shore = (X < EDGE)*np.clip(1-ss(22, 30, W)-far, 0, 1); z = np.where(shore > .999, LAKE-1.2, z)
    drift = .30*fbm(P*st(.10, .34, 1.), 4, seed=2)+.05*fbm(P*st(.5, 1.6, 1.), 3, seed=4); z = z+drift*(X > EDGE)*(1-rim*.5)
    return z-16*ss(-10.5, -4.5, X)-6*ss(-30, -8, X)*ss(9, 24, W), rim
def valley(nx=1080, ny=760):
    x = np.linspace(-150+DX, 2, nx); y = np.linspace(-66, 94, ny); X, Y = np.meshgrid(x, y, indexing="ij"); z, rim = vz(X, Y)
    return st(X, Y, z).reshape(-1, 3), grid_faces(nx, ny), dict(rim=rim.ravel().astype(np.float32))
def cliff(ny=900, nz=170):
    y = np.linspace(-66, 94, ny); t = np.linspace(0, 1, nz); T, Y = np.meshgrid(t, y, indexing="ij"); top = float(slope(EDGE)); zt = top+.1; W = np.abs(Y-14-3*np.sin(EDGE*.05)); up = ss(20, 60, W)*18
    Z = LAKE-1.5+(zt+up-LAKE+1.5)*(1-T); P = st(0*Y, Y, Z); X = EDGE+.3-1.0*np.sin(T*np.pi)**.6*0-T**2.2*5.
    fl = ridged(P*np.array([1, .22, .06]), 6, seed=11)-.4; big = noise(P*np.array([1, .06, .05]), 12); led = ridged(P*np.array([1, .10, .30]), 5, seed=14)-.4; k = np.clip(T*9, 0, 1)
    X = X-k*(fl*3.2+big*3.+led*1.5)+k*1.2; X = np.where(T < .02, EDGE+1.2, X)
    return st(X, Y, Z).reshape(-1, 3), grid_faces(nz, ny), dict(t=T.ravel().astype(np.float32))
def clouds(n=760, half=330., z=-9.):
    u = np.linspace(-1, 1, n); g = np.sign(u)*(np.abs(u)*.22+np.abs(u)**3*.78)*half; X, Y = np.meshgrid(g+6, g+4, indexing="ij"); P = st(X, Y, 0*X); w = P+3.5*st(noise(P*.05, 1), noise(P*.05, 2), 0*X)
    r = np.hypot(X, Y); b = 1-billow(w*.045, 5, .55, seed=3); b2 = 1-worley(w*.16, 4); b3 = 1-worley(w*.42, 9)
    Z = z+(b-.55)*7.5+b2*2.6+b3*.8+.25*fbm(w*1.1, 3)+4.0*noise(P*.012, 6)*ss(30, 120, r)
    return st(X, Y, Z).reshape(-1, 3), grid_faces(n, n), {}
def massif(seed, n=420, R=46., H=52.):
    u = np.linspace(-1, 1, n); X, Y = np.meshgrid(u, u, indexing="ij"); P = st(X, Y, 0*X)+seed*7.3; w = P+.16*st(noise(P*1.7, 1), noise(P*1.7, 2), 0*X); r = np.hypot(X, Y)
    e = np.clip(1-r, 0, 1); m = ridged(w*1.35, 9, .53, seed=seed); z = H*(e**.85*(.25+1.0*m)+.02*fbm(P*18, 3)*e**.5)-10*(1-ss(0, .12, e))-8
    return st(X*R, Y*R, z).reshape(-1, 3), grid_faces(n, n), {}
