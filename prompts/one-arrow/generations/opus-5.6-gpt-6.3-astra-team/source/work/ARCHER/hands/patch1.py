p='work/ARCHER/hands/simgrip.py'; s=open(p).read()
s=s.replace("wr=wristrot(p,B,fd); poses=closing(rig,p,B,wrist=wr); kw={}","wr=wristrot(p,B,fd); poses=closing(rig,p,B,wrist=wr); kw=dict(grip_=(.0019,.0019,2.,-1.,1.)) if k=='R' else dict(grip_=(.0128,.0126,2.9,-1.,1.))")
s=s.replace("sn=[flat(x,gp) for x in i['snaps']]","sn=[x if k=='R' else flat(x,gp) for x in i['snaps']]")
s=s.replace("P=wview.load('work/ARCHER/hands/prev.npz',['grip']); P.update","P={}; P.update")
s=s.replace("if 'R' in wh: wview.sheet({k:P[k] for k in ('grip','R')},'stills/ARCHER/s2.png',(0,.0,-.055),.055,n=560)","""
for k in 'RL':
    if k in wh: wview.sheet({k:P[k]},f'stills/ARCHER/s_{k}.png',(0,.02,0 if k=='R' else -.2),.065,n=400)
if 'R' in wh and 'R_k1' in o: wview.sheet({'R':(o['R_k1'],o['R_f'])},'stills/ARCHER/s_Ro.png',(0,.02,0),.08,n=300)""")
open(p,'w').write(s)
p='work/ARCHER/hands/prep.py'; s=open(p).read(); s=s.replace("for k in ('R','L','SAYA_L'):","for k in ('R','L'):"); open(p,'w').write(s)
p='work/ARCHER/hands/build.py'; s=open(p).read(); s=s.replace("publish('HANDS')","publish('HANDS_DRAW')").replace("for S in args() or ['A','B']:","for S in ['B']:"); open(p,'w').write(s)
