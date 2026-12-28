"""Hokusai's fast boat (oshiokuri-bune): long straight slim hull, raised cutwater, cargo under reed mats, no people. bow = +X, 24 m"""
from wv_lib import *
import wv_mats as M
DL = os.path.join(ROOT, "downloads", "wave")
def wood_mat(name, tex_, sc, tint, rough=.55, wet=.35, sat=1.):
    m, n = mat(name); p = M.at(n, "bt", "Vector"); p = n.v("MULTIPLY", p, (sc, sc, 0)); d = tex(n, image(DL+"\\%s_Diffuse.jpg" % tex_, "sRGB"), p); r = tex(n, image(DL+"\\%s_Rough.jpg" % tex_), p); no = tex(n, image(DL+"\\%s_nor_gl.jpg" % tex_), p); g = M.at(n, "dirt")
    v = M.noise(n, M.at(n, "bt", "Vector"), .9, 4.); col = n.mix(1., d, (*tint, 1), "MULTIPLY"); col = n.mix(n.m("MULTIPLY", n.mr(v, .4, .7), .5), col, n.mix(1., col, (.55, .5, .45, 1), "MULTIPLY")); col = n("ShaderNodeHueSaturation", .5, sat, 1.12, 1., col) if sat < 1 else col; col = n.mix(g, col, (.035, .030, .024, 1)); hgt = n("ShaderNodeSeparateColor", d, out=None).outputs[1]
    mout(n, M.fog(n, n("ShaderNodeBsdfPrincipled", Base_Color=col, Roughness=n.m("MULTIPLY", r, rough), IOR=1.45, Coat_Weight=wet, Coat_Roughness=.12, Normal=M.bump(n, hgt, .6, .02)))); return m
