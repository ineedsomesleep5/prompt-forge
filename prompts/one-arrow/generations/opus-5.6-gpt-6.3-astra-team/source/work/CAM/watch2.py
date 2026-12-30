"""watch2.py LASTFRAME MINUTES : ends when preview v2 has this frame (EXR), or when a mail for CAM arrives"""
import sys, os, glob, json, time
last, end, t0 = int(sys.argv[1]), time.time()+60*float(sys.argv[2]), time.time()
def mail():
    r=[]
    for f in glob.glob("board/m*/*.json"):
        try:
            if os.path.getmtime(f) > t0:
                m=json.load(open(f,encoding="utf-8"))
                if m["frm"]!="CAM" and "CAM" in m["to"] and len(m["to"])<4: r.append(m["frm"])
        except (OSError,ValueError): pass
    return r
m=[]
while time.time()<end:
    m=mail()
    if m or os.path.exists(f"render/preview/v2f/F_{last:04d}.exr"): break
    time.sleep(6)
print(time.strftime("%H:%M:%S"), len(glob.glob("render/preview/v2f/*.exr")), "frames, mail from", m)
