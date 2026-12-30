"""how far is CAM's cut, seconds per frame, does the process grow? (about 25 s)"""
import os,re,sys,time; sys.path.insert(0,'tools'); import qlock as q
have=set(); T={}
for d in ('rc_exr','rc_png'):
    p=f'stills/CAM/{d}'
    if os.path.isdir(p):
        for f in os.listdir(p):
            m=re.search(r'(\d{4})\.\w+$',f)
            if m: have.add(int(m.group(1))); T[int(m.group(1))]=max(T.get(int(m.group(1)),0),os.path.getmtime(os.path.join(p,f)))
miss=[f for f in range(1,847) if f not in have]; r=[]
for lo in range(1,847,60): h=[f for f in range(lo,min(lo+60,847)) if f in have]; r.append(f"{lo}-{min(lo+59,846)}:{len(h)}")
now=time.time(); print(time.strftime('%X'),'have',len(have),'of 846, missing',len(miss),'|',' '.join(r)); print('new in 5 min',sum(now-t<300 for t in T.values()),'in 1 min',sum(now-t<60 for t in T.values()))
P=[int(x) for x in sys.argv[1:]]
for i in range(3 if P else 0): print(' '.join(f'{p}: {q.proc_gb(p) or 0:.2f} GB' for p in P),'free %.1f'%q.free_gb()); time.sleep(10 if i<2 else 0)
