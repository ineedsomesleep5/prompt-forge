import sys,time,numpy as np, build, motion, freefall_common as fc
for f in (1,60,200,300,385,440,460,480,490,500,545,570,605,622,632,645,690,715):
    t=float(fc.phys(f)); out=[f]
    for key,fn,hf in (('rows',motion.state,motion.T['half']),('shards',motion.shards,motion.shard_info()['half'])):
        r=fn(t,t); s=r[2]>0; a=s&build._seen(r[0],hf.max(1),f)[0]; b=a&~build._never()[key] if f>=449 else a; out+=[key,len(s),int(s.sum()),int(a.sum()),int(b.sum())]
    print(*out)
