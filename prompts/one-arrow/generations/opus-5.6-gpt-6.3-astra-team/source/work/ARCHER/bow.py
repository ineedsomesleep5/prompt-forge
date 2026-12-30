"""The war bow and its string. Mesh is built straight along Z (z = arc length), 72+67 bones bend it by work/ARCHER/bow.npz (physics), keyed per film frame.
tools/q.py cpu -- --python work/ARCHER/bow.py        -> publish/BOW.blend, collection BOW (objects ARCHER_stave, ARCHER_rattan, ARCHER_string, ARCHER_hoar, rig ARCHER_BOWRIG, empty ARCHER_BOWROOT)"""
import sys; sys.path.insert(0, 'core'); sys.path.insert(0, 'work/ARCHER'); from common import *
import numpy as np, armour_kit as K
D = dict(np.load(P('work/ARCHER/bow.npz'))); NB, NS, iN, iG = (int(D[k]) for k in ('NB', 'NS', 'iN', 'iG')); S = D['S']; L = S[-1]; F0 = D['pos'][97]; BOW_Y = .019
reset(); c = coll('BOW'); rng = np.random.default_rng(7); sst = K.sst
# ---------------------------------------------------------------- materials
def M_bow():
    m = bpy.data.materials.new('ARCHER_bow_lacquer'); k = K.NT(m); co = k.attr('rco', True); w = k.attr('wear'); z = k.n('ShaderNodeSeparateXYZ'); k.set(z.inputs[0], co)
    st = k.n('ShaderNodeMapping'); k.set(st.inputs['Vector'], co); st.inputs['Scale'].default_value = (1, 1, .035); fib = k.noise(st.outputs[0], 900, 4, .6); fib2 = k.noise(st.outputs[0], 260, 3, .6)
    n1 = k.noise(co, 24, 5, .62); n2 = k.noise(co, 190, 5, .65); n3 = k.noise(co, 1100, 3, .6)
    e = k.m('ADD', k.m('MULTIPLY', w, .85), k.m('ADD', k.m('MULTIPLY', k.m('SUBTRACT', n2, .5), 1.1), k.m('MULTIPLY', k.m('SUBTRACT', n1, .5), 1.0))); chip = k.ss(e, .52, .60); deep = k.ss(e, .70, .80)
    lac = k.mix(k.ss(n1, .3, .7), (.020, .016, .014), (.034, .024, .018)); brown = k.mix(k.ss(fib2, .3, .7), (.10, .052, .024), (.045, .022, .012)); bam = k.mix(k.ss(fib, .3, .7), (.36, .24, .115), (.20, .12, .055))
    base = k.mix(deep, k.mix(chip, lac, brown), bam)
    mp = k.n('ShaderNodeMapping'); k.set(mp.inputs['Vector'], co); mp.inputs['Rotation'].default_value = (.1, .25, .3); mp.inputs['Scale'].default_value = (1, 1, .05); q = k.noise(mp.outputs[0], 420, 1, .5, .15); sc = k.m('MULTIPLY', k.ss(k.m('ABSOLUTE', k.m('SUBTRACT', q, .5)), 0, .012, 1., 0.), k.ss(k.noise(co, 50, 2), .5, .62))
    base = k.mix(k.m('MULTIPLY', sc, .35), base, (.14, .11, .09)); dust = k.m('MULTIPLY', k.ss(k.m('ADD', n1, k.m('MULTIPLY', n2, .5)), .72, .95), .35); base = k.mix(dust, base, (.12, .10, .085))
    h = k.m('ADD', k.m('MULTIPLY', fib2, .35), k.m('ADD', k.m('MULTIPLY', n2, .16), k.m('MULTIPLY', k.m('SUBTRACT', 1., chip), .5))); nb = k.bump(h, .00045, .8); lq = k.m('SUBTRACT', 1., chip)
    ro = k.f(chip, k.m('ADD', .22, k.m('MULTIPLY', k.ss(n2, .3, .75), .24)), .62); ro = k.f(k.m('MULTIPLY', sc, .6), ro, .55); ro = k.f(dust, ro, .8)
    k.out(Base_Color=base, Roughness=ro, IOR=1.52, Normal=nb, Coat_Weight=k.m('MULTIPLY', lq, .5), Coat_Roughness=k.m('ADD', .26, k.m('MULTIPLY', n1, .26)), Coat_IOR=1.5); return m
