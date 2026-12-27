import numpy as np
_g = np.random.default_rng(7); _P = _g.permutation(256); _P = np.concatenate([_P]*3); _G = _g.normal(size=(256, 3)); _G /= np.linalg.norm(_G, axis=1)[:, None]; _G = _G.astype(np.float32)
def noise(p, seed=0):
    """gradient noise, about -1..1, p (...,3)"""
    p = np.asarray(p, np.float32)+np.float32(seed*13.7); i = np.floor(p).astype(np.int32); f = p-i; u = f*f*f*(f*(f*6-15)+10); i &= 255; r = 0.
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                g = _G[_P[_P[_P[(i[..., 0]+dx)]+i[..., 1]+dy]+i[..., 2]+dz] & 255]; d = f-np.array([dx, dy, dz], np.float32)
                w = (u[..., 0] if dx else 1-u[..., 0])*(u[..., 1] if dy else 1-u[..., 1])*(u[..., 2] if dz else 1-u[..., 2]); r = r+w*(g*d).sum(-1)
    return r*1.6
def fbm(p, o=5, gain=.5, lac=2.03, seed=0):
    r = 0.; a = 1.; p = np.asarray(p, np.float32)
    for k in range(o): r = r+a*noise(p, seed+k); a *= gain; p = p*lac
    return r
def ridged(p, o=6, gain=.52, lac=2.07, seed=0, sharp=2.):
    r = 0.; a = 1.; w = 1.; p = np.asarray(p, np.float32); t = 0.
    for k in range(o): n = (1-np.abs(noise(p, seed+k)))**sharp; r = r+a*n*w; t += a; w = np.clip(n*1.6, 0, 1); a *= gain; p = p*lac
    return r/t
def billow(p, o=5, gain=.5, lac=2.1, seed=0):
    r = 0.; a = 1.; t = 0.; p = np.asarray(p, np.float32)
    for k in range(o): r = r+a*np.abs(noise(p, seed+k)); t += a; a *= gain; p = p*lac
    return r/t
def worley(p, seed=0):
    """distance to the nearest point, about 0..1"""
    p = np.asarray(p, np.float32); i = np.floor(p).astype(np.int32); f = p-i; best = np.full(p.shape[:-1], 9., np.float32)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                h = _P[_P[_P[(i[..., 0]+dx+seed) & 255]+((i[..., 1]+dy) & 255)]+((i[..., 2]+dz) & 255)]; o = (_G[h & 255]*.5+.5)*.9+.05; d = o+np.array([dx, dy, dz], np.float32)-f; best = np.minimum(best, (d*d).sum(-1))
    return np.sqrt(best)
def grid_faces(n, m, wrap=False):
    """n rows, m columns -> quads"""
    i, j = np.meshgrid(np.arange(n-1), np.arange(m if wrap else m-1), indexing="ij"); j2 = (j+1) % m; return np.stack([i*m+j, i*m+j2, (i+1)*m+j2, (i+1)*m+j], -1).reshape(-1, 4)
