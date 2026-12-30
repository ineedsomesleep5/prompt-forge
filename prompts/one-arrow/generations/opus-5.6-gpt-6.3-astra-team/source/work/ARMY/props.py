"""spears, back banners, torches (ARMY_SPEAR), war banners (ARMY_FLAG). tools/q.py cpu -- --python work/ARMY/props.py -- spears|flags|sashi [ids]"""
import sys, time, json; sys.path[:0] = ['core', 'work/ARMY']; from common import *; import numpy as np, amats, armour_kit as K
from parts import PB, rng, fbm, nz, sst, dome; from soldier import tomesh; from armour_kit import NT
from amats import _m, base, frost
def m_shaft():
    """rco.z runs along the shaft; wear 0 = lacquered .. 1 = bare wood"""
    m = _m('ARMY_shaft'); k = NT(m); c, r = base(k, .25); co = k.attr('rco', True); w = k.attr('wear'); rn = k.attr('rnd'); o = k.n('ShaderNodeCombineXYZ'); k.set(o.inputs[2], k.m('MULTIPLY', rn, 9.)); p = k.vm('ADD', co, o.outputs[0])
    def st(sc, s, d=3, ro=.6): mp = k.n('ShaderNodeMapping'); k.set(mp.inputs['Vector'], p); mp.inputs['Scale'].default_value = s; return k.noise(mp.outputs[0], sc, d, ro)
    g1 = st(420, (1, 1, .012), 4); g2 = st(1500, (1, 1, .02), 2); n1 = k.noise(p, 9, 4, .6); n2 = k.noise(p, 90, 5, .65); n3 = k.noise(p, 600, 3); cr = k.ss(k.m('ABSOLUTE', k.m('SUBTRACT', st(230, (1, 1, .03), 2), .5)), .0, .018, 1., 0.); cr = k.m('MULTIPLY', cr, k.ss(n1, .42, .6))
    wood = k.mix(k.ss(g1, .3, .7), (.115, .075, .042), (.050, .031, .019)); wood = k.mix(k.m('MULTIPLY', k.ss(g2, .4, .75), .5), wood, (.17, .13, .09)); wood = k.mix(k.m('MULTIPLY', k.ss(n1, .5, .75), .6), wood, (.035, .026, .019)); wood = k.mix(k.m('MULTIPLY', cr, .8), wood, (.010, .007, .005))
    e = k.m('ADD', k.m('MULTIPLY', w, .9), k.m('ADD', k.m('MULTIPLY', k.m('SUBTRACT', n2, .5), 1.1), k.m('MULTIPLY', k.m('SUBTRACT', g1, .5), .7))); bare = k.ss(e, .40, .47); prim = k.ss(e, .30, .36); lac = k.mix(k.ss(n2, .3, .7), c, k.mix(1., c, (.5, .45, .4), 'MULTIPLY')); lac = k.mix(k.m('MULTIPLY', cr, .7), lac, (.03, .016, .010)); q = k.mix(prim, lac, (.045, .020, .011)); q = k.mix(bare, q, wood)
    ro = k.f(bare, k.m('ADD', .20, k.m('MULTIPLY', n2, .30)), k.m('ADD', .48, k.m('MULTIPLY', n3, .3))); q, ro, fr = frost(k, q, ro, co, n2, .85, .30)
    # rime on the windward side (world -Y)
    ge = k.n('ShaderNodeNewGeometry'); s = k.n('ShaderNodeSeparateXYZ'); k.set(s.inputs[0], ge.outputs['Normal']); wi = k.ss(k.m('ADD', k.m('MULTIPLY', s.outputs[1], -1.), k.m('MULTIPLY', k.m('SUBTRACT', n1, .5), 2.2)), .35, 1.1); ri = k.m('MULTIPLY', wi, k.ss(k.m('ADD', n2, k.m('MULTIPLY', n3, .5)), .62, .86)); q = k.mix(k.m('MULTIPLY', ri, .85), q, (.66, .70, .75)); ro = k.f(ri, ro, .65)
    h = k.m('ADD', k.m('SUBTRACT', k.m('MULTIPLY', ri, 1.1), k.m('MULTIPLY', cr, .5)), k.m('ADD', k.m('MULTIPLY', g1, k.f(bare, .08, .30)), k.m('SUBTRACT', k.m('MULTIPLY', n2, .16), k.m('MULTIPLY', prim, .20)))); k.out(Base_Color=q, Roughness=ro, Normal=k.bump(h, .0011, 1.), IOR=1.5, Coat_Weight=k.m('MULTIPLY', k.m('SUBTRACT', 1., bare), k.m('MULTIPLY', k.m('SUBTRACT', 1., ri), .55)), Coat_Roughness=.16); return m
