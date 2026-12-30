"""Letterforms -> metal edges and neon centre lines. Writes tex/glyphs.json (units: cap height = 1). Plain Python (cv2, PIL)."""
import cv2, json, numpy as np, os
from PIL import Image, ImageDraw, ImageFont
F="{{FONTS}}/"; PX=200; PAD=44; HERE=os.path.dirname(os.path.abspath(__file__))
def thin(m):
    ys,xs=np.nonzero(m); full=np.zeros(m.shape,np.uint8)
    if not len(ys): return full
    a,b,c,d=ys.min(),ys.max()+1,xs.min(),xs.max()+1; full[a:b,c:d]=_thin(m[a:b,c:d]); return full
def _thin(m):
    m=m.astype(np.uint8).copy()
    def nb(p): return [p[:-2,1:-1],p[:-2,2:],p[1:-1,2:],p[2:,2:],p[2:,1:-1],p[2:,:-2],p[1:-1,:-2],p[:-2,:-2]]
    while True:
        ch=0
        for k in (0,1):
            p=np.pad(m,1); n=nb(p); B=sum(x.astype(int) for x in n); A=sum(((n[i]==0)&(n[(i+1)%8]==1)).astype(int) for i in range(8)); a,b,c,d=n[0],n[2],n[4],n[6]
            r=(m==1)&(B>=2)&(B<=6)&(A==1)&((a*b*c==0)&(b*c*d==0) if k==0 else (a*b*d==0)&(a*c*d==0)); ch+=int(r.sum()); m[r]=0
        if not ch: return m
def smooth(P,s,closed=False):
    P=np.asarray(P,float)
    if len(P)<5: return P
    r=int(s*3)+1; k=np.exp(-.5*(np.arange(-r,r+1)/s)**2); k/=k.sum()
    Q=np.vstack([P[-r:],P,P[:r]]) if closed and len(P)>r else np.vstack([2*P[0]-P[1:r+1][::-1] if len(P)>r else np.repeat(P[:1],r,0),P,2*P[-1]-P[-r-1:-1][::-1] if len(P)>r else np.repeat(P[-1:],r,0)])
    return np.stack([np.convolve(Q[:,i],k,"valid") for i in (0,1)],1)[:len(P)]
def rs(P,step,closed=False):
    P=np.asarray(P,float); P=np.vstack([P,P[:1]]) if closed else P; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(3,int(s[-1]/step)+1); t=np.linspace(0,s[-1],n); Q=np.stack([np.interp(t,s,P[:,i]) for i in (0,1)],1); return Q[:-1] if closed else Q
