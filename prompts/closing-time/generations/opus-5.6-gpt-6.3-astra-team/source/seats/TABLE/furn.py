"""Chairs, tables and small food court things as shared meshes. Chair faces +X, origin on the floor below the seat centre."""
from herolib import *
DUSTC=(.290,.276,.250,1)
def up_of(m): return m.v(m.xyz(m.n('NewGeometry').outputs['Normal'])[2].k)
def wpos(m):
    if not hasattr(m,'_wp'): m._wp=m.n('NewGeometry').outputs['Position']
    return m._wp
def dusty(m,col,rough,amount=1.0,h=None,metal=None,bump=.0004,ds=1.0,**kw):
    """dust on everything that faces up, thin and streaky on slopes, soft lumps, darker lint; kills gloss"""
    w=wpos(m); n=m.noise(9*ds,4,.62,v=w); f=m.noise(240*ds,3,.7,v=w); up=up_of(m)
    d=((up-.28)*1.5+(n-.5)*1.1+(f-.5)*.5)
    d=(d.ss(.12,.72)*amount).max((n*.22+f*.10-.02)*amount).clip(); c=m.mix((f*.6+n*.5).ss(.35,.75),(.215,.205,.187,1),(.372,.356,.325,1)); c=m.mix((1-f).ss(.60,.75)*.5,c,(.125,.117,.105,1)); col=m.mix(d,col,c)
    hh=d*(f*.8+n*.6) if h is None else d*(f*.8+n*.6)+h
    b=m.bsdf(Base_Color=col,Roughness=(rough*(1-d)+d*.95) if isinstance(rough,V) else (d*(.95-rough)+rough),Normal=m.bump(hh,bump*2.2,.7),**kw)
    if metal is not None: m.set(b.inputs['Metallic'],(1-d)*metal)
    return b
def chair_mats():
    M_={}
    m=Mat('TABLE_ch_chrome'); w=wpos(m); n=m.noise(16,4,.65,v=w); p=m.noise(420,3,.62,v=w); X,Y,Z=m.xyz(); foot=1-Z.ss(.0,.16); r=(n*.62+p*.42+foot*.16).ss(.575,.63); r2=(p*.8+n*.3).ss(.64,.68); r=(r+r2*.8).clip()
    c=m.mix(r,(.60,.60,.60,1),m.mix(p.ss(.4,.65),(.045,.018,.009,1),(.20,.078,.028,1))); M_['chrome']=m.done(dusty(m,c,.13+n*.14+r*.6,.9,h=p*r*1.2,metal=(1-r*.95)))
    for k,(c0,c1) in {'teal':('2F6E70','5E8F8B'),'rose':('B07A7C','C9A19C'),'oak':('6B4229','8E6142')}.items():
        m=Mat('TABLE_ch_seat_'+k); X,Y,Z=m.xyz(); w=wpos(m); n=m.noise(7,3,.6,v=w); g_=m.noise(1.0,4,.65,v=m.mapv(scale=(14,150,14))); sc=m.noise(1.0,2,.5,v=m.mapv(scale=(60,900,60),rot=(0,0,.5)))
        fr=m.v(up_of(m).k); c=m.mix((n*.7+g_*.35).ss(.35,.7),lin(c0),lin(c1)) if k!='oak' else m.mix(g_.ss(.35,.65),lin('6B4229'),lin('8E6142'))
        wear=(-(((X*X+Y*Y)/.021))).exp()*.5; c=m.mix((wear+sc.ss(.66,.72)*.4).clip(),c,m.mix(.5,lin(c1),lin('CBB898'))); M_[k]=m.done(dusty(m,c,.32+sc*.2,1.0,bump=.0003))
    m=Mat('TABLE_ch_ply'); X,Y,Z=m.xyz(); g_=m.noise(1.0,5,.65,v=m.mapv(scale=(9,130,9))); st=m.noise(22,3,.6); col=m.mix(g_.ss(.35,.65),lin('7C5A3E'),lin('9C7C5C')); col=m.mix(st.ss(.56,.7)*.55,col,lin('5A3E2A')); M_['ply']=m.done(dusty(m,col,.62,1.0,h=g_*.5))
    m=Mat('TABLE_ch_plyedge'); X,Y,Z=m.xyz(); l=((Z*1000/1.5)+m.noise(20,2)*.8).fract(); col=m.mix(l.gt(.5),lin('8A6A4A'),lin('583D28')); M_['edge']=m.done(dusty(m,col,.6,.8))
    m=Mat('TABLE_nylon'); M_['nylon']=m.done(dusty(m,m.mix(m.noise(200,2).ss(.4,.7),lin('3A3936'),lin('7A766C')),.5,1.0))
    m=Mat('TABLE_gum'); r=m.rand(); M_['gum']=m.done(dusty(m,m.mix(m.noise(60,1).ss(.4,.6),lin('B59FA0'),lin('8FA39A')),.55,.45,h=m.noise(300,3)*.7))
    m=Mat('TABLE_label'); M_['label']=m.done(dusty(m,m.img(TEX+'/label.png'),.6,.55))
    m=Mat('TABLE_web'); e=m.bsdf(Base_Color=(.55,.53,.49,1),Roughness=.7); M_['web']=m.done(e)
    m=Mat('TABLE_screw'); M_['screw']=m.done(dusty(m,m.mix(m.noise(300,2).ss(.45,.6),(.35,.34,.32,1),(.14,.06,.03,1)),.35,.7,metal=.9))
    return M_
