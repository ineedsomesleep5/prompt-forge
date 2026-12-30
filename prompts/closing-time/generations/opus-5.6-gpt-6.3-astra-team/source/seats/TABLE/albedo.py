"""after views.py in the same launch: true base colours (diffuse colour pass) as sRGB pictures + mean values of named objects"""
import bpy,sys,os,numpy as np
src=open(r"{{FOLDER}}/seats/TABLE/views.py").read(); exec(src)
import OpenImageIO as oiio
vl=bpy.context.view_layer; vl.use_pass_diffuse_color=True; vl.use_pass_object_index=True; sc.cycles.samples=6; sc.cycles.use_denoising=False; r.use_motion_blur=False; r.resolution_percentage=40; r.image_settings.media_type='MULTI_LAYER_IMAGE' if hasattr(r.image_settings,'media_type') else r.image_settings.media_type; r.image_settings.file_format='OPEN_EXR_MULTILAYER'; r.image_settings.color_depth='16'
G={'hero top':['TABLE_hero_top'],'cup':['TABLE_cup'],'chairs':['TABLE_chair'],'table tops':['TABLE_table_i'],'counters':['TABLE_counter_'],'piers':['TABLE_pier'],'shell':['SHELL'],'paper':['TABLE_ball','TABLE_set']}
for i,(n,p) in enumerate(G.items()):
    for o in sc.objects:
        if any(o.name.startswith(q) for q in p): o.pass_index=i+1
S=lambda x:np.where(x<=.0031308,12.92*x,1.055*np.clip(x,1e-9,None)**(1/2.4)-.055)
for f in [int(q) for q in a.get('alb','1040,1110,1235').split(',')]:
    sc.frame_set(f); r.filepath=f'{out}/alb_{f:04d}.exr'; bpy.ops.render.render(write_still=True); ip=oiio.ImageInput.open(r.filepath); D=I=None; k=0
    while ip.seek_subimage(k,0):
        sp=ip.spec(); px=ip.read_image(k,0,0,sp.nchannels,'float'); px=np.asarray(px).reshape(sp.height,sp.width,-1)
        for j,c in enumerate(sp.channelnames):
            if 'DiffCol' in c or 'Diffuse Color' in c: D=np.zeros(px.shape[:2]+(3,)) if D is None else D; D[...,'RGB'.index(c[-1].upper()) if c[-1].upper() in 'RGB' else 0]=px[...,j]
            if 'IndexOB' in c or 'Object Index' in c: I=px[...,j]
        k+=1
    ip.close();
    if D is None: print('VIEW no pass',sp.channelnames); break
    out8=(np.clip(S(D),0,1)*255).astype(np.uint8); o=oiio.ImageOutput.create(f'{out}/alb_{f:04d}.png'); o.open(f'{out}/alb_{f:04d}.png',oiio.ImageSpec(D.shape[1],D.shape[0],3,'uint8')); o.write_image(out8); o.close()
    for i,n in enumerate(G):
        m=np.abs(I-(i+1))<.01
        if m.sum()>150: print('VIEW albedo',f,n,(S(D[m].mean(0))*255).round().astype(int).tolist(),int(m.sum()),flush=True)
