"""timetable: seconds per frame (one worker alone) x frames; start times from the freezes"""
import json, time, sys
SEC = json.load(open("core/sections.json")); C = {"R01": 30, "R02": 24, "R03": 15, "R04": 16, "R05": 13, "R06": 8, "R07": 7.2, "R08": 8, "R09": 8.5, "R10": 13, "R11": 15}
C.update({k: float(v) for k, v in (x.split("=") for x in sys.argv[1:])}); t = 23 * 60 + 30; tot = 0
hm = lambda m: f"{int(m // 60) % 24:02d}:{int(m % 60):02d}"
for s in "R11 R10 R09 R08 R07 R06 R01 R02 R03 R04 R05".split():
    if s in ("R01", "R02"): t = max(t, 24 * 60 + 5)
    if s in ("R03", "R04", "R05"): t = max(t, 24 * 60 + 20)
    n = SEC[s][1] - SEC[s][0] + 1; m = n * C[s] / 60 + 1.5; tot += m; print(f"{s} {n:3d} frames x {C[s]:4.1f} s = {m:5.1f} min   {hm(t)} - {hm(t + m)}"); t += m
print("sum", round(tot / 60, 2), "h")
