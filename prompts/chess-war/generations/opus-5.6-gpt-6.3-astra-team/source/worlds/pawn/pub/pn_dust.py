"""soft things: dust walls at every slam, smoke of the captures, the snow blast out of the trapdoor. Cards that face the lens, shaded like round puffs."""
import bpy, math, numpy as np
import pn_core as C, pn_cam, pn_sky
from pn_nodes import NT, material, geogroup, add_mod, key_path
from pn_wheat import G, lib, points
from pn_burst import unit
import puffs as PF
LIT = dict(sun=tuple(pn_sky.SUN), sun_color=(1., .71, .39), frames=C.FR, clock=C.tau(C.FR))
def build(cam, haze):
    rng = np.random.default_rng(8); P = pn_cam.poses(); D = {k: [] for k in ("pos", "v", "born", "life", "s0", "s1")}; E = {k: [] for k in D}; H = {k: [] for k in D}; FT = {k: [] for k in D}
    def put(X, **k): [X[a].append(np.asarray(b, float)) for a, b in k.items()]
    for i, L in enumerate(C.LAND):                                  # walls of dust in front of both armies + puffs round the feet close by
        c = P(float(C.film(L+3)))[0]; e = C.GAP0-10.*(i+1); far = 420 if i in (1, 2) else 170; n = 230 if i in (1, 2) else 110; r = np.abs(rng.normal(0, 1, n))**1.2*far*.45; x = c.x+r*np.where(rng.random(n) < (.12 if i else .5), -1, 1)
        for s in (-1, 1): y = s*(e+rng.uniform(-1., 4.5, n)); h = np.where((i == 0) & (s < 0) & (np.abs(x-c.x) < 40), .28, 1.); put(D, pos=np.stack([x, y, rng.uniform(.2, .9, n)], -1), v=np.stack([rng.normal(0, .06, n), -s*rng.uniform(.10, .46, n), rng.uniform(.05, .28, n)], -1), born=np.full(n, L)+rng.uniform(0, 1.2, n), life=rng.uniform(16, 34, n)*(.80 if i == 3 else 1.)*h, s0=rng.uniform(2.4, 4.4, n), s1=rng.uniform(7., 14., n))
        for a in range(-2, 9):
            for rr in range(0, 3):
                for s in (-1, 1):
                    X, Y = math.floor(c.x/10)*10+a*10+5, s*(e+5+10*rr)
                    if math.hypot(X-c.x, Y-c.y) > 46: continue
                    m = 7; an = rng.uniform(0, 6.283, m); put(FT if i in (1, 2) else D, pos=np.stack([X+np.cos(an)*C.PR, Y+np.sin(an)*C.PR, 0*an+.3], -1), v=np.stack([np.cos(an)*.20, np.sin(an)*.20, rng.uniform(.02, .10, m)], -1), born=np.full(m, L), life=rng.uniform(10, 24, m), s0=rng.uniform(1.3, 2.4, m), s1=rng.uniform(4., 7.5, m))
    for f in C.FILES:                                               # captures: dark smoke with fire in it, then the dust of the landing
        T = float(C.strike(f))
        if T > C.tau(415): continue
        V = np.array([f*10+5., 5., 0]); m = 22 if f == 0 else (24 if abs(f) < 42 else 7)
        if f:                                                       # the flash: balls of fire, gone within a third of a second
            j = 11 if abs(f) < 42 else 4; put(H, pos=np.stack([rng.normal(0, .8, j), rng.normal(0, .8, j), rng.uniform(2., 8., j)], -1)+V, v=np.stack([rng.normal(0, .20, j), rng.normal(0, .20, j), rng.uniform(.05, .45, j)], -1), born=np.full(j, T)+rng.uniform(0, 1., j), life=rng.uniform(11, 20, j), s0=rng.uniform(2.0, 3.2, j), s1=rng.uniform(5., 9., j))
        z = rng.uniform(1.5, 9., m); q = np.stack([rng.normal(0, 1., m), rng.normal(0, 1., m), z], -1)+(0 if f else np.array([1.8, 2.6, -1.])); k = 1. if f else .7
        put(E, pos=q+V, v=(unit(q-np.array([-2.5, -2.5, 5.5]))*rng.uniform(.10, .50, m)[:, None]+np.array([.02, .10, .16 if f else .05]))*k, born=np.full(m, T)+rng.uniform(.2, 2.5, m), life=rng.uniform(26, 60, m), s0=rng.uniform(1.2, 2.6, m), s1=rng.uniform(4.5, 10., m))
        if f:
            m = 9 if abs(f) < 42 else 3; an = rng.uniform(0, 6.283, m); put(FT, pos=np.stack([np.cos(an)*C.PR, np.sin(an)*C.PR, 0*an+.3], -1)+V, v=np.stack([np.cos(an)*.24, np.sin(an)*.24, rng.uniform(.03, .12, m)], -1), born=np.full(m, T+9), life=rng.uniform(16, 34, m), s0=rng.uniform(1., 2., m), s1=rng.uniform(3.2, 6., m))
    n = 760; r = 4+150*rng.random(n)**.75; an = rng.uniform(0, 6.283, n); put(D, pos=np.stack([5+np.cos(an)*r, 5+np.sin(an)*r, rng.uniform(.2, .7, n)], -1), v=np.stack([np.cos(an)*.42, np.sin(an)*.42, rng.uniform(.03, .16, n)], -1), born=C.T0+13+r/6., life=rng.uniform(14, 26, n), s0=rng.uniform(2.6, 4.6, n), s1=rng.uniform(7., 13., n))      # shock ring of the hero's landing
    cat = lambda X: {k: np.concatenate(v) for k, v in X.items()}; d, e, h = cat(D), cat(E), cat(H); print("DUST", len(d["born"]), "SMOKE", len(e["born"]), "FIRE", len(h["born"]))
    PF.puffs("PN_dust", cam, kind="dust", near=4., sun_energy=5.4, sky=(.075, .070, .115), ground=0., stretch=1.45, albedo=(.84, .58, .33), density=.40, **d, **LIT)
    PF.puffs("PN_feet", cam, kind="dust", sun_energy=5.4, sky=(.075, .070, .115), ground=0., stretch=1.45, albedo=(.84, .58, .33), density=.20, a0=.66, **cat(FT), **LIT)      # seen from above: starts torn and thin, never as a little cloud
    PF.puffs("PN_smoke", cam, kind="smoke", sun_energy=7., sky=(.060, .060, .110), ground=0., glow=(1.15, 1.15, 1.15), glow_time=5., rise=.05, density=.86, **e, **LIT)
    PF.puffs("PN_fire", cam, kind="smoke", sun_energy=7., sky=(.050, .045, .080), glow=(2.1, 2.7, 3.0), glow_time=1.5, albedo=(.10, .08, .07), density=1., **h, **LIT)
    K = {k: [] for k in D}; Wi = {k: [] for k in D}
    for q in [*range(-13, 0), 1, 2]:                                # thick black smoke with fire in it climbs behind the broken pawns
        n = 24; b = np.sort(rng.exponential(8., n)); T = float(C.strike(q)); put(K, pos=np.stack([q*10+5.8+rng.normal(0, .8, n), 6.4+rng.normal(0, .8, n), rng.uniform(.6, 3.5, n)], -1), v=np.stack([rng.normal(.06, .05, n), rng.normal(.10, .05, n), rng.uniform(.34, .72, n)], -1), born=T+1+b, life=rng.uniform(34, 62, n), s0=rng.uniform(1.9, 3.2, n), s1=rng.uniform(8., 14., n))
    PF.puffs("PN_column", cam, kind="smoke", sun_energy=7., sky=(.050, .052, .095), glow=(1.7, 1.9, 2.0), glow_time=5.5, albedo=(.085, .075, .072), rise=.05, drag=.07, density=.95, ground=0., **cat(K), **LIT)
    n = 90; sq = [(i, j) for i in range(-24, 5) for j in (-3, -2, -1, 0, 1) if (i+j) % 2 == 0]; w = np.array([sq[i] for i in rng.integers(0, len(sq), n)]); put(Wi, pos=np.stack([w[:, 0]*10+rng.uniform(1.5, 8.5, n), w[:, 1]*10+rng.uniform(1.5, 8.5, n), 0*w[:, 0]+.1], -1), v=np.stack([rng.normal(.03, .02, n), rng.normal(0, .02, n), rng.uniform(.05, .11, n)], -1), born=np.where(w[:, 1] >= 0, 251., 251.)+rng.uniform(0, 60, n), life=rng.uniform(26, 50, n), s0=rng.uniform(.25, .5, n), s1=rng.uniform(1.6, 3.2, n))
    PF.puffs("PN_wisps", cam, kind="smoke", sun_energy=6., sky=(.10, .11, .17), albedo=(.42, .40, .39), a0=.45, density=.20, ground=0., stretch=1.8, near=1.5, **cat(Wi), **LIT)      # the trodden black squares smoulder
    f = C.FR; (cx, cy, _), S = pn_cam.GATE_C, pn_cam.GATE_S; n = 210; k = rng.integers(0, 4, n); u = rng.uniform(-.5, .5, n)*S; q = np.where((k < 2)[:, None], np.stack([np.where(k == 0, -S/2, S/2), u], -1), np.stack([u, np.where(k == 2, -S/2, S/2)], -1)); w = q/np.linalg.norm(q, axis=1)[:, None]; T = float(C.tau(390.))      # powder snow blows out along the four edges
    PF.puffs("PN_powder", cam, kind="snow", pos=np.stack([cx+q[:, 0]*1.02, cy+q[:, 1]*1.02, 0*u+.05], -1), v=np.stack([w[:, 0]*rng.uniform(.10, .42, n), w[:, 1]*rng.uniform(.10, .42, n), rng.uniform(.10, .50, n)], -1), born=T+np.where(np.arange(n) < 120, rng.uniform(-.2, .9, n), rng.uniform(1., 11, n)), life=rng.uniform(9, 16, n), s0=np.where(np.arange(n) < 120, rng.uniform(.7, 1.5, n), rng.uniform(1.1, 2.1, n)), s1=rng.uniform(2.8, 5.5, n), sun_energy=5., sky=(.50, .62, .85), density=.42, a0=.58, ground=0., stretch=1.3, **LIT)
    snow(cam, rng)
