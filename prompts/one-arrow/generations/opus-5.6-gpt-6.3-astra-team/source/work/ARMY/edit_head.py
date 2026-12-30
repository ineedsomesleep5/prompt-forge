p='work/ARMY/parts.py'; s=open(p,encoding='utf8').read()
# 1 face: cut the sockets, real eyes and lids (macro level only)
a="    u, inv = np.unique(f, return_inverse=True); ff = inv.reshape(-1, 3); mb.col = (.17, .085, .050); mb.wf = ['head', 'neck']; mb.add(BV[u], np.c_[ff, ff[:, 2]], m['skin'], BV[u][:, :2], 0., .5)\n"
assert a in s
b='''    if q == 0: ce_ = BV[f].mean(1); f = f[~((ce_[:, 1] < -.10) & (((np.abs(ce_[:, 0]) - EX) / .0195) ** 2 + ((ce_[:, 2] - EZ) / .0112) ** 2 < 1))]
    u, inv = np.unique(f, return_inverse=True); ff = inv.reshape(-1, 3); sk = np.array([(.150, .078, .047), (.115, .058, .034), (.180, .098, .062)][seed % 3]); mb.col = sk; mb.wf = ['head', 'neck']; mb.add(BV[u], np.c_[ff, ff[:, 2]], m['skin'], BV[u][:, :2], 0., .5)
    if q == 0: eyes(mb, m, sk, seed, r, gaze)
'''
s=s.replace(a,b)
s=s.replace("def head(mb, m, c, seed, q=0, mask=True):","""EX, EZ = .0318, 1.6345
def eyes(mb, m, sk, seed, r, gaze=(0, 0)):
    \"\"\"wet eyeballs, lids that grow out of the face, lashes. gaze = degrees to own left, up\"\"\"
    from scipy.interpolate import LinearNDInterpolator
    k = (BV[:, 1] < -.095) & (np.abs(BV[:, 2] - EZ) < .045); fy = LinearNDInterpolator(BV[k][:, [0, 2]], BV[k][:, 1]); Re = .0121; op = r.uniform(.72, 1.); mb.wf = 'head'
    for sg in (1, -1):
        c = np.array([sg * EX, float(fy(sg * EX, EZ)) + Re + .0022, EZ]); g = np.array([math.sin(math.radians(gaze[0])), -1, math.tan(math.radians(gaze[1]))]); g /= np.linalg.norm(g); a1 = nz(np.cross([0, 0, 1.], g)); a2 = np.cross(g, a1)
        th = np.r_[np.linspace(0, .56, 30), np.linspace(.60, 1.9, 26)]; ph = np.arange(48) / 48 * 6.2832; T, F_ = np.meshgrid(th, ph, indexing='ij'); R = Re * (1 + .055 * np.sqrt(np.clip(1 - (T / .53) ** 2, 0, 1))); X = c + (R * np.cos(T))[..., None] * g + (R * np.sin(T))[..., None] * (np.cos(F_)[..., None] * a1 + np.sin(F_)[..., None] * a2)
        st = .5 + .5 * np.sin(F_ * 23 + 3 * np.sin(F_ * 7)); iris = np.array([.050, .024, .010]) * (.5 + .9 * st[..., None]); col = np.where((T < .19)[..., None], .003, np.where((T < .47)[..., None], iris * np.interp(T, [.19, .3, .42, .47], [.6, 1.2, .8, .25])[..., None], np.array([.40, .345, .30]) * (1 - .35 * np.clip((T - .8) / .6, 0, 1)[..., None] * [0, 1, 1]))); mb.col = col.reshape(-1, 3); mb.grid(X, m['eye'], None, 0., .5, close=True)
        ph = np.arange(72) / 72 * 6.2832; cx, sx = np.cos(ph), np.sin(ph); up = sx > 0; ix = .0142 * cx; iz = np.where(up, .0052 * op, -.0036 * op) * np.abs(sx) ** .85 + .0012 * cx * sg; Rl = Re + .0011; iy = c[1] - np.sqrt(np.clip(Rl ** 2 - (ix * .80) ** 2 - iz ** 2, 1e-7, None)); ox, oz = .0205 * cx, .0122 * sx; oy = fy(c[0] + ox, EZ + oz)
        oy = np.where(np.isfinite(oy), oy, -.13); I = np.stack([c[0] + ix, iy, EZ + iz], -1); O = np.stack([c[0] + ox, oy + .0004, EZ + oz], -1); rows = [I + [0, .0030, 0] + np.stack([cx * -.0002, cx * 0, sx * .0010], -1), I + [0, .0008, 0], I + np.stack([cx * .0003, cx * 0 - .0004, sx * .0006], -1)]
        for t in np.linspace(.10, 1, 14): k_ = t * t * (3 - 2 * t); X_ = I * (1 - t) + O * t; X_[:, 1] = I[:, 1] * (1 - k_) + O[:, 1] * k_ - .0016 * np.sin(np.pi * t) * np.where(up, 1, .6) + .0013 * np.exp(-((t - .52) / .07) ** 2) * up; rows.append(X_)
        P = np.array(rows); tint = np.interp(np.arange(len(P)), [0, 2, 4, 16], [.9, .62, .85, 1.]); mb.col = (np.asarray(sk) * tint[:, None, None] * np.where(np.arange(len(P)) < 2, 1, 0)[:, None, None] * [1.5, .9, .9] + np.asarray(sk) * tint[:, None, None] * np.where(np.arange(len(P)) < 2, 0, 1)[:, None, None]).repeat(72, 1).reshape(-1, 3); P2 = P if sg else P; mb.grid(P2[::-1], m['skin'], None, 0., .5, close=True)
        mb.col = (.010, .007, .006)
        for j in range(30): t = (j + r.random()) / 30; f_ = .25 + 2.65 * t; k_ = int(f_ / 6.2832 * 72) % 72; p0 = P[2][k_]; d = np.array([.55 * math.cos(f_) , -1, .35 + .3 * math.sin(f_)]); l = r.uniform(.0045, .0080); K.tube(mb, m['cloth'], [p0, p0 + d * l * .5 + [0, 0, -.0004], p0 + d * l * .85 + [0, 0, l * .30]], .00022, k=3, step=.003, wear=0)
        for j in range(70): t = r.random(); p0 = np.array([c[0] + sg * (-.016 + .036 * t), 0, EZ + .0165 + .0045 * math.sin(t * 2.6) + r.normal(0, .0013)]); p0[1] = float(fy(p0[0], p0[2])); d = nz(np.array([sg * r.uniform(.6, 1.2), -.25, r.normal(.25, .3)])); K.tube(mb, m['cloth'], [p0, p0 + d * .003, p0 + d * .007 + [0, .0010, 0]], .00025, k=3, step=.004, wear=0) if np.isfinite(p0[1]) else 0
def head(mb, m, c, seed, q=0, mask=True, gaze=(0, 0)):""")
# 2 the slit: clean cloth edge, rolled hem, instead of missing squares
a=s[s.index("ce = (P[:-1] + P[1:]) / 2; eh = .0165"):s.index("    # scarf: two or three loose turns")]
b='''tl = .07 * (seed % 3 - 1); lo_h, hi_h = .0150 + .004 * r.random(), .0145 + .005 * r.random(); dz = P[..., 2] - EZ - .001 - tl * P[..., 0] - .0018 * np.sin(P[..., 0] * 95 + seed); fr_ = P[..., 1] < -.03; rho = np.where(fr_, np.sqrt((P[..., 0] / .071) ** 2 + (dz / np.where(dz > 0, hi_h, lo_h)) ** 2), 9.)
    if q == 0:       # push the cloth out of the opening: rho 0.. -> 1.. ; the edge follows one clean curve
        out_ = rho < 1.0; ce = (rho[:-1] + rho[1:]) / 2; eye = (ce + np.roll(ce, -1, 1)) / 2 < 1.; vk = np.zeros(rho.shape, bool); [vk.reshape(-1).__setitem__(Q[~eye][:, j], True) for j in range(4)]; ve = np.zeros(rho.shape, bool); [ve.reshape(-1).__setitem__(Q[eye][:, j], True) for j in range(4)]; edge = vk & ve; P0 = P.copy()
        def snap(k_, r_): f_ = (r_ / np.maximum(rho[k_], .3)); x0 = P0[k_][:, 0]; P[k_, 0] = x0 * f_; P[k_, 2] = P0[k_][:, 2] + dz[k_] * (f_ - 1)
        snap(edge, np.full(edge.sum(), 1.)); ring2 = vk & ~edge & (rho < 1.55); snap(ring2, 1.12 + (rho[ring2] - 1.) * .78); Rn = np.hypot(P[..., 0], P[..., 1] + .02)
        P[..., 1] -= .0035 * np.exp(-((rho - 1.12) / .16) ** 2) * fr_      # a soft roll round the opening
    else: ce = (rho[:-1] + rho[1:]) / 2; eye = (ce + np.roll(ce, -1, 1)) / 2 < 1.
    mb.col = np.array(c); mb.wf = ['head', 'neck', 'chest']; mb.add(P, Q[~eye], m['cloth'], np.stack([T * .1, Z], -1), 0., .7)
    if q == 0:       # hem turned inwards: thickness, no paper edge
        E0 = np.sort(np.concatenate([Q[~eye][:, [j, (j + 1) % 4]] for j in range(4)]), 1); un, cn = np.unique(E0, axis=0, return_counts=True); bd = un[cn == 1]; V_ = P.reshape(-1, 3); ed_ = edge.reshape(-1); bd = bd[ed_[bd].all(1)]; iv = np.unique(bd); mp = -np.ones(len(V_), int); mp[iv] = np.arange(len(iv)); A0 = V_[iv]; cen = np.array([0, -.02, EZ]); A1 = A0 + [0, .003, 0] + (cen - A0) * [.012, 0, .10]; A2 = A0 + [0, .013, 0] + (cen - A0) * [-.01, 0, -.15]; X_ = np.r_[A0, A1, A2]; n_ = len(iv); e0, e1 = mp[bd[:, 0]], mp[bd[:, 1]]; Fh = np.r_[np.c_[e0, e1, e1 + n_, e0 + n_], np.c_[e0 + n_, e1 + n_, e1 + 2 * n_, e0 + 2 * n_]]; mb.col = np.array(c) * .7; mb.add(X_, Fh, m['cloth'], X_[:, [0, 2]], 0., .7)
'''
s=s.replace(a,b)
open(p,'w',encoding='utf8').write(s)
p='work/ARMY/amats.py'; s=open(p,encoding='utf8').read()
s=s.replace("def snow():","""def eye():
    m = _m('ARMY_eye'); k = NT(m); c = k.attr('pc', True); co = k.attr('rco', True); n = k.noise(co, 900, 3); k.out(Base_Color=k.mix(k.m('MULTIPLY', k.ss(n, .55, .75), .25), c, k.mix(1., c, (1.2, .55, .5), 'MULTIPLY')), Roughness=.12, IOR=1.38, Coat_Weight=1., Coat_Roughness=.02, Subsurface_Weight=.1, Subsurface_Scale=.002); return m
def snow():""",1).replace("skin=skin(), snow=snow())","skin=skin(), eye=eye(), snow=snow())")
s=s.replace("""n2 = k.noise(co, 300, 4); k.out(Base_Color=c, Roughness=.5, Normal=k.bump(n2, .0006, .5), Subsurface_Weight=.15, Subsurface_Scale=.004); return m""","""n1 = k.noise(co, 55, 4, .6); n2 = k.noise(co, 420, 4, .65); n3 = k.noise(co, 1400, 2); c = k.mix(k.m('MULTIPLY', k.ss(n1, .42, .70), .65), c, (.030, .021, .016)); c = k.mix(k.m('MULTIPLY', k.ss(n2, .45, .7), .30), c, k.mix(1., c, (1.35, .75, .65), 'MULTIPLY'))      # soot, sweat, cold-red skin
    k.out(Base_Color=c, Roughness=k.f(n1, .34, .55), Normal=k.bump(k.m('ADD', n2, k.m('MULTIPLY', n3, .4)), .0007, .6), Subsurface_Weight=.18, Subsurface_Scale=.004, Specular_IOR_Level=.45); return m""")
open(p,'w',encoding='utf8').write(s)
