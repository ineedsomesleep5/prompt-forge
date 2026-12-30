import sys; sys.path.insert(0,'core'); sys.path.insert(0,'work/CATCH/hand'); sys.path.insert(0,'work/CATCH'); from common import *
import numpy as np, armour_kit as K, mat
G=dict(np.load(P('work/CATCH/hand/glove.npz'))); PT=dict(np.load(P('work/CATCH/hand/parts.npz'))); reset(); np.random.seed(5)
F0,UV,REST=G['f'],G['uv'],G['rest']
def vn(v,f):
    n=np.cross(v[f[:,2]]-v[f[:,0]],v[f[:,3]]-v[f[:,1]]); a=np.zeros_like(v)
    for i in range(4): np.add.at(a,f[:,i],n)
    return a/(np.linalg.norm(a,axis=1,keepdims=True)+1e-12)
E=np.concatenate([F0[:,[i,(i+1)%4]] for i in range(4)])
def lap(x):
    s=np.zeros_like(x); c=np.zeros(len(REST)); np.add.at(s,E[:,0],x[E[:,1]]); np.add.at(s,E[:,1],x[E[:,0]]); np.add.at(c,E[:,0],1); np.add.at(c,E[:,1],1); return s/c.reshape(-1,*[1]*(x.ndim-1))
def cavity(v,f):
    n=vn(v,f); a=np.zeros(len(v)); y=v
    for i in range(10): y=lap(y); a+=((y-v)*n).sum(1)*(1 if i in (2,9) else 0)
    a=a/.0009
    for _ in range(2): a=lap(a)
    return a
def put(me,nm,x,ty='FLOAT'): a=me.attributes.new(nm,ty,'POINT'); a.data.foreach_set('value' if ty=='FLOAT' else 'vector',np.asarray(x,'f').ravel())
def rcofix(o,dz=1.6):
    a=o.data.attributes['rco']; q=np.empty(len(a.data)*3,'f'); a.data.foreach_get('vector',q); q.reshape(-1,3)[:,2]+=dz; a.data.foreach_set('vector',q)
def torus(R_,r,n=14,k=6,sq=1.):
    a=np.arange(n)/n*2*np.pi; b=np.arange(k)/k*2*np.pi; x=(R_+r*np.cos(b)[None])*np.cos(a)[:,None]; y=(R_+r*np.cos(b)[None])*np.sin(a)[:,None]*sq; z=np.repeat(r*np.sin(b)[None],n,0)
    i=np.arange(n*k).reshape(n,k); j=np.roll(i,-1,0); f=np.stack([i,j,np.roll(j,-1,1),np.roll(i,-1,1)],-1).reshape(-1,4); return np.stack([x,y,z],-1).reshape(-1,3),f
# THIN: the glove sim gives sausage fingers; pull the leather in on the free sides, not where it holds the shaft
import pickle; RG=type('R',(),pickle.load(open(P('work/CATCH/hand/rigdata.pkl'),'rb'))); lab=G['lab']; fm=np.isin(lab,[3,4,5,10,11,12,13,14,15,16,17,18,19,21,22]).astype(float); ax=np.zeros(len(REST)); 
for q,(fn_,_b) in enumerate(RG.bi.items()):
    J_=RG.J[fn_]; idx=np.where(np.isin(lab,{'thumb':[21,22],'index':[3,16,19],'middle':[4,15,18],'ring':[5,14,17],'pinky':[10,11,12,13]}[fn_]))[0]
    dj=np.min([np.linalg.norm(REST[idx]-j,axis=1) for j in J_[1:3]],0); ax[idx]=.75+.55*K.sst(.006,.016,dj)      # joints stay knobbly, bones between get slim
