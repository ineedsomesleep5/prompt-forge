"""my mail, including mails whose sender swapped the first two arguments (frm = the receivers)"""
import subprocess, json, glob, os
print(subprocess.run([os.path.abspath("venv/Scripts/python.exe"),"tools/msg.py","read","ASM"],capture_output=True,text=True,encoding="utf-8").stdout.strip())
sf="work/ASM/.swap_seen"; seen=set(open(sf).read().split()) if os.path.exists(sf) else None; allf=[os.path.basename(p) for p in sorted(glob.glob("board/mail/*.json"))]
for f in allf:
    if seen is None or f in seen: continue
    d=json.load(open("board/mail/"+f,encoding="utf8"))
    if "ASM" in d["frm"].split(",") and "," not in "".join(x for x in d["to"] if len(x)<9) and len(" ".join(d["to"]))>30: print("SWAPPED", d["t"], ",".join(d["to"]), d["text"], "\n")
open(sf,"w").write("\n".join(allf))