def smooth_path(P,r,n=6):
    """3D polyline with rounded bends, resampled so that bends are dense"""
    P=[np.array(p,float) for p in P]; out=[P[0]]
    for a,b,c in zip(P,P[1:],P[2:]):
        u,w=a-b,c-b; lu,lw=np.linalg.norm(u),np.linalg.norm(w); q=min(r,lu*.48,lw*.48); p0,p1=b+u/lu*q,b+w/lw*q
        for t in np.linspace(0,1,n+1): out.append((1-t)**2*p0+2*t*(1-t)*b+t*t*p1)
    return np.array(out+[P[-1]])
def tube1(P,r,sides=12,cap=True):
    v,f=tubes(np.asarray(P)[None],r,sides); return v,f
def chair_mesh(name,M_,seat='teal',seed=0,back_top=.755,webs=False):
    r=np.random.default_rng(seed); parts={k:[] for k in M_}; T=.0115
    # rear frame: one tube, foot - back - over the top - back down - foot
    j=lambda a:r.normal(0,a); L=[(-.225+j(.003),.195,.010),(-.178,.186,.44),(-.232,.178,back_top),(-.232,-.178,back_top),(-.178,-.186,.44),(-.225+j(.003),-.195,.010)]
    parts['chrome'].append(tube1(smooth_path(L,.055,8),T,14))
    # front frame: foot - knee - under the seat to the rear tube, each side, plus cross rails
    for s in (-1,1): parts['chrome'].append(tube1(smooth_path([(.196+j(.002),s*.200,.010),(.178,s*.172,.427),(.02,s*.168,.424),(-.186,s*.176,.418)],.050,8),T,14))
    for x,z,y in ((.120,.424,.168),(-.120,.421,.170)): parts['chrome'].append(tube1(np.linspace((x,-y,z),(x,y,z),6),.0085,12))
    parts['chrome'].append(tube1(np.linspace((-.213,-.186,.155),(-.213,.186,.155),5),.0070,10));
    for s in (-1,1): parts['chrome'].append(tube1(np.linspace((-.213,s*.190,.155),(.189,s*.190,.165),5),.0070,10))
    for s in (-1,1):                                                                     # weld collars
        for q in ((-.186,s*.176,.418),(-.213,s*.188,.155),(.189,s*.189,.165)): v,f=lathe(np.array([(.0001,-.006),(.0120,-.004),(.0128,0),(.0120,.004),(.0001,.006)]),12); parts['chrome'].append((v[:,[0,2,1]]*np.array([1,1,1])+np.array(q),f))
    # glides: grey nylon cups, one is missing, one is worn at an angle
    miss=r.integers(0,5)
    for k,q in enumerate(((-.226,.195),(-.226,-.195),(.196,.200),(.196,-.200))):
        if k==miss: continue
        v,f=lathe(round_prof([(.0001,0),(.0125,0),(.0150,.004),(.0150,.020),(.0128,.022),(.0120,.020)],.003,3),18); parts['nylon'].append((v+np.array([q[0],q[1],0]),f))
    # seat pan: bent ply, dished, waterfall front
    n=34; u=np.linspace(-1,1,n); U,V_=np.meshgrid(u,u,indexing='ij'); k=.72; su=np.sign(U)*np.abs(U)**.9; sv=np.sign(V_)*np.abs(V_)**.9
    m_=np.maximum(np.abs(su),np.abs(sv))+1e-9; ex=3.6; q=(np.abs(su/m_)**ex+np.abs(sv/m_)**ex)**(-1/ex); X=su*q*.205-.005; Y=sv*q*(.205-.012*(1-su)/2); Z=.4475-.0135*np.exp(-((X+.02)**2/.012+Y**2/.018))+.004*(np.abs(Y)/.2)**2-.030*np.clip((X-.115)/.085,0,1)**2+.010*np.clip((-X-.12)/.08,0,1)**2
    top=np.stack([X,Y,Z],-1).reshape(-1,3); bot=top-np.array([0,0,.0125]); gf=grid_faces(n,n); parts[seat].append((top,gf)); parts['ply'].append((bot,gf[:,::-1]))
    ring=np.concatenate([np.arange(n)*n,(n-1)*n+np.arange(1,n),(np.arange(n-2,-1,-1))*n+n-1,np.arange(n-2,0,-1)]); a,b=ring,np.roll(ring,-1); N=n*n; parts['edge'].append((np.concatenate([top,bot]),np.stack([a,a+N,b+N,b],1)))
    # back rest: wide bent ply slat on the front of the uprights
    nz,ny=14,30; t=np.linspace(-1,1,nz); s=np.linspace(-1,1,ny); TT,SS=np.meshgrid(t,s,indexing='ij'); hh=.082*(1-.18*np.abs(SS)**4); zc=back_top-.098; Zb=zc+TT*hh; xb=-.178-(Zb-.44)*(.054/(back_top-.44))+.0125; Xb=xb+.020*SS**2-.004*(1-TT**2); Yb=SS*(.206-.012*np.abs(TT)**6); fr=np.stack([Xb,Yb,Zb],-1).reshape(-1,3); bk=fr-np.array([.011,0,0]); gf=grid_faces(nz,ny); parts[seat].append((fr,gf[:,::-1])); parts['ply'].append((bk,gf))
    ring=np.concatenate([np.arange(ny),np.arange(1,nz)*ny+ny-1,(nz-1)*ny+np.arange(ny-2,-1,-1),np.arange(nz-2,0,-1)*ny]); a,b=ring,np.roll(ring,-1); N=nz*ny; parts['edge'].append((np.concatenate([fr,bk]),np.stack([a,b,b+N,a+N],1)))
    dome=round_prof([(.0095,0),(.0092,.0015),(.006,.0042),(.0001,.0050)],.002,3)
    for y in (-.160,.160):
        for z in (zc-.045,zc+.045): v,f=lathe(dome,14); v=v[:,[2,1,0]]; x=-.178-(z-.44)*(.054/(back_top-.44))+.0125+.020*(y/.206)**2-.003; parts['screw'].append((v+np.array([x,y,z]),f[:,::-1]))
    for x in (-.12,.12):
        for y in (-.115,.115): v,f=lathe(dome,14); v=v*np.array([1,1,-1.]); parts['screw'].append((v+np.array([x,y,.4125-.0005]),f[:,::-1]))
    # underside: chewing gum, the maker's label
    for k in range(r.integers(3,7)):
        x,y=r.uniform(-.15,.17),r.uniform(-.17,.17); R=r.uniform(.007,.013); v,f=lathe(np.array([(R,0),(R*.96,.002),(R*.7,.0045),(.0001,.0052)]),12); v=v*(1+r.normal(0,.10,(len(v),1)))*np.array([1,r.uniform(.6,1),-1.]); i=np.argmin(np.hypot(bot[:,0]-x,bot[:,1]-y)); parts['gum'].append((v+np.array([x,y,bot[i,2]+.0005]),f[:,::-1]))
    lab=np.array([(-.030,-.021,0),(.030,-.021,0),(.030,.021,0),(-.030,.021,0)])+np.array([.035,.03*(1 if seed%2 else -1),.4335-.0135-.0012]);
    if webs:
        W=[]
        P0=[(.196,.200,.06),(.196,-.200,.05),(-.226,.195,.07),(-.226,-.195,.03),(-.213,0,.155),(.189,.0,.30),(.18,.18,.36),(.18,-.18,.34),(-.19,.18,.35),(.12,.0,.41)]
        for k in range(26):
            a_,b_=r.choice(len(P0),2,replace=False); p,q=np.array(P0[a_])+r.normal(0,.012,3),np.array(P0[b_])+r.normal(0,.012,3); s=np.linspace(0,1,12)[:,None]; c=p+(q-p)*s; c[:,2]+=(4*s*(1-s))[:,0]*r.uniform(.0,.030); W.append(c)      # sags toward the floor when the chair is upside down
        v,f=tubes(np.array(W),.00022,3); parts['web'].append((v,f))
    keys=[k for k in parts if parts[k]]+['label']; vs,fs,mi,o=[],[],[],0
    for i,k in enumerate(keys):
        if k=='label': v,f=lab,[np.array([[0,3,2,1]])]
        else: v,f=join(parts[k])
        for x in f: fs.append(x+o); mi.append(np.full(len(x),i))
        vs.append(v); o+=len(v)
    order=sorted(range(len(fs)),key=lambda i:0); V_all=np.concatenate(vs); uv=np.zeros((len(V_all),2)); uv[-4:]=[(1,0),(0,0),(0,1),(1,1)]
    return mesh(name,V_all,fs,[M_[k] for k in keys],uv=uv,mi=np.concatenate(mi))
def label_tex():
    p=TEX+'/label.png'
    return p
