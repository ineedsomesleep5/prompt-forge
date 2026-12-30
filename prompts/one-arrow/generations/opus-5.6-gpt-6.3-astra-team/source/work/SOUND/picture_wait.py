"""Wait up to a mail interval. Return early for direct messages or the cut."""
from pathlib import Path
import sys,time,json,subprocess
limit=time.monotonic()+min(float(sys.argv[1]),1050)
rough=Path("stills/CAM/roughcut.mp4")
mail=Path("board/mail")
seen=set((mail/".seen_SOUND").read_text().split())
while time.monotonic()<limit:
    if "--asm" in sys.argv:
        found=[p for p in Path("stills/ASM").glob("preview_*.mp4") if p.stat().st_size>1024 and time.time()-p.stat().st_mtime>4]
        if found:
            print("ASM proof ready",max(found,key=lambda p:p.stat().st_mtime))
            break
    elif "--mail" not in sys.argv and rough.exists() and rough.stat().st_size>0:
        print("CAM picture is present")
        break
    for f in mail.glob("*.json"):
        if f.name in seen: continue
        try: msg=json.loads(f.read_text(encoding='utf8'))
        except (OSError,ValueError): continue
        seen.add(f.name)
        if "SOUND" in msg["to"] or (msg["frm"] in ["CAM","DIRECTOR","CATCH","ARMY","ASM"] and "ALL" in msg["to"]):
            limit=time.monotonic()
            break
    time.sleep(min(12,max(0,limit-time.monotonic())))
print(time.strftime("%H:%M:%S"),flush=True)
subprocess.run([sys.executable,"tools/msg.py","read","SOUND"],check=True)
