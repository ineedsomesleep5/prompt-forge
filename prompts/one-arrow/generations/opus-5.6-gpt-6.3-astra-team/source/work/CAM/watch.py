"""watch.py MINUTES : ends when preview v2 has new frames to judge, or when a mail for CAM arrives"""
import sys, os, glob, json, time
sys.argv += ["30"]; end = time.time() + 60 * float(sys.argv[1]); t0 = time.time(); D = "render/preview"
cnt = lambda: {d: len(glob.glob(f"{D}/{d}/*.png")) for d in os.listdir(D) if d != "v1" and os.path.isdir(f"{D}/{d}")}
old = cnt()
def mail():
    r = []
    for f in glob.glob("board/m*/*.json"):
        try:
            if os.path.getmtime(f) > t0:
                m = json.load(open(f, encoding="utf-8"))
                if m["frm"] != "CAM" and "CAM" in m["to"] and len(m["to"]) < 4: r.append(m["frm"])
        except (OSError, ValueError): pass
    return r
while time.time() < end:
    n = cnt(); g = sum(n.values()) - sum(old.values()); m = mail()
    if g >= 90 or m: break
    time.sleep(10)
print(time.strftime("%H:%M:%S"), "preview", n, "mail from", m)
