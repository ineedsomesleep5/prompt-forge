"""Hand poses for the archer. L = left fist on the stave, R = thumb draw on the string (thumb hooked in front of the string, index and middle locked over it).
Katana-like frame for both: Z = up along stave / string, wrist behind (+Y), target = -Y.  -> grasp.json entries L, R"""
import sys, json; sys.path.insert(0, 'work/ARCHER/hands'); from rig import *
import grasp as GR
d2r = np.pi / 180; rig = GR.rig; G = {}
def left():
    ab = (.0128, .0126, 2.9); t = dict(index=(46, 78, 40, 2), middle=(54, 86, 46, 0), ring=(62, 90, 48, 0), pinky=(66, 90, 50, 0)); best = None
    for c in ((.5, -.2, 0), (1.1, .5, 0), (.5, .5, .7), (1.1, -.2, .7)):
        r = GR.solve(8 * d2r, 101 * d2r, -.160, t, cmc=c, curl=.55, verbose=False, ab=ab)
        if best is None or r[3] < best[3]: best = r
    x, B, J, cost = best; mir = np.array([-1, 1, 1.]); F = nrm(np.array([.02, -.10, .99])); fd = -(B @ R.from_rotvec(x[:3]).as_matrix() @ F) * mir
    print('L cost %.1f' % cost, 'wrist', (J['wrist'] * mir).round(4), 'fdir', fd.round(3)); return dict(p=x.tolist(), B=B.tolist(), wrist=(J['wrist'] * mir).tolist(), fdir=fd.tolist(), mir=mir.tolist())