def M_rattan():
    m = bpy.data.materials.new('ARCHER_rattan'); k = K.NT(m); co = k.attr('rco', True); w = k.attr('wear'); rn = k.attr('rnd'); uv = k.n('ShaderNodeSeparateXYZ'); k.set(uv.inputs[0], k.attr('cuv', True)); u, v = uv.outputs[0], uv.outputs[1]
    n1 = k.noise(co, 60, 5, .65); n2 = k.noise(co, 700, 3, .6); fb = k.n('ShaderNodeCombineXYZ'); k.set(fb.inputs[0], k.m('MULTIPLY', u, 14)); k.set(fb.inputs[1], k.m('MULTIPLY', v, 60)); k.set(fb.inputs[2], rn); f = k.noise(fb.outputs[0], 1.6, 3, .6)
    c0 = k.mix(k.ss(k.m('ADD', k.m('MULTIPLY', rn, .6), k.m('MULTIPLY', n1, .5)), .2, .9), (.42, .33, .20), (.26, .17, .085)); c0 = k.mix(k.m('MULTIPLY', k.ss(f, .45, .75), .5), c0, (.17, .10, .048)); c0 = k.mix(w, c0, (.055, .036, .022)); g = k.ss(k.m('ADD', n1, k.m('MULTIPLY', n2, .4)), .62, .86); c0 = k.mix(k.m('MULTIPLY', g, .8), c0, (.05, .036, .026))
    k.out(Base_Color=c0, Roughness=k.m('ADD', .34, k.m('MULTIPLY', n2, .35)), IOR=1.5, Normal=k.bump(k.m('ADD', f, k.m('MULTIPLY', n2, .4)), .00022, .8), Coat_Weight=.35, Coat_Roughness=.22); return m
def M_hemp():
    m = bpy.data.materials.new('ARCHER_hemp'); k = K.NT(m); co = k.attr('rco', True); rn = k.attr('rnd'); uv = k.n('ShaderNodeSeparateXYZ'); k.set(uv.inputs[0], k.attr('cuv', True)); u, v = uv.outputs[0], uv.outputs[1]
    th = k.m('SINE', k.m('ADD', k.m('MULTIPLY', u, 56), k.m('MULTIPLY', v, 3900))); n1 = k.noise(co, 90, 4, .6); n2 = k.noise(co, 1500, 3, .6); st = k.m('ABSOLUTE', k.m('COSINE', k.m('MULTIPLY', u, math.pi)))
    c0 = k.mix(k.ss(n1, .3, .7), (.40, .30, .175), (.24, .165, .09)); c0 = k.mix(k.ss(th, .2, -.9, 0., .55), c0, (.10, .065, .035)); c0 = k.mix(k.m('MULTIPLY', k.ss(st, .4, .0), .8), c0, (.05, .033, .02))
    k.out(Base_Color=c0, Roughness=k.m('ADD', .42, k.m('MULTIPLY', n2, .3)), Normal=k.bump(k.m('ADD', k.m('MULTIPLY', th, .5), n2), .00018, 1.), Coat_Weight=.35, Coat_Roughness=.30, Coat_IOR=1.44, Subsurface_Weight=.12, Subsurface_Radius=(.001, .0006, .0003)); return m
def M_ice():
    m = bpy.data.materials.new('ARCHER_hoar'); m['wet'] = 'none'; k = K.NT(m); k.out(Base_Color=(.62, .65, .69), Roughness=.50, IOR=1.31, Transmission_Weight=.25, Subsurface_Weight=.0, Specular_IOR_Level=.3); return m