def flake(rng, i, mat):
    """a snow crystal: six arms with side branches, 1 across"""
    V, F = [], []
    def bar(a, b, w0, w1):
        a, b = np.array(a, float), np.array(b, float); d = (b-a)/np.linalg.norm(b-a); s = np.array([-d[1], d[0], 0]); k = len(V); th = np.array([0, 0, .012])
        V.extend([a-s*w0, a+th, a+s*w0, a-th, b-s*w1, b+th*.6, b+s*w1, b-th*.6]); F.extend([(k+j, k+(j+1) % 4, k+4+(j+1) % 4, k+4+j) for j in range(4)]+[(k+4, k+5, k+6, k+7)])
    r = np.sort(rng.uniform(.12, .44, 4)); L = rng.uniform(.06, .19, 4)*np.array([.7, 1., 1., .7]); hx = rng.uniform(.05, .13)
    for q in range(6):
        c, s = math.cos(q*math.pi/3), math.sin(q*math.pi/3); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]); P = lambda x, y: R @ np.array([x, y, 0.])
        bar(P(0, 0), P(.5, 0), .020, .010)
        for x, l in zip(r, L): [bar(P(x, 0), P(x+l*.5, sg*l*.866), .013, .006) for sg in (-1, 1)]
        bar(P(hx, 0), R @ np.array([hx*.5, hx*.866, 0]), .016, .016)
    me = bpy.data.meshes.new("PN_flake_%d" % i); me.from_pydata([tuple(v) for v in V], [], F); me.materials.append(mat); return me
