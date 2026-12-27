"""a sculpted eye in the coordinates of the Poly Haven head (x, f forward, z). parts: 0 stone, 1 inlay ring, 2 pupil"""
import numpy as np
def fit(V, F):
    """sphere through the original eyeball, right and left. V = (x, f, z)"""
    r = {}
    for sd in (1, -1):
        q = V[(np.hypot(V[:, 1]-.1357, V[:, 2]-.344) < .0056) & (V[:, 0]*sd > .02)]; A = np.c_[2*q, np.ones(len(q))]; s = np.linalg.lstsq(A, (q*q).sum(1), rcond=None)[0]; c = s[:3]; r[sd] = (c, float(np.sqrt(s[3]+c@c)), q.mean(0))
    return r
def eye(sd, c, R, look=(.90, .36, -.02), n=40, m=64):
    a = np.array(look, float); a[0] *= sd; a /= np.linalg.norm(a); u = np.cross([0, 0, 1.], a); u /= np.linalg.norm(u); w = np.cross(a, u); th = np.concatenate([[0], np.linspace(.10, .30, 5), np.linspace(.32, .56, 8), np.linspace(.585, 2.0, 24)]); V = []; tag = []
    ph = np.arange(m)/m*2*np.pi
    for t in th:
        rr = R*(1+.030*np.exp(-(t/.55)**2)-.07*(t < .29)*(1-(t/.30)**2) - .018*(.30 <= t < .575)); el = 1.0
        sq = 1/np.maximum(1e-6, np.sqrt((np.cos(ph)*(.80 if t < .31 else 1))**2+(np.sin(ph))**2)) if t < .31 else 1.
        V.append(c+rr*(np.cos(t)*a[None]+np.sin(t)*(np.cos(ph)[:, None]*u*1.0+np.sin(ph)[:, None]*w))); tag.append(2 if t < .29 else 1 if t < .575 else 0)
    V = np.array(V); k = len(th); V = V.reshape(-1, 3); i, j = np.meshgrid(np.arange(k-1), np.arange(m), indexing="ij"); F = np.stack([i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j], -1).reshape(-1, 4); mt = np.repeat(np.array(tag)[1:], m)
    if sd < 0: F = F[:, ::-1]
    P, G, M = [V], [F], [mt]; n0 = len(V)
    # lids: thick folds that lie on the ball. upper heavy, lower thin
    for lo, hi, tilt, rad, lift in ((-.12, np.pi+.12, .50, .30, 1.10), (np.pi+.10, 2*np.pi-.10, -.62, .17, 1.03)):
        s = np.linspace(lo, hi, 40); rows = []
        for q, x in enumerate(s):
            e = np.sin((x-lo)/(hi-lo)*np.pi)**.6; v = np.sin(x)*(tilt if tilt > 0 else -tilt)*R*1.05; hx = np.cos(x)*R*1.12; dz = np.sqrt(max(1e-9, (R*lift)**2-min(hx*hx+v*v, (R*lift*.97)**2))); p = c+u*hx+w*v+a*dz*.98
            rows.append((p, rad*R*(.35+.65*e)))
        P_ = np.array([r[0] for r in rows]); T = np.gradient(P_, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; O = P_-c; O -= (O*T).sum(1)[:, None]*T; O /= np.linalg.norm(O, axis=1)[:, None]; B = np.cross(T, O); mm = 16; aa = np.arange(mm)/mm*2*np.pi
        L = (P_[:, None]+np.array([r[1] for r in rows])[:, None, None]*(np.cos(aa)[None, :, None]*O[:, None]*.75+np.sin(aa)[None, :, None]*B[:, None]*1.15)); i, j = np.meshgrid(np.arange(len(s)-1), np.arange(mm), indexing="ij"); G_ = np.stack([i*mm+j, i*mm+(j+1) % mm, (i+1)*mm+(j+1) % mm, (i+1)*mm+j], -1).reshape(-1, 4)
        if sd > 0: G_ = G_[:, ::-1]
        P.append(L.reshape(-1, 3)); G.append(G_+n0); M.append(np.zeros(len(G_), int)); n0 += len(P[-1])
    return np.concatenate(P), np.concatenate(G), np.concatenate(M)