bow, rat, hemp, ice = M_bow(), M_rattan(), M_hemp(), M_ice(); lea = K.leather('B', 'ARCHER_grip_leather'); red = K.lacquer('B', 'ARCHER_red_lacquer', mud=False)
# ---------------------------------------------------------------- section of the stave
sG = S[iG]
def half(s):
    s = np.asarray(s, float); r = np.where(s < sG, (sG - s) / sG, (s - sG) / (L - sG)); w = .0116 * (1 - .06 * sst(.0, .25, r) - .34 * sst(.45, 1., r)); t = .0112 * (1 - .12 * sst(.05, .35, r) - .40 * sst(.4, 1., r)); return w, t
NODES = [.17, .37, .55, .93, 1.12, 1.33, 1.55, 1.76, 1.95, 2.08]
def surf(s, a, off=0.):
    """point of the stave surface: s along, a angle (0 = back of the bow, +x, towards the target). off = metres above it"""
    s, a = np.broadcast_arrays(np.asarray(s, float), np.asarray(a, float)); w, t = half(s); ca, sa = np.cos(a), np.sin(a); n = 3.1
    k = (np.abs(ca / t) ** n + np.abs(sa / w) ** n) ** (-1 / n); k = k * (1 + .010 * K.wob(s, 1., 17) + .012 * K.wob(s + a * .02, 2.2, 55))
    for q in NODES: d = (s - q - .003 * np.sin(q * 40)) / .0035; k = k + np.abs(ca) ** .5 * (.00055 * np.exp(-d * d) - .00030 * np.exp(-((d - 2.1) / 1.1) ** 2))
    lam = np.abs(sa) > .72; k = k - np.where(lam, .00010 * (1 + np.sin(ca * t / .0021 * 6.283)), 0)       # laminations just felt on the sides
    k = k + off; return np.stack([k * ca, k * sa, s], -1)
A = np.arange(40) / 40 * 2 * np.pi
# ---------------------------------------------------------------- stave
mb = K.MB(); s = np.concatenate([np.arange(0, L, .0022), [L]]); P0 = surf(s[:, None], A[None]); edge = np.clip(np.abs(np.sin(2 * A)) ** 3, 0, 1)
wr = np.broadcast_to(.10 + .42 * edge[None], P0.shape[:2]).copy(); wr += .25 * sst(.10, .0, np.abs(s - sG - .06))[:, None]; mb.grid(P0[:, ::-1], bow, np.stack(np.broadcast_arrays(A[None, ::-1] / 6.283, s[:, None]), -1), wr[:, ::-1], .4, close=True)
for e, sg in ((0, 1), (1, -1)):       # carved tips
    z0 = 0 if e == 0 else L; q = np.linspace(0, 1, 14); w, t = half(z0); r = np.sqrt(np.clip(1 - q ** 2.4, 0, 1)); PT = np.stack([np.stack([surf(z0, a)[0] * r + .004 * q ** 2, surf(z0, a)[1] * r, z0 - sg * q * .034], -1) for a in A], 1); mb.grid(PT[:, ::(-1 if e else 1)], bow, None, .35, .2, close=True)
o_st = mb.object('ARCHER_stave', c)
# ---------------------------------------------------------------- shigeto: rattan bindings, wound by hand
mb = K.MB(); g0, g1 = sG - .062, sG + .058
def band(s0, n, pitch=.0031, mat=rat, h=.00095, seed=0):
    r_ = np.random.default_rng(seed); m = 9; k = 48; a = np.arange(k) / k * 2 * np.pi; u = np.arange(n * m + 1) / m; ph = u[:, None] - a[None] / (2 * np.pi); ph0 = np.floor(ph); fr = ph - ph0; jit = r_.normal(0, .06, n + 3); jh = r_.uniform(.8, 1.12, n + 3); i = np.clip(ph0.astype(int) + 1, 0, n + 2)
    hh = h * np.sqrt(np.clip(1 - (2 * fr - 1) ** 2, 0, 1)) ** .8 * jh[i]; hh = np.where((ph0 < 0) | (ph0 >= n), -.0004, hh); z = s0 + (u[:, None] + jit[i] * .5) * pitch; z = np.maximum.accumulate(z, 0)
    Q = surf(z, np.broadcast_to(a[None], z.shape), 0.) ; Q2 = surf(z, np.broadcast_to(a[None], z.shape), hh + .00015); mb.grid(Q2[:, ::-1], mat, np.stack([fr, ph * .075], -1)[:, ::-1], np.clip(1 - 3.2 * np.sqrt(np.clip(1 - (2 * fr - 1) ** 2, 0, 1)), 0, 1)[:, ::-1] * .9, r_.uniform(.1, .9), close=True); return s0 + n * pitch