def m_steel():
    m = _m('ARMY_steel'); k = NT(m); co = k.attr('rco', True); n1 = k.noise(co, 60, 4); n2 = k.noise(co, 700, 4, .65); mp = k.n('ShaderNodeMapping'); k.set(mp.inputs['Vector'], co); mp.inputs['Scale'].default_value = (.05, .05, 1); g = k.noise(mp.outputs[0], 1500, 2); c = k.mix(k.ss(k.m('ADD', n1, k.m('MULTIPLY', n2, .4)), .62, .85), (.40, .41, .43), (.10, .058, .035)); c, ro, fr = frost(k, c, k.m('ADD', .20, k.m('MULTIPLY', k.ss(n1, .35, .7), .28)), co, n2, .6, .4); k.out(Base_Color=c, Metallic=k.m('SUBTRACT', 1., k.m('MULTIPLY', fr, .9)), Roughness=ro, Normal=k.bump(k.m('ADD', k.m('MULTIPLY', g, .4), n2), .0003, .5)); return m
def m_ice():
    m = _m('ARMY_ice'); k = NT(m); co = k.attr('rco', True); k.out(Base_Color=(.92, .96, 1.), Roughness=.06, IOR=1.31, Transmission_Weight=1., Normal=k.bump(k.noise(co, 500, 3), .0004, .5)); return m
def m_flag():
    """dyed hemp, thin: the fire shines through it; wet and frozen patches, faded dye, woven threads"""
    m = _m('ARMY_flag'); k = NT(m); c, r = base(k, .15); co = k.attr('rco', True); uv = k.n('ShaderNodeSeparateXYZ'); k.set(uv.inputs[0], co); wv = k.m('MULTIPLY', k.m('SINE', k.m('MULTIPLY', uv.outputs[1], 2600.)), k.m('SINE', k.m('MULTIPLY', uv.outputs[2], 2600.))); n1 = k.noise(co, 3.2, 5, .65); n2 = k.noise(co, 40, 5, .65); n3 = k.noise(co, 300, 3)
    mp = k.n('ShaderNodeMapping'); k.set(mp.inputs['Vector'], co); mp.inputs['Scale'].default_value = (1, 1, .12); run = k.noise(mp.outputs[0], 26, 4, .6)      # dye and water run down
    c = k.mix(k.m('MULTIPLY', k.ss(n1, .40, .72), .55), c, k.mix(1., c, (.50, .45, .40), 'MULTIPLY')); c = k.mix(k.m('MULTIPLY', k.ss(run, .45, .75), .45), c, k.mix(.5, c, (.30, .27, .22))); wet = k.ss(k.m('ADD', n1, k.m('MULTIPLY', n2, .5)), .74, .95); c = k.mix(k.m('MULTIPLY', wet, .55), c, (.035, .027, .020)); c = k.mix(k.m('MULTIPLY', k.ss(k.m('ADD', k.m('MULTIPLY', n1, .9), k.m('MULTIPLY', n2, .35)), .56, .92), .30), c, (.50, .53, .58)); c = k.mix(k.m('MULTIPLY', k.ss(wv, .2, -.9), .25), c, (.02, .02, .02))
    nr = k.bump(k.m('ADD', n2, k.m('ADD', k.m('MULTIPLY', n3, .2), k.m('MULTIPLY', wv, .04))), .006, .6); b = k.n('ShaderNodeBsdfPrincipled'); k.set(b.inputs['Base Color'], c); b.inputs['Roughness'].default_value = .85; b.inputs['Specular IOR Level'].default_value = .2; k.set(b.inputs['Normal'], nr)
    t = k.n('ShaderNodeBsdfTranslucent'); tc = k.mix(1., k.mix(.30, c, (.30, .25, .19)), (1.30, 1.15, .98), 'MULTIPLY'); tc = k.mix(k.m('MULTIPLY', wet, .45), tc, (.05, .035, .025)); k.set(t.inputs['Color'], tc); k.set(t.inputs['Normal'], nr)
    x = k.n('ShaderNodeMixShader'); k.set(x.inputs[0], k.m("MULTIPLY_ADD", k.ss(n1, .38, .70), .30, .12)); k.t.links.new(b.outputs[0], x.inputs[1]); k.t.links.new(t.outputs[0], x.inputs[2]); o = k.n('ShaderNodeOutputMaterial'); k.t.links.new(x.outputs[0], o.inputs[0]); return m
