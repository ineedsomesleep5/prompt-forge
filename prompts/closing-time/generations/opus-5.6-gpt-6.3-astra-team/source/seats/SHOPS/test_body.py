import sys; sys.path.insert(0,r"{{FOLDER}}/seats/SHOPS"); import numpy as np, body, time, cv2
def shade(V,Q,C=None,view=0,S=420,zlo=0,zhi=1.8):
    a=np.radians(view); R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]); P=V@R.T; im=np.full((S,int(S*.55),3),40,np.uint8); k=S/(zhi-zlo); c=P[Q].mean(1); n=np.cross(P[Q[:,1]]-P[Q[:,0]],P[Q[:,2]]-P[Q[:,0]]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
    for i in np.argsort(-c[:,1]):
        if n[i,1]>.05: continue
        l=.25+.75*max(0,n[i]@np.array([-.5,-.65,.57])); col=(C[Q[i,0]] if C is not None else np.array([.6,.5,.45]))**.45*255*l; cv2.fillConvexPoly(im,np.int32(np.c_[P[Q[i],0]*k+im.shape[1]/2,S-(P[Q[i],2]-zlo)*k]),tuple(float(v) for v in col[::-1]))
    return im
t=time.time(); f,J,tab=body.body(False,{"R":{"elb":(.13,.03,-.22),"wri":(-.10,-.07,-.17)},"bend":.012}); V,Q=body.nets(f,(-.42,-.30,0),(.42,.22,1.6),.011); print(len(V),time.time()-t)
W,q=body.nets(body.head,(-.11,-.13,-.19),(.11,.13,.13),.0045); C=body.paint(W); print(len(W),time.time()-t)
cv2.imwrite("test/body.png",np.hstack([shade(V,Q,None,0,640),shade(V,Q,None,55,640),shade(W,q,C,0,640,-.2,.14),shade(W,q,C,40,640,-.2,.14)])); print(time.time()-t)
