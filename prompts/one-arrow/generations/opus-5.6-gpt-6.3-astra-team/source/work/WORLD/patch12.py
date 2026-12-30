p="work/WORLD/ground_sim.py"; s=open(p,encoding="utf-8").read()
if "drags(" not in s:
    s=s.replace("max(0., 1 + G[i, j] / .09)","max(0., 1 + (G[i, j] - G00[i, j]) / .055)").replace("max(0., 1 - G[i, j] / .05); H[i, j]","max(0., 1 - (G[i, j] - G00[i, j]) / .035); H[i, j]")
    s=s.replace("def stamp(H, M, G, C, ST, RN, x0, y0, r, wet):\n    nx, ny = H.shape","def stamp(H, M, G, C, ST, RN, x0, y0, r, wet):\n    nx, ny = H.shape; G00 = G.copy()")
    s=s.replace("def lone(","""def drags(N):
    \"\"\"long smears: somebody was dragged, fell, slid\"\"\"
    g = np.random.default_rng(23); out = []
    for _ in range(N):
        x, y = g.uniform(20, 52), g.normal(0, 6)
        if g.random() > tread(np.array([x]), np.array([y]))[0]: continue
        h = g.uniform(0, 6.283); L = g.uniform(.7, 2.8); w = g.uniform(.13, .24); n = int(L / .07); t = np.linspace(0, L, n); hh = h + .5 * np.sin(t * g.uniform(.6, 1.6)); out.append(np.stack([x + np.cumsum(np.cos(hh)) * .07, y + np.cumsum(np.sin(hh)) * .07, hh, np.full(n, .15), w * (1 - .3 * t / L) * g.uniform(.9, 1.1, n), np.zeros(n), np.full(n, .02)], 1))
    return np.concatenate(out)
def lone(""",1)
    s=s.replace("ST = np.concatenate([ST, LONE])","_k = np.random.default_rng(2).permutation(len(ST)); ST = np.concatenate([ST[_k[:int(len(ST) * .8)]], drags(110), ST[_k[int(len(ST) * .8):]], LONE])")
    # hollows + water at one level inside each
    s=s.replace("H0 = H.copy(); M = ","pn = field(lambda x, y: fbm(x / 1.25, y / .85, 58, 3), .04); hol = (ss(.20, .55, pn) * np.clip((TR - .55) * 3.5, 0, 1) * (1 - op)).astype(np.float32); G -= .050 * hol; H *= 1 - .75 * hol; H0 = H.copy(); M = ",1).replace("M = np.clip(M, 0, 1); slabs(","M = np.clip(M + .7 * hol, 0, 1); slabs(",1)
    a=s.index("    pud = "); b=s.index("    snow = np.clip(Hs / .05")
    s=s[:a]+"""    base = f(G, .9); zw = np.minimum(base - .012, -.118) ; W = np.clip((zw - S) / .009, 0, 1) * np.clip(hol * 4 + (M > .5) * wet * .8, 0, 1) * np.clip((TR - .5) * 4, 0, 1); W = np.clip(W * 1.5, 0, 1).astype(np.float32); S = S + (np.maximum(S, zw) - S) * W
"""+s[b:]
open(p,"w",encoding="utf-8").write(s)