def mats(): d = amats.all_(); d.update(shaft=m_shaft(), steel=m_steel(), ice=m_ice(), flag=m_flag()); return d
def out(mb, name, V=None):
    V = np.concatenate(mb.v) if V is None else V; uv = np.concatenate(mb.uv); return tomesh(name, V, np.concatenate(mb.f), np.concatenate(mb.m), mb.mats, dict(rco=np.concatenate(mb.v), pc=np.concatenate(mb.c), wear=np.concatenate(mb.w), rnd=np.concatenate(mb.r), cuv=np.c_[uv, uv[:, :1] * 0], oz=V[:, 2] + 2))
def lathe(mb, mat, C, R, n, wear=0., rnd=0., sq=1., rot=0.):
    """rings round a nearly vertical line"""
    a = np.arange(n) / n * 2 * np.pi + rot; P = np.stack([C[:, None, 0] + R[:, None] * np.cos(a), C[:, None, 1] + R[:, None] * np.sin(a) * sq, np.repeat(C[:, None, 2], n, 1)], -1); mb.grid(P[::-1], mat, np.stack(np.broadcast_arrays(a[None] * .02, C[:, None, 2]), -1)[::-1], np.repeat(np.broadcast_to(np.asarray(wear, float), len(C))[:, None], n, 1)[::-1], rnd, close=True)
SPEC = [  # length, look, head, extras
    dict(L=3.55, c=(.020, .017, .016), bare=.15, head="su", bl=.17), dict(L=4.10, c=(.060, .016, .011), bare=.30, head="su", bl=.20), dict(L=3.85, c=(.03, .02, .013), bare=1.1, head="su", bl=.15), dict(L=4.35, c=(.022, .018, .017), bare=.45, head="sheath", bl=.24),
    dict(L=3.30, c=(.03, .02, .013), bare=1.2, head="su", bl=.13), dict(L=3.95, c=(.045, .024, .014), bare=.35, head="ju", bl=.21), dict(L=4.55, c=(.020, .018, .020), bare=.25, head="su", bl=.18), dict(L=3.70, c=(.052, .015, .012), bare=.55, head="su", bl=.16), dict(L=4.20, c=(.03, .02, .013), bare=1.0, head="sheath", bl=.22), dict(L=3.45, c=(.026, .019, .015), bare=.6, head="su", bl=.19)]
