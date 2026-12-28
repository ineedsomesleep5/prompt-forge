"""SCREAM geometry made outside Blender (system python: numpy, scipy, skimage) -> cache_np/*.npz, tex/*.   python sc_geo.py [fig|face|hills|sky|all] [quality 0..2]"""
import numpy as np, sys, os, time, math
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import sc_path as P
from scipy.ndimage import zoom, gaussian_filter
sm = lambda a, b, v: (lambda t: t*t*(3-2*t))(np.clip((v-a)/(b-a), 0, 1))
def smin(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b*(1-h)+a*h-k*h*(1-h)
def noise2(H, W, cell, rng, o=6, g=.5, st=(1, 1)):
    r = np.zeros((H, W), np.float32); a = 1.
    for i in range(o):
        n = (max(4, int(H/cell*2**i*st[1])), max(4, int(W/cell*2**i*st[0]))); n = (min(n[0], H), min(n[1], W)); q = zoom(rng.normal(size=n).astype(np.float32), (H/n[0], W/n[1]), order=3 if n[0] < H/2 else 1)
        q = np.pad(q, ((0, max(0, H-q.shape[0])), (0, max(0, W-q.shape[1]))), 'edge')[:H, :W]; r += a*q/(q.std()+1e-9); a *= g
    return r/2
def savez(p, **k):
    """write beside, then swap in: a build that starts meanwhile never reads half a file"""
    np.savez(p[:-4]+'.part.npz', **k); os.replace(p[:-4]+'.part.npz', p)
def quads(nr, nc, wrap=False):
    i, j = np.mgrid[0:nr-1, 0:(nc if wrap else nc-1)]; a = i*nc+j; b = i*nc+(j+1) % nc; return np.stack([a, b, b+nc, a+nc], -1).reshape(-1, 4)
# ------------------------------------------------------------------ the figure, in painting pixels around the head centre (918, 1225), 1 px = PX metres
PX = P.FD*1.2/1630
def cap(X, Y, Z, p, q, r0, r1):
    p, q = np.array(p, float), np.array(q, float); d = q-p; t = np.clip(((X-p[0])*d[0]+(Y-p[1])*d[1]+(Z-p[2])*d[2])/(d@d), 0, 1); return np.sqrt((X-p[0]-t*d[0])**2+(Y-p[1]-t*d[1])**2+(Z-p[2]-t*d[2])**2)-(r0+(r1-r0)*t)
def elli(X, Y, Z, c, r): k0 = np.sqrt(((X-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((Z-c[2])/r[2])**2); return (k0-1)*min(r)
def tris(vol, org, st):
    from skimage.measure import marching_cubes
    v, f, *_ = marching_cubes(vol, 0.); return (v*st+np.array(org)).astype(np.float32), f.astype(np.int32)
def fig(q=1):
    hB = P.basis(P.look(P.YAW, -P.PITCH), P.UPW); up = np.array([0, 0, 1.]); RC = np.stack([hB[0], up, P.unit(np.cross(hB[0], up))])@hB.T                    # head frame -> coat frame
    st = (5., 3., 2.)[q]; ax = lambda a, b, s: np.arange(a, b, s, np.float32)
    x, y, z = ax(-200, 200, st), ax(-372, 215, st), ax(-150, 170, st); X, Y, Z = np.meshgrid(x, y, z, indexing='ij', sparse=True)
    e = lambda px, py, zz=0: (px-918, 1225-py, zz)
    def seg2(p, q, w):                                                                             # soft crease along a line in the picture plane
        p, q = np.array(e(*p)[:2], float), np.array(e(*q)[:2], float); d = q-p; t = np.clip(((X-p[0])*d[0]+(Y-p[1])*d[1])/(d@d), 0, 1); return np.exp(-(((X-p[0]-t*d[0])**2+(Y-p[1]-t*d[1])**2)/w**2))*sm(0, 30, Z)
    wb = 3.2*np.sin(Y*.019+.5); Xc = X*(1+.17*np.exp(-((Y+72)/72.)**2)); h = smin(elli(X-wb, Y, Z, e(918, 1166, -10), (116, 118, 128)), elli(Xc-wb*.6, Y, Z, e(916, 1326, 10), (60, 88, 76)), 66)                  # a pear of wax: heavy skull that runs down into a long jaw, cheeks sunk in, hardly a chin
    B_eye = []
    for s, c in ((-1, 848), (1, 962)):
        h = -smin(-h, elli(X, Y, Z, e(916+s*88, 1324, 78), (34, 74, 50)), 42); h = -smin(-h, elli(X, Y, Z, e(916+s*120, 1132, 60), (32, 60, 44)), 36); h = -smin(-h, elli(X, Y, Z, e(916+s*60, 1376, 92), (22, 40, 26)), 24)                    # cheeks, temples and jaw sunk in
        h = smin(h, cap(X, Y, Z, e(918+s*17, 1141, 101), e(918+s*88, 1176, 66), 9, 6), 26)          # brows, inner ends drawn up in fear
        dx, dy = X-(c-918), Y-30.; ca, sa = math.cos(math.radians(15)), math.sin(math.radians(15)); a_, b_ = s*dx*ca-dy*sa, s*dx*sa+dy*ca; rr_ = np.sqrt((a_/37.)**2+(b_/(17.*(1-.30*np.clip(a_/40., -1, 1)**2)))**2); h = h+26.*sm(1.50, .25, rr_)*sm(5, 45, Z); B_eye.append((c-918, 30., s))       # Munch's eyes: dark hollows, 2.2 times as wide as high, hanging outwards, soft edge, no eyeball
        h = h+1.8*seg2((918+s*74, 1262), (918+s*54, 1372), 9)                                     # one soft furrow where the hand pushes the cheek
    h = h+(.8*np.sin(X*.071+1)*np.sin(Y*.058)*np.sin(Z*.05+2))*sm(0, 40, Z)                   # uneven bone
    h = smin(h, elli(X, Y, Z, e(911, 1220, 103), (10, 36, 14)), 17)
    for c in (900, 923): h = -smin(-h, elli(X, Y, Z, e(c, 1243, 110), (3.8, 9.0, 26)), 3)
    mx, my = X-e(912, 0)[0], Y-e(0, 1310)[1]; th_ = np.arctan2(my/40, mx/22); m = np.sqrt((mx/22)**2+(my/40)**2)*(1+.035*np.sin(th_*3+.7)+.02*np.sin(th_*7+2)); rl = 5.2-1.5*np.sin(th_)+.55*np.cos(th_*26+2*np.sin(th_*3)); lip = np.sqrt(((m-1)*24)**2+((Z-97+3.*np.cos(th_*2))*1.)**2)-rl; h = smin(h, lip, 10); h = -smin(-h, np.maximum((m-1)*22, -14-Z), 4)     # thin dry lips, torn wide
    H = 9e9                                                                                       # long bony hands pressed against the skull
    for s, W, K, tips, th in ((-1, (797, 1476, 54), (806, 1364, 58), [((820, 1318, 76), (812, 1192, 66), (834, 1112, 66)), ((808, 1312, 58), (796, 1172, 42), (829, 1076, 38)), ((800, 1322, 36), (787, 1184, 16), (814, 1094, 10)), ((796, 1340, 14), (784, 1222, -10), (799, 1150, -16))], ((828, 1392, 80), (858, 1336, 88), (871, 1284, 86))),
                              (1, (1045, 1471, 54), (1030, 1362, 58), [((1014, 1316, 76), (1022, 1196, 66), (1001, 1116, 66)), ((1026, 1310, 58), (1038, 1178, 42), (1008, 1086, 38)), ((1034, 1322, 36), (1049, 1190, 16), (1024, 1104, 10)), ((1038, 1342, 14), (1053, 1230, -10), (1040, 1160, -16))], ((1008, 1390, 80), (972, 1338, 88), (957, 1290, 86)))):
        W_, K_ = np.array(e(*W), float), np.array(e(*K), float); far = RC.T@(RC@W_*.45+.55*np.array(e(*((664, 1668, 62) if s < 0 else (1142, 1668, 62)))))
        g = smin(cap(X, Y, Z, W_, K_, 15.5, 20), cap(X, Y, Z, far, W_, 21, 15), 16); g = smin(g, elli(X, Y, Z, W_+np.array([s*13, -12, 6]), (8, 11, 8)), 10)
        for n_, (a, b, c) in enumerate(tips):                                                      # bones, swollen joints, wrinkles over them, tendons, a nail
            A_, B_, C_ = (np.array(e(*q_), float) for q_ in (a, b, c)); r0 = (9.6, 9.4, 8.8, 7.6)[n_]; C_ = C_+np.array([-s*5., 0, 4.]); out_ = np.array([s*.80, 0, .60]); D_ = B_+(C_-B_)*.54+out_*6.
            f_ = smin(cap(X, Y, Z, A_, B_, r0, r0*.86), smin(cap(X, Y, Z, B_, D_, r0*.86, r0*.74), cap(X, Y, Z, D_, C_, r0*.74, r0*.60), 3), 3); d_ = P.unit(C_-D_)
            for J, rj in ((B_+out_*.6, r0*.95), (D_, r0*.80), (A_+out_*1.5, r0*1.08)): f_ = smin(f_, elli(X, Y, Z, tuple(J), (rj, rj*1.3, rj)), 7); tj = (X-J[0])*d_[0]+(Y-J[1])*d_[1]+(Z-J[2])*d_[2]; f_ = f_+0*tj
            o_ = P.unit(out_-d_*float(out_@d_)); w_ = np.cross(d_, o_); nc = C_-d_*3.0+o_*r0*.52; p_ = [X-nc[0], Y-nc[1], Z-nc[2]]; al_, aw_, ao_ = (sum(q_*k_ for q_, k_ in zip(p_, v_)) for v_ in (d_, w_, o_)); nail = (np.sqrt((al_/8.2)**2+(aw_/4.7)**2+((ao_+aw_*aw_*.06)/1.9)**2)-1)*1.9
            M_ = W_*.55+K_*.45; g = smin(g, cap(X, Y, Z, tuple(M_+(A_-K_)*.35), tuple(A_), 13, 10.6), 10); g = smin(g, cap(X, Y, Z, tuple(W_+out_*11+(A_-K_)*.2), tuple(A_+out_*5), 2.0, 2.6), 10); g = smin(g, f_, 5)
        t0, t1, t2 = (np.array(e(*q_), float) for q_ in th); g = smin(g, smin(cap(X, Y, Z, t0, t1, 12.5, 9.5), cap(X, Y, Z, t1, t2, 9.8, 6.8), 4), 9); H = np.minimum(H, g)
    HA_ = H-h; h = smin(h, H, 2.4); h = smin(h, cap(X, Y, Z, e(918, 1396, -12), e(916, 1535, -92), 38, 48), 30)
    for s in (-1, 1): h = smin(h, cap(X, Y, Z, e(918+s*30, 1420, 14), e(918+s*13, 1535, -36), 2.2, 3), 18)   # sinews of the neck
    O_ = np.array((-200, -372, -150)); v, f = tris(h.astype(np.float32), tuple(O_), st); cav = gaussian_filter(h.astype(np.float32), 14/st)-h; ii = np.clip(((v-O_)/st).round().astype(int), 0, np.array(h.shape)-1); cv = cav[ii[:, 0], ii[:, 1], ii[:, 2]]; cv = np.clip(-(cv-np.percentile(cv, 50))/(np.percentile(cv, 98)-np.percentile(cv, 50)), 0, 1)
    eye = np.zeros(len(v)); er = np.zeros(len(v))
    for cx_, cy_, s_ in B_eye:                                                                    # eye = depth of the hollow 0..1, er = dull glimmer at its lower edge
        dx, dy = v[:, 0]-cx_, v[:, 1]-cy_; ca, sa = math.cos(math.radians(15)), math.sin(math.radians(15)); a_, b_ = s_*dx*ca-dy*sa, s_*dx*sa+dy*ca; k_ = v[:, 2] > 20; eye = np.maximum(eye, sm(1.30, .50, np.sqrt((a_/37.)**2+(b_/17.)**2))*k_); er = np.maximum(er, np.exp(-((a_+3)/10.)**2-((b_+7.5)/2.8)**2)*k_)
    d = np.sqrt(((v[:, 0]+6)/21)**2+((v[:, 1]+85)/39)**2); mo = np.maximum(sm(1.18, 1.05, d)*sm(97, 84, v[:, 2]), sm(1.6, 1.4, d)*sm(68, 56, v[:, 2]))*(v[:, 2] > -40); savez('cache_np/fig_head.npz', v=v*PX, f=f, eye=eye.astype(np.float32), er=er.astype(np.float32), mouth=mo.astype(np.float32), cav=cv.astype(np.float32), hand=sm(3., -3., np.broadcast_to(HA_, h.shape)[ii[:, 0], ii[:, 1], ii[:, 2]]).astype(np.float32))
    st = (9., 6., 4.)[q]; x, y, z = ax(-345, 315, st), ax(-1420, 40, st), ax(-190, 190, st); X, Y, Z = np.meshgrid(x, y, z, indexing='ij', sparse=True)   # the black coat
    cx = np.interp(-Y+0, [150, 300, 500, 700, 950, 1400], [0, -28, -36, -70, -100, -60]).astype(np.float32); ra = np.interp(-Y, [120, 190, 260, 420, 520, 700, 950, 1400], [40, 92, 146, 158, 142, 118, 112, 150]).astype(np.float32)
    b = np.sqrt((X-cx)**2+((Z+20)*1.45)**2)-ra; b = np.maximum(b*.8, Y+105)
    an = np.arctan2(Z+20, X-cx); dn = sm(-160, -620, Y); w_ = np.sin(Y*.0085)*.9+np.sin(Y*.021+1.3)*.35                          # long heavy folds that hang from the shoulders and twist, creases at waist and elbow
    b = b-(np.abs(np.sin(an*4.5+w_+.6*np.sin(an*2)))**.7*15-7)*dn-(np.abs(np.sin(an*11+w_*2.2+2))**1.5*4.5)*dn
    for py, am in ((1705, 9.), (1745, 7.), (1800, 6.), (1600, 5.)): b = b+am*np.exp(-((Y-(1225-py)-14*np.sin(an*2.3+py)-X*.10)/9.)**2)
    for s, W, El, Sh in ((-1, (803, 1478, 52), (664, 1676, 62), (772, 1440, -30)), (1, (1051, 1473, 52), (1142, 1676, 62), (1034, 1440, -30))):
        w_ = RC@np.array(e(*W)); el_ = np.array(e(*El)); d_ = P.unit(el_-w_); a_ = w_-d_*30; px_ = [X-a_[0], Y-a_[1], Z-a_[2]]; t_ = sum(c*k for c, k in zip(px_, d_)); rr = np.sqrt(np.maximum(sum(c*c for c in px_)-t_**2, 0)); aw = np.arctan2(px_[2], px_[0]); cone = np.maximum(np.abs(rr-(37+t_*.10+2.2*np.sin(aw*5+t_*.05)))-5.2, np.abs(t_-30)-30)       # open cuff, folds of the sleeve
        cr = 5.*np.abs(np.sin(t_*.055+aw*1.5+s))**.8*sm(20, 80, t_)*sm(330, 230, t_)
        sl = smin(cap(X, Y, Z, tuple(a_+d_*46), tuple(el_), 37, 54), cap(X, Y, Z, tuple(el_), e(*Sh), 54, 50), 24)+cr-2; b = smin(b, smin(sl, cone, 7), 18)
    n0_, n1_ = RC@np.array(e(918, 1430, -30)), RC@np.array(e(916, 1535, -92)); dn_ = P.unit(n1_-n0_); px_ = [X-n0_[0], Y-n0_[1], Z-n0_[2]]; tn = sum(c*k for c, k in zip(px_, dn_)); rr = np.sqrt(np.maximum(sum(c*c for c in px_)-tn**2, 0)); aw = np.arctan2(px_[2], px_[0])                      # soft collar round the neck
    co_ = np.maximum(np.abs(rr-(62+tn*.34+3*np.sin(aw*3+1)+1.6*np.sin(aw*8)))-6., np.abs(tn-34-5*np.sin(aw*2))-30); b = smin(b, co_, 12)
    v, f = tris(b.astype(np.float32), (-345, -1420, -190), st); savez('cache_np/fig_coat.npz', v=v*PX, f=f); print('fig', len(v))
def dark(q=1):
    """the two friends who walk on: long coats, one top hat, one bowler. Metres, feet at 0, z up, walking towards +y"""
    st = .012; ax = lambda a, b: np.arange(a, b, st, np.float32); X, Y, Z = np.meshgrid(ax(-.46, .46), ax(-.42, .42), ax(-.03, 2.06), indexing='ij', sparse=True)
    for k, (stp, lean, hat) in enumerate(((.17, .03, 1), (-.13, -.02, 0))):
        yy = Y-lean*(Z-1.); w = np.interp(Z, [.30, .6, .95, 1.12, 1.35, 1.47, 1.56], [.285, .262, .215, .188, .225, .175, .05]).astype(np.float32); an = np.arctan2(yy, X); fold = (.012*np.sin(an*9+2*np.sin(Z*4)+k)+.010*np.sin(an*17+k*2+Z*3))*sm(1.05, .45, Z); b = np.sqrt(X**2+(yy*1.45)**2)-w-fold; b = np.maximum(b*.75, .32+.03*np.sin(an*3)-Z)
        for s_, o in ((-1, stp), (1, -stp)):
            b = smin(b, np.maximum(cap(X, yy, Z, (s_*.095, 0, .85), (s_*.10, o, .10), .085, .060), -Z-.02), .02); b = smin(b, elli(X, yy, Z, (s_*.105, o+.05, .045), (.052, .135, .05)), .02)
            b = smin(b, smin(cap(X, yy, Z, (s_*.215, 0, 1.42), (s_*.285, -o*.35, 1.12), .078, .062), cap(X, yy, Z, (s_*.285, -o*.35, 1.12), (s_*.262, -o*.75+.03, .86), .062, .050), .02), .03)
        b = smin(b, cap(X, yy, Z, (0, 0, 1.5), (0, .01, 1.62), .062, .056), .03); b = smin(b, elli(X, yy, Z, (0, .015, 1.70), (.078, .098, .118)), .02); rr = np.sqrt(X**2+(yy-.01)**2)
        if hat: b = np.minimum(b, np.maximum(rr-(.098+.05*(Z-1.86)**2*8), np.abs(Z-1.865)-.105)-.004); b = np.minimum(b, np.maximum(rr-.165, np.abs(Z-1.765-.35*X**2)-.007)-.004)
        else: b = np.minimum(b, np.maximum(elli(X, yy, Z, (0, .01, 1.775), (.105, .118, .125)), 1.765-Z)); b = np.minimum(b, np.maximum(rr-.150, np.abs(Z-1.768-.5*X**2)-.007)-.004)
        b = np.broadcast_to(b, (X.shape[0], Y.shape[1], Z.shape[2])); v, f = tris(gaussian_filter(b.astype(np.float32), .7), (-.46, -.42, -.03), st); savez('cache_np/dark_%d.npz' % k, v=v, f=f); print('dark', k, len(v))
# ------------------------------------------------------------------ the face landscape on a screen-space grid of the hero frame
MO = (0., .845); MA, MB = .056, .092; EY = (.105, .545, .065, .054); ET = .22; _EYE = {}
def face_sdf(X, Y, w):
    ell = lambda cx, cy, a, b: (np.sqrt(((X-cx)/a)**2+((Y-cy)/b)**2)-1)*min(a, b)
    def c2(p, q, r0, r1): d = np.array(q)-np.array(p); t = np.clip(((X-p[0])*d[0]+(Y-p[1])*d[1])/(d@d), 0, 1); return np.hypot(X-p[0]-t*d[0], Y-p[1]-t*d[1])-(r0+(r1-r0)*t)
    def alm(s, e_, a, b): dx, dy = (X-s*e_[0])*s, Y-e_[1]; c_ = math.sqrt(1-ET*ET); u, v = dx*c_+dy*ET, dy*c_-dx*ET; return (np.sqrt((u/a)**2+(v/(b*(1-.13*np.clip(u/a, -1, 1)**2)))**2)-1)*b        # Munch's eye: wide, hanging outwards
    head = smin(ell(0, .485, .236, .235), ell(0, .835, .134, .232), .115)+w; eyes = np.minimum(alm(-1, EY[:2], *EY[2:]), alm(1, EY[:2], *EY[2:]))+w*.4; nose = np.minimum(ell(-.017, .693, .0050, .0088), ell(.017, .693, .0050, .0088)); mouth = ell(*MO, MA, MB)
    hands = np.full(X.shape, 9.)
    for s in (-1, 1):
        hh = c2((s*.57, 1.78), (s*.264, .935), .088, .066)
        for (px, py), (qx, qy), r in (((.212, .92), (.270, .560), .0225), ((.248, .92), (.325, .522), .0240), ((.284, .93), (.381, .562), .0225), ((.320, .95), (.431, .660), .0200)): hh = smin(hh, c2((s*px, py), (s*qx, qy), r, r*.86), .0035)
        hands = np.minimum(hands, hh+w*.6+sm(1.02, 1.34, Y)*.105)                       # the wrists sink into the water
    return head, hands, eyes, nose, mouth
def erode(h, n, seed=1, inertia=.06, cap_=3.2, dep=.3, ero=.2, evap=.018, grav=4., life=70, rad=2):
    """water drops carve gullies; numba"""
    import numba as nb
    @nb.njit(cache=True, fastmath=True)
    def run(h, n, seed):
        np.random.seed(seed); H, W = h.shape; fl = np.zeros((H, W), np.float32); B = []
        for i in range(-rad, rad+1):
            for j in range(-rad, rad+1):
                d = math.sqrt(i*i+j*j)
                if d <= rad: B.append((i, j, 1-d/(rad+.5)))
        tw = 0.
        for q in B: tw += q[2]
        for k in range(n):
            x = np.random.random()*(W-8)+4; y = np.random.random()*(H-8)+4; dx = dy = 0.; v = 1.; w = 1.; sed = 0.
            for t in range(life):
                i, j = int(y), int(x); u, s = x-j, y-i; a, b, c, d = h[i, j], h[i, j+1], h[i+1, j], h[i+1, j+1]; gx = (b-a)*(1-s)+(d-c)*s; gy = (c-a)*(1-u)+(d-b)*u; z = a*(1-u)*(1-s)+b*u*(1-s)+c*(1-u)*s+d*u*s
                if z < -1.5: break
                dx = dx*inertia-gx*(1-inertia); dy = dy*inertia-gy*(1-inertia); l = math.sqrt(dx*dx+dy*dy)
                if l < 1e-7: break
                dx /= l; dy /= l; x += dx; y += dy
                if x < 4 or y < 4 or x > W-5 or y > H-5: break
                i2, j2 = int(y), int(x); u2, s2 = x-j2, y-i2; z2 = h[i2, j2]*(1-u2)*(1-s2)+h[i2, j2+1]*u2*(1-s2)+h[i2+1, j2]*(1-u2)*s2+h[i2+1, j2+1]*u2*s2; dz = z2-z; c0 = max(-dz, .01)*v*w*cap_
                if sed > c0 or dz > 0:
                    m = min(dz, sed) if dz > 0 else (sed-c0)*dep; sed -= m; h[i, j] += m*(1-u)*(1-s); h[i, j+1] += m*u*(1-s); h[i+1, j] += m*(1-u)*s; h[i+1, j+1] += m*u*s
                else:
                    m = min((c0-sed)*ero, -dz)
                    for q in B: h[i+q[0], j+q[1]] -= m*q[2]/tw
                    sed += m
                fl[i, j] += w; v = math.sqrt(max(0., v*v-dz*grav)); w *= 1-evap
        return h, fl
    return run(h.astype(np.float32).copy(), n, seed)
def to_screen(px, py):
    """ground point on the sea level -> hero picture coordinates"""
    d = np.stack([px-P.HERO[0], py-P.HERO[1], np.full(px.shape, -P.HF)], -1); z = -(d@P.HB[2]); k = 1.6*18/P.HLENS; return (d@P.HB[0])/z/k, .625-(d@P.HB[1])/z/k
def land_world(q=1):
    """the land in world space (regular grid), so that ridges and gullies have a true scale"""
    st = (2., 1., .55)[q]; x = np.arange(-420, 420, st)+P.HERO[0]; y = np.arange(-60, 860, st)+P.HERO[1]; Xw, Yw = np.meshgrid(x, y); rng = np.random.default_rng(4); H, W = Xw.shape; X, Y = to_screen(Xw, Yw)
    w = noise2(H, W, 70/st, rng, 6)*.0062; head, hands, eyes, nose, mouth = face_sdf(X, Y, w); rb_ = np.random.default_rng(91); eyes = eyes+noise2(H, W, 13/st, rb_, 2, .35)*.0056+np.maximum(noise2(H, W, 8/st, rb_, 2, .35)-.7, 0)*.011; _EYE.update(e=eyes, x=x, y=y, st=st); land = np.minimum(head, hands); sc = np.clip(np.hypot(np.hypot(Xw-P.HERO[0], Yw-P.HERO[1]), P.HF)/182., .7, 1.7)
    f1 = noise2(H, W, 60/st, rng, 7, .5); rid = 1-np.abs(noise2(H, W, 46/st, rng, 6, .5))*1.5; rid2 = 1-np.abs(noise2(H, W, 17/st, rng, 5, .5))*1.5
    hr = np.sqrt(np.clip(1-(1-np.clip(-hands/.021, 0, 1))**2, 0, 1)); h = 8*sm(.004, -.12, head)+3.8*sm(.001, -.014, head)+7.4*hr*(hands < 0)+3.*sm(-.02, -.06, hands); inl = sm(.004, -.035, land)*np.where(hands < head, .55, 1.)
    rid3 = 1-np.abs(noise2(H, W, 8/st, rng, 4, .55))*1.5; nm = sm(.105, .030, mouth); h = h+inl*(rid*1.75+rid2*.80+rid3*.30+f1*.9)*(1-.72*nm)+inl*.42*np.sin(land*250+f1*1.6+rid)*(hands > head);          # round the mouth smooth meadows (ribs there read as teeth), on the face terraces that follow its outline like brush strokes
    h = h+.5*sm(.040, .0, np.abs(eyes-.045))*(eyes > 0)*(1+.5*f1)+1.9*sm(.030, 0, np.abs(mouth-.018))*(1+.4*f1)+.25*sm(.012, 0, np.abs(nose-.006))+2.4*np.exp(-(X/.021)**2-((Y-.635)/.050)**2)*(head < 0); h = np.where(land > 0, -sm(0, .03, land)*8, h)*sc
    hole = np.minimum(eyes, nose*16.); lim = np.minimum(hole, mouth); bk = .7+hole*(92+900*np.maximum(hole, 0))*sc*(1+.22*f1+.20*rid2); h = np.where(hole < .075, smin(h, bk, 1.6), h)
    he, fl = erode(h/st, int(W*H*(.55, .55, .5)[q])); he = gaussian_filter(he*st, .45); kh = np.where((hands < 0) & (hands < head), .62, np.maximum(np.maximum(.20, .82*nm), .70*sm(.060, .012, eyes))); he = he*(1-kh)+h*kh; he = np.where(land < -.003, np.maximum(he, (.5+18*np.clip(-land-.003, 0, .1)+f1*.5*sm(-.003, -.02, land))*sc), he); he = np.where(land > .0012, np.minimum(he, -.7-np.minimum(land, .03)*220), he); he = np.where(hole < .004, np.minimum(he, -.6+hole*260*sc), he); fl = np.log1p(gaussian_filter(fl, .7)); print('erosion', H, W, he.min(), he.max(), fl.max()); return x, y, he, fl/fl.max()
def open_off(X, Y):
    """how far a ground point (hero picture coordinates) moves when the mouth opens"""
    r = np.sqrt(((X-MO[0])/MA)**2+((Y-MO[1])/MB)**2); th = np.arctan2((Y-MO[1])/MB, (X-MO[0])/MA); k = np.where(r < 1, 1, np.exp(-np.maximum(0, r-1)/.95)); return P.face_ground(X+np.cos(th)*.030*k, Y+np.sin(th)*.052*k+.012*k)-P.face_ground(X, Y)
def face(q=1):
    from scipy.ndimage import map_coordinates
    nx, ny = ((560, 480), (1100, 940), (1900, 1560))[q]; rng = np.random.default_rng(5); Xs = np.linspace(-1.0, 1.0, nx); Ys = np.linspace(.105, 1.68, ny); X, Y = np.meshgrid(Xs, Ys); wx, wy, hw, fw = land_world(q); G = P.face_ground(X, Y); st = wx[1]-wx[0]
    co = [(G[..., 1]-wy[0])/st, (G[..., 0]-wx[0])/st]; h = map_coordinates(hw, co, order=1, mode='constant', cval=-8.); flow = map_coordinates(fw, co, order=1, mode='constant', cval=0.)
    head, hands, eyes, nose, mouth = face_sdf(X, Y, 0.); land = np.minimum(head, hands); hole = np.minimum(eyes, nose)
    r = np.sqrt(((X-MO[0])/MA)**2+((Y-MO[1])/MB)**2); th = np.arctan2((Y-MO[1])/MB, (X-MO[0])/MA)                     # the mouth opens: everything near it is pushed outward
    k = np.where(r < 1, 1, np.exp(-np.maximum(0, r-1)/.95)); dx, dy = np.cos(th)*.030*k, np.sin(th)*.052*k+.012*k; Go = P.face_ground(X+dx, Y+dy)
    V = G.copy(); V[..., 2] = P.ZF+h; op = Go-G; keep = r > 1.0; F = quads(ny, nx); F = F[keep.reshape(-1)[F].all(1)]
    LV, LF, LE = [], [], []; k = 192; co_ = lambda q_: map_coordinates(_EYE['e'], [(q_[:, 1]-_EYE['y'][0])/_EYE['st'], (q_[:, 0]-_EYE['x'][0])/_EYE['st']], order=1); ta = np.linspace(0, 2*np.pi, k, endpoint=False)                                     # the black lakes: two eyes, two nostrils
    for cx, cy, a_, b_, tl in ((-EY[0], EY[1], EY[2]*1.20, EY[3]*1.22, -ET), (EY[0], EY[1], EY[2]*1.20, EY[3]*1.22, ET), (-.017, .693, .0062, .0100, 0), (.017, .693, .0062, .0100, 0)):
        for j, rr in enumerate(np.linspace(1, .012, 40)): u_, v_ = np.cos(ta)*a_*rr, np.sin(ta)*b_*rr; c_ = math.sqrt(1-tl*tl); q_ = P.face_ground(cx+u_*c_-v_*tl, cy+u_*tl+v_*c_); q_[:, 2] = P.ZF+.32; LV.append(q_); LE.append(np.stack([u_/EY[3], v_/EY[3], np.clip(1+co_(q_)/EY[3], 0, 1.5)], 1)*(a_ > .03)); LF += [] if j == 0 else [quads(2, k, True)+(len(LV)-2)*k]
    lv_ = np.concatenate(LV); savez('cache_np/lakes.npz', eu=np.concatenate(LE).astype(np.float32), open=open_off(*to_screen(lv_[:, 0], lv_[:, 1])).astype(np.float32), v=lv_.astype(np.float32), f=np.concatenate(LF).astype(np.int32))
    from scipy.ndimage import distance_transform_edt as edt; ln = hw > .1; hl = to_screen(*np.meshgrid(wx, wy)); hm = face_sdf(hl[0], hl[1], 0.)[4]; ln |= (hm < .004); dd = np.where(ln, -edt(ln), edt(~ln))*st; np.save('tex/shore.npy', gaussian_filter(np.clip(dd, -30, 120), .8).astype(np.float16)); np.save('tex/shore_box.npy', np.array([wx[0]-st/2, wx[-1]+st/2, wy[0]-st/2, wy[-1]+st/2]))
    gy, gx = np.gradient(hw, st); L = np.array([-.80, .10, .36]); L = L/np.linalg.norm(L); n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); shd = map_coordinates(np.clip(n@L, 0, 1), co, order=1, mode='constant', cval=.3)
    from PIL import Image; c = np.where((h > 0)[..., None], np.array([.80, .62, .42])*(.10+shd[..., None])*(1-.5*flow[..., None]), np.array([.03, .06, .12])); c[(hole < 0) | (mouth < 0)] = .01; Image.fromarray((np.clip(c, 0, 1)**(1/2.2)*255).astype('uint8')).crop((int(nx*.25), 0, int(nx*.75), ny)).resize((864, int(864*(1.68-.105)))).save('work/face_land.png')
    savez('cache_np/face.npz', v=V.reshape(-1, 3).astype(np.float32), f=F.astype(np.int32), open=op.reshape(-1, 3).astype(np.float32), flow=flow.ravel().astype(np.float32), land=land.ravel().astype(np.float32), hole=hole.ravel().astype(np.float32), mouth=mouth.ravel().astype(np.float32), uv=np.stack([X, Y], -1).reshape(-1, 2).astype(np.float32), nx=nx, ny=ny); print('face', V.shape, len(F), h.min(), h.max())
    na, nd = 512, 90; a = np.linspace(0, 2*np.pi, na, endpoint=False); t = np.linspace(0, 1, nd)**1.2; T = []; O = []                          # the throat
    def ring(mx, my, cx=0., cy=0.): return P.face_ground(MO[0]+cx+np.cos(a)*mx, MO[1]+cy+np.sin(a)*my)
    def both(s): X_, Y_ = MO[0]+np.cos(a)*MA*s, MO[1]+np.sin(a)*MB*s; G_ = P.face_ground(X_, Y_); return G_, G_+open_off(X_, Y_)
    ce = P.MC+np.array([0, 1., 0]); bot = np.stack([ce[0]+np.cos(a)*36, ce[1]-np.sin(a)*42, 0*a], 1)
    def lip(sx):                                                                                 # height of the land on an ellipse round the mouth
        q_ = P.face_ground(MO[0]+np.cos(a)*MA*sx, MO[1]+np.sin(a)*MB*sx); return np.maximum(gaussian_filter(map_coordinates(hw, [(q_[:, 1]-wy[0])/st, (q_[:, 0]-wx[0])/st], order=1), 1., mode='wrap'), .8)
    RK = []
    for sx, k_, dz, rk in ((1.15, 1., -1.8, 1), (1.095, 1., .35, 1), (1.055, 1., 1.25, 1), (1.022, 1., .95, 1), (1.0, .70, 0, 1), (.985, .42, 0, 1), (.965, .18, 0, 1), (.955, 0., -1., .8), (.95, 0, -4., .4)):
        lz = lip(max(sx, 1.03))*k_+dz
        for src, dst in zip(both(sx), (T, O)): R_ = src.copy(); R_[:, 2] = P.ZF+lz; dst.append(R_)
        RK.append(rk)
    n0 = len(T); t = np.linspace(0, 1, nd)
    for ti in t:
        k = sm(0, .55, ti); z = P.ZF-7-ti*(P.GDEPTH+40)
        for src, dst in zip(both(.95), (T, O)): R_ = src*(1-k)+bot*k; R_[:, 2] = z; dst.append(R_)
        RK.append(max(0, .25-ti*8))
    T, O, RK = np.array(T), np.array(O), np.array(RK, float); t = np.r_[np.linspace(0, .02, n0), .02+t*.98]
    ix = np.r_[np.linspace(0, 2, 8, endpoint=False), np.linspace(2, n0+5, 64, endpoint=False), np.arange(n0+5, len(T))]; i0 = np.minimum(ix.astype(int), len(T)-2); fr_ = ix-i0; mixr = lambda Q: Q[i0]*(1-fr_).reshape(-1, *[1]*(Q.ndim-1))+Q[i0+1]*fr_.reshape(-1, *[1]*(Q.ndim-1)); T, O, RK, t = mixr(T), mixr(O), mixr(RK), mixr(t); nd = len(T)      # fine rows on the lip, then broken rock instead of a smooth ring
    rg__ = np.random.default_rng(77); pad = 64; wr = lambda n: n[:, :na]*(w_ := np.clip(np.arange(na)/pad, 0, 1))[None]+n[:, na:na+pad].repeat(1, 1)[:, np.minimum(np.arange(na), pad-1)]*(1-w_)[None]
    big, mid = wr(noise2(nd, na+pad, 34, rg__, o=4)), wr(noise2(nd, na+pad, 9, rg__, o=4)); big, mid = (big-big.mean())/big.std(), (mid-mid.mean())/mid.std(); led = np.abs(mid)**.7*np.sign(mid); w_r = (np.clip((ix-2.2)/1.4, 0, 1)*np.clip((n0+7-ix)/5, 0, 1))[:, None]
    ctr = T.mean(1, keepdims=True); dr_ = T-ctr; dr_[..., 2] = 0; dr_ /= np.linalg.norm(dr_, axis=-1, keepdims=True)+1e-6; dsp = dr_*((big*.9+led*.55)*w_r)[..., None]; dsp[..., 2] = (big*.35+led*.40)*w_r; T = T+dsp; O = O+dsp
    ln_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(gaussian_filter(T, (0, 6, 0), mode='wrap'), axis=0), axis=-1).mean(1))]; savez('cache_np/throat.npz', len=np.repeat(ln_, na).astype(np.float32), v=T.reshape(-1, 3).astype(np.float32), f=quads(nd, na, True).astype(np.int32), open=(O-T).reshape(-1, 3).astype(np.float32), t=np.repeat(t, na).astype(np.float32), a=np.tile(a, nd).astype(np.float32), rock=np.repeat(RK, na).astype(np.float32))
