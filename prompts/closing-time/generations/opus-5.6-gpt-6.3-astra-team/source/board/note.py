"""python board/note.py  < text : puts a timestamped block on top of DIRECTOR_NOTES.md; lines starting with '@SEAT ' also go to that seat's mail"""
import sys, time, re
R = r"{{FOLDER}}/board"; sys.stdin.reconfigure(encoding="utf8"); txt = sys.stdin.read().strip(); T = time.strftime("%H:%M")
title, _, body = txt.partition("\n"); p = R + "/DIRECTOR_NOTES.md"; s = open(p, encoding="utf8").read(); h = "# Director's notes (newest on top)\n"
out = []
for l in body.splitlines():
    m = re.match(r"@([A-Z,]+) (.*)", l)
    if m:
        out.append(f"- **{m[1].replace(',', ', ')}:** {m[2]}")
        for x in m[1].split(","):
            with open(f"{R}/mail/{x}.md", "a", encoding="utf8") as f: f.write(f"\n{T} DIRECTOR. {m[2]}\n")
    else: out.append(l)
open(p, "w", encoding="utf8").write(h + f"\n## {T}, {title}\n\n" + "\n".join(out).strip() + "\n" + s.replace(h, "", 1))
print("ok", T)