def snow(cam, rng):
    """light and powder shoot up out of the gap as the square tips open"""
    f = C.FR; (cx, cy, _), S = pn_cam.GATE_C, pn_cam.GATE_S; h = S/2
    m, t, out = material("PN_flake"); t.link(t.n("ShaderNodeEmission", {0: (.74, .90, 1.20, 1), 1: 1.25}).outputs[0], out.inputs[0])
    c = lib("PN_flakes", [flake(rng, i, m) for i in range(6)]); from_ = __import__("pn_burst"); n = 7000; T = float(C.tau(390.)); u = rng.uniform(-1, 1, (n, 2))*h*.92; edge = rng.random(n) < .75; k = rng.integers(0, 4, n)
    u[edge & (k == 0), 0] = -h*.9; u[edge & (k == 1), 1] = h*.9; u[edge & (k == 2), 1] = -h*.9; w = rng.random(n); v = np.stack([rng.normal(0, .05, n)+u[:, 0]*.022, rng.normal(0, .05, n)+u[:, 1]*.03, .30+.75*w], -1); born = T+rng.uniform(0, 17, n)**1.; pos = np.stack([cx+u[:, 0], cy+u[:, 1], np.full(n, -.6)], -1)
    from_.flyers("PN_snow", c, dict(pos=pos, v=v, ax=unit(rng.normal(0, 1, (n, 3))), om=rng.uniform(.03, .22, n), born=born, rel=np.zeros(n), land=np.full(n, 1e6), size=.022+.075*rng.random(n)**3, idx=rng.integers(0, 6, n), life=np.full(n, 34.)), fade=1-C.ss(407, 415, f))
    l = bpy.data.lights.new("PN_snowlight", "AREA"); l.shape = "SQUARE"; l.size = S*.94; l.color = (.72, .87, 1.); o = bpy.data.objects.new("PN_snowlight", l); o.location = (cx, cy, -.40); o.rotation_euler = (math.pi, 0, 0); bpy.context.scene.collection.objects.link(o); o.visible_camera = False; key_path(l, "energy", f, 26000*C.ss(390, 396, f)*(1-.35*C.ss(405, 416, f))); l.spread = math.radians(150)