# ------------------------------------------------------------------ hills and headland of the match, polar round the match camera
def unproj(px, py, z=0.):
    d = P.ray(px, py); o = P.EYEPOS; return o+d*((z-o[2])/d[2])
def hills(q=1):
    na, nr = ((500, 300), (1000, 600), (1800, 1000))[q]; rng = np.random.default_rng(9); az = np.radians(np.linspace(-75, 115, na)); r = 24*(4200/24)**np.linspace(0, 1, nr); Az, Rr = np.meshgrid(az, r); f1, f2 = noise2(nr, na, na/9, rng, 7), noise2(nr, na, na/40, rng, 6)
    pts = [unproj(*p) for p in ((1090, 1560), (1070, 1450), (1052, 1300), (1062, 1180), (1120, 1040), (1230, 930), (1420, 850), (1600, 800))]; rs = np.array([np.hypot(p[0], p[1]) for p in pts]); as_ = np.array([np.arctan2(p[0], p[1]) for p in pts])
    shore = np.interp(Rr, rs, as_)+np.where(Rr < rs[0], (rs[0]-Rr)*.02, 0); d = (Az-shore)*Rr; near = np.where(d > 0, (66*(1-np.exp(-d/75))+sm(0, 6, d)*2)*(1+.16*noise2(nr, na, na/16, rng, 6)*sm(4, 40, d))+1.1*np.sin(d*.55+3*f1)*sm(5, 30, d), -6)*sm(620, 330, Rr)
    prof = np.interp(np.degrees(Az), [-75, -40, 0, 3, 14, 24, 32, 40, 48, 56, 80, 115], [130, 120, 95, 88, 74, 40, 52, 95, 140, 150, 170, 190])
    far = prof*(sm(700, 1250, Rr)*sm(3600, 1500, Rr))*(1+.18*f1)-6*sm(900, 700, Rr); g1 = 1-np.abs(noise2(nr, na, na/52, rng, 6, .55))*1.4; g2 = 1-np.abs(noise2(nr, na, na/150, rng, 5, .55))*1.4; te = d*.105+.9*f1; te = (te-np.floor(te)); near = np.where((d > 0) & (near > 0), near*(1+.10*g1)+(g1*3.4+g2*1.2)*sm(2, 26, d)+(sm(0, .22, te)-te)*3.2*sm(6, 24, d), near); p = [unproj(*q_) for q_ in ((860, 800), (1010, 772), (1200, 745), (1500, 735))]
    sp = np.full(Rr.shape, 1e9); Xw, Yw = np.sin(Az)*Rr, np.cos(Az)*Rr
    for u, v in zip(p, p[1:]): d_ = v-u; t = np.clip(((Xw-u[0])*d_[0]+(Yw-u[1])*d_[1])/(d_[0]**2+d_[1]**2), 0, 1); sp = np.minimum(sp, np.hypot(Xw-u[0]-t*d_[0], Yw-u[1]-t*d_[1]))
    wsp = np.interp(np.degrees(Az), [28, 34, 48], [16, 45, 70]); spit = 13*sm(1, .25, sp/wsp)*(1+.3*f1)-3; h = np.maximum(np.maximum(near*(1+.10*f1), far), spit); land = h > -.5; h = h+np.where(land, f2*.012*np.minimum(Rr, 700)*sm(0, 12, h), 0)
    V = np.stack([Xw, Yw, h], -1); savez('cache_np/hills.npz', d=np.clip(d, 0, 400).ravel().astype(np.float32), near=((near >= far)*sm(0, 3, near)*sm(700, 380, Rr)).ravel().astype(np.float32), v=V.reshape(-1, 3).astype(np.float32), f=quads(nr, na)[:, ::-1].astype(np.int32)); print('hills', V.shape, h.max())