for _ in range(14): fm=lap(fm); ax=lap(ax)
ct=np.clip(G['C_contact'],0,1); 
for _ in range(6): ct=lap(ct)
TH=.00150*fm*ax*(1-.85*np.clip(ct*1.4,0,1)); mi_=G['C_mir']
for kk in [k_ for k_ in G if k_=='C_v' or k_.startswith('C_k')]: G[kk]=G[kk]-vn(G[kk],G['C_f'])*TH[:,None]*1.
def lames(mb,mat_,riv):
    """long flat iron splints on the backs of the finger bones, one per bone, leather free over the knuckles (DIRECTOR 21:43); in rest space; returns [(from,to,bone)]"""
    out=[]; D=np.array([0,-1.,0]); ed=[0,0,.00018,.00045,.0009]; RD=.0009
    for fn_ in ('index','middle','ring','pinky','thumb'):
        J_=RG.J[fn_]; b0=RG.bi[fn_]
        for seg,(sa,sb) in ({0:(.17,1.03),1:(.02,.93)} if fn_!='thumb' else {1:(.08,.90)}).items():
            a_,b_=J_[seg],J_[seg+1]; L_=np.linalg.norm(b_-a_); d=(b_-a_)/L_; dn=(-RG.tpal if fn_=='thumb' else D); dn=dn-d*(dn@d); dn/=np.linalg.norm(dn); sd_=np.cross(d,dn); q=REST-a_; al=q@d; near=(al>-.004)&(al<L_+.004)&(np.linalg.norm(q-np.outer(al,d),axis=1)<.0165); q=q[near]; al=al[near]; hh=q@dn; xx=q@sd_
            mid=(al>L_*sa)&(al<L_*sb)&(hh>0); x0=(np.percentile(xx[mid],97)+np.percentile(xx[mid],3))/2; hw=.80*(np.percentile(xx[mid],97)-np.percentile(xx[mid],3))/2; hw=float(np.clip(hw,.0046,.0073))
            sg=np.linspace(L_*sa,L_*sb,9); top=np.array([np.percentile(hh[(abs(al-s_)<.0030)&(abs(xx-x0)<.0035)],90) if ((abs(al-s_)<.0030)&(abs(xx-x0)<.0035)).sum()>3 else np.nan for s_ in sg]); ok=~np.isnan(top); c1,c0=np.polyfit(sg[ok],top[ok],1); c0+=min(.0010,max(0,(top[ok]-c1*sg[ok]-c0).max()))      # a straight splint resting on the leather
            LL=L_*(sb-sa); us=np.array(ed+list(np.linspace(.0018,LL-.0018,30))+[LL-e for e in ed[::-1]]); ts=np.array(ed+list(np.linspace(.0016,2*hw-.0016,17))+[2*hw-e for e in ed[::-1]]); nu,nt=len(us),len(ts)
            Pp=np.zeros((nu,nt,3)); W_=np.zeros((nu,nt)); rg=np.random.RandomState(b0*7+(seg if seg!='pip' else 0)); tw=rg.uniform(-.05,.05); wv=rg.uniform(0,6,3)
            for i_,uu in enumerate(us):
                for j_,tt in enumerate(ts):
                    de=min(uu,LL-uu,tt,2*hw-tt); skirt=i_ in (0,nu-1) or j_ in (0,nt-1); U_=2*uu/LL-1; T_=tt/hw-1; s_=L_*sa+LL*(U_*(1-.075*abs(T_)**4)*.5+.5); x=hw*(1-.10*(U_*.5+.5))*T_*(1-.20*abs(U_)**12)
                    h=c0+c1*s_+.0008-x*x/(2*.0105)+.00028*np.exp(-(abs(x)/.0009)**1.4)-RD*(1-np.sqrt(max(0,1-(1-min(de,RD)/RD)**2)))-(.0019 if skirt else 0)+x*tw+.00012*np.sin(s_*520+wv[0])*np.sin(x*700+wv[1])
                    Pp[i_,j_]=a_+d*s_+dn*h+sd_*(x0+x); W_[i_,j_]=.46 if .0001<de<.0011 else (.30 if abs(x)<.0007 else .10)
            r0=mb.n; n_=np.cross(Pp[12,10]-Pp[11,10],Pp[12,11]-Pp[12,10]); mb.grid(Pp if n_@dn>0 else Pp[::-1],mat_,wear=W_,rnd=rg.rand())
            for q_,s_ in enumerate((L_*sa+.0030,L_*sb-.0030)):      # two small rivets of the same dark iron; only two in the whole hand are rubbed bright
                bright=(fn_,seg,q_) in (('index',0,1),('ring',1,0)); c_=a_+d*s_+dn*(c0+c1*s_+.0009)+sd_*x0; f_=np.linspace(0,np.pi/2,5); a2=np.arange(12)/12*2*np.pi; DP=c_+(np.cos(f_)[:,None,None]*(np.cos(a2)[None,:,None]*sd_+np.sin(a2)[None,:,None]*d)*.00092+np.sin(f_)[:,None,None]*dn*.00052); n_=np.cross(DP[1,0]-DP[0,0],DP[0,1]-DP[0,0]); mb.grid(DP if n_@(DP[0,0]-c_)>0 else DP[::-1],riv if bright else mat_,wear=.8 if bright else .22,rnd=.5,close=True)
            print('LAME',fn_,seg,'L %.1f W %.1f mm slope %.2f'%(LL*1e3,2*hw*1e3,c1),flush=True); out.append((r0,mb.n,b0+seg))
    return out
