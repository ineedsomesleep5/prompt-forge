"""A single finite wait, no background worker. Read SOUND mail on return."""
import subprocess,time,json,sys
from pathlib import Path
mail=Path("board/mail")
seen=set((mail/".seen_SOUND").read_text().split())
finish=time.monotonic()+min(1020,int(sys.argv[1]))
sourced=Path("render/frames/R01")
def counts():
    def fresh(f):
        img=Path(f"work/SOUND/frozen/{f.stem}.png")
        return not img.is_file() or img.stat().st_mtime<f.stat().st_mtime
    ready=[f for f in sourced.glob("*.exr") if f.stat().st_size>100000 and time.time()-f.stat().st_mtime>3]
    return len(ready),len([f for f in ready if fresh(f)])
while time.monotonic()<finish:
    n,fresh=counts()
    supplied=sorted(Path("stills/ASM").glob("final_R*.mp4"))
    needed=[f"final_R{int(k):02d}.mp4" for k in sys.argv[2:]]
    if needed and all(any(f.name==name and f.stat().st_size>0 and time.time()-f.stat().st_mtime>6
                          for f in supplied) for name in needed):break
    if not needed and (n>=120 or fresh>=10): break
    for f in mail.glob("*.json"):
        if f.name in seen:continue
        try:m=json.loads(f.read_text(encoding="utf8"))
        except (ValueError,OSError):continue
        seen.add(f.name)
        if m["frm"]!="SOUND" and ("SOUND" in m["to"] or "ALL" in m["to"]):
            finish=0
            break
    time.sleep(max(0,min(15,finish-time.monotonic())))
print(time.strftime("%H:%M:%S"),"R01 ready and new",counts(),"clips",[f.name for f in supplied],flush=True)
subprocess.run([sys.executable,"tools/msg.py","read","SOUND"],check=True)
