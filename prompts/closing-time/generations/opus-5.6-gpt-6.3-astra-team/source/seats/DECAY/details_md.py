import json, numpy as np
LATE = {d["name"] for d in json.load(open("seats/DECAY/out/details.json")) if "from f630" in d.get("note", "")}
import glob; Q = [json.load(open(f)) for f in sorted(glob.glob("seats/DECAY/test/vis2_*.json"))]; S = Q[0]["step"]; V = dict(items=[i for q in Q for i in q["items"]]); W = 30; rows = []; cnt = np.zeros((W, 3), int); who = [[] for _ in range(W)]
for o in V["items"]:
    if o.get("none"): continue
    a = np.array(o["px"]); a[: (629 // S if o["text"] in LATE else 0)] = 0; i = np.nonzero(a >= 12)[0]      # hidden before f630
    if not len(i): rows.append((9999, o, None)); continue
    fr = i * S + 1; runs = []; s = p = fr[0]
    for f in fr[1:]:
        if f - p > 30: runs.append((s, p)); s = f
        p = f
    runs.append((s, p)); rows.append((fr[0], o, (runs, int(a.max()), int(a.argmax()) * S + 1)))
    for w in sorted(set((fr - 1) // 48)):
        d = o["near"]; cnt[w, 0 if d < 3 else 1 if d < 9 else 2] += 1; who[w].append(o["text"])
rows.sort(key=lambda r: r[0]); t = ["# DETAILS: every deliberate thing the camera passes", "", "Made by `seats/DECAY/vis.py`, `vis2.py`, `details_md.py` from the staged scene and camera.json. Pixels = largest size on screen at 1920x1080 (clipped at the frame edge). Seen = a ray from the lens reaches it, sampled every 12 frames, so times are good to about half a second. Smaller than 12 px doesn't count. Focus and darkness are NOT taken into account.", "", "## Per two seconds", "", "| seconds | frames | near (<3 m) | middle | far (>9 m) | total |", "|---|---|---|---|---|---|"]
for w in range(W): t.append(f"| {w*2}-{w*2+2} | {w*48+1}-{w*48+48} | {cnt[w,0]} | {cnt[w,1]} | {cnt[w,2]} | {cnt[w].sum()}{'  **under 15**' if cnt[w].sum() < 15 else ''} |")
t += ["", "## The list", "", "| what | seat | position | seen in frames | biggest | nearest |", "|---|---|---|---|---|---|"]
for _, o, r in rows:
    if r: t.append(f"| {o['text']} | {o['seat']} | {', '.join(str(x) for x in o['pos'])} | {', '.join(f'{a}-{b}' for a, b in r[0][:5])}{' ...' if len(r[0]) > 5 else ''} | {r[1]} px at f{r[2]} | {o['near']} m |")
t += ["", "## Built but never seen (behind something, or under 12 px)", ""] + [f"- {o['text']} ({o['seat']}, {o['pos']})" for _, o, r in rows if not r]
open("board/DETAILS.md", "w", encoding="utf8").write("\n".join(t) + "\n"); print("\n".join(t[7:40])); print("never:", [o["text"] for _, o, r in rows if not r])
