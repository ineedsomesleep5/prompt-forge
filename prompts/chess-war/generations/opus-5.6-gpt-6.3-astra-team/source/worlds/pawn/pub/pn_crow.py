"""crows with real wings: arm with scalloped secondaries, seven finger feathers, fanned tail; eight phases of one wing beat (x = forward, y = side, z = up, half span .60 m)"""
import math, numpy as np
from pn_wheat import Soup
SM = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x, float)-a)/(b-a), 0, 1))
def quads(n, m): return np.array([(i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j) for i in range(n-1) for j in range(m-1)])
def put(S, V, f): V = np.asarray(V, float).reshape(1, -1, 3); S.add(V, f, V*0)
def body(S):
    X = np.array([.345, .325, .295, .262, .240, .205, .165, .120, .060, -.010, -.080, -.150, -.215, -.265, -.31]); R = np.array([.001, .008, .014, .021, .038, .047, .045, .049, .060, .066, .062, .050, .034, .020, .004]); Z = .016*SM(.05, .22, X)-.012*SM(.25, .345, X); k = 13; a = np.arange(k)/(k-1)*2*math.pi
    put(S, np.stack([np.repeat(X, k), np.outer(R, np.cos(a)).ravel(), (np.outer(R*np.where(X > .25, 1.15, .95), np.sin(a))+Z[:, None]).ravel()], -1), quads(len(X), k))
def tail(S, spread):
    n, m = 31, 5; t = np.linspace(-1, 1, n); r = np.linspace(0, 1, m); L = .235-.035*t*t-.016*np.abs(np.sin(t*2.5*math.pi+math.pi/2)); A = t*spread; put(S, np.stack([-.20-np.outer(r, L*np.cos(A)).T.ravel(), (np.outer(L*np.sin(A), r)+np.outer(t*.022, 1-r)).ravel(), np.outer(.012*(1-t*t), np.sin(r*math.pi*.6)).ravel()+.004], -1), quads(n, m))
def wing(S, side, up, up2, fold):
    s = np.linspace(0, .70, 141); an = up+(up2-up)*SM(.12, .30, s); y = np.r_[0, np.cumsum(np.cos(an[1:]))*s[1]]; z = np.r_[0, np.cumsum(np.sin(an[1:]))*s[1]]
    def at(q, x, h): return np.stack([x, side*(.030+np.interp(q, s, y)-h*np.sin(np.interp(q, s, an))), .022+np.interp(q, s, z)+h*np.cos(np.interp(q, s, an))], -1)
    n, m = 49, 8; u = np.linspace(0, 1, n); q = u*.40; c = np.linspace(0, 1, m); lead = .085+.055*np.sin(np.clip(u/.62, 0, 1)*math.pi/2)-.115*SM(.62, 1.05, u)-fold*.05*u; ch = (.205-.030*u)*(1-.62*SM(.74, 1., u))*(1-.055*np.abs(np.sin(u*7.5*math.pi)))
    x = lead[:, None]-ch[:, None]*c[None]; h = .020*np.sin(np.minimum(c*1.25, 1)*math.pi)[None]*(1-.6*u[:, None])-.010*c[None]; put(S, at(np.repeat(q, m), x.ravel(), h.ravel()), quads(n, m))
    for j in range(8):                                             # the fingers of the hand: the first points outwards, the last one backwards
        w = j/7.; q0 = .385-.115*w; x0 = .055-fold*.05-.075*w; a = math.radians(4+74*w**1.05)+fold*.45; L = .285-.095*w-.05*max(0, .16-w)*6; r = np.linspace(0, 1, 9); wd = .021*np.sin(np.clip(.22+r*.86, 0, 1)*math.pi)**.55*(1-.25*r); wd[-1] = .002
        qs = q0+L*r*np.cos(a+.16*r); xs = x0-L*r*np.sin(a+.16*r); V = np.stack([at(qs+k*wd*np.sin(a), xs+k*wd*np.cos(a), .012*(1-r)+.055*r*r*(1-w*.7)+(0 if k else .004)-.0025*j) for k in (-1, 0, 1)], 1); put(S, V, quads(9, 3))
def meshes(mat):
    out = []
    for i in range(8):
        a = i/8*2*math.pi; S = Soup(); body(S); tail(S, .42+.10*math.sin(a)); up = math.radians(40*math.sin(a)+9); up2 = up+math.radians(30*math.sin(a-1.1))
        for side in (-1, 1): wing(S, side, up, up2, max(0., math.cos(a)))
        out.append(S.mesh("PN_crow_%d" % i, mat))
    return out
