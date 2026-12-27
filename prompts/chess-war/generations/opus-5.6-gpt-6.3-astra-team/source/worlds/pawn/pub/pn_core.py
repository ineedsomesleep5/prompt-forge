"""world PAWN: units, clock and choreography. 1 unit = 1 m. A chess square = 10 m, a pawn = 9.8 m. White stands at -y, black at +y, files run along x (a-side = -x).
Square (i, j) covers x 10i..10i+10, y 10j..10j+10; dark when (i+j) is even. The hero victim stands on (0, 0) (dark, as e5), the taker comes from (-1, -1) (as d4)."""
import numpy as np, math
S = 10.; K = S/.56; PH = .55*K; PR = .16*K                      # square, piece scale, pawn height, pawn base radius
F0, F1, X_IN, X_OUT = 121, 421, 151, 421
FILES = range(-84, 66); RANKS = 72                              # 150 x 72 per side = 10800
FR = np.arange(F0-2, F1+4)
# ---- film clock -> world clock (tau, in frames). Real time until the contact, then a crawl, then back.
T0 = 279.                                                        # contact of the hero capture
SPEED = [(271, 1.), (277.5, .85), (281, .42), (288, .13), (297, .055), (330, .045), (342, .075), (349, .35), (355, 1.0)]
def _smooth(keys, f):
    f = np.asarray(f, float); x = [k[0] for k in keys]; y = [k[1] for k in keys]; i = np.clip(np.searchsorted(x, f)-1, 0, len(x)-2); x, y = np.array(x, float), np.array(y, float)
    t = np.clip((f-x[i])/(x[i+1]-x[i]), 0, 1); t = t*t*(3-2*t); return y[i]+(y[i+1]-y[i])*t
_g = np.arange(100., 440., .05); _tau = np.concatenate([[0], np.cumsum(_smooth(SPEED, _g[:-1]+.025)*.05)])
_tau += T0-np.interp(T0, _g, _tau)
def tau(f): return np.interp(f, _g, _tau)
def film(t): return np.interp(t, _tau, _g)
SNAP = float(tau(352.))                                          # world time when the clock is back
# ---- the ranks: four hops, then the front rank leaps
LAND = [200., 217., 233., 250.]; AIR = [14., 12.5, 11., 10.]; HOPZ = [5.2, 5.0, 4.2, 3.6]; GAP0 = 40.          # half gap at the start
def ss(a, b, x): t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return t*t*(3-2*t)
def hop(t):
    """-> forward metres, height, tilt (deg, + = towards the enemy), wobble (deg)"""
    t = np.asarray(t, float); y = np.zeros_like(t); z = np.zeros_like(t); a = np.zeros_like(t); w = np.zeros_like(t)
    for L, d, h in zip(LAND, AIR, HOPZ):
        s = L-d; u = (t-s)/d; y += S*ss(.06, .90, u); up = ss(0, .60, u); dn = np.clip((u-.62)/.38, 0, 1)**2.1; z += np.where((u > 0) & (u < 1), h*up*(1-dn), 0)
        pre = 7. if L == LAND[0] else 3.5; a += -3.2*ss(s-pre, s-1, t)*(1-ss(s-1, s+d*.35, t)); a += 7.5*ss(s, s+d*.4, t)*(1-ss(L-d*.42, L, t))
        q = t-L; z += np.where((q > 0) & (q < 4.4), h*.075*np.sin(np.pi*np.clip(q/4.4, 0, 1)), 0); w += np.where(q > 0, 1.7*np.exp(-np.clip(q, 0, 60)/4.2)*np.sin(q*1.45), 0)
    return y, z, a, w
def edge(t):
    """half width of the standing wheat, time since the last slam, its strength"""
    t = np.asarray(t, float); n = sum((t >= L-.2).astype(float) for L in LAND); last = np.full_like(t, -1e3)
    for L in LAND: last = np.where(t >= L-.2, L, last)
    return GAP0-S*n, t-last
# ---- the front rank: taker n jumps from file n-1 to file n (victim n)
LEAP = 13.
def strike(n):
    """world time at which victim n is hit. 0 = hero"""
    late = np.where(np.asarray(n, float) <= -2, 4.1, 0.); n = np.abs(np.asarray(n, float)); g = np.where(n <= 6, 1.55*n, 9.3+.72*(n-6)); g = np.where(n > 26, 23.7+.50*(n-26), g); return np.where(n == 0, T0, SNAP+.8+g+late)      # one, a breath, then the rattle: the row on our side leaves the ground when the clock is back
def leap(t, n):
    """white taker n at world time t -> x, y, z of its foot centre, tilt in degrees towards (+1, +1)/sqrt2"""
    t, n = np.broadcast_arrays(np.asarray(t, float), np.asarray(n, float)); T = strike(n); r1, r2 = (np.modf(np.abs(np.sin(n*12.9898+s_)*43758.5453))[0] for s_ in (1.7, 5.3)); d = np.where(n == 0, 12., LEAP*np.where(np.abs(n) > 2, .72+.62*r1, 1.)); d = np.where(n <= -2, np.minimum(d, T-(T0+8.6)), d); u = (t-(T-d))/d
    D = 14.142; stop = 3.7; k = ss(.0, 1.18, u)/ss(0, 1.18, 1.); s = (D-stop)*np.where(u < 1, k, 1.)                         # along the diagonal, until the edge of the foot touches the shoulder
    # neighbours 1 and 2 fly higher, out of the picture of the orbit
    ap = np.where(n == 1, 19., np.where(n == 2, 13.5, np.where(n == 0, 9.6, 8.+6.5*r2))); zc = 6.2; z = np.where(u < .60, ap*np.sin(np.clip(u, 0, .6)/.6*np.pi/2)**.9, ap-(ap-zc)*(np.clip(u-.6, 0, .4)/.4)**1.8); z = np.where(u <= 0, 0, z)
    q = np.maximum(t-T, 0.); fall = np.where(n == 0, 13., 9.); p = np.clip(q/fall, 0, 1); s = np.where(u >= 1, (D-stop)+stop*(1-(1-p)**1.7), s); z = np.where(u >= 1, np.maximum(zc*(1-p**1.45), 0), z)
    q2 = q-fall; z = z+np.where((q2 > 0) & (q2 < 5), .45*np.sin(np.pi*np.clip(q2/5, 0, 1)), 0)
    a = -4*ss(-.25, -.02, u)*(1-ss(-.02, .2, u))+10*ss(0, .35, u)*(1-ss(.3, .8, u))+17*ss(.45, 1., u)*(1-p**1.3)
    c = 2**-.5; return n*S-S/2+s*c, -S/2+s*c, z, a

def glow(t):
    """0..1: the inlays of every pawn flare up while it is in the air and at every slam"""
    t = np.asarray(t, float); g = np.zeros_like(t)
    for L, d in zip(LAND, AIR): g = np.maximum(g, ss(L-d-1, L-d*.55, t)*np.exp(-np.clip(t-L, 0, 99)/7.))
    return g

if __name__ == "__main__":
    print("SNAP", SNAP, "slow part", SNAP-T0); print([(f, round(float(tau(f)), 2)) for f in range(265, 425, 6)]); print("strike", [(n, round(float(film(strike(n))), 1)) for n in (0, 1, 2, 3, 5, 8, 12, 20, 40, 70, 99)])
    for f in (262, 270, 275, 279, 290, 320, 350, 356, 362): print(f, [tuple(round(float(v), 1) for v in leap(tau(f), n)) for n in (0, 1, 4, 9)])