# ------------------------------------------------------------------ trees: x, y, z, height, turn, variant
def trees(q=1):
    from scipy.ndimage import map_coordinates; rng = np.random.default_rng(21); na, nr = ((500, 300), (1000, 600), (1800, 1000))[q]; z = np.load('cache_np/hills.npz')['v'].reshape(nr, na, 3); H = z[..., 2]; out = []
    dens = noise2(nr, na, na/22, rng, 5); R = np.hypot(z[..., 0], z[..., 1]); sl = np.hypot(np.gradient(H, axis=0)/np.maximum(1e-3, np.gradient(R, axis=0)), np.gradient(H, axis=1)/np.maximum(1e-3, R*np.radians(190)/na)); s = lambda A_, i, j: map_coordinates(A_, [i, j], order=1)
    def scatter(n, r0, r1, hmin, hmax, size, dmin, smax=1.3):
        lr = np.log(r1/24)/np.log(4200/24)*(nr-1), np.log(r0/24)/np.log(4200/24)*(nr-1); r = np.sqrt(rng.uniform(r0*r0, r1*r1, n)); i = np.log(r/24)/np.log(4200/24)*(nr-1); j = rng.uniform(0, na-1.01, n); h = s(H, i, j); ok = (h > hmin) & (h < hmax) & (s(dens, i, j) > dmin) & (s(sl, i, j) < smax); i, j, h = i[ok], j[ok], h[ok]; x, y = s(z[..., 0], i, j), s(z[..., 1], i, j); k = len(x)
        out.append(np.stack([x, y, h-.3, rng.uniform(*size, k)*(.8+.4*rng.random(k)), rng.uniform(0, 6.283, k), rng.integers(0, 5, k)], 1))
    scatter(52000, 620, 2300, 1.5, 400, (13, 24), -.25); scatter(2600, 62, 520, 13, 400, (9, 19), .05); scatter(9000, 240, 760, 1.2, 40, (6, 13), -.1); d_ = np.load('cache_np/hills.npz')['d'].reshape(nr, na); n = 260000; r = 26*(520/26)**rng.random(n); i = np.log(r/24)/np.log(4200/24)*(nr-1); j = rng.uniform(0, na-1.01, n); h = s(H, i, j); dd = s(d_, i, j); f1_ = s(dens, i, j); row = np.abs(((dd*.105+.35*f1_) % 1)-.5); ok = (h > 2.2) & (dd > 5) & (dd < 390) & (row < .13+.10*f1_) & (s(sl, i, j) < 1.7) & (rng.random(n) < .5*np.clip(r/120, .16, 1)); i, j, h, r, dd = i[ok], j[ok], h[ok], r[ok], dd[ok]; k = len(h)
    out.append(np.stack([s(z[..., 0], i, j), s(z[..., 1], i, j), h-.25, rng.uniform(1.6, 3.6, k)*(1+(rng.random(k) < .10)*1.6)*np.clip(dd/40, .55, 1.25), rng.uniform(0, 6.283, k), rng.integers(0, 5, k)], 1)); T = np.concatenate(out); np.save('cache_np/trees.npy', T.astype(np.float32)); print('trees', len(T), [len(o) for o in out])
    wx, wy, hw, fw = land_world(q); st = wx[1]-wx[0]; n = 2600000; X, Y = rng.uniform(-.66, .66, n), rng.uniform(.27, 1.55, n); G = P.face_ground(X, Y); co = [(G[:, 1]-wy[0])/st, (G[:, 0]-wx[0])/st]; m = lambda A_: map_coordinates(A_, co, order=1, mode='constant', cval=-9); gy, gx = np.gradient(hw, st); d1 = noise2(*hw.shape, 26/st, rng, 6)
    h, fl, sl, dn = m(hw), m(fw), m(np.hypot(gx, gy)), m(d1); p = (sm(.40, .75, fl)*.35+sm(.10, .80, dn)*1.0)*sm(13., 4., h)*sm(1.1, .6, sl)*(h > 1.1)*.42; fs_ = face_sdf(X, Y, 0.); ok = (rng.random(n) < p) & (fs_[4] > .034) & (fs_[3] > .045) & (fs_[2] > .030) & (np.minimum(fs_[2], fs_[3]) > .004) & (np.minimum(fs_[0], fs_[1]) < -.002) & ((fs_[1] > 0) | (Y > .99) | (rng.random(n) < .06)); k = ok.sum(); far = np.clip(np.linalg.norm(G[ok]-P.HERO, axis=1)/182, .8, 2.2)
    F = np.stack([G[ok, 0], G[ok, 1], P.ZF+h[ok]-.05, rng.uniform(2.6, 5.2, k)*(.75+.5*rng.random(k))*far**.35, rng.uniform(0, 6.283, k), rng.integers(0, 5, k), *open_off(X[ok], Y[ok]).T], 1); np.save('cache_np/face_trees.npy', F.astype(np.float32)); print('face trees', k)
