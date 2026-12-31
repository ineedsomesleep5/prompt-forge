"""O3: the steel cable in numpy. wires(frame) gives every vertex for any (fractional) film frame, chandelier frame coordinates.
Six strands of 1 + 9 wires round a core. Strand 0 broke long ago; 1 and 2 part at frame 63, 3 at 74, 4 at 85, the last one (5) thins and snaps at 97."""
import math, sys, os
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "common"))
import freefall_common as fc

TAU = 2 * math.pi
Z0, ZT = 4.780, 5.200                    # finely modelled part; plain rope above it, up to the dome
RS, RC, LAY = .0042, .0079, .150         # strand radius, how far strands sit from the middle, one full turn
RW, RO, WLAY = .00070, .00355, -.060      # wire radius, wires round the strand's middle, their turn (other way: ordinary lay)
NW, SIDES = 16, 5
EV = [-1e9, float(fc.phys(63)), float(fc.phys(63.6)), float(fc.phys(74)), float(fc.phys(85)), 0.0]        # physical seconds
ZB = [4.836, 4.848, 4.841, 4.846, 4.838, 4.843]                                                         # where each strand breaks
_r = np.random.default_rng(97)
JAG = _r.normal(0, .0024, (6, NW)); JAG[5] = np.linspace(-.006, .006, NW)[_r.permutation(NW)]
SPL = _r.uniform(.3, 1.5, (6, 2, NW)); SPA = _r.normal(0, .35, (6, 2, NW)); FRQ = _r.uniform(.8, 1.25, (6, 2))
LAST = np.array([float(fc.phys(f)) for f in (87.5, 89, 90.2, 91.2, 92, 92.8, 93.5, 94.1, 94.6, 95.1, 95.5, 95.9, 96.2, 96.5, 96.8, 97)])              # single wires of the last strand
OLD = [(1, 2, 4.806), (3, 5, 4.879), (4, 1, 4.890), (2, 7, 4.800), (4, 12, 4.812), (1, 9, 4.872)]                                      # wires that were broken before: strand, wire, height
SEG = 96                                 # rings along each wire piece
CORE_BREAK = EV[3]


def spring(tau, T, w, over=.45):
    """0 before the break, then a quick jump to 1 with a dying swing."""
    tau = max(tau, 0.0); return 1 - math.exp(-tau / T) * (math.cos(w * tau) + over * math.sin(w * tau) * 0) if tau > 0 else 0.0


def smooth(a, b, x):
    u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)


def load(t):
    """0..1: how much weight the last strands carry (thinner, straighter, shinier)."""
    n = sum(float(smooth(e - .0004, e + .003, t)) for e in EV[1:5]); return n / 4


def strand_path(k, side, t, l):
    """Middle line of strand k. side 0 = lower piece (root at Z0), 1 = upper piece (root at ZT); l = distance from the break
    (0 at the break). Returns points (n, 3) and a frame."""
    broke = t >= EV[k]; tau = min(t - EV[k], 5.0) if broke else 0.0
    zb = ZB[k]; sg = -1 if side == 0 else 1                       # going away from the break: down for the lower piece
    z = zb + sg * l; Lf = (zb - Z0) if side == 0 else (ZT - zb)
    ld = load(t); ph = TAU * k / 6 + TAU * z / LAY
    free = 0.0
    r = np.full_like(z, RC * (1 - .10 * ld))
    if not broke:                                                 # carries: near the wound the strand is pulled toward the middle
        near = np.exp(-((z - 4.843) / .030) ** 2)
        r = r * (1 - near * (.86 if k == 5 else .16) * ld ** 1.5)
        if k == 5: ph = ph - .55 * ld * near
    else:
        a = spring(tau, .0065, TAU * 105 * FRQ[k, side]) if k else 1.0
        reach = min(.060 + .016 * (k % 3), Lf * .97)               # how far the strand comes off the rope
        x = np.clip(1 - l / reach, 0, 1)
        lift = a * (.0045 + .0085 * ((k * 7) % 5) / 4) * x ** 2.2 * (1.0 if side == 0 else 1.15)
        r = r + lift; ph = ph - sg * a * (.55 + .25 * (k % 2)) * x ** 2   # unwinds
        free = a * (.0135 + .0035 * ((k * 5) % 3)) * x ** 1.6
    p = np.stack([r * np.cos(ph), r * np.sin(ph), z + sg * free], 1)
    return p


def frames(p):
    T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    e = p * [1, 1, 0]; e /= np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]
    e = e - T * (e * T).sum(1)[:, None]; e /= np.linalg.norm(e, axis=1)[:, None]
    return T, e, np.cross(T, e)