def spear(i, l, m):
    s = SPEC[i]; r = rng(700 + i); L = s["L"]; hs = L - s["bl"]; mb = PB(); n = (22, 8, 4)[l]; col = np.array(s["c"]); b1, b2, p1, p2 = r.uniform(-.018, .018), r.uniform(-.007, .007), r.random() * 6, r.random() * 6
    line = lambda z: np.stack([b1 * np.sin(np.pi * z / L) * math.cos(p1) + b2 * np.sin(2.6 * np.pi * z / L + p2), b1 * np.sin(np.pi * z / L) * math.sin(p1) + b2 * np.cos(2.2 * np.pi * z / L + p2), z], -1); rad = lambda z: np.interp(z, [0, .02, .4, L * .5, hs], [.0135, .0165, .0172, .0160, .0132]) * (1 + .02 * np.sin(z * 9 + p1) + .012 * np.sin(z * 31 + p2))
    z = np.linspace(0, hs, (460, 26, 6)[l]); mb.col = col; w = s["bare"] + .5 * np.exp(-((z - 1.25) / .28) ** 2) + .25 * fbm(np.c_[z, z * 0, z * 0], i, 3, 2); Rz = rad(z)
    if l == 0:
        for _ in range(9): q = r.uniform(.3, hs - .2); Rz = Rz - .0011 * np.exp(-((z - q) / r.uniform(.003, .012)) ** 2)      # knocks
        if i % 3 == 2: [Rz.__iadd__(.0011 * np.exp(-((z - q) / .006) ** 2)) for q in np.arange(.25, hs, .31) + r.normal(0, .02, len(np.arange(.25, hs, .31)))]    # bamboo nodes
    lathe(mb, m['shaft'], line(z), Rz, n, w, r.random())
    # bindings where the lens passes and under the head
    B = [(q, r.uniform(.022, .075), r.integers(3)) for q in np.sort(r.uniform(1.62, min(3.0, hs - .5), 4))] + [(hs - .36, r.uniform(.16, .30), 1 + i % 2)]
    for z0, h, k in B:
        if l == 0:
            pt = (.0030, .0016, .012)[k]; zz = np.linspace(z0, z0 + h, int(h / pt * 5)); up = np.abs(np.sin(np.pi * (zz - z0) / pt)) ** .6; mb.col = [(.150, .098, .048), tuple(col * 1.1 + .004), (.085, .060, .042)][k]; ed = np.minimum(1, np.minimum(zz - z0, z0 + h - zz) / .001); lathe(mb, m['cord' if k else 'straw'], line(zz), rad(zz) + (.0016, .0010, .0018)[k] * (.35 + .65 * up) * ed, n, .2, r.random())
        else: zz = np.array([z0, z0 + .001, z0 + h - .001, z0 + h]); mb.col = [(.150, .098, .048), tuple(col * 1.1 + .004), (.085, .060, .042)][k]; lathe(mb, m['cord' if k else 'straw'], line(zz), rad(zz) + [0, .0012, .0012, 0], n) if l == 1 else 0
    if l < 2:       # iron collar, butt cap, tied cloth strip, ice
        for z0, h, t in ((hs - .030, .034, .0020), (0, .045, .0022)): zz = np.array([0, .0008, .3, .7, .9992, 1]) * h + z0; mb.col = (.075, .058, .046); lathe(mb, m['iron'], line(np.minimum(zz, hs)) * [1, 1, 0] + np.c_[zz * 0, zz * 0, zz], rad(np.minimum(zz, hs)) + np.array([0, 1, 1, .9, 1, 0]) * t, n, .4)
        if i % 5 in (0, 1, 3):
            z0 = r.uniform(2.05, 2.7) if i % 2 else hs - .45; mb.col = [(.16, .13, .10), (.12, .022, .016), (.022, .032, .07)][i % 3]; P = line(np.array([z0]))[0]; a = np.linspace(0, 12.5, 60 if l == 0 else 14); K.tube(mb, m['cloth'], P + np.stack([np.cos(a) * (rad(z0) + .003), np.sin(a) * (rad(z0) + .003), a * .0016], -1), .0045, k=6 if l == 0 else 4, step=.006 if l == 0 else .02, wear=0)
            for sgn in (-1, 1):
                t = np.linspace(0, 1, 26 if l == 0 else 6); ln = r.uniform(.14, .30); d = nz(np.array([sgn * .5, .8, 0])); C = P + d * (.018 + .05 * np.sin(t * 2.2) + .012 * np.sin(t * 11 + sgn))[:, None] + np.array([0, 0, -1]) * (t * ln)[:, None] + np.cross(d, [0, 0, 1]) * (.014 * np.sin(t * 7 + sgn))[:, None]; wd = np.cross(d, [0, 0, 1]) * (.0085 * np.interp(t, [0, .2, .7, 1], [.4, 1, .85, .25]) * (1 + .35 * fbm(np.c_[t * 9, t * 0 + sgn, t * 0], i, 1, 2)))[:, None] + d * (.007 * np.sin(t * 9))[:, None]; G = np.stack([C + wd * k for k in np.linspace(-1, 1, 6 if l == 0 else 2)], 1); K.solid(mb, m['cloth'], G, .0012, rnd=.4); [K.tube(mb, m['cloth'], C[-1 - q_] + np.array([r.normal(0, .002), r.normal(0, .002), 0]) + np.array([[0, 0, 0], [r.normal(0, .004), r.normal(0, .004), -.012], [r.normal(0, .008), r.normal(0, .008), -r.uniform(.015, .035)]]), .0004, k=3, step=.006, wear=0) for q_ in range(5) for _ in range(3 * (l == 0))]
    if l == 0:
        for z0, h, k in B:
            for _ in range(r.integers(1, 4)):     # frozen drops under the bindings
                a = r.random() * 6.28; p = line(np.array([z0]))[0] + np.array([math.cos(a), math.sin(a), 0]) * (rad(z0) + .0015); t = np.linspace(0, 1, 9); q = r.uniform(.003, .010); Rr = r.uniform(.0016, .0028) * np.sqrt(np.clip(np.interp(t, [0, .15, .6, 1], [.2, .8, 1., .05]), 0, 1)); mb.col = (.9, .95, 1); lathe(mb, m['ice'], p + np.c_[t * 0, t * 0, -t * q + .001][::-1], Rr[::-1], 10)
        for z0 in r.uniform(1.5, hs, 34):          # crusts of snow blown against the shaft
            a = -np.pi / 2 + r.normal(0, .5); p = line(np.array([z0]))[0]; sz = r.uniform(.002, .009); t = np.linspace(-1, 1, 14); u = np.linspace(-.9, .9, 9); T, U = np.meshgrid(t, u, indexing='ij'); hh = np.clip(1 - T ** 2 - U ** 2 * .9 + 1.1 * fbm(np.stack([T * 2, U * 2, T * 0 + z0 * 50], -1), i, 1.5), 0, None) ** .7 * .0030 - .0009; A = a + U * .55; R_ = rad(z0 + T * sz * 1.8) + hh; X = np.stack([p[0] + np.cos(A) * R_, p[1] + np.sin(A) * R_, z0 + T * sz * 1.8], -1); mb.col = (.75, .77, .8); mb.grid(X[::-1], m['snow'], None, 0., r.random())
    c0 = line(np.array([hs]))[0]; q = (14, 5, 3)[l]; t = np.linspace(0, 1, q); bl = s["bl"]
    if s["head"] == "sheath":
        R_ = np.interp(t, [0, .06, .2, .55, .85, 1], [.015, .017, .019, .023, .016, .002]); mb.col = (.055, .013, .010) if i % 2 else (.022, .018, .017); lathe(mb, m['lacq'], c0 + np.c_[t * 0, t * 0, t * (bl + .03)], R_, (18, 8, 4)[l], .3, .4, sq=.62)
    else:
        def blade(o, d, w, L_, th):
            d = nz(np.asarray(d, float)); u = nz(np.cross(d, [.1, 1, .05])); v = np.cross(d, u); W = np.interp(t, [0, .10, .14, .55, .85, 1], [.45, .40, 1, .86, .62, .02]) * w; H_ = np.interp(t, [0, .10, .14, .9, 1], [.9, .8, 1, .7, .05]) * th; P = o + d * (t * L_)[:, None]; G = np.stack([P + u * W[:, None], P + v * H_[:, None], P - u * W[:, None], P - v * H_[:, None] * .6], 1); mb.col = (.4, .4, .42); mb.grid(G[:, ::-1], m['steel'], None, .2, .5, close=True)
        blade(c0, (0, 0, 1), .0125, bl, .0050)
        if s["head"] == "ju":
            for sg in (1, -1): blade(c0 + [sg * .004, 0, bl * .16], (sg * 1, 0, .28), .010, .085, .004)
    return out(mb, f"AP_{i:03d}_{l}"), dict(len=L, kind="spear")