def strokes(mask,w):
    """skeleton of a glyph as long smooth strokes; w = stem width in px"""
    sk=thin(mask); ys,xs=np.nonzero(sk); S={(y,x) for y,x in zip(ys,xs)}
    N=lambda p:[(p[0]+a,p[1]+b) for a in(-1,0,1) for b in(-1,0,1) if (a or b) and (p[0]+a,p[1]+b) in S]
    J={p for p in S if len(N(p))>2}; E={p for p in S if len(N(p))==1}
    lab={}; cl=[]
    for p in J:                                         # junction clusters
        if p in lab: continue
        st=[p]; lab[p]=len(cl); c=[p]
        while st:
            for q in N(st.pop()):
                if q in J and q not in lab: lab[q]=len(cl); st.append(q); c.append(q)
        cl.append(np.mean(c,0))
    br=[]; seen=set()
    for p in S-J:
        if p in seen: continue
        def walk(a):
            out=[]; cur=a
            while True:
                nx=[q for q in N(cur) if q not in seen and q not in J]
                if not nx: return out,next((lab[q] for q in N(cur) if q in J),None),cur
                seen.add(nx[0]); out.append(nx[0]); cur=nx[0]
        seen.add(p); a,ja,ea=walk(p); b,jb,eb=walk(p); path=a[::-1]+[p]+b
        ja=ja if a or ja is not None else None
        if ja is not None and jb is None and not b and not a: pass
        br.append([np.array(path,float),ja,jb])
    B=[]
    for P,ja,jb in br:                                  # attach junction centres, drop spurs
        if ja is not None: P=np.vstack([cl[ja],P])
        if jb is not None: P=np.vstack([P,cl[jb]])
        L=len(P)
        if (ja is None)!=(jb is None) and L<w*.95: continue
        if ja is not None and ja==jb and L<w*.8: continue
        B.append([P,ja,jb])
    for j in range(len(cl)):                            # go straight on through a junction where two branches line up
        while True:
            ends=[(i,e) for i,b in enumerate(B) for e in (1,2) if b[e]==j]; best=None
            for a in range(len(ends)):
                for b in range(a+1,len(ends)):
                    (i,e),(k,g)=ends[a],ends[b]
                    if i==k: continue
                    q=int(max(6,w*.9)); u=B[i][0] if e==2 else B[i][0][::-1]; v=B[k][0] if g==1 else B[k][0][::-1]
                    d1=u[-1]-u[-min(q,len(u))]; d2=v[min(q,len(v))-1]-v[0]; c=np.dot(d1,d2)/(np.linalg.norm(d1)*np.linalg.norm(d2)+1e-9)
                    if c>.35 and (best is None or c>best[0]): best=(c,i,e,k,g,u,v)
            if not best: break
            _,i,e,k,g,u,v=best; nb=[np.vstack([u,v[1:]]),B[i][3-e],B[k][3-g]]; B=[x for n,x in enumerate(B) if n not in(i,k)]+[nb]
    out=[]
    for P,ja,jb in B:
        closed=np.linalg.norm(P[0]-P[-1])<3 and len(P)>w*3
        Q=smooth(P[:,::-1],max(3,w*.22),closed)
        if len(Q)*1.0>=w*.8: out.append(Q)
    return sorted(out,key=lambda q:-len(q))
def contours(mask,s=1.6,step=2.5,minlen=24):
    m=cv2.GaussianBlur(mask.astype(np.float32),(0,0),1.0); cs,_=cv2.findContours((m>.5).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); out=[]
    for c in cs:
        c=c[:,0].astype(float)
        if len(c)<minlen: continue
        out.append(rs(smooth(c,s,True),step,True))
    return out
def word(text,font,mode,inset=.055,index=0,size=None,edge_step=2.5,track=0.0):
    ft=ImageFont.truetype(F+font,PX*2,index=index); bb=ft.getbbox("H"); cap=bb[3]-bb[1]; ft=ImageFont.truetype(F+font,int(PX*2*PX/cap),index=index); bb=ft.getbbox("H"); base=bb[3]; k=1/PX
    out=[]
    for i,ch in enumerate(text):
        if ch==" ": continue
        x0=(ft.getlength(text[:i+1])-ft.getlength(ch))*k+track*i; W=int(ft.getlength(ch))+PAD*4; im=Image.new("L",(W,int(PX*1.9))); d=ImageDraw.Draw(im); d.text((PAD*2,int(PX*1.35)-base),ch,255,font=ft); m=(np.array(im)>127).astype(np.uint8)
        conv=lambda P:[[round(x0+(p[0]-PAD*2)*k,4),round((int(PX*1.35)-p[1])*k,4)] for p in P]
        g=dict(ch=ch,edge=[conv(c) for c in contours(m,step=edge_step)]); dt=cv2.distanceTransform(m,cv2.DIST_L2,5); w=float(np.percentile(dt[thin(m)==1],70))*2
        if mode in("skel","both"): g["tubes"]=[conv(rs(q,4.5)) for q in strokes(m,w)]
        if mode in("inset","both"): g["inset"]=[conv(c) for c in contours((dt>inset*PX).astype(np.uint8),s=3,step=4.5)]
        out.append(g)
    return dict(font=font,text=text,width=ft.getlength(text)*k+track*len(text),letters=out)
