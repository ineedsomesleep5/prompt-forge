"""traffic mask for DECAY's dust: R = dust factor. ground and food, same extents as common/decay_maps. No Blender needed (geo needs mathutils, so outlines are repeated here from ct)"""
import sys,json,math,numpy as np
sys.path.insert(0,r"{{FOLDER}}/common"); import ct
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf
R=np.random.default_rng(5); MP=r"{{FOLDER}}/common/decay_maps/"
def noise(h,w,sc,o=4):
    a=np.zeros((h,w));k=1.
    for i in range(o): b=gf(R.normal(size=(h,w)),sc/2**i,mode="wrap"); a+=b/b.std()*k; k*=.55
    return a/a.std()
def make(which,W,outline,objs,lanes,openv,edge=1.0):
    e=json.load(open(MP+which+".json")); s=W/(e["x1"]-e["x0"]); H=int((e["y1"]-e["y0"])*s); X=lambda x,y:((x-e["x0"])*s,(e["y1"]-y)*s)
    m=Image.new("L",(W,H),0); d=ImageDraw.Draw(m); d.polygon([X(*p) for p in outline],fill=255)
    for o in objs:
        if len(o)==3: x,y,r=o; a=X(x-r,y+r); b=X(x+r,y-r); d.ellipse((*a,*b),fill=0)
        else: x0,x1,y0,y1=o; d.rectangle((*X(x0,y1),*X(x1,y0)),fill=0)
    D=edt(np.pad(np.asarray(m)>0,((1,1),(0,1))))[1:-1,:-1]/s; n1=noise(H,W,s*.9); n2=noise(H,W,s*.16,3); D=np.maximum(D+n1*.16+n2*.05,0)
    E=np.exp(-D/.30)*.6+np.exp(-D/1.1)*.4; T=np.zeros((H,W))
    for pts,w,st in lanes:
        q=Image.new("L",(W,H),255); dq=ImageDraw.Draw(q); L=[X(*p) for p in pts]; dq.line(L,fill=0,width=1); dl=edt(np.asarray(q)>0)/s+n1*.22+n2*.06
        T=np.maximum(T,st*np.clip(1.25-dl/w,0,1)**1.0) if False else np.maximum(T,st/(1+np.exp((dl-w)/(.16*w+.06))))
    n3=noise(H,W,s*.05,2); o=openv*np.clip(1+n1*.25+n2*.45+n3*.55,0,3);           # small broken patches, no clouds
    M=np.clip((o+(1-o)*E*edge)*(1-.90*T),.015,1); M=gf(M,.4)
    Image.fromarray((M*255).astype("uint8")).save(f"tex/dust_{which}.png"); print(which,W,H,"mean",M.mean().round(3))
T8=math.tan(math.radians(22.5)); a=ct.COURT_AP; h=a*T8; cx=ct.COURT_C[0]; SY,UY=ct.STORE_Y,ct.UPPER_Y; low=[(ct.ANCHOR_X,-h),(cx-a,-h),(cx-h,-a),(cx+h,-a),(cx+a+h-UY,-UY),(8.0,-UY),(8.0,-SY),(ct.CONC_X[1],-SY)]
G=low+[(x,-y) for x,y in reversed(low)]
def door(k): nm,s,x0,x1=ct.STORES[k][:4]; return (x0+x1)/2,s*SY
mid=[(-18,0),(-6,.3),(-2,-1.0),(2,-1.4),(6,-.6),(12,.4),(20,-.2),(28,.1),(29.4,.0)]
lanes=[(mid,.85,1.0),([(3,-1.2),(9,1.9),(18,2.3),(27,1.6),(29.4,.9)],.45,.75),([(5,-1.6),(12,-2.4),(21,-2.2),(29.4,-.9)],.42,.7),([(-6,.3),(-1,3.6),(3,5.2),(8,3.0),(12,1.9)],.4,.6),([(27,1.6),(31,3.6),(38,4.6)],.45,.65),([(27,-1.6),(31,-3.4),(38,-4.4)],.45,.6)]
for k in ct.STORES:
    x,y=door(k); s=1 if y>0 else -1; lanes.append(([(x-1.8,s*1.0),(x-.4,s*3.0),(x,y+s*.3)],.5,.9)); lanes.append(([(x+1.7,s*1.2),(x+.4,s*3.2),(x,y+s*.3)],.38,.75))
objs=[(*ct.FOUNTAIN,ct.FOUNTAIN_R),(*ct.TREE,ct.TREE_PLANTER_R),(0,0,.3),(*ct.DIRECTORY,.45),(29.6,39.8,-1.6,1.6)]+[(*p,.72) for p in ct.PALMS]
objs+=[(x-(.3 if yaw else .95),x+(.3 if yaw else .95),y-(.95 if yaw else .3),y+(.95 if yaw else .3)) for x,y,yaw in ct.BENCHES]+[(x,s*4.85,.32) for x in (3.95,) for s in (-1,1)]+[(-4.9,s*6.7,.32) for s in (-1,1)]
make("ground",2048,G,objs,lanes,.065)
F0,F1=ct.FOOD_X; FY=ct.FOOD_Y; fo=[(F0-.5,-FY),(F1,-FY),(F1,FY),(F0-.5,FY)]
fl=[([(41,0),(45,0),(50,.6),(56,.3),(62,0),(65,0)],.75,1.0),([(44,-.5),(48,-5),(52,-9.8),(60,-10.4),(64,-8)],.6,.85),([(44,.5),(48,5),(52,9.8),(60,10.4),(64,8)],.6,.85),([(64,-10),(64.2,0),(64,10)],.55,.8),([(50,.5),(53,-5),(54,-10)],.4,.6),([(55,.4),(57,5),(56,10)],.4,.6)]
make("food",1024,fo,[(41,41.8,-12,-7),(41,41.8,7,12),(*ct.PALM[:2],.6)] if hasattr(ct,"PALM") else [],fl,.09)
