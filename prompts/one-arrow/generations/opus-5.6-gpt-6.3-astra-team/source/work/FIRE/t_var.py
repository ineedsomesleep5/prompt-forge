import sys, time, cv2, numpy as np, math; sys.path.insert(0, "work/FIRE"); import sim, march, random
def logs(seed, n=9, r0=.55, h=.55, rad=.05, st=1.):
    rnd = random.Random(seed); caps = []
    for i in range(n):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, r0); x, y = r * math.cos(a), r * math.sin(a) * 1.3; b = rnd.uniform(0, 3.14); l = rnd.uniform(.25, .6); z = rnd.uniform(.05, h); caps.append(((x - l * math.cos(b), y - l * math.sin(b), z), (x + l * math.cos(b), y + l * math.sin(b), z + rnd.uniform(-.1, .35)), rad, st))
    return caps
VAR = dict(a=dict(g=22, wind=(-.1, .35, 0), cover=-.08, noise=.14), b=dict(g=30, wind=(-.1, .35, 0), cover=-.15, noise=.12, conf=.25, jet=.9), c=dict(g=30, wind=(-.1, .5, 0), cover=-.15, noise=.10, conf=.4, zst=.18, cool=1.2, jet=.8), d=dict(g=36, wind=(-.1, .5, 0), cover=-.05, noise=.2, conf=.4, zst=.25, cool=1.5, jet=1.2))
if __name__ == "__main__":
    q = float(sys.argv[1]); T = []; t0 = time.time()
    for nm in sys.argv[2:]:
        S = sim.Sim(**{**dict(n=tuple(int(round(k / q / 16)) * 16 for k in (3.2, 4.2, 5.4)), dx=q, org=(-1.6, -1.5, 0.), caps=logs(4), hz=200), **VAR[nm]}); V = march.State(S, life=.62, smk=(.8, 2.2), ks=.012 * q / .0125)
        for k in range(int(2.2 * S.hz)):
            S.step()
            if k >= int(2.2 * S.hz) - 2 or k == int(1.7 * S.hz): V.grab()
            if k == int(1.7 * S.hz) or k == int(2.2 * S.hz) - 1: T.append(march.tone(V.image(S.t, [(-9, 0.5, 1.7)], [(0, 1.7, 4.2)], [(0, -2.8, 0)], [(0, 0, -4.2)], 480, 720, ss=2, thick=.45), 8))
        print(nm, round(time.time() - t0, 1), flush=True); del S, V
    cv2.imwrite(f"stills/FIRE/t_var_{''.join(sys.argv[2:])}.png", np.hstack(T))