x = .055; sd = 1; r_ = np.random.default_rng(12); marks = []
while x < L - .05:
    n = int(r_.choice([4, 6, 7, 10, 15], p=[.25, .25, .2, .2, .1]))
    if x + n * .0031 > g0 - .012 and x < g1 + .075: x = g1 + .080; continue
    e = band(x, n, seed=sd); marks.append((x, e)); sd += 1; x = e + r_.choice([.028, .042, .058, .075, .10], p=[.15, .3, .3, .15, .1]) * r_.uniform(.85, 1.15)
band(g1 + .001, 19, .0031, seed=90); band(g0 - .016, 5, seed=91)          # arrow rest binding above the hand, one below
for i, (x, e) in enumerate(marks):                                      # thin red silk rings beside some bands
    if i % 3 == 1: band(e + .0015, 3, .0012, red, .0005, 200 + i)
# grip: one long strip of smoked leather, edges overlapping
m_ = 13; pitch = .0185; n = int((g1 - g0) / pitch) + 1; k = 56; a = np.arange(k) / k * 2 * np.pi; u = np.arange(n * m_ + 1) / m_; ph = u[:, None] - a[None] / 6.2832; fr = ph - np.floor(ph); z = np.clip(g0 + u[:, None] * pitch * np.ones_like(a)[None], g0, g1); hh = .0010 + .0011 * fr ** 6 - .0006 * np.exp(-(fr / .05) ** 2) + .00022 * K.wob(z * 9 + a[None] * .7, 3, 40)
mb.grid(surf(z, np.broadcast_to(a[None], z.shape), hh)[:, ::-1], lea, np.stack([fr, ph], -1)[:, ::-1], (.75 * sst(.86, .99, fr) + .3 * sst(.3, .9, np.abs(np.sin(2 * a)))[None])[:, ::-1], .5, close=True)
o_rt = mb.object('ARCHER_rattan', c)
# ---------------------------------------------------------------- string: three strands of hemp, waxed; served where the arrow sits; loops at the ends
mb = K.MB(); np.random.seed(3); q = np.r_[F0[:1], F0[NB:], F0[NB - 1:NB]]; Ls = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; LS = Ls[-1]; zN = Ls[iN + 1]; print('string length', LS, 'nock at', zN)
def rope(z0, z1, r, ply=3, tw=.011, k=18, step=.0009, rnd=.3, taper=None):
    z = np.arange(z0, z1 + step, step); a = np.arange(k) / k * 2 * np.pi; ph = a[None] * ply + z[:, None] / tw * 2 * np.pi; R = r * (.80 + .22 * np.abs(np.cos(ph / 2)) ** .6) * (1 + .05 * K.wob(z, 2, 70) + .03 * K.wob(z, 5, 310))[:, None]
    if taper is not None: R = R * taper(z)[:, None]
    wx = .00025 * K.wob(z, 1, 45); wy = .00025 * K.wob(z, 4, 38); PP = np.stack([wx[:, None] + R * np.cos(a), wy[:, None] + R * np.sin(a), np.broadcast_to(z[:, None], R.shape)], -1); mb.grid(PP[:, ::-1], hemp, np.stack([ph / 6.283, np.broadcast_to(z[:, None], ph.shape)], -1)[:, ::-1], 0., rnd, close=True)