def boat(name="WV_boat"):
    wood = wood_mat("WV_cedar", "japanese_cedar_planks", .33, (1.30, 1.22, 1.02), sat=.62); dark = wood_mat("WV_oldwood", "weathered_brown_planks", .5, (.9, .8, .7)); reed = wood_mat("WV_reed", "reed_roof_04", .45, (1.15, 1.06, .86), .9, 0., sat=.8)
    V, F, MI, BT, DI = [], [], [], [], []; o = 0; L = 24.; R = np.random.default_rng(2)
    def add(v, f, k, bt, di=0.): nonlocal o; v = np.asarray(v, float).reshape(-1, 3); f = np.asarray(f); V.append(v); F.append(f+o); MI.append(np.full(len(f), k)); BT.append(np.concatenate([np.asarray(bt, float).reshape(-1, 2), np.zeros((len(v), 1))], 1)); DI.append(np.broadcast_to(di, (len(v),)).astype(float)); o += len(v)
    ns = 90; s = np.linspace(0, 1, ns); x = (s-.5)*L; half = 1.42*np.clip(1-np.clip((s-.52)/.48, 0, 1)**2.3, 0, 1)*np.interp(s, [0, .25, .5, 1], [.72, .93, 1, 1])+.035; bot = 1.9*np.clip((s-.70)/.30, 0, 1)**2.2+.35*np.clip((.18-s)/.18, 0, 1)**2; top = 1.25+1.75*np.clip((s-.60)/.40, 0, 1)**2.+.40*np.clip((.25-s)/.25, 0, 1)**2
    # five strakes per side, each a board that laps over the one below
    lv = [0, .18, .40, .62, .82, 1.]; fl = lambda q: (.50+.50*q**.62)
    for sd in (1, -1):
        for k in range(5):
            a, b = lv[k], lv[k+1]+.02; yo = .045*(1 if k % 2 == 0 else 0)+.02*k; P = []
            for q, e in ((a, .05), (a, 0.), (b, 0.), (b, .05)): P.append(np.stack([x+.25*q*(s > .9)*(s-.9)*10, sd*(half*fl(q)-e+yo*np.clip(half*3, 0, 1)), bot+(top-bot)*q], -1))
            P = np.stack(P, 1); g = grid_faces(ns, 4); bt = np.stack(np.broadcast_arrays(x[:, None]*1.+k*3.3+sd, np.array([0, .05, .5, .55])[None]+k*.7), -1); add(P, g, 0, bt, np.stack([0*s+.35*(k == 0)]*4, 1).ravel())
    P = np.stack([np.stack([x, half*fl(0)*w, bot+.02], -1) for w in np.linspace(-1, 1, 5)], 1); add(P, grid_faces(ns, 5), 1, np.stack(np.broadcast_arrays(x[:, None], np.linspace(-.7, .7, 5)[None]), -1), .3)
    def box(c, d, k, rot=(0, 0, 0), di=0.):
        q = np.array([[a, b, e] for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)], float)*np.array(d)/2; f = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]); from mathutils import Euler; v = q[f].reshape(-1, 3); ax = int(np.argmax(d)); uv = np.stack([v[:, ax], v[:, (ax+1) % 3]+v[:, (ax+2) % 3]], -1)+R.random(2)*5; add(v@np.array(Euler(rot).to_matrix()).T+np.array(c), np.arange(24).reshape(6, 4), k, uv, di)
    for i in range(0, ns-1):                                                                 # gunwale
        for sd in (1, -1): a, b = (np.array([x[j], sd*(half[j]+.05), top[j]+.03]) for j in (i, i+1)); d = b-a; box((a+b)/2, (np.linalg.norm(d)*1.02, .15, .10), 1, (0, -math.atan2(d[2], d[0]), math.atan2(d[1], d[0])))
    box((L/2-.12, 0, 2.05), (.16, .13, 2.5), 1, (0, .32, 0)); [box((q, 0, float(np.interp(q, x, top))-.22), (.24, 2*float(np.interp(q, x, half))-.1, .09), 1, (0, 0, R.normal(0, .02))) for q in np.linspace(-10.8, 7.6, 12)]
    for sd in (1, -1): box((-11.9, sd*.95, 1.75), (1.9, .10, .42), 0, (0, .16, 0)); box((-9.6, sd*1.55, 1.75), (4.4, .09, .09), 1, (0, .05, sd*.05))           # stern wings, oar rests
    xs = np.linspace(-5.2, 4.6, 80); th = np.linspace(-.08, np.pi+.08, 41); X_, H_ = np.meshgrid(xs, th, indexing="ij"); sag = 1+.05*np.sin(X_*2.1)+.04*vnoise(np.stack([X_*1.3, H_*2, 0*X_], -1), 3); add(np.stack([X_, 1.62*np.cos(H_)*sag, 1.0+1.02*np.abs(np.sin(H_))**.72*np.sign(np.sin(H_))*sag], -1), grid_faces(80, 41), 2, np.stack([H_*1.5, X_*1.], -1))
    for q in np.linspace(-4.9, 4.3, 7):                                                      # bamboo hoops over the mats
        for i in range(16): t0, t1 = np.pi*i/16, np.pi*(i+1)/16; f_ = lambda t: np.array([q, 1.68*np.cos(t), 1.0+1.09*np.sin(t)**.72 if 0 < t < np.pi else 1.0]); a, b = f_(t0), f_(t1); d = b-a; box((a+b)/2, (.07, np.linalg.norm(d)*1.06, .07), 1, (math.atan2(d[2], d[1]), 0, 0))
    for sd in (1, -1):
        for zz in (1.35, 1.75): box((-.3, sd*(1.69 if zz < 1.5 else 1.42), zz), (10.4, .075, .075), 1)
        n = 420; fx = R.uniform(-5.2, 4.6, n); ln = R.uniform(.25, .55, n); w = .028; b = np.stack([fx, np.full(n, sd*1.66), np.full(n, 1.02)], -1); sw = R.normal(0, .06, n); v = np.stack([b+[-w, 0, 0], b+[w, 0, 0], b+np.stack([sw+w*.4, sd*.06+0*sw, -ln], -1), b+np.stack([sw-w*.4, sd*.06+0*sw, -ln], -1)], 1); add(v, np.arange(4*n).reshape(-1, 4), 2, np.stack([np.repeat(R.random(n)*4, 4), np.tile([0, 0, .5, .5], n)], -1))     # fringe
    me = mesh(name, np.concatenate(V), np.concatenate(F), [wood, dark, reed], smooth_=False, mi=np.concatenate(MI)); attr(me, "bt", np.concatenate(BT)); attr(me, "dirt", np.concatenate(DI)); return me
