"""second pass: which details are really seen (a ray from the lens to the thing), per frame. -> test/vis2.json"""
import sys, json, re; sys.path[:0] = [r"{{FOLDER}}/common", r"{{FOLDER}}/seats/DECAY"]
import bpy, numpy as np, ct, time
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["0", "1"]; PI, PN = int(A[0]), int(A[1])
from mathutils import Vector
from details_list import D
V = json.load(open(ct.ROOT + "/seats/DECAY/test/vis.json")); O = V["objects"]; S = V["step"]; F = ct.load("camera.json")["frames"][::S]; dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene; out = []; t0 = time.time(); n = 0
items = [(p, s, t, [k for k in O if re.search(p, k) and not k.endswith("_hw")]) for p, s, t in D] + [("REG", "DECAY", k[4:], [k]) for k in O if k.startswith("REG:")]
items = items[PI::PN]; glass = re.compile("glass|Glass|motes|web|air|Air|haze|steam|Laminated|glazing|railing", re.I)
def seen(o, c, size, base):
    global n
    o = Vector(o); d = Vector(c) - o; L = d.length; d.normalize(); p = o; left = L
    for _ in range(6):
        n += 1; ok, loc, nn, idx, ob, _m = sc.ray_cast(dg, p, d, distance=left)
        if not ok: return True
        go = (loc - o).length
        if go > L - max(size * .75, .05): return True
        if ob.name == base or glass.search(ob.name): p = loc + d * .01; left = L - (p - o).length; continue
        return False
    return False
for p, s, t, ks in items:
    if not ks: out.append(dict(p=p, seat=s, text=t, none=1)); continue
    ks = sorted(ks, key=lambda k: -max(O[k]["px"]))[:8]; px = np.zeros(len(F), int); near = 99; pos = O[ks[0]]["pos"]
    for i in range(0, len(F), 3):
        for k in sorted(ks, key=lambda k: -O[k]["px"][i]):
            a = O[k]
            if a["px"][i] < 12: break
            if seen(F[i]["pos"], a["pos"], a["size"], k): px[i] = a["px"][i]; dd = float(np.linalg.norm(np.array(F[i]["pos"]) - np.array(a["pos"]))); near = min(near, dd); pos = a["pos"] if dd <= near else pos; break
    out.append(dict(p=p, seat=s, text=t, pos=pos, size=O[ks[0]]["size"], px=px.tolist(), near=round(near, 2)))
    if time.time() - t0 > 75: print("VIS2 time is up at", t); break
json.dump(dict(step=S, items=out), open(ct.ROOT + "/seats/DECAY/test/vis2_%d.json" % PI, "w")); print("VIS2", len(out), "rays", n, round(time.time() - t0, 1), "s; no object:", [o["p"] for o in out if o.get("none")])
