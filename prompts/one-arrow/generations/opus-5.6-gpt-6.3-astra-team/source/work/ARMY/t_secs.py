"""are the same men there in every section? builds ARMY alone for each section and counts them per side in the visible groups + living. t_secs.py -- [frame png f0 f1 ...]"""
import sys, time; sys.path[:0] = ['core', 'work/ARMY']; import f as FF, film; from common import *
a = args(); t0 = time.time(); f0, f1, fr = int(a[0]), int(a[1]), [int(x) for x in a[2].split(",")]; S = film.build(list(range(f0, f1 + 1)), (f0, f1), {}, ["ARMY"], [])
s = S.scene
for f in fr:
    s.frame_set(f); n = {}
    for o in s.objects:
        if o.hide_render or not o.name.startswith("ARMY_"): continue
        if o.name.startswith("ARMY_men_"): n[o.name[9]] = n.get(o.name[9], 0) + len(o.data.vertices)
        if o.name.startswith("ARMY_live_"): k = "A" if o.location.x > 60 else "B"; n[k] = n.get(k, 0) + 1; n["live"] = n.get("live", 0) + 1
    print("SEC", f0, f1, "frame", f, dict(sorted(n.items())), "%.0f s" % (time.time() - t0), flush=True)
