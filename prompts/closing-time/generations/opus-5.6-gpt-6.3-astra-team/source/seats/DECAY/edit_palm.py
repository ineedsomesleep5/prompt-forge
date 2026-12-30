p = "seats/DECAY/plants.py"; s = open(p, encoding="utf8").read()
a = s.index("    for k in range(fronds):\n        a = k * 2.4"); b = s.index("    for k in range(3):                                                   # and two or three on the floor")
s = s[:a] + '''    nb = max(8, int(fronds * .72)); stand = max(2, int(nb * .30))
    for k in range(nb):                                                  # two or three still stand, the rest is broken and hangs down the trunk
        a = k * 2.4 + r.normal(0, .35)
        if k < stand: d = np.array([math.cos(a), math.sin(a), r.uniform(1.0, 2.2)]); frond(S, M_palm(), M_trunk(), top + [0, 0, .0], d, r.uniform(1.15, 1.6), r.uniform(.30, .48), r, pairs=24, ll=.42, lw=.046, limp=r.uniform(.5, .85), miss=r.uniform(.12, .3), stem=.014, kink=r.uniform(.45, .7) if r.random() < .6 else None)
        elif k < nb * .6: d = np.array([math.cos(a), math.sin(a), r.uniform(.1, .7)]); frond(S, M_palm(), M_trunk(), top + [0, 0, r.uniform(-.08, .02)], d, r.uniform(1.0, 1.45), r.uniform(.7, 1.1), r, pairs=22, ll=.40, lw=.048, limp=r.uniform(.8, 1.3), miss=r.uniform(.15, .4), stem=.013, kink=r.uniform(.15, .35))
        else: d = np.array([math.cos(a) * .55, math.sin(a) * .55, -1.0]); frond(S, M_palm(), M_trunk(), top + [.05 * math.cos(a), .05 * math.sin(a), r.uniform(-.22, -.05)], d, r.uniform(.8, 1.35), .25, r, pairs=20, ll=.34, lw=.050, limp=r.uniform(.9, 1.4), miss=r.uniform(.2, .45), stem=.012)
''' + s[b:]
s = s.replace("r.uniform(.8, 1.4), .02, r, limp=.9, miss=.3, zmin=.004)", "r.uniform(.8, 1.4), .02, r, pairs=20, lw=.045, limp=.9, miss=.35, zmin=.004)")
open(p, "w", encoding="utf8").write(s); print("palms ok")
