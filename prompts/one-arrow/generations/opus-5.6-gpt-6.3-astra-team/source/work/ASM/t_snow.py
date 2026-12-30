"""--python work/ASM/t_snow.py -- old|new R07:R08:625 ...   flakes in the picture per distance, both sections, same frame"""
import sys, os, json, time, numpy as np; sys.path[:0] = [os.getcwd() + "/core"]; import bpy
a = sys.argv[sys.argv.index("--") + 1:]; sys.argv = sys.argv[:sys.argv.index("--") + 1]; import film; SEC = json.load(open("core/sections.json"))
if a[0] == "bak": film.FILE["snow"] = os.getcwd() + "/work/ASM/snow_bak_2300.py"
if a[0] == "new": film.FILE["snow"] = os.getcwd() + "/work/ASM/snow_test.py"
def cnt(sec, f):
    t = time.time(); S = film.build([f], tuple(SEC[sec]), only=["SNOW"]); s = S.scene; s.frame_set(f); d = bpy.context.evaluated_depsgraph_get(); c = S.cam_at(f); L, W, R, U = (np.array(q[:]) for q in (c.loc, c.fwd, c.right, c.up)); k = c.lens / 36; O = {"near": [], "mid": [], "far": []}
    def add(g, X): p = X - L; z = p @ W; q = (z > .05) & (np.abs(p @ R) * k < z * .5) & (np.abs(p @ U) * k < z * .5 * .5625); O[g] += z[q].tolist()
    for o in s.objects:
        g = next((g for g in O if "WORLD_snow_" + g in o.name), None)
        if not g or o.type != "MESH" or g == "near": continue
        v = np.empty(len(o.data.vertices) * 3, "f4"); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
        if g == "far" and not o.name.split(".")[0].endswith("c"): v = v[::6]
        M = np.array(o.evaluated_get(d).matrix_world); add(g, v @ M[:3, :3].T + M[:3, 3])
    n = [np.array(i.matrix_world)[:3, 3] for i in d.object_instances if i.is_instance and i.object.name.startswith("WF_near")]
    if n: add("near", np.array(n))
    return {g: np.histogram(x, [0, 1, 2.4, 4, 6, 8, 12, 15, 20, 24, 30, 36, 99])[0].tolist() for g, x in O.items()}, time.time() - t
for x in a[1:]:
    p, q, f = x.split(":"); A, B = cnt(p, int(f)), cnt(q, int(f))
    for g in ("near", "mid", "far"): print(f"SNOW {a[0]} f{f} {g:4s} {p} {A[0][g]}\nSNOW {a[0]} f{f} {g:4s} {q} {B[0][g]}", flush=True)
