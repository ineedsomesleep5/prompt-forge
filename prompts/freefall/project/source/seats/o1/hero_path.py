"""python seats/o1/hero_path.py   after every new burst cache: where the hero crystal flies (from O2's motion.state) -> layout/hero_path.npz, read by camera.py"""
import sys; from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / "seats/o1"), str(R / "seats/o2"), str(R / "common")]
import motion, freefall_common as fc
T = motion.T; h = next(i for i, k in enumerate(np.asarray(T["kind"])) if T["kinds"][int(k)]["name"] == "hero_drop")
f = np.arange(600, 722.01, .5); p = np.array([motion.state(float(fc.phys(x)))[0][h] for x in f]); 
if np.linalg.norm(p[-1] - [.585, -7.365, .017]) > .05: raise SystemExit(f"the hero crystal ends at {p[-1].round(3)}, the bake is not finished: layout/hero_path.npz left as it is")
PIECES = {                                                   # what the focus follows during the dive: first and last frame, kinds. The best placed big piece of the current table is taken
    "candle": (168, 186, ("bobeche",)), "spearA": (199, 217, ("spear140", "spear200", "spear115")), "dropA": (222, 230, ("drop_l", "spear200", "spear140")),
    "spearC": (261, 291, ("spear200",)), "dropC": (300, 318, ("drop_l",))}
names = np.array([T["kinds"][int(k)]["name"] for k in np.asarray(T["kind"])]); half = np.array([max(T["kinds"][int(k)]["half"]) for k in np.asarray(T["kind"])]); rows = {}
if not (R / "layout/hero_path.npz").exists(): np.savez(R / "layout/hero_path.npz", frame=f, pos=p, piece_frame=[0., 1.], piece_names=list(PIECES), piece_pos=np.zeros((len(PIECES), 2, 3)))
import camera, json; J = R / "layout/focus_pieces.json"; old = json.loads(J.read_text()) if J.exists() and "--pick" not in sys.argv else {}      # chosen once per table; --pick chooses again with the present camera
if old.get("N") == len(names): rows = old["rows"]; PIECES = {}
for tag, (a, b, kinds) in PIECES.items():
    i = np.flatnonzero(np.isin(names, kinds)); sc = 0; pos = []
    for x in range(a, b + 1, 3):
        q = camera.project(x, motion.state(float(fc.phys(x)))[0][i]); r = np.hypot(q[:, 0], q[:, 1]); pos.append(q)
        sc = sc + ((q[:, 2] > .16) & (abs(q[:, 0]) < .42) & (abs(q[:, 1]) < .44)) * np.clip(1 - 1.3 * r, 0, 1) * np.minimum(half[i] / np.maximum(q[:, 2], .16), .35)
    j = int(np.argmax(sc)); rows[tag] = int(i[j]); print("focus piece", tag, names[i[j]], rows[tag], " ".join(f"({q[j, 0]:+.2f},{q[j, 1]:+.2f},{q[j, 2]:.2f})" for q in pos))
J.write_text(json.dumps(dict(N=len(names), rows=rows)))
pf = np.arange(150, 345.01, 1.0); tr = np.stack([motion.state(float(fc.phys(x)))[0][list(rows.values())] for x in pf], 1)
fl = R / "seats/o2/floaters.json"; more = {d["name"]: d["row"] for d in json.loads(fl.read_text())["pieces"] if d["name"] in ("touch_a", "touch_b", "float_1", "float_breath")} if fl.exists() else {}      # O2's weightless pieces, placed from the camera's own path
for tag in ("touch_a", "float_breath"):
    if tag in more: q = np.stack([motion.state(float(fc.phys(x)))[0][more[tag]] for x in pf])
    else: q = np.stack([camera.at(x)[0] - camera.at(x)[1][:, 2] * (.30 if tag == "touch_a" else .45) for x in pf])      # not there yet: a point in front of the lens
    print("floater", tag, more.get(tag, "missing, a point in front of the lens")); tr = np.concatenate([tr, q[None]]); rows[tag] = more.get(tag, -1)
np.savez(R / "layout/hero_path.npz", frame=f, pos=p, piece_frame=pf, piece_names=list(rows), piece_pos=tr)
v = np.linalg.norm(np.diff(p, axis=0), axis=1); print("row", h, "rest", p[-1].round(4), "stops at frame", f[np.flatnonzero(v > 2e-4)[-1] + 1] if (v > 2e-4).any() else None)
for x in range(610, 700, 6): print(x, p[int((x - 600) * 2)].round(3), end=" | ")
print()

sub = [(168, 186, "candle", "we sink past the crown and the first candles, short shutter"), (190, 228, "ballet", "weightless: O2's big teardrops and the touching pair 0.2 to 0.35 m from the lens (seats/o2/floaters.json), a ring C candle low right, dark house far behind"), (229, 256, "slot", "the breath: the camera looks level to the house's right side, the balconies are gold streaks"), (262, 300, "bowl", "across the crystal bowl: dishes and stem, sharp"), (302, 326, "dropC", "the drops round the finial, then the ball")]
out = []
for a, b, tag, what in sub:
    d = dict(first=a, last=b, what=what)
    if tag in rows: d.update(row=rows[tag], kind=str(names[rows[tag]]), hang=[round(float(x), 3) for x in motion.state(float(fc.phys(1)))[0][rows[tag]] - [0, 0, 12]])
    else: d.update(hang=dict(slot=[.75, -.40, 2.4], ballet=[.45, -.70, 3.48], bowl=[0, 0, .7])[tag])
    out.append(d)
(R / "layout/subjects.json").write_text(json.dumps(out, indent=1))
