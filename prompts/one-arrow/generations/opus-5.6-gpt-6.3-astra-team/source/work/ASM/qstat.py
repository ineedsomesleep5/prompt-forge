"""python work/ASM/qstat.py [minutes]   who uses and who waits in the queue"""
import sys, time, csv, os, collections
m = float(sys.argv[1]) if len(sys.argv) > 1 else 15; now = time.localtime(); n = now.tm_hour * 3600 + now.tm_min * 60 + now.tm_sec; R = []
for r in csv.reader(open("tmp/qlog.csv", errors="replace")):
    if len(r) < 7: continue
    h = list(map(int, r[0].split(":"))); s = h[0] * 3600 + h[1] * 60 + h[2]; age = (n - s) % 86400
    if age < m * 60: R.append((r[1], float(r[2]), float(r[3]), float(r[4]), r[5], r[6]))
for k in sorted({r[0] for r in R}):
    q = [r for r in R if r[0] == k]; print(f"{k:6s} {len(q)} runs, wait avg {sum(r[2] for r in q)/len(q):.0f}s max {max(r[2] for r in q):.0f}s, run avg {sum(r[3] for r in q)/len(q):.0f}s, busy {sum(r[3] for r in q)/m/60:.2f} slots, peak GB max {max(r[1] for r in q):.1f}")
print("longest:"); [print("  ", r[0], f"{r[3]:.0f}s wait {r[2]:.0f}s {r[1]:.1f}GB rc{r[4]}", r[5]) for r in sorted(R, key=lambda r: -r[3])[:10]]
print("waiting now:", collections.Counter(f.split("-")[1] for f in os.listdir("tmp/locks") if f.startswith("wait-")))
