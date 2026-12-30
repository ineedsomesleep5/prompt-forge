"""R01.blend --python work/ASM/t_glove2.py -- R01 107,103 TAG [keep]   the powder that leaves the LEFT GLOVE is thinned (blurred it looked like white fur); crop round glove and wrist with the farm's settings -> work/ASM/glove/<sec>_<f>_<tag>.exr + BOX lines"""
import bpy,sys,os,json,numpy as np; from bpy_extras.object_utils import world_to_camera_view as W; from mathutils import Vector, kdtree
ROOT=os.getcwd(); sys.path[:0]=[ROOT+"/render",ROOT+"/core"]; import finalset,farm
a=sys.argv[sys.argv.index("--")+1:]; sec,fr,tag=a[0],[int(x) for x in a[1].split(",")],a[2]; keep=float(a[3]) if len(a)>3 else .10; s=bpy.context.scene; r=s.render
Q=dict(np.load("work/ARCHER/burst.npz")); G=Q["gloveL_p"].astype(float); SL=Q["sleeveL_p"].astype(float); rng=np.random.default_rng(3)
def tree(P):
    t=kdtree.KDTree(len(P)); [t.insert(p,i) for i,p in enumerate(P)]; t.balance(); return t
tg,ts=tree(G),tree(SL)
for nm,kg,ks in (("ARCHER_FLY_powder",keep,keep),("ARCHER_FLY_grain",.5,.6)):
    o=bpy.data.objects[nm]; me=o.data; n=len(me.vertices); D={}
    for at in me.attributes:
        if at.domain!="POINT" or at.name.startswith("."): continue
        k={"FLOAT":(1,"value","f4"),"INT":(1,"value","i4"),"FLOAT_VECTOR":(3,"vector","f4")}.get(at.data_type)
        if not k: print("ATTR?",at.name,at.data_type); continue
        v=np.empty(n*k[0],k[2]); at.data.foreach_get(k[1],v); D[at.name]=(at.data_type,k[1],v.reshape(n,k[0]))
    P=D["p0"][2]; ok=np.ones(n,bool); box=np.all((P>G.min(0)-.03)&(P<G.max(0)+.03),1); ng=0
    for i in np.nonzero(box)[0]:
        if tg.find(P[i])[2]<.022: ng+=1; ok[i]=rng.random()<kg
    b2=ok&~box&np.all((P>SL.min(0)-.02)&(P<SL.max(0)+.02),1)
    for i in np.nonzero(b2)[0]:
        if ts.find(P[i])[2]<.014: ok[i]=rng.random()<ks
    m2=bpy.data.meshes.new(nm+"_thin"); m2.vertices.add(int(ok.sum())); m2.vertices.foreach_set("co",D["position"][2][ok].ravel())
    for k,(ty,f,v) in D.items():
        if k!="position": m2.attributes.new(k,ty,"POINT").data.foreach_set(f,v[ok].ravel())
    for m in me.materials: m2.materials.append(m)
    o.data=m2; print("THIN",nm,n,"->",int(ok.sum()),"on glove",ng,flush=True)
finalset.apply(s,farm.table(sec,{})); SH=json.loads(s["shutter"]); os.makedirs("work/ASM/glove",exist_ok=True); r.use_border=True; r.use_crop_to_border=True; PP=np.r_[G[::20],SL[::20]]
for f in fr:
    s.frame_set(f); r.motion_blur_shutter=SH[str(f)]; q=np.array([W(s,s.camera,Vector(p)) for p in PP]); X=q[:,0]*1920; Y=(1-q[:,1])*1080; ex=90
    x0,x1,y0,y1=max(0,int(X.min()-ex)),min(1920,int(X.max()+ex*1.6)),max(0,int(Y.min()-130)),min(1080,int(Y.max()+ex)); print("BOX",f,x0,y0,x1-x0,y1-y0,flush=True)
    if x1-x0<20 or y1-y0<20: continue
    r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=(x0+.01)/1920,(x1+.01)/1920,1-(y1-.01)/1080,1-(y0-.01)/1080
    if tag!="box": r.filepath=f"{ROOT}/work/ASM/glove/{sec}_{f:04d}_{tag}.exr"; bpy.ops.render.render(write_still=True); print("CROP",f,flush=True)