def right(twist=28.):
    """hand frame: X thumb side, Y palm, Z to the wrist. The string runs along u (X turned by twist round Z)"""
    tw = twist * d2r; u = np.array([np.cos(tw), -np.sin(tw), 0]); rs = .0019; rad = rig.rad
    def split(q): p = np.zeros(29); p[6:8] = [.10, .20]; p[8:13] = q[:5]; p[13:17] = q[5:9]; p[17:21] = q[9:13]; p[21:25] = [78 * d2r, 0, 92 * d2r, 50 * d2r]; p[25:29] = [80 * d2r, 0, 90 * d2r, 50 * d2r]; return p, q[13:15]
    pri = np.array([.75, .25, .2, 8 * d2r, 14 * d2r, 38 * d2r, 0, 74 * d2r, 34 * d2r, 48 * d2r, 0, 82 * d2r, 38 * d2r, .030, -.060]); sig = np.array([.5, .5, .5, .2, .2, .3, .08, .35, .25, .3, .08, .35, .25, .01, .012])
    I3 = np.eye(3)
    def res(q, full=False):
        p, (ys, zs) = split(q); Rm, T = rig.fk(p, I3); J = rig.joints(Rm, T); r = []; s0 = np.array([.02, ys, zs]); th = J['thumb']; a, b = s0 - u * .05, s0 + u * .05
        r.append((segdist(a, b, th[1], th[2] * .4 + th[3] * .6) - (rad['thumb', 1] * .96 + rs)) * 1800)
        c = th[1] * .30 + th[2] * .70; r.append(min((s0[2] - c[2]) - .011, 0) * 1500)                       # the thumb crosses in front of the string
        td = nrm(th[3] - th[1]); r.append(td @ u * 9); r.append(min(td[1] - .55, 0) * 12); w = s0 + u * ((c - s0) @ u) - c; r.append((w @ td) * 500)
        for f, k in (('index', .55), ('middle', .92)):
            e = th[2] * (1 - k) + th[3] * k; f3 = J[f][2] * .35 + J[f][3] * .65; q_ = f3 - e; r += [(np.linalg.norm(q_) - (rad['thumb', 2] + rad[f, 2]) * .92) * 1300, min(-(q_ @ np.array([0, -.35, 1.])) - .009, 0) * 900]
        r.append((min(segdist(J['index'][i], J['index'][i + 1], J['middle'][j], J['middle'][j + 1]) for i in (1, 2) for j in (1, 2)) - (rad['index', 1] + rad['middle', 1]) * .92) * 900)
        for f in ('index', 'middle'):
            for i in range(3): r.append(min(segdist(a, b, J[f][i], J[f][i + 1]) - rad[f, i] - rs - .001, 0) * 1500)
            for i in (0, 1): r.append(min(segdist(th[1], th[2], J[f][i], J[f][i + 1]) - (rad['thumb', 1] + rad[f, i]) * .9, 0) * 1200)
        r += list((q - pri) / sig * .6)
        return (p, J, s0, Rm, T) if full else np.array(r)
    lo = np.array([-.3, -1.2, -1.2, -.1, -.1, -.1, -.2, .1, 0, -.1, -.2, .1, 0, .012, -.085]); hi = np.array([1.6, 1.4, 1.5, .8, 1.2, 1.5, .2, 1.9, 1.2, 1.6, .2, 1.95, 1.2, .055, -.030]); best = None; R_ = np.random.default_rng(1)
    for k in range(14):
        x0 = np.clip(pri + R_.normal(0, .8, 15) * sig * (k > 0), lo + 1e-3, hi - 1e-3); s = least_squares(res, x0, bounds=(lo, hi), x_scale=sig, max_nfev=150)
        if best is None or s.cost < best.cost: best = s
    p, J, s0, Rm, T = res(best.x, True); print('R cost %.2f' % best.cost, 'thumb', (p[8:13] / d2r).round(0), 'index', (p[13:17] / d2r).round(0), 'middle', (p[17:21] / d2r).round(0), 'string at y,z', s0[1:].round(4))
    # frame: Z_k = u (up the string), -Y_k = -Z_hand (target), X_k = Y x Z; origin on the string at the middle of the thumb
    c = J['thumb'][1] * .30 + J['thumb'][2] * .70; o = s0 + u * ((c - s0) @ u); zk = u; yk = np.array([0, 0, 1.]); xk = np.cross(yk, zk); B = np.stack([xk, yk, zk]); p[3:6] = -B @ o; F = nrm(np.array([-.05, -.10, .99])); fd = -(B @ F); Jk = (J['wrist'] - o) @ B.T
    print('R wrist', Jk.round(4), 'fdir', fd.round(3), 'thumb radius', rig.rad['thumb', 1]); return dict(p=p.tolist(), B=B.tolist(), wrist=Jk.tolist(), fdir=fd.tolist(), mir=[1, 1, 1.])
if __name__ == '__main__':
    wh = sys.argv[1:] or ['L', 'R']; g = json.load(open('work/ARCHER/hands/grasp.json'))
    if 'L' in wh: g['L'] = left()
    if 'R' in wh: g['R'] = right()
    json.dump(g, open('work/ARCHER/hands/grasp.json', 'w')); import wview
    def cyl(a, b, n=2., z0=-.12, z1=.10): t = np.arange(32) / 32 * 2 * np.pi; X = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / n) * a; Y = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / n) * b; v = np.concatenate([np.stack([X, Y, 0 * X + z], 1) for z in (z0, z1)]); i = np.arange(32); return v, np.stack([i, (i + 1) % 32, 32 + (i + 1) % 32, 32 + i], 1)
    W = rig.weights(rig.m1)
    for k in wh:
        q = g[k]; Rm, T = rig.fk(np.array(q['p']), np.array(q['B'])); v = dqs(rig.m1.v, W, Rm, T) * np.array(q['mir']); f = rig.m1.f if np.prod(q['mir']) > 0 else rig.m1.f[:, ::-1]
        wview.sheet({'grip': cyl(.0019, .0019) if k == 'R' else cyl(.0128, .0126, 2.9, -.3, .0), k: (v, f)}, f'stills/ARCHER/h_{k}.png', (0, .02, 0 if k == 'R' else -.2), .075, n=400)