def torch(i, l, m):
    r = rng(900 + i); mb = PB(); L = 1.25; z = np.linspace(0, L - .16, (60, 12, 4)[l]); mb.col = (.05, .03, .02); C = np.c_[.006 * np.sin(z * 4), .005 * np.cos(z * 5), z]; lathe(mb, m['shaft'], C, .015 + .0015 * np.sin(z * 23), (16, 8, 4)[l], 1.2, .3); n = (40, 12, 5)[l]; t = np.linspace(0, 1, (40, 8, 4)[l]); T, A = np.meshgrid(t, np.arange(n) / n * 6.2832, indexing='ij'); R = np.interp(T, [0, .08, .3, .75, .95, 1], [.016, .045, .062, .066, .050, .004]) + .010 * (1 - 2 * np.abs(fbm(np.stack([np.cos(A) * 2, np.sin(A) * 2, T * 9 + A * .8], -1), i, 1, 3))) * (l == 0); mb.col = (.021, .020, .019); mb.grid(np.stack([R * np.cos(A), R * np.sin(A), L - .22 + T * .22], -1)[::-1], m['leather'], None, .8, .2, close=True); return out(mb, f"AP_{i:03d}_{l}"), dict(len=L, kind="torch")
def cloth_sheet(W, H, res, seed, wind, frames=56, tear=3, slack=1.05, ties=.45, strips=0, side=.55, bar=1., hem=.10, furl=0):
    """hangs from a top bar (y 0..W), tied to the pole (y=0) every `ties` m with slack between; wind to +Y with gusts to the side; strips = torn from the hem upwards"""
    ny, nz_ = int(W / res) + 1, int(H / res) + 1; r = rng(seed); Y, Z = np.meshgrid(np.linspace(0, W, ny), np.linspace(0, -H, nz_), indexing='ij'); X = np.stack([.02 * fbm(np.stack([Y * 3, Z * 3, Y * 0], -1), seed, 1), Y * .96 * bar + .004, Z * .985], -1).reshape(-1, 3); tier = []
    if furl:       # gathered in uneven folds against the pole, tied, twisted; opens below the last tie
        nf = r.uniform(2.3, 3.6); a = W / (2 * nf) * .5; ph = nf * Y / W + .22 * fbm(np.stack([Y * 5, Z * 1.6, Y * 0], -1), seed, 1, 2); tri = 1 - 4 * np.abs((ph % 1) - .5); tz_ = np.cumsum(r.uniform(.22, .62, 40)); tz_ = tz_[tz_ < H * furl]; amp = 1 - .72 * np.exp(-((Z[..., None] + tz_) / .05) ** 2).max(-1); amp = amp * (.8 + .5 * fbm(np.stack([Z * 1.7, Z * 0, Z * 0], -1), seed + 4, 1, 2)); u_ = .030 + a * (1 + tri) * amp * 1.7; w_ = (Y / W - .5) * (.16 if W > .35 else .09) * amp + .012 * fbm(np.stack([Y * 9, Z * 3, Y * 0], -1), seed + 5, 1); an = .5 * np.sin(Z * r.uniform(1., 2.4) + seed) + r.uniform(-.4, .4); X = np.stack([w_ * np.cos(an) - u_ * np.sin(an), u_ * np.cos(an) + w_ * np.sin(an) - .026, Z * .99], -1).reshape(-1, 3); tier = [int(round(t_ / H * (nz_ - 1))) for t_ in tz_]
    i = np.arange(ny * nz_).reshape(ny, nz_); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1); keep = np.ones(q.shape[:2], bool); cy, cz = (np.arange(ny - 1) + .5) / (ny - 1), (np.arange(nz_ - 1) + .5) / (nz_ - 1); ragged = lambda f, a, sd: a * np.abs(fbm(np.stack([cy * f, cy * 0, cy * 0], -1), sd, 1, 3)); lim = 1 - ragged(6, hem * 1.6, seed + 1) - ragged(21, hem * .7, seed + 2) - .22 * sst(.45, 1, cy) * r.random()
    cuts = np.sort(r.uniform(.12, .92, strips)) if strips else []
    for a_, y0 in enumerate(cuts): l = r.uniform(.22, .62); path = y0 + .05 * fbm(np.stack([cz * 5, cz * 0 + a_, cz * 0], -1), seed, 1) + .012 * fbm(np.stack([cz * 40, cz * 0 + a_, cz * 0], -1), seed, 1); keep &= ~((cz[None] > 1 - l) & (np.abs(cy[:, None] - path[None]) < .010 + .07 * np.maximum(cz[None] - 1 + l, 0) ** 1.3))
    if strips: b_ = np.searchsorted(cuts, cy); lim = lim - r.uniform(0, .30, strips + 1)[b_]
    keep &= cz[None] < lim[:, None]; fr = 1 - ragged(9, .10, seed + 9)[:1].mean() - .07 * np.abs(fbm(np.stack([cz * 17, cz * 0, cz * 0], -1), seed + 3, 1, 3)); keep &= cy[:, None] < np.where(cz > .04, fr, 1.)[None]      # the free edge is frayed too
    for _ in range(tear):
        if r.random() < .5: z0 = r.uniform(.30, .95); l = r.uniform(.2, .75); path = z0 + .03 * fbm(np.stack([cy * 9, cy * 0 + _, cy * 0], -1), seed, 1) + .05 * (cy - .5) * r.normal(); keep &= ~((cy[:, None] > 1 - l) & (np.abs(cz[None] - path[:, None]) < .003 + .012 * (cy[:, None] - 1 + l)))
        else: y0 = r.uniform(.2, .9); l = r.uniform(.12, .4); path = y0 + .06 * fbm(np.stack([cz * 14, cz * 0 + _, cz * 0], -1), seed, 1); keep &= ~((cz[None] > 1 - l) & (np.abs(cy[:, None] - path[None]) < .012 + .05 * (cz[None] - 1 + l)))
    for _ in range(r.integers(0, 4)): p = r.uniform(.15, .95, 2); keep &= ~(((cy[:, None] - p[0]) * W) ** 2 + ((cz[None] - p[1]) * H) ** 2 < r.uniform(.008, .03) ** 2)
    from collections import deque      # nothing that floats: only what still hangs together with the top row
    seen = np.zeros_like(keep); dq = deque((a_, 0) for a_ in range(ny - 1) if keep[a_, 0]); [seen.__setitem__(x, True) for x in dq]
    while dq:
        a_, b_ = dq.popleft()
        for c_, d_ in ((a_ + 1, b_), (a_ - 1, b_), (a_, b_ + 1), (a_, b_ - 1)):
            if 0 <= c_ < ny - 1 and 0 <= d_ < nz_ - 1 and keep[c_, d_] and not seen[c_, d_]: seen[c_, d_] = True; dq.append((c_, d_))
    keep = seen; F = q[keep]; me = bpy.data.meshes.new("f"); me.from_pydata(X.tolist(), [], F.tolist()); o = bpy.data.objects.new("f", me); s = bpy.context.scene; s.collection.objects.link(o); g = o.vertex_groups.new(name="pin"); top = [int(i[k, 0]) for k in np.unique(np.linspace(0, ny - 1, max(3, int(W / .13))).astype(int))]; tz = np.clip(np.r_[0, np.cumsum(np.full(int(H / ties) + 1, ties) * r.uniform(.6, 1.4, int(H / ties) + 1))] / H, 0, .97); tz = tz[r.random(len(tz)) < .86]; sd = [int(i[0, int(k * (nz_ - 1))]) for k in tz]; g.add((top if not furl else [int(x_) for x_ in i[:, 0]]) + sd + [int(x_) for j_ in tier for x_ in i[:, j_]], 1., 'REPLACE')
    for k, (d, st) in enumerate(((Vector((0, 1, -.06)), wind), (Vector((1 if seed % 2 else -1, .35, .1)), wind * side))): e = bpy.data.objects.new(f"w{k}", None); s.collection.objects.link(e); e.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); bpy.context.view_layer.objects.active = e; e.select_set(True); bpy.ops.object.forcefield_toggle(); e.field.type = 'WIND'; e.field.strength = st; e.field.flow = .5; e.field.noise = 5.; e.field.seed = seed + k
    c = o.modifiers.new("c", 'CLOTH'); z = c.settings; z.quality = 6; z.mass = .22; z.tension_stiffness = 22; z.compression_stiffness = 10; z.shear_stiffness = 4; z.bending_stiffness = .05; z.vertex_group_mass = "pin"; z.shrink_min = 1 - slack; z.shrink_max = 1 - slack; c.collision_settings.use_self_collision = False; c.point_cache.frame_end = frames
    for f in range(1, frames + 1): s.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; R = np.zeros(len(X) * 3); e.vertices.foreach_get('co', R); R = R.reshape(-1, 3); [bpy.data.objects.remove(x) for x in list(bpy.data.objects) if x.name[0] in "fw"]
    UV = np.stack([Y, -Z], -1).reshape(-1, 2); E_ = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]), 1); un, cn = np.unique(E_, axis=0, return_counts=True); be = un[cn == 1]; cnt = np.bincount(be.ravel(), minlength=len(R)).astype(float); mv = (cnt == 2) & (UV[:, 0] > res * .5) & (UV[:, 1] > res * .5) & (UV[:, 0] < W - res * .5)
    for it in range(7):          # torn threads, not a staircase
        for A_ in (R, UV): q_ = np.zeros_like(A_); np.add.at(q_, be[:, 0], A_[be[:, 1]]); np.add.at(q_, be[:, 1], A_[be[:, 0]]); A_[mv] = A_[mv] * .45 + .55 * (q_[mv] / cnt[mv][:, None])
    u, inv = np.unique(F, return_inverse=True); cloth_sheet.tier = [j_ / (nz_ - 1) * H for j_ in tier]; return R[u], inv.reshape(-1, 4), UV[u], i
