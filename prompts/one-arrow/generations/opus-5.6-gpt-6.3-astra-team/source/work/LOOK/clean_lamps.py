"""lamps nobody builds any more out of cache/LOOK/lamps.json (else haze.py keeps glowing for them). usage: clean_lamps.py [--do] ; prints name, minutes since last seen, in firetable"""
import json, os, re, sys, time, glob
p = "cache/LOOK/lamps.json"; d = json.load(open(p)); src = open("core/firetable.py", encoding="utf-8").read(); fpy = "".join(open(f, encoding="utf-8").read() for f in glob.glob("core/*.py") + glob.glob("beats/*.py")); names = set(re.findall(r'^\s*"([A-Z0-9_]+)":\s*dict', src, re.M)); now = time.time(); keep = []
for q in d:
    n = q["name"].replace("FIRE_L_", ""); base = re.sub(r"\d$", "", n); ok = n in names or base in names or n.startswith("GREAT") or (not re.match(r"T\d", n) and re.sub(r"\d$", "", n) in fpy); age = (now - q.get("t", 0)) / 60
    if not ok or age > 180: print("%-20s %6.0f min  table %s" % (q["name"], age, ok), "" if ok else "<- stale")
    if ok: keep.append(q)
print(len(d), "->", len(keep), "| table without lamp:", sorted(n for n in names if not any(re.match("FIRE_L_%s\\d?$" % n, q["name"]) for q in d)))
if "--do" in sys.argv: t = p + ".new"; json.dump(keep, open(t, "w")); os.replace(t, p)
