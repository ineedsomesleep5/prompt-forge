import glob, json, os, time, sys
end=time.time()+60*float(sys.argv[1]); t0=time.time()-300
def hit():
    for f in glob.glob("board/m*/*.json"):
        try:
            if os.path.getmtime(f)>t0:
                m=json.load(open(f,encoding="utf-8")); t=str(m)
                if m["frm"]=="LOOK" and "GRADED COMPLETE" in t: return t
        except (OSError,ValueError): pass
r=None
while time.time()<end and not (r:=hit()): time.sleep(5)
print(time.strftime("%H:%M:%S"), (r or "no GRADED COMPLETE yet")[:900])