rope(0, LS, .00150)
# serving: thin waxed thread wound tight, 11 cm, thicker where the nock sits
zz = np.arange(zN - .060, zN + .050, .00011); k = 16; a = np.arange(k) / k * 2 * np.pi; ph = zz[:, None] / .00062 - a[None] / 6.2832; fr = ph - np.floor(ph); R = .00172 + .00042 * np.exp(-((zz - zN) / .010) ** 4)[:, None] + .00020 * np.sqrt(np.clip(1 - (2 * fr - 1) ** 2, 0, 1)); R *= (sst(0, .004, zz - zz[0]) * sst(0, .004, zz[-1] - zz))[:, None] * .25 + .75
mb.grid(np.stack([R * np.cos(a), R * np.sin(a), np.broadcast_to(zz[:, None], R.shape)], -1)[:, ::-1], hemp, np.stack([ph * .33, np.broadcast_to(zz[:, None] * 3, ph.shape)], -1)[:, ::-1], 0., .75, close=True)
# single fibres standing off
nf = 2600; zf = rng.uniform(.01, LS - .01, nf); af = rng.uniform(0, 6.283, nf); lf = np.clip(rng.lognormal(np.log(.0032), .55, nf), .001, .014); t = np.linspace(0, 1, 6); d0 = np.stack([np.cos(af), np.sin(af), rng.normal(0, 1.1, nf)], 1); d0 /= np.linalg.norm(d0, axis=1, keepdims=True); d1 = rng.normal(0, .7, (nf, 3))
cen = np.stack([np.cos(af) * .0013, np.sin(af) * .0013, zf], 1)[:, None] + (d0[:, None] * t[None, :, None] + d1[:, None] * (t ** 2)[None, :, None]) * lf[:, None, None]
def hairs(cen, rad, mat, rnd):
    n, m = cen.shape[:2]; T = np.gradient(cen, axis=1); T /= np.linalg.norm(T, axis=2, keepdims=True) + 1e-12; X = np.cross(T, [.31, .22, .92]); X /= np.linalg.norm(X, axis=2, keepdims=True) + 1e-12; Y = np.cross(T, X); V_ = np.stack([cen + rad * (X * math.cos(b) + Y * math.sin(b)) for b in (0, 2.094, 4.189)], 2); i = np.arange(n * m * 3).reshape(n, m, 3)
    f = np.concatenate([np.stack([i[:, :-1, j], i[:, :-1, (j + 1) % 3], i[:, 1:, (j + 1) % 3], i[:, 1:, j]], -1).reshape(-1, 4) for j in range(3)]); mb.add(V_.reshape(-1, 3), f, mat, None, 0., np.repeat(rnd, m * 3))