def tubes(P, rad):
    """P (m, n, 3) centre lines, rad (m, n) to vertices (m, n, SIDES, 3)."""
    T = np.gradient(P, axis=1); T /= np.maximum(np.linalg.norm(T, axis=2), 1e-12)[..., None]
    e = np.cross(T, np.array([.31, .22, .92])); e /= np.linalg.norm(e, axis=2)[..., None]; w = np.cross(T, e)
    a = TAU * np.arange(SIDES) / SIDES
    return P[:, :, None] + rad[..., None, None] * (np.cos(a)[None, None, :, None] * e[:, :, None] + np.sin(a)[None, None, :, None] * w[:, :, None])


def snapped(P, side, t):
    """After the last strand goes: the upper end whips up and away, the lower stub jumps and rings."""
    if t <= 0: return P
    P = P.copy()
    if side == 1:
        up = 4.0 * t + 1600 * t * t; h = P[..., 2] - 4.84
        w = np.clip(1 - h / .30, 0, 1); g = min(t / .006, 1)
        P[..., 0] += g * (.030 * w ** 1.6 * math.sin(TAU * 62 * t + .4) + .018 * np.sin(18 * h - 420 * t) * w)
        P[..., 1] += g * (.022 * w ** 1.6 * math.sin(TAU * 47 * t) + .012 * np.sin(23 * h - 380 * t + 1) * w)
        P[..., 2] += up
    else:
        h = np.clip((P[..., 2] - Z0) / .07, 0, 1.6); d = math.exp(-t / .055)
        P[..., 0] += h ** 2 * (.0075 * (1 - math.exp(-t / .004)) + .0085 * d * math.sin(TAU * 74 * t))
        P[..., 1] += h ** 2 * (-.004 * (1 - math.exp(-t / .004)) + .006 * d * math.sin(TAU * 91 * t + .6))
        P[..., 2] -= h ** 2 * .004 * (1 - math.exp(-t / .003))
    return P


def pieces(t):
    """All wires as (centre lines (m, SEG, 3), radii (m, SEG), strain (m, SEG)). Order never changes."""
    C, Rr, St = [], [], []
    ld = load(t)
    for k in range(6):
        broke = t >= EV[k]
        for side in (0, 1):
            Lf = (ZB[k] - Z0) if side == 0 else (ZT - ZB[k])
            u = np.linspace(0, 1, SEG) ** (1.0 if side == 0 else 1.9)
            l = u * Lf; p = strand_path(k, side, t, l); T, e, w = frames(p); z = ZB[k] + (-l if side == 0 else l)
            neck = np.exp(-((z - ZB[5]) / .019) ** 2) * (ld ** 2) * (1 if k == 5 else 0)
            tau = max(t - EV[k], 0) if broke else 0
            sp = (spring(tau, .004, TAU * 160 * FRQ[k, side]) if k else 1.0) if broke else 0.0
            C.append(p); Rr.append(np.full(SEG, .0029) * (1 - .35 * neck)); St.append(neck)                # middle wire
            for j in range(NW):
                a = TAU * j / NW + TAU * z / WLAY + k
                wb = 0.0
                if k == 5 and t >= LAST[j] - 1e-12: wb = spring(t - LAST[j], .0035, TAU * 190) + .0
                q = max(sp, wb); jag = JAG[k, j] * (1 if (broke or wb) else 0)
                x = np.clip(1 - l / (.016 + .010 * SPL[k, side, j]), 0, 1)
                ro = RO * (1 - .30 * neck) + q * SPL[k, side, j] * .0030 * x ** 1.8
                a2 = a + q * SPA[k, side, j] * x
                sh = (-1 if side else 1) * jag * np.clip(1 - l / .03, 0, 1)                                 # each wire ends at its own height
                P = p + ro[:, None] * (np.cos(a2)[:, None] * e + np.sin(a2)[:, None] * w) + T * sh[:, None] * (1 if side else -1) * (1 if side else -1)
                rad = np.full(SEG, RW) * (1 - .34 * neck)
                for (ok_, oj, oz) in OLD:                                                                  # wires broken long ago stick out
                    if ok_ == k and oj == j:
                        d = z - oz; b = np.exp(-(np.abs(d) / .011) ** 1.4); P = P + b[:, None] * e * .0040 + b[:, None] * w * .0014 * np.sign(d)[:, None]
                        rad = rad * np.where(np.abs(d) < .0016, .02, 1)
                if broke or wb: rad = rad * (1 - .55 * np.exp(-l / .0011) * (1 if k == 5 else .35))        # ends drawn out to a point
                C.append(P); Rr.append(rad); St.append(np.maximum(neck, q * np.exp(-l / .002) * .9))
    zc = np.linspace(0, 1, SEG)                                                                            # fibre core, two pieces
    for side in (0, 1):
        zb = 4.838; z = zb + (-(zb - Z0) if side == 0 else (ZT - zb)) * zc; c = 1.0 if t >= CORE_BREAK else 0.0
        g = c * smooth(0, .012, t - CORE_BREAK) * .010 * np.clip(1 - np.abs(z - zb) / .03, 0, 1)
        C.append(np.stack([.0006 * np.sin(z * 300), .0006 * np.cos(z * 270), z + (g if side else -g)], 1)); Rr.append(np.full(SEG, .0036) * (1 - .8 * c * np.exp(-np.abs(z - zb) / .006))); St.append(np.zeros(SEG) - 1)
    sides = np.array(([0] * (NW + 1) + [1] * (NW + 1)) * 6 + [0, 1])
    return np.array(C), np.array(Rr), np.array(St), sides


