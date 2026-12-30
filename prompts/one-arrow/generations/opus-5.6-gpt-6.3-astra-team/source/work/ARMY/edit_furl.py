p='work/ARMY/props.py'; s=open(p,encoding='utf8').read()
s=s.replace("side=.55, bar=1., hem=.10):","side=.55, bar=1., hem=.10, furl=0):")
s=s.replace("Z * .985], -1).reshape(-1, 3); i = np.arange","Z * .985], -1).reshape(-1, 3); tier = []\n    if furl:       # gathered in uneven folds against the pole, tied, twisted; opens below the last tie\n        nf = r.uniform(2.3, 3.6); a = W / (2 * nf) * .5; ph = nf * Y / W + .22 * fbm(np.stack([Y * 5, Z * 1.6, Y * 0], -1), seed, 1, 2); tri = 1 - 4 * np.abs((ph % 1) - .5); tz_ = np.cumsum(r.uniform(.22, .62, 40)); tz_ = tz_[tz_ < H * furl]; amp = 1 - .72 * np.exp(-((Z[..., None] + tz_) / .05) ** 2).max(-1); amp = amp * (.8 + .5 * fbm(np.stack([Z * 1.7, Z * 0, Z * 0], -1), seed + 4, 1, 2)); u_ = .030 + a * (1 + tri) * amp; w_ = (Y / W - .5) * .085 * amp + .012 * fbm(np.stack([Y * 9, Z * 3, Y * 0], -1), seed + 5, 1); an = .5 * np.sin(Z * r.uniform(1., 2.4) + seed) + r.uniform(-.4, .4); X = np.stack([w_ * np.cos(an) - u_ * np.sin(an), u_ * np.cos(an) + w_ * np.sin(an) - .026, Z * .99], -1).reshape(-1, 3); tier = [int(round(t_ / H * (nz_ - 1))) for t_ in tz_]\n    i = np.arange")
s=s.replace("g.add(top + sd, 1., 'REPLACE')","g.add((top if not furl else [int(x_) for x_ in i[:, 0]]) + sd + [int(x_) for j_ in tier for x_ in i[:, j_]], 1., 'REPLACE')")
s=s.replace("return R[u], inv.reshape(-1, 4), UV[u], i","cloth_sheet.tier = [j_ / (nz_ - 1) * H for j_ in tier]; return R[u], inv.reshape(-1, 4), UV[u], i")
a=s.index("    furl = \"f\" in st; W_, H_") if '    furl = "f" in st; W_, H_' in s else None
i=s.index('furl = "f" in st; W_, H_'); j=s.index("    mb.add(R + [0, off, top], np.asarray(F), m['flag']")
s=s[:i]+'''furl = "f" in st; W = W if not furl else (r.uniform(.24, .30) if small else r.uniform(.42, .58))
    R, F, uv, _ = cloth_sheet(W, H, (.013 if small else .021), 800 + i, st.get("wind", 130) * (1.15 if small else 1.), tear=1 + i % 3 if not furl else 0, slack=r.uniform(1.04, 1.09) if not furl else 1.0, ties=(.22 if small else .5), strips=st.get("strips", 2), side=st.get("side", 1.), hem=.10, furl=0 if not furl else r.uniform(.62, .86)); C = design(uv, W, H, side, i + i // 4, i)
    if furl:
        for t_ in cloth_sheet.tier: z0 = top - t_ * .99; mb.col = (.16, .135, .10); q_ = r.uniform(1., 1.4); K.tube(mb, m['cloth'], [[.034 * k * q_ * math.cos(b), .020 * k + .052 * k * q_ * math.sin(b), z0 + .012 * k * math.sin(b + t_ * 9) + .004 * b * k] for b in np.linspace(0, 12.566, 25)], .0050 * k, k=5, step=.012, wear=0)
'''+s[j:]
# the turned "table legs" are gone
i=s.index("def furled("); j=s.index("def flag("); s=s[:i]+s[j:]
open(p,'w',encoding='utf8').write(s)
