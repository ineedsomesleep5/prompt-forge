"""LIGHT, post-load key for sec_H (use it like drive.py pre=...). Saves nothing. A second run changes nothing.
Cause: the light tree is off from f1345, so Cycles picks one of N lamps evenly and multiplies the hit by N. The indirect clamp (4) then cuts the
bounce from the table to the cup, more when N is large. Ten dead lamps reached exact zero only on f1440 (N 18 -> 8): cup +26 % on the last frame.
1. every lamp that is off at f1440 fades from its last 10 % to EXACT zero right after its own shutdown: F1 bank
   (out f1345) zero from f1350, F2+F3 (out f1357) zero from f1358, all that went out before f1345 zero from f1345. So N is 8 from f1358 to f1440. The shutdown frames themselves do not move.
2. indirect clamp 4 -> 40, even in stops from f1106 to f1200, then 40 to the end: it no longer cuts anything on the cup."""
import bpy
def _run():
    s = bpy.context.scene
    if s.get("LIGHT_h_zero"): print("PRE LIGHT h_zero already on", flush=True); return
    A, Z = 1345, 1440; CLAMP, R0, R1 = 40, 1106, 1200
    def curve(d, path="energy", index=0):
        a = d.animation_data and d.animation_data.action
        return a.fcurve_ensure_for_datablock(d, path, index=index) if a else None
    def put(c, first, vals):                        # vals = {frame: value} replaces everything from `first` on
        for k in reversed([k for k in c.keyframe_points if k.co[0] >= first - 1e-3]): c.keyframe_points.remove(k, fast=True)
        for f, v in sorted(vals.items()): k = c.keyframe_points.insert(f, v, options={"FAST"}); k.interpolation = "LINEAR"
        c.update()
    lamps = [o for o in s.objects if o.type == "LIGHT" and not o.hide_render]; E = {}; done = []
    for o in lamps:
        c = curve(o.data); v = {f: (c.evaluate(f) if c else o.data.energy) for f in range(1105, Z + 1)}; m = max(v.values())
        if c and v[Z] == 0 and m > 0 and any(v[f] > 0 for f in range(A, Z)):
            t = max(f for f in v if v[f] > .1 * m); end = 1345 if t <= 1340 else 1350 if t <= 1350 else 1358; new = {}
            t = {1345: 1337, 1350: min(t, 1346), 1358: 1357}[end]; FADE = end - t      # whole groups end together: every change of N gives a new noise pattern
            for f in range(t, t + FADE + 1): x = (f - t) / FADE; new[f] = v[f] * (1 - x * x * (3 - 2 * x)) if f < t + FADE else 0.0
            new[Z] = 0.0; put(c, t, new); v = {f: (c.evaluate(f) if f < t + FADE else 0.0) for f in v}; done.append((t + FADE, o.name))
        if o.name == "LIGHT_court_moon":            # starts at f1363; 1e-6 W before that keeps N the same
            st = max(f for f in v if v[f] == 0); keep = {k.co[0]: k.co[1] for k in c.keyframe_points if k.co[0] > st}
            put(c, A - 1, {**keep, A - 1: 0.0, A: 1e-6, st: 1e-6}); v = {f: c.evaluate(f) for f in v}
        E[o.name] = v
    n = {f: sum(e[f] != 0 for e in E.values()) for f in range(A - 1, Z + 1)}; base = s.cycles.sample_clamp_indirect
    if CLAMP:
        s.keyframe_insert("cycles.sample_clamp_indirect", frame=1); c = curve(s, "cycles.sample_clamp_indirect")
        for f in range(R0, R1 + 1): c.keyframe_points.insert(f, base * (CLAMP / base) ** ((f - R0) / (R1 - R0)), options={"FAST"})
        for k in c.keyframe_points: k.interpolation = "CONSTANT"
        c.update()
    s["LIGHT_h_zero"] = 1; s.frame_set(s.frame_current)
    print("PRE LIGHT h_zero", len(done), "lamps, last zero f%d" % max(done)[0], "clamp %g to %g" % (base, CLAMP), "N", [(f, n[f]) for f in n if f == A - 1 or n[f] != n[f - 1]], flush=True)
_run()