# ------------------------------------------------------------------ the sky comes down: whole bands from edge to edge, as curtains that fall on the hills, run down their slopes and out over the fjord
def pour(q=1):
    from scipy.ndimage import map_coordinates; na, nr = ((500, 300), (1000, 600), (1800, 1000))[q]; H = np.load('cache_np/hills.npz')['v'].reshape(nr, na, 3)[..., 2]
    hill = lambda az, r: np.maximum(map_coordinates(H, [np.log(r/24)/np.log(4200/24)*(nr-1), np.clip((np.degrees(az)+75)/190*(na-1), 0, na-1)], order=1), 0.)
    for k, (el, rt, rl, sd, re) in enumerate(((9.5, 1650., 1420., 3, 420.), (21., 1330., 1080., 5, 400.), (37., 860., 640., 8, 330.))):
        A, Ns = (520, 1050)[q > 0], 260; az = np.radians(np.linspace(-72, 100, A)); rng = np.random.default_rng(sd); wv = np.interp(np.arange(A), np.linspace(0, A-1, 24), rng.normal(size=24)); wv = gaussian_filter(wv, A/60); r1 = rl*(1+.035*wv); zt = np.tan(np.radians(el+1.2*wv))*rt+P.ZB; pts = []
        for i in range(A):
            fall = np.linspace(0, 1, 60)[:, None]; land = hill(np.full(1, az[i]), np.full(1, r1[i]))[0]+3; f_ = np.concatenate([rt+(r1[i]-rt)*fall**.8, zt[i]+(land-zt[i])*fall], 1); r = np.linspace(r1[i], re, 240); g_ = np.stack([r, hill(np.full(240, az[i]), r)+2.], 1); c = np.concatenate([f_, g_[1:]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; t = np.linspace(0, s[-1], Ns)
            rr, zz = np.interp(t, s, c[:, 0]), np.interp(t, s, c[:, 1]); tl_ = s[59]; pts.append(np.stack([np.sin(az[i])*rr, np.cos(az[i])*rr, gaussian_filter(zz, 2.), t, sm(tl_-12, tl_+30, t), np.interp(t, s, np.r_[np.zeros(60), g_[1:, 1]])], 1))
        V = np.array(pts); N_ = np.cross(np.gradient(V[..., :3], axis=1), np.gradient(V[..., :3], axis=0)); N_ = gaussian_filter(P.unit(N_), (2, 2, 0)); sg = np.sign(-(N_*V[..., :3]).sum(-1, keepdims=True)+.8*N_[..., 2:]*np.linalg.norm(V[..., :3], axis=-1, keepdims=True)); N_ = P.unit(N_*np.where(sg == 0, 1, sg)); u, w = np.meshgrid(np.linspace(0, 1, A), np.linspace(0, 1, Ns), indexing='ij')
        hh_ = V[..., 5]; rdg = np.clip((hh_-gaussian_filter(hh_, (A/40, 5)))/14., -1.5, 1.5)*V[..., 4]; savez('cache_np/pour_%d.npz' % k, q=np.stack([V[..., 4], rdg, hh_*0], -1).reshape(-1, 3).astype(np.float32), v=V[..., :3].reshape(-1, 3).astype(np.float32), f=quads(A, Ns).astype(np.int32), n=N_.reshape(-1, 3).astype(np.float32), len=V[..., 3].ravel().astype(np.float32), u=u.ravel().astype(np.float32), s=w.ravel().astype(np.float32), ns=Ns, na=A, landing=float(60/300)); print('pour', k, V.shape, 'fall share', (V[:, :, 3] < 0).mean())
# ------------------------------------------------------------------ real cloud bands over the face landscape, drawn in the hero picture, floating over the sea
def clouds(q=1):
    al = lambda x, y, h: P.HERO+(P.face_ground(x, y)-P.HERO)*((P.HF-h)/P.HF)[..., None]
    B = [([(-.85, .070), (-.45, .083), (-.10, .070), (.25, .088), (.60, .072), (.90, .080)], .016, 34, 0), ([(-.85, .118), (-.50, .102), (-.15, .124), (.20, .108), (.55, .126), (.90, .110)], .030, 30, 1), ([(-.85, .172), (-.52, .188), (-.20, .164), (.12, .170), (.45, .186), (.90, .168)], .030, 26, 2),
         ([(-.64, .20), (-.50, .27), (-.455, .38), (-.505, .54), (-.525, .74), (-.565, .95), (-.65, 1.32)], .055, 19, 3), ([(.62, .20), (.51, .27), (.460, .37), (.495, .53), (.53, .74), (.575, .96), (.67, 1.32)], .055, 19, 4), ([(-.85, .30), (-.62, .42), (-.57, .62), (-.61, .86), (-.72, 1.3)], .055, 16, 5), ([(.85, .29), (.63, .42), (.58, .60), (.62, .86), (.74, 1.3)], .055, 16, 6)]
    from scipy.interpolate import CubicSpline; Vs, Fs, D_, M_, C_, n0 = [], [], [], [], [], 0
    for pts, wd, alt, sd in B:
        p = np.array(pts); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; ns, nt = ((420, 60), (900, 110), (1500, 170))[q]; t = np.linspace(0, s[-1], ns); cs = CubicSpline(s, p); c = cs(t); d = cs(t, 1); d /= np.hypot(*d.T)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); u = np.linspace(-1.6, 1.6, nt); rng = np.random.default_rng(40+sd)
        wd = wd*(1.6 if sd > 2 else 1.25); asp = s[-1]/(3.2*wd); f1 = noise2(nt, ns, ns/(asp*.42), rng, 7, .55, (.33, 1)).T; f2 = noise2(nt, ns, ns/(asp*2.2), rng, 6, .58, (.5, 1)).T; T, U_ = np.meshgrid(t, u, indexing='ij'); D = (.80 if sd > 2 else .98)-np.abs(U_)**1.35*.95+f1*.66+f2*.30; W = wd*(1+.18*np.sin(T*9+sd)); X = c[:, None, 0]+n[:, None, 0]*U_*W; Y = np.maximum(c[:, None, 1]+n[:, None, 1]*U_*W, .063)
        G = al(X, Y, np.full(X.shape, float(alt))); sc = np.clip(np.linalg.norm(G-P.HERO, axis=-1)/182, .7, 4); G[..., 2] += np.sqrt(np.clip(D, 0, 1.6))*6.5*sc**.7*(1+.35*f2); Vs.append(G.reshape(-1, 3)); Fs.append(quads(ns, nt)+n0); n0 += ns*nt; D_.append(D.ravel()); M_.append((T/wd).ravel()); C_.append(U_.ravel())
    V, F, D = np.concatenate(Vs), np.concatenate(Fs), np.concatenate(D_); F = F[(D[F] > -.05).any(1)]; savez('cache_np/clouds.npz', v=V.astype(np.float32), f=F.astype(np.int32), dens=D.astype(np.float32), m=np.concatenate(M_).astype(np.float32), cy=np.concatenate(C_).astype(np.float32)); print('clouds', len(V), len(F))
# ------------------------------------------------------------------ the sky: bands traced from the scan, extended to the whole dome
TX_ = np.array([0, 50, 250, 450, 650, 850, 1050, 1250, 1450, 1630.])
LINES = np.array([[62, 62, 66, 76, 52, 50, 76, 70, 58, 60], [136, 134, 114, 112, 98, 104, 124, 114, 104, 104], [196, 192, 205, 228, 214, 200, 194, 214, 206, 230], [292, 292, 312, 358, 362, 350, 330, 302, 300, 320], [432, 430, 430, 448, 488, 480, 450, 402, 372, 400], [562, 560, 540, 560, 580, 580, 556, 500, 462, 480], [640, 636, 604, 620, 648, 640, 620, 570, 545, 532]], float)
def band(az, el):
    """(b, U) of a direction: b = band coordinate, 0 at the first line of the painting .. 6 at the hills, negative = further up; U = along the band in picture widths. Exact in the match view, bent round the rest of the dome"""
    d = np.stack([np.sin(az+P.YAW)*np.cos(el), np.cos(az+P.YAW)*np.cos(el), np.sin(el)], -1); B = P.basis(P.look(P.YAW, -P.PITCH), P.UPW); S = 1.2/1630; c = -(d@B[2]); ok = np.maximum(c, .25); x0, y0 = 820+(d@B[0])/ok/S, 1078-(d@B[1])/ok/S
    x1 = 820+az*1360; y1 = 690-np.degrees(el)*30.; k = sm(.80, .56, c); x = x0*(1-k)+x1*k; y = y0*(1-k)+y1*k; per = 1630.; u = np.abs((x+per) % (2*per)-per); L = [np.interp(u, TX_, gaussian_filter(np.interp(TX_, TX_, l), .5)) for l in LINES]
    b = np.zeros(y.shape, np.float32)
    for i in range(6): t = (y-L[i])/(L[i+1]-L[i]); b = np.where(t >= 0, i+np.clip(t, 0, 1), b)
    over = y < L[0]; b = np.where(over, (y-L[0])/(105.+np.clip(L[0]-y, 0, 2000)*.12), b); return np.where(y > L[6], 6+(y-L[6])/80., b).astype(np.float32), ((x-820)/1630).astype(np.float32)
_TILE = None
def fb(u, v, o=6, g=.5, seed=0, ridge=False):
    """tileable fractal noise at any coordinates, about -1..1"""
    import cv2; global _TILE; N = 1024
    if _TILE is None: r = np.random.default_rng(77).normal(size=(8, N//4, N//4)).astype(np.float32); _TILE = [np.pad(cv2.resize(np.pad(t, 4, 'wrap'), None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)[16:-16, 16:-16], 0, 'wrap') for t in r]; _TILE = [t/t.std() for t in _TILE]
    r = np.zeros(u.shape, np.float32); a = 1.; q = 4.
    for i in range(o):
        t = _TILE[(i+seed) % 8]; n = cv2.remap(t, ((u*q+.37*i+.11*seed) % N).astype(np.float32), ((v*q+.71*i+.23*seed) % N).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); r += a*(np.abs(n)*1.6-1.2 if ridge else n); a *= g; q *= 2.03
    return r*.55
def sky(q=1):
    W = (4096, 8192, 12288)[q]; H = W//4; az = ((np.arange(W)+.5)/W*2*np.pi-np.pi).astype(np.float32); el = (np.radians(93)*(1-(np.arange(H)+.5)/H)-np.radians(3)).astype(np.float32); k = lambda *a: np.array(a, np.float32); step = max(1, H//24); fb(np.zeros((2, 2), np.float32), np.zeros((2, 2), np.float32), 1)
    def part(y0):
        yy = np.arange(max(0, y0-8), min(H, y0+step+8)); Az, El = np.meshgrid(az, el[yy]); b, U = band(Az, np.maximum(El, -.02)); zz = sm(np.radians(38), np.radians(62), El); rz = (np.pi/2-El)*1.05; U = (U*(1-zz)+(rz*np.sin(Az)*1.5+3.)*zz).astype(np.float32); b = (b*(1-zz)+(-7.+rz*np.cos(Az)*7.5+np.sin(rz*np.sin(Az)*5.)*.9)*zz).astype(np.float32); w1 = fb(U*1.1, b*.5, 4, .5, 1); b = b+w1*.10+fb(U*4, b*1.2, 4, .5, 2)*.05; U2 = U+fb(U*2, b*1.3, 3, .5, 3)*.05
        b0 = b; b = np.where(b < -7.2, -7.2+np.abs((-7.2-b+5.) % 10.-5.), b).astype(np.float32); prof = np.interp(b, k(-8, -7.2, -6.2, -5.4, -4.6, -3.8, -3.0, -2.2, -1.5, -.9, -.45, 0, .2, .85, 1.1, 1.5, 1.8, 2.05, 2.25, 2.85, 3.1, 3.4, 3.7, 3.95, 4.12, 4.85, 5.05, 5.4, 6.3), k(.3, .8, .2, .9, .25, .85, .3, .95, .35, .15, .3, .55, .95, .9, .35, .12, .35, .6, 1., 1., .55, .3, .12, .35, .95, .98, .55, .28, .1))
        fib = fb(U2*3.0, b0*.9, 8, .60, 4); rol = fb(U2*2.4, b0*2.6, 6, .52, 5); puf = fb(U2*10, b0*1.1, 7, .60, 6); T = prof*1.15-.12+fib*.22+rol*.15+puf*.16; al = sm(.12, .78, T)
        d = max(1, int(.0045*W/6.28)); dn = np.roll(T, -d, 0); dn[-d:] = T[-d:]; lit = np.clip((T-dn)*3.2, -1, 1); l = np.clip(.50+lit*.45-.24*np.clip(T-.6, 0, 1)+rol*.12+fib*.06, 0, 1)
        stops = k(0, .22, .45, .62, .8, 1.); C = np.stack([np.interp(l, stops, c) for c in ((.085, .26, .66, .95, 1.20, 1.5), (.010, .016, .050, .15, .40, .80), (.016, .012, .010, .014, .050, .16))], -1)
        low = sm(4., 6.2, b); gap = np.interp(b, k(-3, 0, 1.2, 1.55, 2, 3.2, 3.6, 4, 5, 6.2), k(.45, .1, .2, .85, .2, .0, .6, .1, 0, 0)); hi = sm(-1.2, -2.6, b); gap = gap*(1-hi)+hi*sm(-.25, .55, np.sin(b0*3.1+w1*1.6)+fib*.5); bg = (k(.80, .27, .045)*(1-gap)[..., None]+(k(.20, .27, .27)*(1-hi)[..., None]+k(.175, .255, .31)*hi[..., None])*gap[..., None])*np.maximum(1+fib[..., None]*.42+puf[..., None]*.12*hi[..., None], .62); bg = bg*(1-low[..., None])+k(1.05, .40, .055)*(1+fib[..., None]*.25)*low[..., None]
        zen = sm(np.radians(24), np.radians(70), El)[..., None]; c = bg*(1-al[..., None])+C*al[..., None]; c = c*(1-.42*zen); back = sm(1.3, 2.7, np.abs(Az))[..., None]; c = c*(1-back)+c*back*k(.55, .50, .62)
        s0 = y0-yy[0]; return np.clip(c[s0:s0+min(step, H-y0)], 0, 4).astype(np.float16)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as ex: C = np.concatenate(list(ex.map(part, range(0, H, step))))
    n_ = W//28; k_ = .5*sm(n_, 0, np.arange(n_).astype(np.float32))[None, :, None]; L_, R_ = C[:, :n_].astype(np.float32), C[:, ::-1][:, :n_].astype(np.float32); C[:, :n_] = L_*(1-k_)+R_*k_; C[:, W-n_:] = (R_*(1-k_)+L_*k_)[:, ::-1]                       # no seam behind the lens
    np.save('tex/sky.npy', np.concatenate([C, np.ones((H, W, 1), np.float16)], -1)); print('sky', C.shape)
if __name__ == "__main__":
    a = sys.argv[1:] or ['all']; q = int(a[1]) if len(a) > 1 else 0; t = time.time()
    for n in ('fig', 'dark', 'face', 'hills', 'trees', 'pour', 'clouds', 'sky'):
        if a[0] in (n, 'all'): globals()[n](q); print(n, '%.0fs' % (time.time()-t))
