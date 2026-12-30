import sys, os; sys.path.insert(0, "core"); import bpy, film
for t in sys.argv[sys.argv.index("--") + 1:]:
    n, lo, hi = t.split(","); lo, hi = int(lo), int(hi); S = film.build([lo], (lo, hi), {}, ["ARROW", "B6"] if lo < 760 else ["ARROW"], [])
    print("RESULT", n, {k: {o.name: ("hidden" if o.hide_render else "on") for o in v if o.type != 'LIGHT' and o.type != 'EMPTY'} for k, v in S.made.items() if v and k in ("arrow", "B6")}, "| lit:", {c: sorted(o.name for o in bpy.data.collections[c].objects) for c in ("LOOK_SPLIT", "LOOK_ARROW_ONLY", "LOOK_ARROW_ONLY_SHAFT") if c in bpy.data.collections}, flush=True)
