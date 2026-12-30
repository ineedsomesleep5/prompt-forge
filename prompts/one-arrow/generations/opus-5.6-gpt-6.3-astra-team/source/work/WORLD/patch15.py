p = "work/WORLD/ground_sim.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
# last walkers = fresh crisp prints, stamped after the thaw has rounded the rest
r("_k = np.random.default_rng(2).permutation(len(ST)); ST = np.concatenate([ST[_k[:int(len(ST) * .8)]], drags(110), ST[_k[int(len(ST) * .8):]], LONE]).astype(np.float32);",
  "_k = np.random.default_rng(2).permutation(len(ST)); NF = int(len(ST) * .90); ST = np.concatenate([ST[_k[:int(len(ST) * .8)]], drags(110), ST[_k[int(len(ST) * .8):NF]], ST[_k[NF:]], LONE]).astype(np.float32); NF = len(ST) - len(LONE) - (len(_k) - NF);")
r("def slabs(H, M, G, C, x0, y0, r, wet, w=9.):", "def slabs(H, M, G, C, x0, y0, r, wet, ST, RN, w=9.):")
# snow that thousands have walked on is packed: thin in the fight, in patches of metres
r("heat = np.zeros_like(H)            #", "pat = field(lambda x, y: fbm(x / 2.3 + .4 * fbm(x / .8, y / .8, 31, 2), y / 1.7, 37, 4), .05); H = (H * (1 - np.clip(TR, 0, 1) * np.clip(.62 - .55 * pat, .30, .93))).astype(np.float32)\n    heat = np.zeros_like(H)            #")
r("slabs(H, M, G, C, x0, y0, r, wet); print(name, H.shape", "slabs(H, M, G, C, x0, y0, r, wet, ST[:NF], RN[:NF]); print(name, H.shape")
r("Hs = H + wa * (np.minimum(H, lo1 + .012 + .010 * np.tanh((H - lo1) / .05)) - H)", "Hs = H + wa * (np.minimum(H, lo1 + .004 + .008 * np.tanh((H - lo1) / .05)) - H)")
r("Hs = f(Hs, .009) * (1 - wa) + f(Hs, .017) * wa; G = f(G, .009); G = np.clip(G, f(G, .06) - .028, f(G, .06) + .013); M = f(M, .016)",
  "Hs = f(Hs, .009) * (1 - wa) + f(Hs, .020) * wa; G = f(G, .014); G = np.clip(G, f(G, .07) - .018, f(G, .07) + .007); M = np.clip(.40 * f(M, .02) + .60 * f(M, .22) + .30 * act * np.clip(-pat, -.5, .5), 0, 1).astype(np.float32)\n    Hs = Hs.astype(np.float32); G = G.astype(np.float32); C = act.astype(np.float32); slabs(Hs, M, G, C, x0, y0, r, wet, ST[NF:], RN[NF:]); act = np.clip(C, 0, 1); Hs = f(Hs, .0065); G = f(G, .0065); M = f(M, .012)          # the fresh prints keep their edges")
r("c1 = field(lambda x, y: fbm(x / .055, y / .055, 81, 3, .6), r); Hs = Hs + act * .0050 * c1", "c1 = field(lambda x, y: fbm(x / .045, y / .045, 81, 3, .62), r); Hs = Hs + act * .0032 * c1"); r("G = G + .0045 * act *", "G = G + .0030 * act *")
open(p, "w", encoding="utf-8").write(s)
