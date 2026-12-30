# exec'd at the end of build_food.py. Light rafts: teal steel frames on chains with bare cross tubes. The first one hangs where the coffee mirrors it into the last shot (mirror.py)
from lampmat import tube as _tube
TM_Y=_tube(axis='Y')
def raft(name,x,y,z,xs,evs,sag=0,yaw=0,w=1.30):
    """xs: tube places along x (m, local), evs: (event, fate or None) per tube. sag: one corner has lost its chain (m)"""
    b=PB(); x0,x1=min(xs)-.16,max(xs)+.16; R=.019
    for s in (-1,1): b.box((x0,x1),(s*(w/2+.045)-R,s*(w/2+.045)+R),(-.03,.03),TEALP,.004)
    for q in (x0,x1): b.box((q-R,q+R),(-w/2-.045,w/2+.045),(-.03,.03),TEALP,.004)
    for q in xs: b.box((q-.030,q+.030),(-w/2-.02,w/2+.02),(.010,.052),WHITEP,.004); [b.box((q-.014,q+.014),(s*(w/2-.012)-.010,s*(w/2-.012)+.010),(-.050,.012),WHITEP,.003) for s in (-1,1)]
    v,f=xf(rbox(.22,.09,.055,.006),((x0+x1)/2,0,.075)),None; b.add((v[0],v[1]),WHITEP)
    A=Matrix.Translation((x,y,z))@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(math.atan2(sag,w),4,'X')@Matrix.Rotation(-math.atan2(sag*.8,x1-x0),4,'Y')
    o=obj(name,b.mesh(name),F); o.matrix_world=A; c=PB(); roof=lambda q:9.94+.125*(q-42.54)-.07                   # underside of SHELL's glass roof, measured by rays
    for i,(sx,sy) in enumerate(((x0,-1),(x0,1),(x1,-1),(x1,1))):
        P=np.array(A@Vector((sx,sy*(w/2+.045),.03))); top=roof(P[0])
        if sag and i==2:                                                                 # the broken chain: a short end still hangs from the steel
            L=.9; n=int(L/.034); pts=[(P[0]+.03*np.sin(k*.21),P[1]-.05+.02*np.cos(k*.3),top-k*.034) for k in range(n)]
        else: n=int((top-P[2])/.034); pts=[tuple(P+np.array([0,0,(top-P[2])*k/n])) for k in range(n)]
        for k,p in enumerate(pts):                                                       # links: flat ovals turned by 90 degrees one after the other
            a=np.linspace(0,2*np.pi,9)[:-1]; e=np.stack([.0075*np.cos(a),0*a,.021*np.sin(a)],1); e=e if k%2 else e[:,[1,0,2]]; q=np.concatenate([e,e[:1]])+np.array(p)+np.array([0,0,.017]); c.tube(q,.0021,STEEL,4)
    obj(name+'_chain',c.mesh(name+'_chain'),F)
    b=PB(); P=np.array(A@Vector(((x0+x1)/2,0,.09))); top=roof(P[0]); s=np.linspace(0,1,22); b.tube(np.stack([P[0]+.10*np.sin(s*np.pi)*(1-s),P[1]+.16*np.sin(s*np.pi*1.2)*(1-s),P[2]+(top-P[2])*s],1),.0055,BLACK,6); obj(name+'_flex',b.mesh(name+'_flex'),F)
    for i,(q,(ev,fate)) in enumerate(zip(xs,evs)):
        if ev is None: continue
        v,f=lathe(np.array([(1e-3,0),(.010,.0005),(.0128,.004),(.0128,w-.032),(.010,w-.0285),(1e-3,w-.028)]),16); v=v[:,[0,2,1]]-np.array([0,(w-.028)/2,0]); f=[k[:,::-1] for k in f] if isinstance(f,list) else f[:,::-1]
        t=obj(f'{name}_tube{i}',mesh(f'{name}_tube{i}',v,f,[TM_Y]),F); t.matrix_world=A@Matrix.Translation((q,0,-.036)); ct.tag_lamp(t,ev,'tube',.30)
        if fate: t['ct_fate']=fate.strip('*')
        if fate and fate.endswith('*'): t['ct_lamp']=0                                     # only seen and mirrored: LIGHT balanced the room without it
raft('TABLE_raft_1',43.85,-2.25,8.386,(-1.15,-.45,.30,1.15),(('F1','ok*'),('F1','ok*'),('F1','ok'),('F2','ok')))      # one bar after the other crosses the coffee: 42.7 for rings 1-2, 43.4 for 3-5, 44.15 for 4-9, 45.0 for 7-10
raft('TABLE_raft_2',55.0,-4.6,8.42,(-.75,-.25,.25,.75),(('F3','ok'),('F3','flutter'),('F3','ends'),(None,None)),sag=.34,yaw=.05)
raft('TABLE_raft_3',53.4,5.6,8.40,(-.75,-.25,.25,.75),(('F2','ok'),('F2','dead'),('F3','ok'),('F3','ok')),yaw=-.03)
