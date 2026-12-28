"""STARRY: everything that moves, planned in numpy (no Blender). Writes work/plan.npz (camera per frame) and work/plan.jpg (wireframes).
World: metres, +Y = the direction of the match view, X right, Z up. C0 = camera at the match (0,0,14), level, lens shifted up (shift_y) so that the verticals stay straight.
Match picture: px = tan to the right, q = tan above the horizon; q = py + Q0, frame y of the horizon 934 of 1140."""
import numpy as np, sys
from scipy_free import CubicSpline, PchipInterpolator
from sn_const import *
W = r"D:\Blender Videos\museum\worlds\starry\work"; F0, F1 = 391, 691; Q0 = .479; C0 = np.array([0, 0, 14.])
ss = lambda x, a, b: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x, float)-a)/(b-a), 0, 1))
def pq(x, y): a, b = tan(x, y); return a, b+Q0
def depth(px, q):
    """distance (world y) of the sky sheet for a direction of the match view"""
    q = np.asarray(q, float); return 330+1500*(1-ss(q, .10, .56))
def sky(px, q, d=None): d = depth(px, q) if d is None else d; return np.stack([px*d, d+0*np.asarray(px), C0[2]+q*d], -1)
S1 = sky(*pq(*SWIRL1[1]), 330.); S2 = sky(*pq(*SWIRL2[1])); MOONP = sky(*pq(*MOON[1]), 270.); MOONR = 62*K*270
def ground(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.hypot(x, y+6)
    z = 5*ss(y, 60, 150)+9*ss(y, 150, 420)+9.0*(1-ss(r, 8, 52))*1.0+7*(1-ss(y, -60, 10))*(1-0*x)          # valley floor, knoll of the painter with the cypress, slope behind him
    hill = lambda cx, cy, sx, sy, h: h*np.exp(-((x-cx)/sx)**2-((y-cy)/sy)**2)
    return z+hill(-260, 820, 200, 170, 78)+hill(60, 900, 150, 190, 96)+hill(330, 980, 210, 220, 190)+hill(760, 1050, 330, 260, 330)+hill(-800, 1000, 380, 300, 170)+hill(150, 1500, 900, 220, 120)+hill(0, -900, 900, 330, 120)+hill(-900, 0, 330, 700, 130)+hill(1000, 100, 330, 600, 150)
CYP = np.array([-8.3, 18.])
def cyp_axis(s):
    """axis of the grown cypress, s = 0 foot .. 1 tip in the river"""
    k = np.array([[-8.3, 18, 8.0], [-8.3, 18, 34], [-13, 26, 86], [-18, 62, 158], [-7, 118, 211], [25, 174, 237]]); t = np.array([0, .08, .25, .51, .77, 1.]); return CubicSpline(t, k)(s)
CHURCH = np.array([27., 125.])
# ---- the falling stars: name -> keys (frame, x, y, z) after they let go; G is the hero wheel that rolls over the roofs into the cypress, I (Venus) rolls behind the village
ROLL = {"G": [(483, 92, 124, 40), (488, 74, 112, 27), (493, 52, 103, 31), (498, 30, 97, 27), (503, 11, 87, 30), (508, 3, 75, 25), (513, 0, 61, 26), (518, -2.5, 47, 22), (523, -5.5, 32, 21.5), (528, -8, 19, 21), (536, -8.3, 18, 20)],
        "I": [(471, -46, 250, 26), (478, -30, 246, 34), (486, -6, 240, 25), (494, 22, 236, 28), (502, 52, 232, 25), (512, 90, 226, 27), (524, 134, 216, 38), (540, 190, 200, 60)],
        "E": [(490, 60, 380, 40), (497, 44, 352, 50), (506, 14, 318, 34), (516, -20, 280, 32), (528, -62, 238, 30), (545, -120, 190, 40)],
        "H": [(480, -88, 236, 30), (488, -80, 214, 36), (497, -68, 186, 21), (508, -54, 150, 20), (520, -40, 112, 18), (535, -34, 70, 18)],
        "D": [(498, -10, 420, 44), (506, 4, 390, 50), (518, 26, 340, 34), (532, 50, 290, 30), (550, 70, 240, 26)],
        "F": [(486, -120, 300, 40), (494, -106, 270, 46), (505, -92, 230, 30), (518, -84, 180, 26), (535, -80, 120, 26)],
        "C": [(505, -70, 430, 50), (513, -58, 400, 56), (526, -40, 350, 38), (545, -20, 280, 32)],
        "A": [(500, -190, 330, 60), (510, -170, 290, 56), (525, -150, 230, 44), (545, -140, 160, 44)],
        "B": [(512, 90, 470, 60), (522, 96, 430, 56), (540, 110, 360, 44), (556, 120, 300, 40)],
        "J": [(476, -170, 260, 50), (486, -150, 236, 46), (500, -130, 200, 34), (520, -110, 150, 30)],
        "K": [(484, -140, 210, 40), (494, -124, 186, 38), (508, -104, 150, 28), (526, -86, 104, 26)]}
SIZE = {"G": 11.5, "I": 15., "E": 14., "H": 9., "D": 9., "F": 11., "C": 11., "A": 12., "B": 9., "J": 8., "K": 9.}      # outer radius of the fire wheel on the ground
SKYD = {"I": 420.}
def star_track(n, f=None):
    """-> position (F,3), radius (F), wheel axis (F,3), spin angle (F) per frame"""
    f = np.arange(F0, F1+1, dtype=float) if f is None else np.asarray(f, float); c, r = STARS[n][1], STARS[n][2]; a, b = pq(*c); d = SKYD.get(n, float(depth(a, b))); p0 = sky(a, b, d); R0 = r*K*d*1.0; K_ = ROLL[n]; hit = K_[0][0]; let = hit-20
    t = np.clip((f-let)/(hit-let), 0, 1); fall = p0+(np.array(K_[0][1:])-p0)*(t**2.3)[:, None]+np.stack([0*t, 0*t, 6*np.sin(np.pi*t)*(1-t)], -1)
    T = np.array([k[0] for k in K_], float); P = np.array([k[1:] for k in K_], float); run = PchipInterpolator(T, P)(np.clip(f, hit, T[-1])); g = f >= hit; pos = np.where(g[:, None], run, fall); R = R0+(SIZE[n]-R0)*ss(f, let+2, hit)
    v = np.gradient(pos, axis=0); v[:, 2] = 0; sp = np.linalg.norm(v, axis=1); h = v/np.maximum(sp, 1e-3)[:, None]; ax = np.stack([-h[:, 1], h[:, 0], 0*sp], -1); w = ss(f, hit-3, hit+8)*(sp > .05); ref = np.array([0, 1., 0]); sg = np.sign(ax@ref); sg[sg == 0] = 1; sg = np.where(f < hit+1, sg, sg[np.argmax(f >= hit+1)] if (f >= hit+1).any() else 1); ax = ref*(1-w)[:, None]+(ax*sg[:, None])*w[:, None]
    m = np.linalg.norm(ax, axis=1); ax = np.where((m > .2)[:, None], ax/np.maximum(m, .2)[:, None], ref); om = (.035+.05*ss(f, let-14, let+6))*(1-ss(f, hit-1, hit+3))+sg*sp/np.maximum(R*.8, 1)*ss(f, hit-1, hit+3)*1.0; return pos, R, ax, np.cumsum(om)
def star_path(f): return star_track("G")[0][int(round(float(np.ravel(f)[0])))-F0] if np.ndim(f) == 0 else star_track("G")[0]
R421, D421 = np.array([0, -150, 212.]), np.array([15, 112, 0.])-np.array([0, -150, 212.]); D421 = D421/np.linalg.norm(D421)
GW = 34.                                                       # width of the exit gate
def dist(f, X=691, size=GW, last=.18, power=1.35): return size*(last+(1/(2*.6*.25)-last)*(max(0, X-f)/30)**power)
def swing(D, a, b, k=.45):
    """even turn between the view directions of frames a and b (great circle), instead of a jerk in the middle"""
    i, j = a-F0, b-F0; u, v = D[i], D[j]; w = np.arccos(np.clip(u@v, -1, 1)); t = np.linspace(0, 1, j-i+1); t = t*(1-k)+k*t*t*(3-2*t); D[i:j+1] = (np.sin((1-t)*w)[:, None]*u+np.sin(t*w)[:, None]*v)/np.sin(w); return D
def camera():
    """per frame: location, look point, up roll, lens, shift"""
    f = np.arange(F0, F1+1); V = 11.5; P = []; add = lambda t, p, l: P.append((t, np.array(p, float), np.array(l, float)))
    for t in (391, 398, 406, 414, 421, 424): p = R421+D421*V*(t-421); add(t, p, p+D421*100)
    add(431, [0, -62, 98], [8, 60, 20]); add(437, [0, -24, 39], [2, 70, 23]); add(442, [0, -6.2, 19.4], [.4, 92, 17]); add(446, [0, -1.0, 14.6], [0, 99, 14.3]); add(451, [0, .1, 14], [0, 100, 14]); add(456, [0, 1.0, 13.9], [0, 101, 14.2]); add(462, [1.2, 3.6, 13.9], [5, 103, 26]); add(470, [5, 9, 14.8], [18, 110, 36]); add(481, [12, 14, 16], [52, 112, 36]); add(488, [17, 17, 17], [66, 112, 28])
    G = lambda t, z=0: star_path(t)+[0, 0, z]
    add(494, [21, 19.5, 17.4], G(494.6, 1)); add(500, [24.5, 21.5, 17.4], G(500.8, 0)); add(506, [27, 23, 17.2], G(506.6, 0)); add(512, [28, 24, 17], G(512.4, 0)); add(518, [27.5, 25.5, 16.8], G(518, 0)); add(524, [25, 27, 16.4], G(524, 1)); add(530, [19, 28.5, 16.5], [-8, 18.5, 24])
    MD = np.array([.746, .655, .121]); on = lambda m, dz=0.: MOONP-MD*m+[0, 0, dz]                          # the straight line to the moon
    n = 8; s = np.linspace(.060, .70, n); t = np.linspace(537, 564, n); ph = np.linspace(np.radians(38), np.radians(38+305), n)
    for i in range(n):
        a = cyp_axis(s[i]); ta = cyp_axis(min(1, s[i]+.01))-cyp_axis(max(0, s[i]-.01)); ta /= np.linalg.norm(ta); x = np.array([1., 0, 0])-ta*ta[0]; x /= np.linalg.norm(x); y = np.cross(ta, x)
        r = 16+5*np.sin(np.pi*i/(n-1)); p = a+r*(np.cos(ph[i])*x+np.sin(ph[i])*y); q = a+ta*(18+22*i/n)-p; q /= np.linalg.norm(q); m = MOONP-p; m /= np.linalg.norm(m); w = ss(t[i], 541, 566)*.85; q = q*(1-w)+m*w; add(t[i], p, p+q/np.linalg.norm(q)*30)
    add(572, on(188, 4), on(0, -4)); add(580, on(154, 2), on(0, -2)); add(588, on(122, 1), on(0)); add(596, on(91), on(0)); add(603, on(66), on(0)); add(608, [92, 238, 262], [122, 262, 272]); add(613, [140, 192, 178], [60, 150, 60]); add(618, [140, 126, 98], [30, 132, 24]); add(625, [98, 56, 52], [22, 140, 34]); add(632, [62, 38, 54], [19, 146, 56]); add(640, [36, 66, 104], [18, 160, 112])          # low round the east side: roofs, steeple and windows stand against the whirl; add(648, [18, 122, 171], [17, 232, 204]); add(655, [16, 171, 218], [16, 300, 238])
    for t in (661, 666, 672, 678, 684, 691): p = S1-[0, dist(t), 0]; add(t, p, p+[0, 100, 0])
    P.sort(key=lambda a: a[0]); T = np.array([a[0] for a in P]); L = np.array([a[1] for a in P]); A = np.array([a[2] for a in P]);
    d = A-L; d /= np.linalg.norm(d, axis=1)[:, None]; loc = PchipInterpolator(T, L)(f)*.0+CubicSpline(T, L)(f); D = PchipInterpolator(T, d)(f); D /= np.linalg.norm(D, axis=1)[:, None]
    g = f >= 661; loc[g] = np.array([S1-[0, dist(q), 0] for q in f[g]]); D[g] = [0, 1, 0]; g = f <= 421; loc[g] = R421+D421*V*(f[g]-421)[:, None]; D[g] = D421
    D = swing(D, 602, 617)
    lens = np.interp(f, [391, 440, 452, 470, 500, 520, 545, 575, 600, 645, 661, 691], [24, 24, 24, 24, 24, 23, 20, 20, 20, 22, 24, 24]); sh = .3193*ss(f, 426, 444)*(1-ss(f, 453, 482)); roll = np.interp(f, [391, 426, 533, 550, 566, 580, 594, 606, 620, 634, 648, 658, 691], [0, 0, 0, 12, -8, -20, 10, 14, 12, 14, 4, 0, 0])
    k = np.hanning(9)[1:-1]; k /= k.sum(); roll = np.convolve(np.pad(roll, 3, "edge"), k, "valid"); roll = tree_up(D, roll, 533, 566); roll = even_roll(D, roll, 601, 626)
    return f, loc, D, lens, sh, roll
def tree_up(D, roll, a, b):
    """the cypress stands in the picture from below while the lens spirals round it: the spin is spread evenly instead of whipping round when the lens looks along the trunk"""
    a, b = a-F0, b-F0; roll = roll.copy(); y = basis(D[a], roll[a])[1]; r = [roll[a]]; t = [0.]
    for i in range(a+1, b+1):
        y = y-D[i]*(y@D[i]); y /= np.linalg.norm(y); x0, y0, _ = basis(D[i], 0.); r.append(np.degrees(np.arctan2(-(y@x0), y@y0)))
    r = np.degrees(np.unwrap(np.radians(r))); want = np.degrees(np.unwrap(np.radians(roll[a:b+1]))); d = want-r; n = len(d); k = np.hanning(19)[1:-1]; k /= k.sum(); p = np.concatenate([2*d[0]-d[8:0:-1], d, 2*d[-1]-d[-2:-10:-1]]); d2 = np.convolve(p, k, "valid"); w = np.minimum(1, np.minimum(np.arange(n), n-1-np.arange(n))/6.); d = d*(1-w)+d2*w; r = r+d; roll[a:b+1] = r; roll[b+1:] += round((r[-1]-roll[b+1])/360)*360; return roll
def even_roll(D, roll, a, b):
    """looking almost straight down the horizon spins: carry the picture's up along without twist from a to b and spread the rest evenly"""
    a, b = a-F0, b-F0; roll = roll.copy(); y = basis(D[a], roll[a])[1]; r = [roll[a]]
    for i in range(a+1, b+1): y = y-D[i]*(y@D[i]); y /= np.linalg.norm(y); x0, y0, _ = basis(D[i], 0.); r.append(np.degrees(np.arctan2(-(y@x0), y@y0)))
    r = np.degrees(np.unwrap(np.radians(r))); d = (roll[b]-r[-1]+180) % 360-180; q = np.linspace(0, 1, len(r)); r = r+d*q*q*(3-2*q); roll[a:b+1] = r; roll[b+1:] += round((r[-1]-roll[b+1])/360)*360; return roll
def basis(D, roll):
    z = -D; x = np.cross([0, 0, 1.], z); x /= np.linalg.norm(x); y = np.cross(z, x); c, s = np.cos(np.radians(roll)), np.sin(np.radians(roll)); return c*x+s*y, -s*x+c*y, z
def project(P, i, cam, Wd=288, H=360):
    f, loc, D, lens, sh, roll = cam; x, y, z = basis(D[i], roll[i]); v = np.asarray(P, float)-loc[i]; a, b, c = v@x, v@y, -(v@z); k = lens[i]/36*H; c_ = np.where(c > .5, c, np.nan); return Wd/2+a/c_*k, H/2-b/c_*k+sh[i]*H, c
def orbit(p0, t0, rho, yy, a0, turns, T, f):
    """the flight into the swirl. p0 rest place, t0 start; ends on a funnel round the axis (S1, along y): radius rho*, depth yy, angle a0 - turns (clockwise for the lens). Same formula as in the geometry nodes"""
    age = np.maximum(0, f-t0); k = ss(age/T, 0, 1); a = a0-turns*(age/60)*(1+.012*age); sh = 1-.62*ss(f, 664, 694); y = yy+(S1[1]-4-yy)*ss(f, 660, 700)*.75; r = np.maximum(rho*sh, 33*ss(f, 648, 674))
    q = np.stack([S1[0]+r*np.cos(a), y+0*a, S1[2]+r*np.sin(a)], -1); up = .055*age**2*(1-ss(age, 14, 40)); return p0*(1-k)[..., None]+q*k[..., None]+np.stack([0*up, 0*up, up*(1-k)], -1)
TURNS = 1.55
def orbits(P, seed=5, loose=0.):
    """start time and place in the funnel for things at rest at P: two spiral arms, everything turns the same way at the same rate, so the arms stay arms. First torn off = innermost"""
    r = np.random.default_rng(seed); n = len(P); d = np.hypot(P[:, 0]-20, P[:, 1]-128); t0 = 619+d*.13+r.uniform(0, 4, n); u = (np.argsort(np.argsort(t0))+.5)/n; u = np.clip(u+r.normal(0, .05+.25*loose, n), 0, 1)
    rho = 27+66*u**.9+r.normal(0, 3.5+9*loose, n); yy = 314-112*u+r.normal(0, 7+12*loose, n); a0 = (np.arange(n) % 2)*np.pi+1.9*np.pi*u+r.normal(0, .16+.35*loose, n)+.6; T = r.uniform(20, 27, n)
    if n < 120 and not loose:                                                # houses keep 17 m apart on their way (the church 30 m)
        fr = np.array([635., 639, 644, 650, 656, 663]); cz = float(ground(*CHURCH)); C = np.stack([orbit(np.array([*CHURCH, cz]), 624., 62., 268., 3.9, TURNS, 30., q)+[0, 0, 8.] for q in fr])
        for _ in range(140):
            Q = np.stack([orbit(P, t0, rho, yy, a0, TURNS, T, q) for q in fr]); V = Q[:, :, None]-Q[:, None]; D_ = np.linalg.norm(V, axis=3)+np.eye(n)*1e3; j = D_.argmin(0); dm = D_.min(0); W_ = np.clip(17-dm, 0, 17)/17
            if W_.max() < .03: break
            I, J = np.meshgrid(np.arange(n), np.arange(n), indexing="ij"); vy = V[j, I, J][..., 1]; e = Q[j, I]-S1; ta = np.stack([-e[..., 2], e[..., 0]], -1); ta /= np.linalg.norm(ta, axis=2, keepdims=True); vt = V[j, I, J][..., 0]*ta[..., 0]+V[j, I, J][..., 2]*ta[..., 1]; sg = lambda q: np.where(np.abs(q) < 1e-3, np.sign(I-J), np.sign(q)); yy = yy+(W_*sg(vy)).sum(1)*1.1; a0 = a0+(W_*sg(vt)).sum(1)*1.1/np.maximum(rho, 25)
            yy = np.clip(yy, 198, 319); dc = Q-C[:, None]; k = np.linalg.norm(dc, axis=2); w = np.clip(30-k.min(0), 0, 30)/30; i_ = k.argmin(0); yy = yy+w*np.sign(dc[i_, np.arange(n), 1]+1e-3)*3
    return t0, rho, yy, a0, np.full(n, TURNS), T
def village(seed=3):
    """house places: x, y, width, depth, height, turn (radians)"""
    r = np.random.default_rng(seed); out = []; ok = lambda x, y, d: all(np.hypot(x-h[0], y-h[1]) > d for h in out) and np.hypot(x-CHURCH[0], y-CHURCH[1]) > 19 and np.hypot(x-CYP[0], y-CYP[1]) > 24
    fixed = [(22, 46, 8, 11, 5.4, .25), (36, 55, 9, 12, 5.6, -.5), (13, 62, 8, 9, 5.2, 1.2), (47, 74, 9, 12, 6, .3), (4, 84, 8, 10, 5.5, .1), (30, 82, 8, 10, 5.4, 1.4), (-9, 104, 8, 11, 5.6, .5), (8, 112, 9, 10, 6, 1.3), (52, 104, 9, 13, 6.2, .9)]
    out += fixed
    for _ in range(6000):
        x, y = r.normal(24, 46), r.uniform(56, 240)
        if len(out) >= 78: break
        if ok(x, y, 14.5) and abs(x-24) < 30+y*.36 and not (abs(x-3-.06*(y-60)) < 4.5): out.append((x, y, r.uniform(7, 10), r.uniform(9, 14), r.uniform(4.6, 7), r.choice([0, np.pi/2])+r.normal(.15, .25)))
    return np.array(out)
HERO = [(8, 628., -1, -.55), (3, 634., 1, .10), (1, 640., -1, .35), (5, 646., 1, -.45), (0, 652., -1, -.25), (6, 657.5, 1, .55)]      # house number, frame of the pass, side, height
def hero_track(i):
    """-> location (F,3), euler (F,3), start frame: rest place, torn off, past the lens"""
    f, loc, D, lens, sh, roll = camera(); H = village()[i]; tp, sd, up = [q[1:] for q in HERO if q[0] == i][0]; rest = np.array([H[0], H[1], float(ground(H[0], H[1]))-.05]); t0 = min(tp-13, 616+(i % 3)); at = lambda t: int(np.clip(round(t), F0, F1))-F0
    def rel(t, a, s, u): x, y, z = basis(D[at(t)], roll[at(t)]); return loc[at(t)]+D[at(t)]*a+x*s+y*u
    K = [(t0-3, rest), (t0, rest), (t0+4, rest+[0, 0, 5.]), (tp-5, rel(tp-5, 40, sd*13, up*15)), (tp, rel(tp, 7, sd*11.5, up*13)), (tp+5, rel(tp+5, -16, sd*17, up*18))]; T = np.array([k[0] for k in K], float); P = np.array([k[1] for k in K]); L = PchipInterpolator(T, P)(np.clip(f, T[0], T[-1])); w = ss(f, t0, tp)*(f-t0).clip(0); r = np.random.default_rng(i); return L, np.stack([w*r.uniform(-.022, .022), w*r.uniform(-.022, .022), H[5]+w*r.uniform(.01, .03)*sd], -1), t0
def tube():
    """centre line of the river of light that the lens rides in: the camera path 580..603, then on to the moon, which stands in its mouth"""
    MD = np.array([.746, .655, .121]); m = np.array([236., 212, 188, 154, 122, 91, 66, 46, 20, 4]); w = np.array([[-22, 14, -20], [-9, 6, -6], [0, 0, 2.], [0, 0, 1], [0, 0, .5], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]]); P = MOONP-MD*m[:, None]+w; d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); x = np.arange(0, d[-1], 1.); return CubicSpline(d, P)(x)