def design(uv, W, H, side, k, seed):
    """invented plain shapes: bands, halves, a ring, brush strokes; dull old dyes: indigo, grey, rust, raw hemp"""
    P = dict(B=[(.066, .036, .029), (.120, .102, .078), (.056, .042, .034), (.070, .066, .063)], A=[(.040, .050, .078), (.150, .140, .122), (.100, .112, .130), (.150, .135, .115)])[side]; a, b = np.array(P[k % 4]), np.array(P[(k + 1 + k // 4) % 4]); y, z = uv[:, 0] / W, uv[:, 1]; n = fbm(np.c_[uv * 14, uv[:, 0] * 0], seed, 1, 3) * .012; t = [np.abs(z - H * .30 + n) < .11, z + n < H * .33, (np.abs(np.hypot((y - .5) * W, z - H * .20) + n - W * .26) < W * .075), z * 0 > 1, y + n * 3 < .5, (np.abs(z - H * .2 + (y - .5) * .5 + n) < .07) | (np.abs(z - H * .32 + (y - .5) * .5 + n) < .07), z * 0 > 1][(k * 3 + seed) % 7]; return np.where(t[:, None], b, a)
# style of every banner: W, H, wind, slack, ties, strips, sideways gust. f = furled round the pole
STY = [dict(W=.52, H=3.0, wind=170, strips=0, side=.8), dict(W=.46, H=2.7, wind=130, strips=3, side=1.), dict(W=.60, H=2.3, wind=260, strips=1, side=.5), dict(W=.44, H=3.2, wind=90, strips=0, side=1.3), dict(f=1, H=2.4), dict(f=1, H=2.9), dict(W=.40, H=2.1, wind=330, strips=4, side=.5), dict(W=.56, H=2.6, wind=110, strips=2, side=1.1),
       dict(W=.48, H=3.3, wind=210, strips=2, side=.7), dict(W=.50, H=2.0, wind=150, strips=5, side=.9), dict(f=1, H=1.9), dict(W=.42, H=2.9, wind=70, strips=1, side=1.6), dict(W=.54, H=1.7, wind=420, strips=3, side=.4), dict(f=1, H=2.6), dict(W=.46, H=2.5, wind=240, strips=0, side=.8), dict(W=.38, H=3.0, wind=140, strips=4, side=1.)]
def flag(i, m, small=False):
    side = "BA"[i % 2]; r = rng(800 + i + 50 * small); st = dict(STY[(i - 12) * 5 % 16 if small else i]); mb = PB(); sc = .36 if small else 1.; top = r.uniform(1.25, 1.65) if small else 5.1; off = .012 if small else .026; mb.wf = 'chest'; k = .55 if small else 1.
    if small: st["H"] = r.uniform(.55, 1.05); st["W"] = r.uniform(.22, .32); st["strips"] = 2 + i % 4; st["side"] = r.uniform(.9, 1.9); st["wind"] = r.uniform(180, 520)
    H = st["H"]; W = st.get("W", .3); furl = "f" in st; W = W if not furl else (r.uniform(.24, .30) if small else r.uniform(.42, .58))
    R, F, uv, _ = cloth_sheet(W, H, (.013 if small else .021), 800 + i, st.get("wind", 130) * (1.15 if small else 1.), tear=(2 + i % 3) if not furl else 0, slack=(r.uniform(1.12, 1.22) if small else r.uniform(1.07, 1.14)) if not furl else 1.0, ties=(.34 if small else .5), strips=st.get("strips", 2), side=st.get("side", 1.), hem=.10, furl=0 if not furl else r.uniform(.62, .86)); C = design(uv, W, H, side, i + i // 4, i)
    if furl:
        for t_ in cloth_sheet.tier: z0 = top - t_ * .99; mb.col = (.16, .135, .10); q_ = r.uniform(1., 1.4); K.tube(mb, m['cloth'], [[.030 * k * q_ * math.cos(b), .030 * k + .040 * k * q_ * math.sin(b), z0 + .012 * k * math.sin(b + t_ * 9) + .004 * b * k] for b in np.linspace(0, 12.566, 25)], .0050 * k, k=5, step=.012, wear=0)
    mb.add(R + [0, off, top], np.asarray(F), m['flag'], uv, 0., r.random()); mb.c[-1] = np.array(C); z = np.linspace(0, top + .03, 40 if small else 90); rr = np.interp(z, [0, top], [.011, .008] if small else [.030, .019]); lathe(mb, m['shaft'], np.c_[.010 * np.sin(z * 1.4) * (z / 5), .012 * (z / 5) ** 2, z], rr, 10, 1.1, .3); mb.col = (.05, .032, .022)
    if not furl: dr = r.uniform(-.02, .05) * (W / .5); K.tube(mb, m['wood'], [[0, -.03, top + .006], [0, W * .5, top + .012 - dr * .4], [0, W + .03, top + .004 - dr]], .006 if small else .010, k=7, step=.05)
    if not furl:
        for zz in np.arange(.08, H, .24): mb.col = (.14, .12, .10); K.tube(mb, m['cloth'], [[.02 * math.cos(a) * (.6 if small else 1.3), (off * .5 + .02 * math.sin(a)) * (.6 if small else 1.3), top - zz] for a in np.linspace(0, 6.283, 9)], .0045, k=5, step=.012, wear=0)
    if small: return out(mb, f"AP_{i:03d}_0"), dict(len=top, kind="sashi", side=side)
    return out(mb, f"AF_{i:03d}"), dict(side=0 if side == "B" else 1, furl=int(furl))
def save(name, obs, meta): f = P(f"work/ARMY/data/{name}.blend"); bpy.data.libraries.write(f + ".tmp", set(obs), compress=False); os.replace(f + ".tmp", f); json.dump(meta, open(f[:-6] + ".json", "w"))
def dec(me, nf, name):
    t = bpy.data.objects.new("t", me); bpy.context.scene.collection.objects.link(t); d = t.modifiers.new("d", 'DECIMATE'); d.ratio = min(1, nf / (2 * len(me.polygons))); q = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t); q.name = name; return q
if __name__ == "__main__":
    a = args(); reset(); m = mats(); obs = []; meta = []; ob = lambda me: obs.append(bpy.data.objects.new(me.name, me)); t0 = time.time()
    if a[0] == "spears":
        for i in range(12):
            for l in range(3): me, s = (spear if i < 10 else torch)(i, l, m); ob(me)
            meta.append(s); print(i, s, [len(x.data.polygons) for x in obs[-3:]])
        save("spears", obs, meta)
    if a[0] == "sashi":
        for i in [int(x) for x in a[1].split(",")]: me, s = flag(i, m, True); ob(me); ob(dec(me, 1600, f"AP_{i:03d}_1")); ob(dec(me, 220, f"AP_{i:03d}_2")); save(f"sashi_{i:03d}", obs, s); obs.clear(); print(i, s, f"{time.time()-t0:.0f}s", flush=True)
    if a[0] == "flags":
        for i in [int(x) for x in a[1].split(",")]: me, s = flag(i, m); ob(me); save(f"flag_{i:03d}", obs, s); obs.clear(); print(i, s, len(me.polygons), f"{time.time()-t0:.0f}s", flush=True)
