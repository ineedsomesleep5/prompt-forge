import sys,cv2,numpy as np
sys.path.insert(0,'../../common'); d=sys.argv[1]
R=dict(table=(.02,.20,.70,.95),cup=(.33,.42,.76,.86),steam=(.30,.55,.05,.42),dark=(.62,.98,.05,.35),coffee=(.33,.50,.60,.68)); S={k:[] for k in R}; F=range(1362,1441); prev=None; D=[]
for f in F:
    i=cv2.imread(f'{d}/f{f:04d}.png');
    if i is None: continue
    i=i.astype(np.float32); h,w=i.shape[:2]
    for k,(a,b,c,e) in R.items(): S[k].append(i[int(c*h):int(e*h),int(a*w):int(b*w)].mean())
    if prev is not None: D.append(np.abs(i-prev)[int(.70*h):int(.95*h),int(.02*w):int(.20*w)].mean())
    prev=i
for k,v in S.items(): v=np.array(v); print(k,'mean %.1f  min %.1f max %.1f  biggest step frame to frame %.2f'%(v.mean(),v.min(),v.max(),np.abs(np.diff(v)).max()),'(0-255)')
print('table pixel change per frame mean %.2f max %.2f'%(np.mean(D),np.max(D)))
import grade
for A in (.003,.005):
    for base in (.0,.002,.01):
        x=np.full((8,8,3),base,np.float32); m=(1-np.exp(-(np.array([10.,40.])-1)/26)); o=[grade.agx(x*(1-.08*q)+q*A)[0,0].mean()*255 for q in (0,*m)]; print('dark level',base,'mist',A,'display value: no mist %.1f, 10 m %.1f, 40 m %.1f'%tuple(o))
print('cup  ',[round(float(x)) for x in S['cup']]); print('table',[round(float(x)) for x in S['table']]); print('coffee',[round(float(x)) for x in S['coffee']])
import json,power
C=json.load(open('../../common/camera.json'))['frames']; print('exposure',[round(C[f-1]['exposure'],2) for f in range(1362,1441,6)]); e=power.exposure_curve(); print('rig exposure',[round(float(e[f-1]),2) for f in range(1362,1441,6)])