hairs(cen, (.000045 * (1 - .75 * t))[None, :, None], hemp, rng.random(nf))
o_s = mb.object('ARCHER_string', c)
# hoar frost: little ice needles grown on the weather side of string and stave (they jump off at the release: beats/B2.py)
def hoar(pc, nn, ln, r, seed, name):
    mb2 = K.MB(); R = np.random.default_rng(seed); n = len(pc); d = nn + R.normal(0, .45, (n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); x_ = np.cross(d, [.3, .2, .9]); x_ /= np.linalg.norm(x_, axis=1, keepdims=True) + 1e-9; y_ = np.cross(d, x_); base = pc - nn * .0002
    V_ = np.concatenate([np.stack([base + r[:, None] * (x_ * math.cos(b) + y_ * math.sin(b)) for b in (0, 2.094, 4.189)], 1), np.stack([base + d * ln[:, None] * .55 + 1.35 * r[:, None] * (x_ * math.cos(b) + y_ * math.sin(b)) for b in (.5, 2.6, 4.7)], 1), (base + d * ln[:, None])[:, None]], 1); i = np.arange(n * 7).reshape(n, 7)
    f = np.concatenate([np.stack([i[:, j], i[:, (j + 1) % 3], i[:, 3 + (j + 1) % 3], i[:, 3 + j]], -1) for j in range(3)] + [np.stack([i[:, 3 + j], i[:, 3 + (j + 1) % 3], i[:, 6], i[:, 6]], -1) for j in range(3)]); mb2.add(V_.reshape(-1, 3), f, ice, None, 0., np.repeat(R.random(n), 7)); o = mb2.object(name, c, smoothing=False); return o
n = 9000; z_ = rng.uniform(.03, LS - .03, n); cl = .5 + .5 * K.wob(z_, 7, 60); keep = (rng.random(n) < .25 + .9 * cl) & (np.abs(z_ - zN) > .030); z_ = z_[keep]; a_ = rng.normal(2.2, .9, len(z_)); nn = np.stack([np.cos(a_), np.sin(a_), 0 * a_], 1); hs = hoar(nn * .00142 + np.c_[0 * z_, 0 * z_, z_], nn, np.clip(rng.lognormal(np.log(.0011), .5, len(z_)), .0004, .004), np.clip(rng.lognormal(np.log(.00010), .3, len(z_)), .00005, .0002), 1, 'ARCHER_hoar_string')
n = 30000; z_ = rng.uniform(.02, L - .02, n); a_ = rng.normal(2.4, .75, n) * np.where(rng.random(n) < .75, 1, -1); cl = .5 + .5 * K.wob(z_ + a_ * .02, 9, 34); keep = (rng.random(n) < .1 + 1.0 * cl ** 1.5) & ((z_ < g0 - .01) | (z_ > g1 + .02)); z_, a_ = z_[keep], a_[keep]; p_ = surf(z_, a_, .0002); p2 = surf(z_, a_, .001); nn = K.nz(p2 - p_); hb = hoar(p_, nn, np.clip(rng.lognormal(np.log(.0010), .5, len(z_)), .0004, .0035), np.clip(rng.lognormal(np.log(.00014), .35, len(z_)), .00006, .0003), 2, 'ARCHER_hoar_stave')
# ---------------------------------------------------------------- rig
ad = bpy.data.armatures.new('ARCHER_BOWRIG'); ro = bpy.data.objects.new('ARCHER_BOWRIG', ad); c.objects.link(ro); bpy.context.view_layer.objects.active = ro; bpy.ops.object.mode_set(mode='EDIT')
def chain(pre, zz):
    for i in range(len(zz) - 1): e = ad.edit_bones.new(f'{pre}{i:03d}'); e.head = (0, 0, zz[i]); e.tail = (0, 0, zz[i + 1]); e.roll = 0
chain('b', S); chain('s', Ls); bpy.ops.object.mode_set(mode='OBJECT'); ro.hide_render = True
def weigh(o, pre, zz):
    n = len(o.data.vertices); co = np.empty(n * 3, 'f'); o.data.vertices.foreach_get('co', co); z = np.clip(co.reshape(-1, 3)[:, 2], zz[0], zz[-1]); m = .5 * (zz[1:] + zz[:-1]); nb = len(m); x = np.interp(z, m, np.arange(nb)); i = np.minimum(x.astype(int), nb - 2); w = x - i
    gr = [o.vertex_groups.new(name=f'{pre}{j:03d}') for j in range(nb)]; lv = np.round(w * 40).astype(int)
    for j in range(nb):
        for a_, l_ in ((i == j, 40 - lv), (i + 1 == j, lv)):
            ix = np.nonzero(a_ & (l_ > 0))[0]
            for q in np.unique(l_[ix]): gr[j].add(ix[l_[ix] == q].tolist(), q / 40, 'REPLACE')
    m_ = o.modifiers.new('RIG', 'ARMATURE'); m_.object = ro; o.parent = ro
for o in (o_st, o_rt, hb): weigh(o, 'b', S)
for o in (o_s, hs): weigh(o, 's', Ls)
# keys: whole frames while he draws, eighths of a frame after the release
FR = np.r_[-1, D['frames'][:97], np.arange(97, 172.01, .25)]; sub = D['sub']
def nodes(f):
    if f < 97: return D['pos'][int(max(f, 0))]
    x_ = min((f - 97) / .125, len(sub) - 1.001); i = int(x_); return sub[i] * (1 - (x_ - i)) + sub[i + 1] * (x_ - i)
sys.path.insert(0, P('core')); import path
fx = float(D['fexit']); rest = {b.name: np.array(b.matrix_local) for b in ad.bones}; ks = {b: [] for b in rest}
grip = np.array([.72, BOW_Y, 1.452])
for f in FR:
    N = nodes(f); B = N[:NB]; q = np.r_[N[:1], N[NB:], N[NB - 1:NB]]; h = np.abs(np.linspace(-1, 1, len(q))); idx = np.arange(len(q)); yS = BOW_Y * np.where(idx < iN + 1, 1 - idx / (iN + 1.), (idx - iN - 1) / (len(q) - 2. - iN)) ** .8
    if f > fx: g = sst(0, 14, f - fx); yS = yS * (1 - g) + g * (BOW_Y * .55 * np.ones(len(q)) + BOW_Y * .45 * h ** 2)
    for pre, pts, y in (('b', B, np.full(NB, BOW_Y)), ('s', q, yS)):
        P3 = np.c_[pts[:, 0], y, pts[:, 1]]; d = np.diff(P3, axis=0); ln = np.linalg.norm(d, axis=1); zd = d / ln[:, None]; yv = np.array([0, 1., 0]) - zd * zd[:, 1:2]; yv /= np.linalg.norm(yv, axis=1, keepdims=True); xv = np.cross(yv, zd); z0 = S if pre == 'b' else Ls
        for i in range(len(d)):
            M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = xv[i], yv[i], zd[i]; T = np.eye(4); T[2, 3] = -z0[i]; M[:3, 3] = P3[i]; ks[f'{pre}{i:03d}'].append(np.linalg.inv(rest[f'{pre}{i:03d}']) @ (M @ T) @ rest[f'{pre}{i:03d}'])
act = bpy.data.actions.new('ARCHER_BOW'); sl = act.slots.new('OBJECT', ro.name); ro.animation_data_create().action = act; ro.animation_data.action_slot = sl; lay = act.layers.new('L'); st_ = lay.strips.new(type='KEYFRAME'); cb = st_.channelbag(sl, ensure=True)
def fcurve(dp, i, v):
    fc = cb.fcurves.new(dp, index=i); fc.keyframe_points.add(len(FR)); co = np.empty(2 * len(FR), 'f'); co[0::2] = FR; co[1::2] = v; fc.keyframe_points.foreach_set('co', co); fc.keyframe_points.foreach_set('interpolation', [1] * len(FR)); fc.update()
for b, l_ in ks.items():
    loc = np.array([m[:3, 3] for m in l_]); qs = []
    for m in l_:
        q_ = Matrix(m[:3, :3].tolist()).to_quaternion()
        if qs and qs[-1].dot(q_) < 0: q_.negate()
        qs.append(q_)
    ro.pose.bones[b].rotation_mode = 'QUATERNION'; qs = np.array([list(q_) for q_ in qs])
    for i in range(3): fcurve(f'pose.bones["{b}"].location', i, loc[:, i])
    for i in range(4): fcurve(f'pose.bones["{b}"].rotation_quaternion', i, qs[:, i])
# the bow turns in the open hand after the shot (yugaeri), starts once the string has stopped
e = bpy.data.objects.new('ARCHER_BOWROOT', None); c.objects.link(e); e.location = grip; ro.parent = e; ro.matrix_parent_inverse = Matrix.Translation(-Vector(grip))
for f in range(96, 173): t_ = max(0., path.tw(f) - path.tw(fx)); e.rotation_euler = (math.radians(4 * sst(0, .02, t_)), math.radians(-6 * sst(0, .02, t_)), min(4.7, 110 * (t_ - .003 * (1 - math.exp(-t_ / .003))))); e.keyframe_insert('rotation_euler', frame=f)
for o in (o_st, o_rt, o_s, hs, hb): print(o.name, len(o.data.polygons))
for o in c.objects: o['part'] = 'BOW'
bpy.context.scene.frame_set(97); publish('BOW')
