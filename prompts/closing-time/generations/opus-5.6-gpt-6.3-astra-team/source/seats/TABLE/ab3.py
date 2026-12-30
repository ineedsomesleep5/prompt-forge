import bpy,sys,time,numpy as np; sys.path.insert(0,r"{{FOLDER}}/seats/TABLE"); sys.argv+=['--','out=work/ab3','pct=33','samples=48','rig=rig_none.py','views=film:1400']
src=open(r"{{FOLDER}}/seats/TABLE/views.py").read(); i=src.index("for q in a['views']"); exec(src[:i])
r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='32'; c=sc.cycles; sc.camera=bpy.data.objects['CAM_film']
print('VIEW start adaptive',c.use_adaptive_sampling,c.adaptive_threshold,c.adaptive_min_samples,'tree',c.use_light_tree,'clamp',c.sample_clamp_direct,c.sample_clamp_indirect,flush=True)
def shot(n):
    r.filepath=f'{out}/{n}.exr'; t=time.time(); bpy.ops.render.render(write_still=True); t=time.time()-t; im=bpy.data.images.load(r.filepath); w,h=im.size; A=np.array(im.pixels[:]).reshape(h,w,4)[...,:3]; bpy.data.images.remove(im); return A@np.array([.2126,.7152,.0722]),t
def setc(tree,ad,mn,sp,den=True): c.use_light_tree=tree; c.use_adaptive_sampling=ad; c.adaptive_min_samples=mn; c.samples=sp; c.use_denoising=den
V=[('now',(True,True,4,48)),('tree_noadapt',(True,False,4,48)),('tree_min24',(True,True,24,48)),('notree_adapt4',(False,True,4,48)),('notree_noadapt',(False,False,4,48))]
for f in (1400,1060,1215):
    sc.frame_set(f); setc(False,False,4,48); shot('warm'); setc(False,False,4,768); R,t=shot(f'ref_{f}'); print('VIEW',f,'ref mean %.5f  %.1fs'%(R.mean(),t),flush=True)
    for n,v in V:
        setc(*v); I,t=shot(f'{n}_{f}'); k=8; B=lambda x:x[:x.shape[0]//k*k,:x.shape[1]//k*k].reshape(x.shape[0]//k,k,-1,k).mean((1,3)); a_,b_=B(I),B(R); ok=b_>.002; q=np.log2(np.maximum(a_[ok],1e-5)/b_[ok]); print('VIEW',f,n,'mean ratio %.3f  median EV err %.2f  p10 %.2f p90 %.2f  %.1fs'%(I.mean()/R.mean(),np.median(q),*np.percentile(q,[10,90]),t),flush=True)
