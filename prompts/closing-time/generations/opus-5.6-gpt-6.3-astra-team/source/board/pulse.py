"""director's overview: python board/pulse.py  -> new mail to me, last status line of each seat, new out files, new test images since last pulse"""
import os, glob, json, time, sys; sys.stdout.reconfigure(encoding="utf8", errors="replace")
R = r"{{FOLDER}}"; S = R + "/board/.pulse.json"; st = json.load(open(S)) if os.path.exists(S) else {"t": 0, "mail": 0}
print(time.strftime("%H:%M:%S"), open(R + "/tools/cpu.json").read())
m = R + "/board/mail/ORCHESTRATOR.md"; txt = open(m, encoding="utf8", errors="replace").read() if os.path.exists(m) else ""
if len(txt) > st["mail"]: print("--- MAIL TO ME\n" + txt[st["mail"]:].strip())
c = open(R + "/board/CHANGES.md", encoding="utf8", errors="replace").read(); n = st.get("chg", 0)
if len(c) != n: print("--- CHANGES (top)\n" + c[:900])
for f in sorted(glob.glob(R + "/board/status/*.md")):
    if os.path.getmtime(f) > st["t"]: print("---", os.path.basename(f)[:-3], time.strftime("%H:%M", time.localtime(os.path.getmtime(f)))); print(open(f, encoding="utf8", errors="replace").read().strip()[-int(sys.argv[1]) if len(sys.argv) > 1 else -700:])
new = []
for d, _, fs in os.walk(R + "/seats"):
    for f in fs:
        p = os.path.join(d, f).replace("\\", "/")
        try: t = os.path.getmtime(p)
        except OSError: continue
        if t > st["t"] and f.lower().endswith((".png", ".jpg", ".blend", ".wav")) and ".tmp" not in f and "/assets/" not in p: new.append((t, p[len(R) + 7:], os.path.getsize(p)))
for x in ("common", "master", "board/preview", "sound", "final", "frames"):
    for p in glob.glob(f"{R}/{x}/*.*"):
        if os.path.getmtime(p) > st["t"]: new.append((os.path.getmtime(p), "../" + os.path.relpath(p, R).replace("\\", "/"), os.path.getsize(p)))
print("--- NEW FILES", len(new))
for t, p, s in sorted(new)[-60:]: print(time.strftime("%H:%M", time.localtime(t)), f"{s/1e6:8.2f}MB", p)
json.dump({"t": time.time(), "mail": len(txt), "chg": len(c)}, open(S, "w"))
