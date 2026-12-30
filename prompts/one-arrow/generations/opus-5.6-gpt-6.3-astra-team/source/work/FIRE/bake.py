"""bake.py SET [coarse=1] [--items A,B] [--frames a-b] [--step n] [--px 1]: runs the sim of SET once along the world clock and renders every item of core/fire.py that uses it
from the film camera (core/cams/FILM.json), frame by frame, as cards: cache/FIRE/<item>/s<slice>_####.exr + cards.json.  Re-run after camera changes."""
import sys, os, json, math, time, numpy as np; sys.path[:0] = ["work/FIRE", "core"]
import sim, march, sets, exr, path, firetable as ft; from concurrent.futures import ThreadPoolExecutor
if os.environ.get("FIRE_DEV"): sim.wp.set_device(os.environ["FIRE_DEV"])          # small tests on the processor
OUT = os.environ.get("FIRE_OUT", "cache/FIRE")
def opt(n, d=None): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
nm = sys.argv[1]; k = float(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2][0] != "-" else 1.; only = opt("--items"); fr = opt("--frames", "1-864").split("-"); fa, fb = int(fr[0]), int(fr[-1]); step = int(opt("--step", 1)); PX = float(opt("--px", 1))
D = sets.SETS[nm]; CAM = {int(e["n"]): e for e in json.load(open("core/cams/FILM.json"))["f"]}
def qrot(q): w, x, y, z = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
jobs = []; meta = {}
for name, it in ft.FIRES.items():
    if it.get("set") != nm or (only and name not in only.split(",")): continue
    at = np.array(it["at"], float); sc = it.get("scale", 1.); ya = math.radians(it.get("yaw", 0)); R = np.array([[math.cos(ya), -math.sin(ya), 0], [math.sin(ya), math.cos(ya), 0], [0, 0, 1]]); lo, hi = np.array(D["view"][0], float), np.array(D["view"][1], float)
    cor = np.array([[(lo, hi)[a][0], (lo, hi)[b][1], (lo, hi)[c][2]] for a in (0, 1) for b in (0, 1) for c in (0, 1)]); cw = at + sc * cor @ R.T; mid = at + sc * R @ np.array(D.get("mid", (0, 0, 0)), float); SL = it.get("slices", D.get("slices", (0.,))); meta[name] = {}
    for f in range(max(it["r"][0], fa), min(it["r"][1], fb) + 1, step):
        e = CAM[f]; E = np.array(e["loc"]); M = qrot(e["quat"]); c = (cw - E) @ M; foc = e["lens"] / 36 * 1920; front = -c[:, 2]
        xs, ys = c[:, 0] / np.maximum(front, .05) * foc, c[:, 1] / np.maximum(front, .05) * foc; seen = front.max() > .3 and xs.min() < 1060 and xs.max() > -1060 and ys.min() < 640 and ys.max() > -640; mir = f <= 135 and at[0] > 0
        if not (seen or mir): continue
        n = E - mid; n[2] = 0; dist = np.linalg.norm(n); n /= dist; rt = np.cross((0, 0, 1), n); edges = [-1e6] + list(np.array(SL[1:]) * sc) + [1e6]
        for s in range(len(SL)):
            off = 0. if len(SL) == 1 else (edges[s] - .5 * sc * D.get("half", 1) if s == len(SL) - 1 and s == 0 else (edges[s + 1] - .4 * D.get("half", 1) * sc if s == 0 else edges[s] + .4 * D.get("half", 1) * sc))
            C = mid + n * off; dp = np.dot(E - C, n)
            if dp < .15: continue
            d = cw - E; t = -dp / np.minimum(d @ n, -.05); H = E + d * t[:, None]; a, b = (H - C) @ rt, H[:, 2]; a0, a1, b0, b1 = a.min(), a.max(), b.min(), b.max(); lim = 2.6 * dp; a0, a1 = max(a0, -lim * 1.6), min(a1, lim * 1.6); b0, b1 = max(b0, E[2] - lim), min(b1, E[2] + lim)
            px = PX * (foc if seen else 700) / dp; W = int(min(it.get("maxpx", 1500), max(40, (a1 - a0) * px))); Hh = int(min(it.get("maxpx", 1500), max(40, (b1 - b0) * px)))
            jobs.append((D["spin"] + it.get("off", 0.) + path.tw(f), name, s, f, dict(dp=dp, E=E, P0=np.array([*(C + rt * a0)[:2], b1]), U=rt * (a1 - a0), V=np.array([0, 0, b0 - b1]), W=W, H=Hh, ref=mid, n=n, s0=edges[s], s1=edges[s + 1], at=at, R=R, sc=sc)))
            meta[name].setdefault(s, {})[f] = [round(float(v), 4) for v in (*(C + rt * (a0 + a1) / 2)[:2], (b0 + b1) / 2, math.atan2(n[1], n[0]), a1 - a0, b1 - b0)]
