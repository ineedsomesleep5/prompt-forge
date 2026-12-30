import re,sys
t=open(sys.argv[1],errors="replace").read(); cur=None; R=[]
for l in t.splitlines():
    if l.startswith("== START"): cur=l[9:].strip()
    m=re.search(r"Rendering in main loop is done in ([\d.]+)",l)
    if m and cur: v=float(m[1])
    if l.startswith("== END") and cur: R.append((cur,v,float(l.split()[-1]))); cur=None
b=next((x[1] for x in R if x[0]=="all"),None)
for n,v,w in R: print(f"{n:16s} samples {v:6.1f} s   whole {w:5.1f} s   {'' if not b else f'{100*(v/b-1):+.0f} %'}")
