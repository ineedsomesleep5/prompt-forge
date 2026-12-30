"""axes of the mirror picture from CAM's frame 1 and the lower flat -> work/ARROW/mirror.json.  args image u0 v0 zoom gain [frame]"""
import sys, math, json, numpy as np; sys.path.insert(0,'core'); import arrow as A, cam
im,u0,v0,zoom,gain=sys.argv[1],*map(float,sys.argv[2:6]); f=int(sys.argv[6]) if len(sys.argv)>6 else 1; asp=float(sys.argv[7]) if len(sys.argv)>7 else 120/46
e=cam.at(f); T,ro=A.pose(f); T=np.array(T); C=np.array(e['loc']); w=np.array([0,math.cos(ro),math.sin(ro)]); n=np.array([0,-math.sin(ro),math.cos(ro)]); sl=2.4/12; nn=(n-sl*w)/math.hypot(1,sl)
R=lambda v: v-2*(v@nn)*nn; p=T+np.array([-.045,0,0])-w*.006+n*.0015; I=(p-C)/np.linalg.norm(p-C); up=np.array(e['up']); ri=np.array(e['right']); ed=R(I); ey=R(up-(up@I)*I); ey/=np.linalg.norm(ey); ex=R(ri-(ri@I)*I-((ri@(up-(up@I)*I)))*0); ex=ex-(ex@ed)*ed-(ex@ey)*ey; ex/=np.linalg.norm(ex)
J=dict(ed=ed.tolist(),ex=ex.tolist(),ey=ey.tolist(),u0=u0,v0=v0,zu=zoom/asp,zv=zoom,gain=gain,image=im,amount=.94); json.dump(J,open('work/ARROW/mirror.json','w')); print({k:(np.round(v,2).tolist() if isinstance(v,list) else v) for k,v in J.items()})