jobs.sort(key=lambda j: j[0]); print(nm, len(jobs), "cards", {n: sum(map(len, m.values())) for n, m in meta.items()}, "Mpx", round(sum(j[4]["W"] * j[4]["H"] for j in jobs) / 1e6), flush=True)
if "--check" in sys.argv:          # which baked cards do not fit the camera any more
    for n, m in meta.items():
        p = f"{OUT}/{n}/cards.json"; o = json.load(open(p)) if os.path.exists(p) else {}; bad = sorted({f for s, d in m.items() for f, v in d.items() if str(f) not in o.get(str(s), {}) or max(abs(a - b) for a, b in zip(v[:3] + v[4:], o[str(s)][str(f)][:3] + o[str(s)][str(f)][4:])) > .004 * max(1, abs(v[4]))}); R = []
        for f in bad: R[-1][1] = f if R and f <= R[-1][1] + 2 else R.append([f, f]) or R[-1][1]
        print("  CHECK", n, "all fit" if not bad else f"{len(bad)} stale: {R}")
    sys.exit()
if not jobs: sys.exit()
q = D["dx"] * k; t0 = time.time(); c = D["sim"]; S = sim.Sim(**{**dict(n=tuple(int(round(a / q / 16)) * 16 for a in D["size"]), dx=q, org=D["org"], caps=D["caps"]), **c, "hz": c["hz"] / min(k, 1.6)}); V = march.State(S, **{**D["st"], "ks": D["st"]["ks"] * k}); print(S.n, flush=True)
for name in meta: os.makedirs(f"{OUT}/{name}", exist_ok=True)
FD = D.get('fade', (.09, .09)); pool = ThreadPoolExecutor(10); fut = []; mx = {}; tr = 0; grabbed = -1.
for t, name, s, f, j in jobs:
    while S.t < t:
        if S.t + S.dt >= t and grabbed != S.t: V.grab()
        S.step()
        if S.t >= t: V.grab(); grabbed = S.t
    loc = lambda p: (j["R"].T @ (p - j["at"])) / j["sc"]; vec = lambda p: (j["R"].T @ p) / j["sc"]; t1 = time.time()
    a = V.image(t, [loc(j["E"])], [loc(j["P0"])], [vec(j["U"])], [vec(j["V"])], j["W"], j["H"], ref=loc(j["ref"]), nrm=j["R"].T @ j["n"], s0=j["s0"] / j["sc"], s1=j["s1"] / j["sc"], ss=2, step=.6 * max(1, .8 / k), **D.get("look", {})); tr += time.time() - t1
    e = np.minimum(np.minimum(np.arange(j["W"]), np.arange(j["W"])[::-1])[None, :] / (FD[0] * j["W"]), np.arange(j["H"])[:, None] / (FD[1] * j["H"])); e = np.clip(e, 0, 1); u = min(1, max(0, (j['dp'] - .35) / .75)); a = a * (u * u * (3 - 2 * u)) * (e * e * (3 - 2 * e))[..., None].astype(np.float32); a[..., :3][a[..., 3] < 1e-4] = 0
    mx[name] = max(mx.get(name, 0), float(a[..., 0].max())); fut.append(pool.submit(exr.write, f"{OUT}/{name}/s{s}_{f:04d}.exr", a, "RGBA"))
    while len([1 for x in fut[-60:] if not x.done()]) > 40: time.sleep(.01)
[x.result() for x in fut]
if step == 1:          # frames between, in which the card is out of the picture: tiny empty files, so the sequence has no holes
    for name, m in meta.items():
        for s, d in m.items():
            for f in range(min(d) - 1, max(d) + 1):
                if f not in d and ((fa, fb) == (1, 864) or not os.path.exists(f"{OUT}/{name}/s{s}_{f:04d}.exr")): exr.write(f"{OUT}/{name}/s{s}_{f:04d}.exr", np.zeros((4, 4, 4), np.float32), "RGBA")
for name, m in meta.items():
    p = f"{OUT}/{name}/cards.json"; old = json.load(open(p)) if os.path.exists(p) and (fa, fb) != (1, 864) else {}
    for s, d in m.items(): o = old.setdefault(str(s), {}); o.update({str(f): v for f, v in d.items()})
    json.dump(old, open(p + ".tmp", "w")); os.replace(p + ".tmp", p)
print("brightest", {n: round(v, 2) for n, v in mx.items()}, "  !! EMPTY" if min(mx.values()) < .05 else ""); print(nm, "done", round(time.time() - t0), "s, render", round(tr), "s", flush=True)
