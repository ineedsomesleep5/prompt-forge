import bpy,sys,os,json,time; ROOT=os.getcwd(); sys.path[:0]=[ROOT+"/render",ROOT+"/core",ROOT+"/work/ASM"]; import finalset,farm
a=sys.argv[sys.argv.index("--")+1:]; sec,f=a[0],int(a[1]); s=bpy.context.scene; r=s.render; finalset.apply(s,{**farm.table(sec,{}),"samples":int(os.environ.get("SPP","33"))}); s.cycles.use_denoising=False; SH=json.loads(s["shutter"]); s.frame_set(f); r.motion_blur_shutter=SH[str(f)]
def go(n,names=()):
    H=[o for o in s.objects if not o.hide_render and any(o.name.startswith(x) for x in names)]
    for o in H:
        if o.animation_data and o.animation_data.action:
            for fc in [c for l in o.animation_data.action.layers for st in l.strips for b in st.channelbags for c in b.fcurves if c.data_path=="hide_render"]: fc.mute=True
        o.hide_render=True
    print("TIME",sec,f,n,[o.name for o in H],flush=True); bpy.ops.render.render(); print("ENDT",n,flush=True)
    for o in H: o.hide_render=False
for g in a[2:]: go(g, [x for x in g.split(",") if x!="asis"])