def funnel(u):
    """axis of the whirl that lifts the village, u 0 ground .. 1 eye"""
    k = np.array([[24, 130, 2], [23, 134, 60], [20, 152, 128], [16, 200, 200], [S1[0], 262, 240], [S1[0], 326, S1[2]]]); return CubicSpline(np.array([0, .18, .40, .64, .82, 1.]), k)(u)
if __name__ == "__main__":
    import cv2
    cam = camera(); V0 = village(); OB = orbits(np.stack([V0[:, 0], V0[:, 1], ground(V0[:, 0], V0[:, 1])], -1)); f, loc, D, lens, sh, roll = cam; np.savez(W+r"\plan.npz", f=f, loc=loc, D=D, lens=lens, shift=sh, roll=roll, cyp=cyp_axis(np.linspace(0, 1, 200)), S1=S1, S2=S2, moon=MOONP, moonr=MOONR, **{'st_%s_%s' % (n, k): v for n in STARS for k, v in zip(('p', 'r', 'ax', 'sp'), star_track(n))}); V = village(); B_ = np.array([np.stack(basis(d_, r_)) for d_, r_ in zip(D, roll)]); tw = np.degrees(np.arccos(np.clip((np.einsum("nij,nij->n", B_[1:], B_[:-1])-1)/2, -1, 1))); w_ = np.argsort(-tw)[:6]; print("whole turn per frame, the six fastest:", [(int(f[i]), round(float(tw[i]), 1)) for i in sorted(w_)]); print("houses", len(V)); v = np.linalg.norm(np.diff(loc, axis=0), axis=1); an = np.degrees(np.arccos(np.clip((D[1:]*D[:-1]).sum(1), -1, 1)))
    print("speed m/frame:", " ".join("%d:%.1f" % (f[i], v[i]) for i in range(0, 300, 12))); print("turn deg/frame:", " ".join("%d:%.1f" % (f[i], an[i]) for i in range(0, 300, 12))); print("height over ground min", (loc[:, 2]-ground(loc[:, 0], loc[:, 1])).min(), "at", f[(loc[:, 2]-ground(loc[:, 0], loc[:, 1])).argmin()])
    crop = cv2.resize(cv2.imread(r"D:\Blender Videos\museum\reference\crops\starry.jpg"), (288, 360)) if len(sys.argv) > 2 else None
    fr = [int(a) for a in sys.argv[1].split(",")] if len(sys.argv) > 1 and "," in sys.argv[1] else list(range(391, 692, 10)); tiles = []; TR = {n: star_track(n) for n in STARS}
    gx, gy = np.meshgrid(np.concatenate([np.linspace(-900, -120, 14), np.linspace(-100, 160, 27), np.linspace(180, 900, 14)]), np.concatenate([np.linspace(-300, -20, 8), np.linspace(0, 300, 31), np.linspace(330, 1500, 24)])); G = np.stack([gx, gy, ground(gx, gy)], -1); th = np.linspace(0, 2*np.pi, 40)
    for t in fr:
        i = t-F0; im = np.full((360, 288, 3), (40, 18, 8), np.uint8)
        def line(P, c, w=1):
            x, y, z = project(P, i, cam); g = np.isfinite(x) & np.isfinite(y) & (np.abs(x) < 4000) & (np.abs(y) < 4000)
            for a in range(len(x)-1):
                if g[a] and g[a+1]: cv2.line(im, (int(x[a]), int(y[a])), (int(x[a+1]), int(y[a+1])), c, w, cv2.LINE_AA)
        for r_ in range(0, G.shape[0]): line(G[r_], (90, 70, 40) if gy[r_, 0] < 330 else (160, 90, 50))
        for c, rr in ((SWIRL1[1], 165), (SWIRL1[1], 90), (SWIRL2[1], 95)):
            a, b = pq(c[0]+rr*np.cos(th), c[1]+rr*np.sin(th)); line(sky(a, b), (255, 190, 90), 1)
        for nme, (_, c, rr) in STARS.items():
            P, R, ax, sp = [q[i] for q in TR[nme]]; e1 = np.cross(ax, [0, 0, 1.]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
            if t >= 540: continue
            P = P+R*(np.cos(th)[:, None]*e1+np.sin(th)[:, None]*e2); line(P, (120, 240, 255) if nme in "GI" else (60, 200, 230), 2 if nme in "GI" else 1)
        line(MOONP+MOONR*np.stack([np.cos(th), 0*th, np.sin(th)], -1), (0, 170, 255), 2); line(MOONP+MOONR*2.4*np.stack([np.cos(th), 0*th, np.sin(th)], -1), (0, 170, 255))
        for j, h in enumerate(V):
            p_ = orbit(np.array([h[0], h[1], float(ground(h[0], h[1]))]), *[o[j] for o in OB], t); x, y, w, dd, hh, a = h; x, y, z = p_; c, s = np.cos(a), np.sin(a); q = np.array([[-w/2, -dd/2, 0], [w/2, -dd/2, 0], [w/2, dd/2, 0], [-w/2, dd/2, 0], [-w/2, -dd/2, 0], [-w/2, -dd/2, hh], [0, -dd/2, hh+w*.32], [w/2, -dd/2, hh], [w/2, -dd/2, 0], [w/2, -dd/2, hh], [w/2, dd/2, hh], [0, dd/2, hh+w*.32], [0, -dd/2, hh+w*.32]]); q = np.stack([q[:, 0]*c-q[:, 1]*s+x, q[:, 0]*s+q[:, 1]*c+y, q[:, 2]+z], -1); line(q, (90, 180, 255))
        z = float(ground(*CHURCH)); line(np.array([[*CHURCH, z], [*CHURCH, z+42]]), (255, 255, 255), 2); line(CHURCH_BOX+[0, 0, z], (255, 255, 255)) if "CHURCH_BOX" in globals() else None
        g_ = .07+.93*ss(t, 530, 574); a = cyp_axis(np.linspace(0, g_, 50)); RC = 2.6+4.4*ss(t, 530, 556); line(a, (60, 160, 60), 3); line(a+np.array([RC, 0, 0])*np.sin(np.linspace(0, 1, 50)**.6*np.pi)[:, None], (60, 130, 60), 1); line(a-np.array([RC, 0, 0])*np.sin(np.linspace(0, 1, 50)**.6*np.pi)[:, None], (60, 130, 60), 1)
        if t >= 655: w = GW/2; h = w*1.25; line(S1+np.array([[-w, 0, -h], [w, 0, -h], [w, 0, h], [-w, 0, h], [-w, 0, -h]]), (0, 215, 255), 2)
        cv2.putText(im, str(t), (6, 18), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); tiles.append(im)
    n = 8 if len(tiles) > 8 else len(tiles);
    while len(tiles) % n: tiles.append(np.zeros_like(tiles[0]))
    cv2.imwrite(W+r"\plan.jpg", np.vstack([np.hstack(tiles[k:k+n]) for k in range(0, len(tiles), n)]), [1, 90])
