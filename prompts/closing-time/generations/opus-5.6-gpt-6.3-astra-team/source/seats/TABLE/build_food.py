"""FOOD: the room around the hero table. Everything repeated shares mesh data."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from furn import *
import neon, math
from mathutils import Matrix, Vector
ct.reset(); top=ct.coll('FOOD'); F=ct.coll('FOOD.FOOD',top); Z=ct.Z1; rng=np.random.default_rng(1996)
CM=chair_mats()
CH=[chair_mesh(f'TABLE_chair_{k}{s}',CM,k,s,webs=w) for k,s,w in (('teal',1,True),('teal',4,False),('rose',2,True),('rose',5,False),('oak',3,False),('teal',7,True),('oak',8,True))]
# ---------------------------------------------------------------- tables
def top_material(name,tint):
    m=Mat(name); w=wpos(m); c=m.img(TEX+'/laminate2.jpg'); c=m.mix(.9,c,lin(tint),'MULTIPLY'); vd=m.n('TexVoronoi'); vd.inputs['Scale'].default_value=5.0; m.L.new(w,vd.inputs['Vector']); sc=m.n('SeparateColor'); m.L.new(vd.outputs['Color'],sc.inputs[0]); cr=1-V(m.nt,vd.outputs['Distance']).ss(.05,.075)*1.0; on=V(m.nt,sc.outputs[0]).gt(.62); cr=(cr*on)      # drip craters
    n=m.noise(3.0,4,.6,v=w); f=m.noise(260,3,.7,v=w); d=((n-.5)*.7+(f-.5)*.35+.93).ss(.35,.80)*(1-cr*.9); dust=m.mix((f*.6+n*.5).ss(.35,.75),(.215,.205,.187,1),(.372,.356,.325,1)); up=up_of(m).ss(.4,.8)
    return m.done(m.bsdf(Base_Color=m.mix(d*up,c,dust),Roughness=d*up*.62+.33,Normal=m.bump(f*d*.8+n*.4-cr*.8,.0010,.8)))
TM=[top_material('TABLE_top_a','6E9492'),top_material('TABLE_top_b','F2ECDE'),top_material('TABLE_top_c','D8AFAE')]
def edge_material():
    m=Mat('TABLE_edge2'); X,Y,Zz=m.xyz(); w=wpos(m); n=m.noise(26,4,.65,v=w); ch=(m.noise(14,3,.6,v=w)*.7+n*.4).ss(.66,.69); c=m.mix(n,lin('2F7371'),lin('5D8E86')); c=m.mix(ch,c,m.mix(m.noise(500,2,v=w),lin('5A3D26'),lin('8A6642'))); return m.done(dusty(m,c,.4,.8,h=ch*-1.5,bump=.0006))
EM=edge_material(); ch_,ir_=metal_mats()
def outline(kind,r=.05,off=0):
    if kind=='round': a=np.linspace(0,2*np.pi,64,endpoint=False); return np.stack([(.45+off)*np.cos(a),(.45+off)*np.sin(a)],1)
    hx,hy=(.38,.38) if kind=='sq' else (.61,.38); P=[]
    for cx,cy,a0 in ((hx-r,hy-r,0),(-(hx-r),hy-r,90),(-(hx-r),-(hy-r),180),(hx-r,-(hy-r),270)):
        for k in range(9): a=np.radians(a0+k*11.25); P.append((cx+(r+off)*np.cos(a),cy+(r+off)*np.sin(a)))
    return np.array(P)
def table_mesh(name,kind,tm,seed):
    r=np.random.default_rng(seed); parts=[]; O=outline(kind); n=len(O); H=.74
    # top: rings toward the rim
    rings=[O*s for s in (.9985,.985,.9,.6,.3)]; v=np.concatenate([np.c_[q,np.full(n,H+(0 if i else -.0006))] for i,q in enumerate(rings)]+[[[0,0,H]]]); f=[np.stack([i*n+np.arange(n),i*n+(np.arange(n)+1)%n,(i+1)*n+(np.arange(n)+1)%n,(i+1)*n+np.arange(n)],1) for i in range(4)]; f=[np.concatenate(f),np.stack([4*n+np.arange(n),4*n+(np.arange(n)+1)%n,np.full(n,5*n)],1)]; parts.append((v,f,0));
    prof=round_prof([(-.003,-.0002),(-.0005,.0008),(.0026,-.0014),(.0032,-.013),(.0026,-.0272),(-.004,-.029),(-.05,-.029)],.0012,3); N=np.roll(O,-1,0)-np.roll(O,1,0); N=np.stack([N[:,1],-N[:,0]],1); N/=np.linalg.norm(N,axis=1,keepdims=True); jag=1+0*prof[:,0]
    v=np.stack([O[:,0:1]+N[:,0:1]*prof[None,:,0],O[:,1:2]+N[:,1:2]*prof[None,:,0],np.broadcast_to(H+prof[None,:,1],(n,len(prof)))],-1).reshape(-1,3); parts.append((v,[grid_faces(n,len(prof),True)],1)); U=O*.985; parts.append((np.c_[np.concatenate([U,[[0,0]]]),np.full(n+1,H-.0285)],[np.stack([(np.arange(n)+1)%n,np.arange(n),np.full(n,n)],1)],3))
    for cx in ((-.30,.30) if kind=='long' else (0,)):
        parts.append((*[(lambda q:(q[0]+np.array([cx,0,0]),[q[1]]))(lathe(round_prof([(.030,H-.03),(.030,.075),(.044,.070),(.046,.058)],.004,3),26))][0],2)); toes=[]
        for k in range(4 if kind!='long' else 2):
            a=np.pi/4+k*np.pi/2 if kind!='long' else np.pi/2+k*np.pi; s=np.linspace(0,1,10); L=.03+s*(.27 if kind!='round' else .33); zz=.052-.030*s**1.6; w=.030-.011*s; hh=.022-.009*s; q=np.linspace(0,2*np.pi,12,endpoint=False)
            Pp=np.stack([np.broadcast_to(L[:,None],(10,12)),w[:,None]*np.sign(np.cos(q))*np.abs(np.cos(q))**.5,zz[:,None]+hh[:,None]*np.sign(np.sin(q))*np.abs(np.sin(q))**.6],-1).reshape(-1,3); R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]); f=np.array([[i*12+j,(i+1)*12+j,(i+1)*12+(j+1)%12,i*12+(j+1)%12] for i in range(9) for j in range(12)]); toes.append((Pp@R.T,f)); toes.append((np.concatenate([Pp[-12:]@R.T,[[L[-1]*np.cos(a),L[-1]*np.sin(a),.022]]]),np.array([[j,(j+1)%12,12] for j in range(12)])))
            v,f=lathe(np.array([(.0005,0),(.015,0),(.016,.012),(.0005,.013)]),12); toes.append((v+np.array([.95*L[-1]*np.cos(a),.95*L[-1]*np.sin(a),0]),f))
        v,f=lathe(round_prof([(.001,.080),(.040,.080),(.056,.066),(.060,.035)],.006,3),24); toes.append((v,f)); v,f=join(toes+[xf(rbox(.36,.04,.004,.001),(0,0,H-.031),(0,0,k*np.pi/2+np.pi/4)) for k in (0,1)]); parts.append((v+np.array([cx,0,0]),f,3))
    for k in range(r.integers(2,6)):     # gum under the rim, where thumbs put it
        i=r.integers(n); R=r.uniform(.006,.011); v,f=lathe(np.array([(R,0),(R*.9,-.003),(R*.6,-.005),(.0001,-.0055)]),10); parts.append((v+np.array([O[i,0]*.9,O[i,1]*.9,H-.0285]),[f[:,::-1]],4))
    vs,fs,mi,uv,o=[],[],[],[],0
    for v,f,k in parts:
        v=np.asarray(v);
        for x in f: x=np.asarray(x); fs.append(x+o); mi.append(np.full(len(x),k))
        vs.append(v); uv.append(v[:,:2]/1.3+.5+r.uniform(-.03,.03)); o+=len(v)
    return mesh(name,np.concatenate(vs),fs,[tm,EM,ch_,ir_,CM['gum']],uv=np.concatenate(uv),mi=np.concatenate(mi))
TB={(k,i):table_mesh(f'TABLE_t_{k}{i}',k,TM[i],i*7+len(k)) for k in ('sq','long','round') for i in range(3)}
def chair(P,yaw,upside,parent=None,tilt=(0,0),which=None):
    k=rng.integers(len(CH)) if which is None else which; o=obj(f'TABLE_chair_i{len(F.objects)}',CH[k],F); R=Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(tilt[0],4,'X')@Matrix.Rotation(tilt[1],4,'Y');
    if upside: R=R@Matrix.Rotation(math.pi,4,'X')
    o.matrix_world=Matrix.Translation(P)@R; return o
def table(x,y,yaw,kind,chairs=True,drop=()):
    i=int(rng.choice(3,p=[.5,.28,.22])); o=obj(f'TABLE_table_i{len(F.objects)}',TB[(kind,i)],F,loc=(x,y,Z),rot=(rng.normal(0,.004),rng.normal(0,.004),yaw)); S_={'sq':[(-.222,0,0),(.222,0,np.pi)],'long':[(-.29,-.222,np.pi/2),(.29,-.222,np.pi/2),(-.29,.222,-np.pi/2),(.29,.222,-np.pi/2)],'round':[(-.285*np.cos(a),-.285*np.sin(a),a) for a in (0,2.094,4.189)]}[kind]
    if not chairs: return
    fam=int(rng.choice(3,p=[.55,.3,.15])); pool=[(0,1,5),(2,3,2),(4,6,4)][fam]
    for k,(cx,cy,a) in enumerate(S_):
        if k in drop or rng.random()<.045: continue
        c,s=np.cos(yaw),np.sin(yaw); cx+=rng.normal(0,.008); cy+=rng.normal(0,.016); lift=.0045+(.012 if kind=='round' and k else 0); w=pool[rng.integers(3)] if rng.random()<.88 else int(rng.integers(len(CH)))
        chair((x+c*cx-s*cy,y+s*cx+c*cy,Z+.74+.4478+lift),yaw+a+rng.normal(0,.055),True,tilt=(rng.normal(0,.010),rng.normal(0,.008)+(.03 if kind=='round' and k==2 else 0)),which=w)
# ---------------------------------------------------------------- where: keep the path, the aisle, the palm and the hero free
cam=ct.load('camera.json')['frames']; PATH=np.array([r['pos'] for r in cam if r['f']>=835 and r['f']<=1440])
def foot(kind): return {'sq':(.475,.40),'long':(.62,.475),'round':(.52,.52)}[kind]
def clear(x,y,yaw,kind,gap=.27):
    hx,hy=foot(kind); d=PATH[:,:2]-np.array([x,y]); c,s=np.cos(yaw),np.sin(yaw); u,v=np.abs(d[:,0]*c+d[:,1]*s)-hx,np.abs(-d[:,0]*s+d[:,1]*c)-hy; q=np.hypot(np.clip(u,0,9),np.clip(v,0,9)); q[(u<0)&(v<0)]=0; low=PATH[:,2]<Z+1.34; return (q[low].min() if low.any() else 9),gap
placed=[]
def ok(x,y,yaw,kind,gap=.27,near=.36):
    hx,hy=foot(kind); r=np.hypot(hx,hy)*.92; q,_=clear(x,y,yaw,kind)
    if q<gap: return False
    if ct.AISLE['x'][0]-.2<x-r and x-r<ct.AISLE['x'][1] and ct.AISLE['y'][0]-r<y<ct.AISLE['y'][1]+r and x-r<ct.AISLE['x'][1]: return False
    if x-r<ct.AISLE['x'][1]+.1 and ct.AISLE['y'][0]<y+r*.0+0 and ct.AISLE['y'][0]-r<y<ct.AISLE['y'][1]+r: return False
    if np.hypot(x-ct.PALM[0],y-ct.PALM[1])<1.25+r*.8 or np.hypot(x-51.5,y+1.2)<1.05+r or abs(y)+r>10.55 or x-r<42.6 or x+r>64.2: return False
    if np.hypot(x-60.6,y-0.4)<1.0+r: return False                       # condiment island
    return all(np.hypot(x-a,y-b)>r+c+near for a,b,c in placed)
def put(x,y,yaw,kind,**k): placed.append((x,y,np.hypot(*foot(kind))*.92)); table(x,y,yaw,kind,**k)
# close ones first: tables that the lens nearly touches between f985 and f1110
P2=PATH[(np.array([r['f'] for r in cam if 835<=r['f']<=1440])>=975)&(np.array([r['f'] for r in cam if 835<=r['f']<=1440])<=1112)]; T2=np.gradient(P2[:,:2],axis=0); T2/=np.linalg.norm(T2,axis=1,keepdims=True); near_n=0
for i,side in ((4,1),(14,-1),(34,1),(50,-1),(62,1),(80,-1),(92,1),(112,-1),(122,1)):
    p,t=P2[min(i,len(P2)-1)],T2[min(i,len(P2)-1)]; n=np.array([-t[1],t[0]])*side; kind=['long','sq','sq','round','long','sq','sq','long','round'][near_n%9]; hit=False
    for d in np.arange(.60,1.5,.02):
        for ya in rng.permutation(np.arctan2(t[1],t[0])+np.array([-.35,-.12,.1,.3,1.57,1.4])):
            q=p[:2]+n*d
            if ok(q[0],q[1],ya,kind,gap=.255,near=.05): put(q[0],q[1],float(ya),kind); hit=True; near_n+=1; print('NEAR',kind,np.round(q,2),'clear',round(float(clear(q[0],q[1],ya,kind)[0]),3)); break
        if hit: break
tries=0
while len(placed)<46 and tries<40000:
    tries+=1; kind=str(rng.choice(['sq','long','round'],p=[.42,.38,.20])); gx,gy=rng.uniform(43,64),rng.uniform(-10.2,10.2); base=0 if rng.random()<.6 else np.pi/2
    if ok(gx,gy,base,kind,gap=.33,near=.30 if tries<20000 else .16): put(gx,gy,base+rng.normal(0,.07),kind,drop=(1,) if rng.random()<.06 else ())
print('TABLES',len(placed),'near',near_n)
# the one that is different: chairs on the floor, one pulled out and turned, its seat wiped clean by whoever sat there
hx,hy,_=ct.TABLE
clean={}
for k in ('teal',):
    m=CM[k].copy(); m.name='TABLE_ch_seat_clean'; clean[k]=m
def sat_mat():
    m=Mat('TABLE_ch_seat_clean'); X,Y,Zz=m.xyz(); w=wpos(m); n=m.noise(7,3,.6,v=w); g_=m.noise(1.0,4,.65,v=m.mapv(scale=(14,150,14))); f=m.noise(240,3,.7,v=w); c=m.mix((n*.7+g_*.35).ss(.35,.7),lin('2F6E70'),lin('5E8F8B')); u=(X-.02)/.150; v=Y/.168; q=((u*u*u*u+v*v*v*v)+(n-.5)*.55); d=q.ss(.55,1.15)*up_of(m).ss(.3,.8); d=(d+(f-.5)*.22*d+up_of(m).ss(.3,.8)*.05).clip(); dust=m.mix((f*.6+n*.5).ss(.35,.75),(.215,.205,.187,1),(.372,.356,.325,1)); return m.done(m.bsdf(Base_Color=m.mix(d,c,dust),Roughness=d*.6+.30,Normal=m.bump(f*d+q.ss(.5,.9)*.5,.0012,.7)))
me=CH[1].copy(); me.name='TABLE_chair_sat'; sm=sat_mat()
for i,mm in enumerate(me.materials):
    if mm and mm.name.startswith('TABLE_ch_seat_teal'): me.materials[i]=sm
o=obj('TABLE_chair_pulled',me,F,loc=(hx+.83,hy+.16,Z),rot=(0,0,np.pi-.62))
chair((hx+.02,hy+.70,Z),-np.pi/2-.62,False,which=4); chair((hx-.13,hy-.405,Z),np.pi/2+.11,False,which=5)      # one shoved back at an angle, one pushed right in
# small stories
chair((56.35,-3.35,Z+.232),1.1,False,tilt=(math.pi/2-.03,0),which=3)          # one fell off its table
for i in range(7): chair((64.6,3.3+.02*rng.normal(),Z+.085*i),np.pi+rng.normal(0,.02),False,which=[0,1,1,5,2,1,0][i],tilt=(0,-.02))    # a stack by the pier
exec(open(HERE+'/counters.py',encoding='utf8').read()); exec(open(HERE+'/props.py',encoding='utf8').read()); exec(open(HERE+'/rafts.py',encoding='utf8').read())
bpy.ops.file.pack_all(); ct.save('TABLE',os.environ.get('FOOD_OUT','food.blend')); us={o.data.name:o.data for o in top.all_objects if o.type=='MESH'}; print('UNIQUE TRIS',sum(sum(len(p.vertices)-2 for p in m.polygons) for m in us.values()),'objects',len(top.all_objects))