def mesh(t):
    C, Rr, St, sides = pieces(t)
    for s in (0, 1): C[sides == s] = snapped(C[sides == s], s, t)
    return tubes(C, Rr), St, sides


def topology():
    m = 6 * 2 * (NW + 1) + 2; idx = np.arange(m * SEG * SIDES).reshape(m, SEG, SIDES)
    a, b = idx[:, :-1], idx[:, 1:]; q = np.stack([a, np.roll(a, -1, 2), np.roll(b, -1, 2), b], -1).reshape(-1, 4)
    caps = np.concatenate([idx[:, 0, ::-1], idx[:, -1]]); return q, caps, m


# ---------------------------------------------------------------- rust
class Rust:
    """Flecks and dust thrown off at every break. Closed form, so any frame stands alone."""
    def __init__(s, n=5200):
        g = np.random.default_rng(74); s.ev, P, V, Z, W, A = [], [], [], [], [], []
        when = [EV[1], EV[2], EV[3], EV[4], EV[5]] + list(LAST[:-1]); where = [ZB[1], ZB[2], ZB[3], ZB[4], ZB[5]] + [ZB[5]] * (NW - 1); many = [n, n // 2, n, n, int(n * 1.5)] + [n // 18] * (NW - 1)
        for e, z, c in zip(when, where, many):
            a = g.uniform(0, TAU, c); r = g.uniform(.003, .012, c); s.ev.append(np.full(c, e)); P.append(np.stack([r * np.cos(a), r * np.sin(a), z + g.normal(0, .011, c)], 1))
            sp = g.gamma(1.5, .95, c); d = np.stack([np.cos(a), np.sin(a), g.normal(0, .7, c)], 1) + g.normal(0, .35, (c, 3)); V.append(d * sp[:, None])
            big = g.random(c) < .05; Z.append(np.where(big, g.uniform(.00016, .00060, c), g.uniform(.00004, .00012, c))); W.append(g.normal(0, 130, (c, 3))); A.append(np.where(big, .034, g.uniform(.004, .014, c)))
        s.ev, s.P, s.V, s.size, s.W, s.drag = (np.concatenate(x) for x in (s.ev, P, V, Z, W, A)); s.n = len(s.ev)
        o = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, .45], [0, 0, -.45]], float); s.shape = o[None] * g.uniform(.55, 1.4, (s.n, 6, 1))
        s.tri = np.array([[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4], [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5]])

    def verts(s, t):
        tau = np.maximum(t - s.ev, 0); on = t > s.ev
        p = s.P + s.V * (s.drag * (1 - np.exp(-tau / s.drag)))[:, None]; p[:, 2] -= .5 * 9.81 * np.where(s.drag > .02, tau * tau, tau * .012)
        a = s.W * tau[:, None]; c, sn = np.cos(a), np.sin(a); q = s.shape * (s.size * on)[:, None, None]
        x, y = q[..., 0] * c[:, None, 2] - q[..., 1] * sn[:, None, 2], q[..., 0] * sn[:, None, 2] + q[..., 1] * c[:, None, 2]; z = q[..., 2]
        y, z = y * c[:, None, 0] - z * sn[:, None, 0], y * sn[:, None, 0] + z * c[:, None, 0]
        return (np.stack([x, y, z], -1) + p[:, None]).reshape(-1, 3)
