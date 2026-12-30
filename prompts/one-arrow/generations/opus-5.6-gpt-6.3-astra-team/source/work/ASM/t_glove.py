import bpy,sys,os,json; ROOT=os.getcwd(); sys.path[:0]=[ROOT+"/render",ROOT+"/core",ROOT+"/work/ASM"]; import finalset,farm
a=sys.argv[sys.argv.index("--")+1:]; sec,f=a[0],int(a[1]); x,y,w,h=map(int,a[2].split(",")); s=bpy.context.scene; r=s.render; finalset.apply(s,{**farm.table(sec,{}),"samples":64}); SH=json.loads(s["shutter"]); s.frame_set(f); r.motion_blur_shutter=SH[str(f)]
r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x/1920,(x+w)/1920,1-(y+h)/1080,1-y/1080; os.makedirs("work/ASM/glove",exist_ok=True)
for g in a[3:]:
    H=[o for o in s.objects if not o.hide_render and any(o.name.startswith(q) for q in g.split(",") if q!="asis")]
    for o in H:
        if o.animation_data and o.animation_data.action:
            for c in [c for l in o.animation_data.action.layers for st in l.strips for b in st.channelbags for c in b.fcurves if c.data_path=="hide_render"]: c.mute=True
        o.hide_render=True
    r.filepath=f"{ROOT}/work/ASM/glove/{sec}_{f}_{g.replace(',','+')}.exr"; bpy.ops.render.render(write_still=True); print("GL",g,[o.name for o in H],flush=True)
    for o in H: o.hide_render=False
