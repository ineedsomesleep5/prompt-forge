"""curves.py f0 f1 : light curves of finished frames, cached in out/curves.npz: mean, darkest and brightest percent, share of pure white and black, colour; lists steps that are not on an event"""
import sys, os, json, cv2, numpy as np; from concurrent.futures import ThreadPoolExecutor; cv2.setNumThreads(1)
R = "{{FOLDER}}/"; a, b = int(sys.argv[1]), int(sys.argv[2]); C = R + "seats/LIGHT/out/curves.json"; J = json.load(open(C)) if os.path.exists(C) else {}
def one(f):
    p = f"{R}frames/final/f{f:04d}.png"
    if not os.path.exists(p): return f, None
    m = os.path.getmtime(p); o = J.get(str(f))
    if o and o["m"] == m: return f, o
    i = cv2.resize(cv2.imread(p), (640, 360), interpolation=cv2.INTER_AREA); g = i @ np.array([.0722, .7152, .2126]); return f, dict(m=m, mean=float(g.mean()), p1=float(np.percentile(g, 1)), p50=float(np.median(g)), p99=float(np.percentile(g, 99)), white=float((g > 250).mean() * 100), black=float((g < 2).mean() * 100), bgr=[float(x) for x in i.reshape(-1, 3).mean(0)])
with ThreadPoolExecutor(3) as ex: r = {f: o for f, o in ex.map(one, range(a, b + 1)) if o}
J.update({str(f): o for f, o in r.items()}); json.dump(J, open(C, "w")); F = sorted(r); m = np.array([r[f]["mean"] for f in F]); ev = json.load(open(R + "common/events.json")); L = ev if isinstance(ev, list) else ev.get("events", []); S = {}
for e in L:
    for k in ("f", "frame", "f0", "start", "f1", "end"):
        if isinstance(e.get(k), (int, float)): S.setdefault(int(e[k]), []).append(str(e.get("id", e.get("name", "?"))))
    for h in e.get("hits", []) or []: S.setdefault(int(h[0] if isinstance(h, (list, tuple)) else h), []).append(str(e.get("id", e.get("name", "?"))) + " hit")
print("frames", len(F), "missing", [f for f in range(a, b + 1) if f not in r][:10], "events known", len(L), "mean %.1f..%.1f" % (m.min(), m.max()), "white max %.2f%% at f%d" % max((r[f]["white"], f) for f in F), "black max %.1f%% at f%d" % max((r[f]["black"], f) for f in F))
d = [(abs(r[f]["mean"] - (r[f - 1]["mean"] + (r[f - 1]["mean"] - r[f - 2]["mean"] + r[f + 1]["mean"] - r[f]["mean"]) / 2)), f, r[f]["mean"] - r[f - 1]["mean"]) for f in F if all(x in r for x in (f - 2, f - 1, f + 1))]
for x, f, s in sorted(d, reverse=True)[:16]: print("f%04d step %+.2f (against its surroundings %.2f)" % (f, s, x), "event:", sorted({n for k in (f - 1, f, f + 1) for n in S.get(k, [])})[:5] or "NONE")
