import sys; sys.path.insert(0,'core'); sys.path.insert(0,'work/CATCH'); from common import *; import samurai as S, pose as C, copy, itertools
out=[]
for yaw,lean,elb,eR in itertools.product((12,20,28),(0,6),((.55,-.83),(.3,-.95),(.8,-.6),(0,-1)),((-.1,-.5,-1),(-.5,-.4,-1),(.3,-.5,-1))):
    p=copy.deepcopy(C.A); p['pelvis_r']=(yaw,3+lean/2,0); p['spine']=(5,lean/4,0); p['chest']=(8,lean/4,0); p['elbowR']=eR; p=C.fit_eye(p); p['holdR']=C.shaft_hold(p,elb=Vector((0,*elb)).normalized()); r=[]
    with C.mygrip(): D=S.solve(p,r)
    W=S.place_matrix(p); e=W@D['forearm.R']@S.J['forearm.R'][0]; w=W@D['hand.R']@S.J['hand.R'][0]; out.append((float(r[0].split('wrist-bend')[1]),float(r[0].split('gap')[1].split('cm')[0]),yaw,lean,elb,eR,[round(x,2) for x in e],[round(x,2) for x in w],round(p['place'][3],3)))
out.sort(key=lambda a:a[0]+50*a[1])
for o in out[:14]: print('T',*o)
