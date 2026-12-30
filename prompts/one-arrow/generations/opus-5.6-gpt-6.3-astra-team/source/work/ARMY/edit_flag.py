p='work/ARMY/props.py'; s=open(p,encoding='utf8').read()
# --- material: thin hemp, much more light through it, weave gaps, folds and wet patches darker
i=s.index('def m_flag():'); j=s.index('def mats():')
s=s[:i]+'''def m_flag():
    """dyed hemp, thin: the fire shines through it; wet and frozen patches, faded dye, woven threads"""
    m = _m('ARMY_flag'); k = NT(m); c, r = base(k, .15); co = k.attr('rco', True); uv = k.n('ShaderNodeSeparateXYZ'); k.set(uv.inputs[0], co); wv = k.m('MULTIPLY', k.m('SINE', k.m('MULTIPLY', uv.outputs[1], 2600.)), k.m('SINE', k.m('MULTIPLY', uv.outputs[2], 2600.))); n1 = k.noise(co, 3.2, 5, .65); n2 = k.noise(co, 40, 5, .65); n3 = k.noise(co, 300, 3)
    mp = k.n('ShaderNodeMapping'); k.set(mp.inputs['Vector'], co); mp.inputs['Scale'].default_value = (1, 1, .12); run = k.noise(mp.outputs[0], 26, 4, .6)      # dye and water run down
    c = k.mix(k.m('MULTIPLY', k.ss(n1, .40, .72), .55), c, k.mix(1., c, (.50, .45, .40), 'MULTIPLY')); c = k.mix(k.m('MULTIPLY', k.ss(run, .45, .75), .45), c, k.mix(.5, c, (.30, .27, .22))); wet = k.ss(k.m('ADD', n1, k.m('MULTIPLY', n2, .5)), .74, .95); c = k.mix(k.m('MULTIPLY', wet, .55), c, (.035, .027, .020)); c = k.mix(k.m('MULTIPLY', k.ss(k.m('ADD', k.m('MULTIPLY', n1, .9), k.m('MULTIPLY', n2, .35)), .56, .92), .30), c, (.50, .53, .58)); c = k.mix(k.m('MULTIPLY', k.ss(wv, .2, -.9), .25), c, (.02, .02, .02))
    nr = k.bump(k.m('ADD', n2, k.m('ADD', k.m('MULTIPLY', n3, .2), k.m('MULTIPLY', wv, .04))), .006, .6); b = k.n('ShaderNodeBsdfPrincipled'); k.set(b.inputs['Base Color'], c); b.inputs['Roughness'].default_value = .85; b.inputs['Specular IOR Level'].default_value = .2; k.set(b.inputs['Normal'], nr)
    t = k.n('ShaderNodeBsdfTranslucent'); tc = k.mix(1., k.mix(.30, c, (.30, .25, .19)), (2.1, 1.75, 1.35), 'MULTIPLY'); tc = k.mix(k.m('MULTIPLY', wet, .45), tc, (.05, .035, .025)); k.set(t.inputs['Color'], tc); k.set(t.inputs['Normal'], nr)
    x = k.n('ShaderNodeMixShader'); x.inputs[0].default_value = .60; k.t.links.new(b.outputs[0], x.inputs[1]); k.t.links.new(t.outputs[0], x.inputs[2]); o = k.n('ShaderNodeOutputMaterial'); k.t.links.new(x.outputs[0], o.inputs[0]); return m
'''+s[j:]
# --- cloth: ties, slack, strips
i=s.index('def cloth_sheet('); j=s.index('def design(')
s=s[:i]+'''def cloth_sheet(W, H, res, seed, wind, frames=56, tear=3, slack=1.05, ties=.45, strips=0, side=.55, bar=1., hem=.10):
    """hangs from a top bar (y 0..W), tied to the pole (y=0) every `ties` m with slack between; wind to +Y with gusts to the side; strips = torn from the hem upwards"""
    ny, nz_ = int(W / res) + 1, int(H / res) + 1; r = rng(seed); Y, Z = np.meshgrid(np.linspace(0, W, ny), np.linspace(0, -H, nz_), indexing='ij'); X = np.stack([.02 * fbm(np.stack([Y * 3, Z * 3, Y * 0], -1), seed, 1), Y * .96 * bar + .004, Z * .985], -1).reshape(-1, 3); i = np.arange(ny * nz_).reshape(ny, nz_); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1); keep = np.ones(q.shape[:2], bool); cy, cz = (np.arange(ny - 1) + .5) / (ny - 1), (np.arange(nz_ - 1) + .5) / (nz_ - 1); ragged = lambda f, a, sd: a * np.abs(fbm(np.stack([cy * f, cy * 0, cy * 0], -1), sd, 1, 3)); lim = 1 - ragged(6, hem * 1.6, seed + 1) - ragged(21, hem * .7, seed + 2) - .22 * sst(.45, 1, cy) * r.random()
    cuts = np.sort(r.uniform(.12, .92, strips)) if strips else []
    for a_, y0 in enumerate(cuts): l = r.uniform(.22, .62); path = y0 + .05 * fbm(np.stack([cz * 5, cz * 0 + a_, cz * 0], -1), seed, 1) + .012 * fbm(np.stack([cz * 40, cz * 0 + a_, cz * 0], -1), seed, 1); keep &= ~((cz[None] > 1 - l) & (np.abs(cy[:, None] - path[None]) < .010 + .07 * (cz[None] - 1 + l) ** 1.3))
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
    keep = seen; F = q[keep]; me = bpy.data.meshes.new("f"); me.from_pydata(X.tolist(), [], F.tolist()); o = bpy.data.objects.new("f", me); s = bpy.context.scene; s.collection.objects.link(o); g = o.vertex_groups.new(name="pin"); top = [int(i[k, 0]) for k in np.unique(np.linspace(0, ny - 1, max(3, int(W / .13))).astype(int))]; tz = np.clip(np.r_[0, np.cumsum(np.full(int(H / ties) + 1, ties) * r.uniform(.6, 1.4, int(H / ties) + 1))] / H, 0, .97); tz = tz[r.random(len(tz)) < .86]; sd = [int(i[0, int(k * (nz_ - 1))]) for k in tz]; g.add(top + sd, 1., 'REPLACE')
    for k, (d, st) in enumerate(((Vector((0, 1, -.06)), wind), (Vector((1 if seed % 2 else -1, .35, .1)), wind * side))): e = bpy.data.objects.new(f"w{k}", None); s.collection.objects.link(e); e.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); bpy.context.view_layer.objects.active = e; e.select_set(True); bpy.ops.object.forcefield_toggle(); e.field.type = 'WIND'; e.field.strength = st; e.field.flow = .5; e.field.noise = 5.; e.field.seed = seed + k
    c = o.modifiers.new("c", 'CLOTH'); z = c.settings; z.quality = 6; z.mass = .22; z.tension_stiffness = 22; z.compression_stiffness = 10; z.shear_stiffness = 4; z.bending_stiffness = .05; z.vertex_group_mass = "pin"; z.shrink_min = 1 - slack; z.shrink_max = 1 - slack; c.collision_settings.use_self_collision = False; c.point_cache.frame_end = frames
    for f in range(1, frames + 1): s.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; R = np.zeros(len(X) * 3); e.vertices.foreach_get('co', R); R = R.reshape(-1, 3); [bpy.data.objects.remove(x) for x in list(bpy.data.objects) if x.name[0] in "fw"]
    UV = np.stack([Y, -Z], -1).reshape(-1, 2); E_ = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]), 1); un, cn = np.unique(E_, axis=0, return_counts=True); be = un[cn == 1]; cnt = np.bincount(be.ravel(), minlength=len(R)).astype(float); mv = (cnt == 2) & (UV[:, 0] > res * .5) & (UV[:, 1] > res * .5) & (UV[:, 0] < W - res * .5)
    for it in range(7):          # torn threads, not a staircase
        for A_ in (R, UV): q_ = np.zeros_like(A_); np.add.at(q_, be[:, 0], A_[be[:, 1]]); np.add.at(q_, be[:, 1], A_[be[:, 0]]); A_[mv] = A_[mv] * .45 + .55 * (q_[mv] / cnt[mv][:, None])
    u, inv = np.unique(F, return_inverse=True); return R[u], inv.reshape(-1, 4), UV[u], i
'''+s[j:]
i=s.index('def design('); j=s.index('def save(')
s=s[:i]+'''def design(uv, W, H, side, k, seed):
    """invented plain shapes: bands, halves, a ring, brush strokes; dull old dyes: indigo, grey, rust, raw hemp"""
    P = dict(B=[(.170, .052, .030), (.30, .25, .185), (.115, .060, .040), (.105, .098, .092)], A=[(.055, .078, .150), (.27, .25, .215), (.100, .112, .130), (.150, .135, .115)])[side]; a, b = np.array(P[k % 4]), np.array(P[(k + 1 + k // 4) % 4]); y, z = uv[:, 0] / W, uv[:, 1]; n = fbm(np.c_[uv * 14, uv[:, 0] * 0], seed, 1, 3) * .012; t = [np.abs(z - H * .30 + n) < .11, z + n < H * .33, (np.abs(np.hypot((y - .5) * W, z - H * .20) + n - W * .26) < W * .075), z * 0 > 1, y + n * 3 < .5, (np.abs(z - H * .2 + (y - .5) * .5 + n) < .07) | (np.abs(z - H * .32 + (y - .5) * .5 + n) < .07), z * 0 > 1][(k * 3 + seed) % 7]; return np.where(t[:, None], b, a)
# style of every banner: W, H, wind, slack, ties, strips, sideways gust. f = furled round the pole
STY = [dict(W=.52, H=3.0, wind=170, strips=0, side=.8), dict(W=.46, H=2.7, wind=130, strips=3, side=1.), dict(W=.60, H=2.3, wind=260, strips=1, side=.5), dict(W=.44, H=3.2, wind=90, strips=0, side=1.3), dict(f=1, H=2.4), dict(f=1, H=2.9), dict(W=.40, H=2.1, wind=330, strips=4, side=.5), dict(W=.56, H=2.6, wind=110, strips=2, side=1.1),
       dict(W=.48, H=3.3, wind=210, strips=2, side=.7), dict(W=.50, H=2.0, wind=150, strips=5, side=.9), dict(f=1, H=1.9), dict(W=.42, H=2.9, wind=70, strips=1, side=1.6), dict(W=.54, H=1.7, wind=420, strips=3, side=.4), dict(f=1, H=2.6), dict(W=.46, H=2.5, wind=240, strips=0, side=.8), dict(W=.38, H=3.0, wind=140, strips=4, side=1.)]
def furled(mb, m, H, top, col, r, seed, k=1., q=0):
    """cloth wound round the pole and tied; a loose tail blows below"""
    n, nz_ = (54, 210) if k > .8 else (30, 80); a = np.arange(n) / n * 6.2832; v = np.linspace(0, 1, nz_); T, V = np.meshgrid(a, v, indexing='ij'); tie = np.sort(r.uniform(.05, .97, int(H / .38))); pin = 1 - .55 * np.exp(-((V[..., None] - tie) / (.022 / H)) ** 2).max(-1); w = V * H * r.uniform(2.2, 3.6); fat = np.interp(V, [0, .06, .35, .75, 1], [.35, .9, 1., .85, .45]) * (1 + .35 * fbm(np.stack([V * H * 2.1, V * 0, V * 0], -1), seed, 1, 2)); lob = .5 + .5 * np.sin(T * 4 + w + 1.6 * fbm(np.stack([np.cos(T), np.sin(T), V * H * 1.5], -1), seed + 1, 1, 2)); f2 = 1 - 2 * np.abs(fbm(np.stack([np.cos(T + w * .4) * 2.2, np.sin(T + w * .4) * 2.2, V * H * 1.8], -1), seed + 2, 1, 3)); R = k * pin * fat * (.034 + .030 * lob ** 1.6 + .014 * f2) + .016 * k; bend = .03 * k * np.sin(V * 5 + seed); X = np.stack([R * np.cos(T) + bend, R * np.sin(T) * 1.15 + .012 * k + .02 * k * lob, top - .03 - V * H], -1); uv = np.stack([T * .08, V * H], -1); mb.col = np.array(col); mb.wf = 'chest'; mb.grid(X, m['flag'], uv, 0., .5, close=True) if False else mb.grid(X.transpose(1, 0, 2)[::-1], m['flag'], uv.transpose(1, 0, 2)[::-1], 0., .5, close=True)
    for t_ in tie: z0 = top - .03 - t_ * H; mb.col = (.14, .12, .10); K.tube(mb, m['cloth'], [[.040 * k * math.cos(b), .012 * k + .044 * k * math.sin(b), z0 + .006 * math.sin(b * 2)] for b in np.linspace(0, 6.283, 13)], .0050 * k, k=5, step=.012, wear=0)
def flag(i, m, small=False):
    side = "BA"[i % 2]; r = rng(800 + i + 50 * small); st = dict(STY[(i - 12) * 5 % 16 if small else i]); mb = PB(); sc = .36 if small else 1.; top = r.uniform(1.25, 1.65) if small else 5.1; off = .012 if small else .026; mb.wf = 'chest'; k = .55 if small else 1.
    if small: st["H"] = r.uniform(.62, 1.05); st["W"] = r.uniform(.24, .34)
    H = st["H"]; W = st.get("W", .3); furl = "f" in st; W_, H_ = (W, H) if not furl else ((.34, r.uniform(.5, .9)) if not small else (.2, r.uniform(.22, .4)))
    R, F, uv, _ = cloth_sheet(W_, H_, (.013 if small else .021), 800 + i, st.get("wind", 160) * (1.15 if small else 1.), tear=1 + i % 3, slack=r.uniform(1.04, 1.09), ties=(.22 if small else .5), strips=st.get("strips", 2), side=st.get("side", 1.), hem=.10); C = design(uv, W_, H if furl else H_, side, i + i // 4, i)
    if furl: R = R * [1, .8, 1] + [0, 0, -H + .10 * k]; col = C.mean(0); furled(mb, m, H, top, col, r, 800 + i, k); C = np.broadcast_to(col, C.shape)
    mb.add(R + [0, off, top], np.asarray(F), m['flag'], uv, 0., r.random()); mb.c[-1] = np.array(C); z = np.linspace(0, top + .03, 40 if small else 90); rr = np.interp(z, [0, top], [.011, .008] if small else [.030, .019]); lathe(mb, m['shaft'], np.c_[.010 * np.sin(z * 1.4) * (z / 5), .012 * (z / 5) ** 2, z], rr, 10, 1.1, .3); mb.col = (.05, .032, .022)
    if not furl: dr = r.uniform(-.02, .05) * (W / .5); K.tube(mb, m['wood'], [[0, -.03, top + .006], [0, W * .5, top + .012 - dr * .4], [0, W + .03, top + .004 - dr]], .006 if small else .010, k=7, step=.05)
    if not furl:
        for zz in np.arange(.08, H, .24): mb.col = (.14, .12, .10); K.tube(mb, m['cloth'], [[.02 * math.cos(a) * (.6 if small else 1.3), (off * .5 + .02 * math.sin(a)) * (.6 if small else 1.3), top - zz] for a in np.linspace(0, 6.283, 9)], .0045, k=5, step=.012, wear=0)
    if small: return out(mb, f"AP_{i:03d}_0"), dict(len=top, kind="sashi", side=side)
    return out(mb, f"AF_{i:03d}"), dict(side=0 if side == "B" else 1, furl=int(furl))
'''+s[j:]
open(p,'w',encoding='utf8').write(s)
