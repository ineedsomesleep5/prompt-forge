from pathlib import Path
import csv,json,sys
for folder in [Path("sound"),Path("work/SOUND/stage")]:
    with (folder/"edit.csv").open(newline="") as fp:
        edit=list(csv.DictReader(fp))
    p=json.loads((folder/"passes.json").read_text())
    m=json.loads((folder/"motion.json").read_text())
    p=sorted(p+[a["shaft"][:4] for k,a in m.get("actors",{}).items() if k!="LOWER" and a["shaft"][1]<1.1])
    takes=[("poles",3.72),("staff",.101),("fly",1.949),("swish",.343),("poles",7.738),
           ("fly",3.091),("poles",10.114),("poles",12.392),("fly",20.584),
           ("poles",14.349),("fly",22.489),("poles",15.449),("poles",16.629)]
    delays=[]
    for i,(f,dist,side,x) in enumerate(p):
        k,c=takes[i%len(takes)]
        v=[.48,.78,.42,.62,.86,.55,.73,.65][i%8]
        dur=.18 if k!="swish" else .287
        pre=min(c-.001,dur)*.96
        start=f-pre/v*24
        row=next(r for r in edit if r["stem"]=="flight" and r["source"]==k and abs(float(r["start_frame"])-start)<.0001)
        pk=float(row["dry_peak_frame"])
        delays.append([round(abs(pk-f),3),f,dist,k,c,v,round(pk-f,3)])
    print(folder,"total",len(delays),sum(row[0]<1 for row in delays),"within 1 frame by peak")
    print(*sorted(delays,reverse=True)[:6],sep="\n")