def bone_tf(RR,TT,bn):
    """rotation and shift of a plate; a knuckle plate turns halfway between its two bones and stays on the joint"""
    if not isinstance(bn,tuple): return RR[bn],TT[bn]
    from mathutils import Matrix
    a,b,j=bn; q0,q1=(Matrix(np.asarray(RR[x],float).tolist()).to_quaternion() for x in (a,b)); R=np.array(q0.slerp(q1,.5).to_matrix()); return R,RR[a]@j+TT[a]-R@j
for S in ['A']:
    c=coll('CATCH_HAND'); M=K.mats(S); LAME=__import__('iron').iron('CATCH_iron_lame',high='wear',dull=True); gm=mat.glove(S); lac=K.lacquer(S,f'HANDS_lacquer_{S}',mud=False)
    for k in ('C',):
        mi=G[k+'_mir']; f=G[k+'_f']; flip=mi.prod()<0; bone='hold.R'; keys=[j for j in range(1,40) if f'{k}_k{j}' in G]
        def tag(o): o['bone']=bone; o['hand']='R'; return o
        def shape(o,vs,nm='k'):
            o.shape_key_add(name='Basis')
            for j,v in enumerate(vs): kb=o.shape_key_add(name=f'{nm}{j+1}'); kb.value=0.; kb.data.foreach_set('co',np.asarray(v,'f').ravel())
        # glove
        v=G[k+'_v']; me=bpy.data.meshes.new('CATCH_hand_glove'); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype('f').ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.astype('i').ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(len(f),dtype='i')*4); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
        off=dict(C=.2)[k]+(S=='B')*1.3; put(me,'rco',REST+[off,0,0],'FLOAT_VECTOR'); put(me,'strain',G[k+'_strain']); put(me,'contact',G[k+'_contact']); put(me,'cav',cavity(v,f)); 
        for a in ('sd','su','sk'): put(me,a,G[a])
        uv=UV.reshape(-1,4,2); uv=uv[:,::-1] if flip else uv; me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.astype('f').ravel())
        me.materials.append(gm); me.validate(); o=bpy.data.objects.new(me.name,me); c.objects.link(o); tag(o); 
        if keys: shape(o,[G[f'{k}_k{j}'] for j in keys])
        if k+'_sq' in G: kb=o.shape_key_add(name='squash'); kb.value=0.; kb.data.foreach_set('co',G[k+'_sq'].astype('f').ravel())
        if keys:
            for kb in o.data.shape_keys.key_blocks[1:]: kb.slider_min=-1.5
        m=o.modifiers.new('sub','SUBSURF'); m.levels=0; m.render_levels=1; m.uv_smooth='NONE'
        # plates
        def plates(sfx):
            mb=K.MB(); rng=[]
            for q,th in (('_plate',.0016),('_tplate',.0013)):
                r0=mb.n; Pg=PT[k+sfx+q]; N=K._normals(np.concatenate([Pg[-1:],Pg,Pg[:1]]))[1:-1]; out=np.cross(Pg[:,-1]-np.roll(Pg[:,-1],1,0),Pg[:,-1]-Pg[:,0]).mean(0)
                gl=v if not sfx else G[k+sfx]; ctr=Pg.reshape(-1,3).mean(0); near=gl[np.argsort(np.linalg.norm(gl-ctr,axis=1))[:400]].mean(0)
                if (N.reshape(-1,3).mean(0)@(ctr-near))<0: Pg=Pg[::-1]; N=-N[::-1]
                n,m_=Pg.shape[:2]; d=np.linalg.norm(Pg-Pg[:,-1:],axis=2); w=K.sst(.0035,0,d)
                K.solid(mb,lac,Pg,th,N,w,rnd=.37 if q=='_plate' else .62,closed=True)
                V_=mb.v[-1]; i=np.arange(n*m_).reshape(n,m_); j_=i+n*m_; i2,j2=np.roll(i,-1,0),np.roll(j_,-1,0); e=[]
                e.append(np.stack([i[-1,:-1],i[-1,1:],i[0,1:],i[0,:-1]],-1)); e.append(np.stack([j_[-1,:-1],j_[0,:-1],j_[0,1:],j_[-1,1:]],-1)); e.append(np.array([[i[-1,-1],j_[-1,-1],j_[0,-1],i[0,-1]]])); mb.f.append(np.concatenate(e)+mb.n-len(V_)); mb.m.append(np.full(sum(len(x) for x in e),mb.mi(lac)))
                # centre boss: small chrysanthemum washer and domed rivet
                c0=Pg[:,0].mean(0); nn=K.nz(N[:,0].mean(0)); t1=K.nz(np.cross(nn,[.3,.5,.8])); t2=np.cross(nn,t1); sc=1. if q=='_plate' else .62; a=np.arange(96)/96*2*np.pi; pe=1-.07*np.abs(np.sin(a*6))
                rr=np.array([0.02,.3,.42,.46,.7,.95,1.02,1.0])*.0052*sc; hh=np.array([.0021,.0018,.0010,.0006,.0010,.0007,.0002,-.0006])*sc; X=np.cos(a)[:,None]*rr*np.where(rr>.0025*sc,pe[:,None],1); Y=np.sin(a)[:,None]*rr*np.where(rr>.0025*sc,pe[:,None],1)
                PB=c0+X[...,None]*t1+Y[...,None]*t2+hh[None,:,None]*nn; mb.grid(np.swapaxes(PB,0,1),M['gold'],wear=.3,rnd=.4,close=True)
                if q=='_tplate': rng.append((r0,mb.n,5))
            for q,r in ((0,.00125),(1,.00115),(2,.0016)): np.random.seed(q); r0=mb.n; K.cord(mb,M['cord'],PT[f'{k}{sfx}_cord{q}'],r,3,rnd=.2+q*.2); rng.append((r0,mb.n,5 if q==1 else 10)) if q<2 else None
            # mail: round rings lying flat, oval links standing between them
            mp,mn=PT[f'{k}{sfx}_mailp'],PT[f'{k}{sfx}_mailn']; tv,tf=torus(.00235,.00042); lv,lf=torus(.00165,.00036,12,5); rg=np.random.RandomState(3); rows,cols=mp.shape[:2]
            def fr(n,t): t=K.nz(t-n*(t@n)); return np.stack([t,np.cross(n,t),n],1)
            for a in range(rows):
                for b in range(cols):
                    t=mp[a,min(b+1,cols-1)]-mp[a,max(b-1,0)]; n=K.nz(mn[a,b]+rg.normal(0,.12,3)); Rt=fr(n,t); mb.add(tv@Rt.T+mp[a,b],tf,M['iron'],wear=.35,rnd=rg.rand())
                    for nb in ((a,b+1),(a+1,b)):
                        if nb[0]<rows and nb[1]<cols:
                            d=mp[nb]-mp[a,b]; L=np.linalg.norm(d)
                            if L>.0095: continue
                            side=K.nz(np.cross(mn[a,b],d)); Rt=np.stack([K.nz(d),np.cross(side,K.nz(d)),side],1); mb.add((lv*[L*.5/.00165*.62,.75,1])@Rt.T+(mp[a,b]+mp[nb])/2,lf,M['iron'],wear=.35,rnd=rg.rand())
            return mb,rng
        mb,rng=plates(''); LA=len(rng); rng+=lames(mb,LAME,M['iron']); LR={}
        VV=np.concatenate(mb.v)
        for q_ in range(LA,len(rng)):
            a_,b_,bn=rng[q_]; LR[q_]=VV[a_:b_].copy(); R_,T_=bone_tf(G[k+'_Rm'],G[k+'_T'],bn); VV[a_:b_]=(LR[q_]@R_.T+T_)*mi
        n_=0
        for i_,v_ in enumerate(mb.v): mb.v[i_]=VV[n_:n_+len(v_)]; n_+=len(v_)
        o=tag(mb.object('CATCH_hand_tekko',c)); rcofix(o); print(S,k,'tekko faces',mb.faces())
        if keys:
            V0=np.concatenate(mb.v); vs=[]; VR=V0.copy()
            for j in keys:
                x=V0.copy()
                for q_,(a_,b_,bn) in enumerate(rng):
                    if q_>=LA: R_,T_=bone_tf(G[f'{k}_Rm{j}'],G[f'{k}_T{j}'],bn); x[a_:b_]=(LR[q_]@R_.T+T_)*mi; continue
                    R0,T0,R1,T1=G[k+'_Rm'][bn],G[k+'_T'][bn],G[f'{k}_Rm{j}'][bn],G[f'{k}_T{j}'][bn]; y=(((x[a_:b_]*mi-T0)@R0)@R1.T+T1)*mi
                    if bn==10: e=PT[k+'_cord0'][0]*.5+PT[k+'_cord0'][-1]*.5; w=K.sst(.004,.022,np.linalg.norm(x[a_:b_]-e,axis=1))[:,None]; y=x[a_:b_]*(1-w)+y*w
                    x[a_:b_]=y
                vs.append(x)
            shape(o,vs)
            for kb in o.data.shape_keys.key_blocks[1:]: kb.slider_min=-1.5
c['KF']=[float(x) for x in G['KF']]
for o_ in bpy.data.objects:                                   # never publish a hand that is not in its rest pose
    if o_.type=='MESH' and o_.data.shape_keys: assert all(kb.value==0 for kb in o_.data.shape_keys.key_blocks[1:]), 'KEYS NOT ZERO '+o_.name
publish('CATCH_HAND')
