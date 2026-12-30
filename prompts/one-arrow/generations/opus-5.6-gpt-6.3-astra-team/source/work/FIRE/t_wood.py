import sys, time, cv2, numpy as np, math; sys.path.insert(0, "work/FIRE"); import sim, march, random
rnd = random.Random(4); caps = []
for i in range(9):
    a = rnd.uniform(0, 6.28); r = rnd.uniform(0, .55); x, y = r * math.cos(a), r * math.sin(a) * 1.3; b = rnd.uniform(0, 3.14); l = rnd.uniform(.25, .6); z = rnd.uniform(.05, .55); caps.append(((x - l * math.cos(b), y - l * math.sin(b), z), (x + l * math.cos(b), y + l * math.sin(b), z + rnd.uniform(-.1, .35)), .055, 1.))
q = float(sys.argv[1]) if len(sys.argv) > 1 else .02
S = sim.Sim(n=tuple(int(round(k / q / 16)) * 16 for k in (3.2, 4.8, 6.4)), dx=q, org=(-1.6, -1.6, 0.), wind=(-.15, .8, 0), caps=caps, hz=.012 / q * 180 if q > .013 else 180)
V = march.State(S, ks=.03 * q / .0125); t = time.time(); T = []
for k in range(int(2.6 * S.hz)):
    S.step()
    if k % int(S.hz * .4) == int(S.hz * .4) - 1:
        V.grab(); W, H = 480, 720; T.append(V.image(S.t, [(-9, 0.5, 1.7)], [(0, 2.4, 5.0)], [(0, -3.6, 0)], [(0, 0, -5.4)], W, H)); print(round(S.t, 2), round(time.time() - t, 1), "s  Zmax", float(S.Z.numpy().max()), "wmax", float(S.w.numpy().max()), flush=True)
cv2.imwrite("stills/FIRE/t_wood.png", np.hstack([march.tone(a) for a in T[-4:]])); t = time.time(); a = V.image(S.t, [(-9, 0.5, 1.7)], [(0, 1.6, 3.2)], [(0, -2.4, 0)], [(0, 0, -3.2)], 960, 1280, ss=2); print("big", time.time() - t); cv2.imwrite("stills/FIRE/t_wood_big.png", march.tone(a)); np.save("tmp/fire_wood.npy", a)
