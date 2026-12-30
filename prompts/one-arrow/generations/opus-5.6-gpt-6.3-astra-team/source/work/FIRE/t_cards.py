"""quick look without Blender: cards + softly lit cloth, in the right order.  t_cards.py DIR f f f"""
import sys, json, numpy as np, cv2, os; os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"; sys.path[:0] = ["work/FIRE", "core"]; import readexr
d = sys.argv[1]; pre, js = ("g", "shaft") if "-g" in sys.argv else ("f", "cards"); sys.argv = [a for a in sys.argv if a != "-g"]; C = json.load(open(f"{d}/{js}.json")); rows = []
for f in sys.argv[2:]:
    e = C[f]; r = e["r"]; im = np.zeros((360, 640, 3), np.float32) + .02; x0, x1 = [int((v + .5) * 640) for v in r[:2]]; y0, y1 = [int(180 - v * 640) for v in (r[3], r[2])]
    for k in sorted(e["used"], reverse=True):
        a = readexr.read(f"{d}/{pre}{k}_{int(f):04d}.exr"); a = cv2.resize(a, (max(1, x1 - x0), max(1, y1 - y0)), interpolation=cv2.INTER_AREA); ys, xs = max(0, y0), max(0, x0); a = a[ys - y0:ys - y0 + 360 - ys, xs - x0:xs - x0 + 640 - xs]; s = im[ys:ys + a.shape[0], xs:xs + a.shape[1]]; s[:] = s * (1 - a[..., 3:]) + a[..., :3]
    c = im * .9; c = c / (1 + c * .6); o = (np.clip(c, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[..., ::-1].copy(); cv2.putText(o, f, (8, 24), 0, .7, (255, 255, 255), 2); rows.append(o)
rows += [rows[-1] * 0] * (-len(rows) % 3); cv2.imwrite("tmp/fire_cards.png", np.vstack([np.hstack(rows[i:i + 3]) for i in range(0, len(rows), 3)]))