def pan(text,h,halfw,gap=.26):
    """the geometric single-stroke letters of common/neon.py, fattened to a pan letter: edges in cap heights"""
    import importlib.util,types,sys
    src=open("{{FOLDER}}/common/neon.py",encoding="utf8").read(); a=src.index("def arc("); b=src.index("def circle("); c=src.index("def _L():"); d=src.index("GLYPH = _L()"); ns=dict(np=np); exec(src[a:b]+src[c:d]+"GLYPH=_L()",ns)
    out=[]; x=0
    for ch in text:
        w,st=ns["GLYPH"][ch]
        if st:
            im=np.zeros((int(PX*1.7),int((w+1)*PX)),np.uint8)
            for s in st: cv2.polylines(im,[np.int32(np.stack([(s[:,0] if hasattr(s,'shape') else np.array(s)[:,0])*PX+PX*.5,PX*1.35-(np.array(s)[:,1])*PX],1)*8)],False,1,int(halfw*2*PX),cv2.LINE_8,3)
            out.append(dict(ch=ch,edge=[[[round(x+(p[0]-PX*.5)/PX,4),round((PX*1.35-p[1])/PX,4)] for p in c] for c in contours(im,step=3.5)]))
        x+=w+(gap if ch!=" " else .12)
    return dict(text=text,letters=out,width=x-gap)
JOBS={"GROOVE":lambda:pan("GROOVE",.42,.13),"ORBIT":lambda:pan("ORBIT",.42,.13),"QUARTER":lambda:pan("QUARTER",.34,.14),
 "VIDEO":lambda:word("VIDEO","ERASBD.TTF","skel"),"Lagoon":lambda:word("Lagoon","BRUSHSCI.TTF","skel"),"MARLOWE":lambda:word("MARLOWE","PERTIBD.TTF","skel",track=.10),"VINE":lambda:word("VINE","PERTIBD.TTF","skel",track=.10),"amp":lambda:word("&","GOUDOSI.TTF","skel"),
 "COSMIC":lambda:word("COSMIC","BAUHS93.TTF","both",inset=.05,track=.05),"MV":lambda:word("M&V","PERTIBD.TTF","skel",track=.03),"HOLLIS":lambda:word("Hollis","PALSCRI.TTF","skel"),"Knot":lambda:word("Knot Hut","COOPBL.TTF","both",inset=.05),
 "Stitch":lambda:word("Stitch in Time","HARLOWSI.TTF","skel"),"Bon":lambda:word("Trunk Song","MISTRAL.TTF","skel"),"Halloran":lambda:word("Halloran's","MAGNETOB.TTF","skel")}
def proof(n,g):
    im=np.full((330,1500,3),20,np.uint8); s=190; T=lambda P:np.int32([[ [40+p[0]*s,240-p[1]*s] for p in P]])
    for L in g["letters"]:
        for c in L["edge"]: cv2.polylines(im,T(c),True,(110,110,110),1,cv2.LINE_AA)
        for i,c in enumerate(L.get("tubes",[])): cv2.polylines(im,T(c),False,[(255,80,220),(80,255,255),(80,255,80),(255,160,60)][i%4],3,cv2.LINE_AA)
        for c in L.get("inset",[]): cv2.polylines(im,T(c),True,(0,140,255),2,cv2.LINE_AA)
    return im
if __name__=="__main__":
    import sys,time
    names=list(JOBS); part=sys.argv[1] if len(sys.argv)>1 else ""
    if part=="join":
        G={n:json.load(open(HERE+f"/tex/g_{n}.json")) for n in names if os.path.exists(HERE+f"/tex/g_{n}.json")}; json.dump(G,open(HERE+"/tex/glyphs.json","w")); H=[proof(n,g) for n,g in G.items()]
        if len(H)%2: H.append(H[-1]*0)
        cv2.imwrite(HERE+"/test/glyphs.png",cv2.resize(np.vstack([np.hstack(H[i:i+2]) for i in range(0,len(H),2)]),None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA)); print(len(G),[n for n in names if n not in G]); sys.exit()
    for n in (names[int(part)::3] if part.isdigit() else sys.argv[1:]):
        t=time.time(); json.dump(JOBS[n](),open(HERE+f"/tex/g_{n}.json","w")); print(n,round(time.time()-t,1),flush=True)
