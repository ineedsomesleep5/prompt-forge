"""python work/LOOK/wait.py [seconds] [glob ...] : returns when mail for LOOK arrives or a NEW file matches one of the globs, or the time is up. Only reads."""
import sys, os, glob, json, time
end = time.time() + float(sys.argv[1]) if len(sys.argv) > 1 else time.time() + 600; G = sys.argv[2:]; R = "board/mail"; old = {f for g in G for f in glob.glob(g)}
def mail():
    p = f"{R}/.seen_LOOK"; seen = set(open(p).read().split()) if os.path.exists(p) else set()
    for f in glob.glob(R + "/*.json"):
        if os.path.basename(f) in seen: continue
        try: m = json.load(open(f, encoding="utf-8"))
        except Exception: continue
        if m["frm"] != "LOOK" and ("LOOK" in m["to"] or "ALL" in m["to"]): return m["frm"]
CNT = [g[6:].split(":", 1) for g in G if g.startswith("count:")]; G = [g for g in G if not g.startswith("count:")]      # count:38:glob = when so many files exist
while time.time() < end:
    c = [g for k, g in CNT if len(glob.glob(g)) >= int(k)]
    if c: print("complete:", c); break
    w = mail(); n = sorted({f for g in G for f in glob.glob(g)} - old)
    if w: print("mail from", w); break
    if n: print("new files:", *n[:12]); break
    time.sleep(3)
else: print("time is up")
