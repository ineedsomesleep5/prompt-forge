import bpy,sys,os,json,time; ROOT=os.getcwd(); sys.path[:0]=[ROOT+"/render",ROOT+"/core",ROOT+"/work/ASM"]; import finalset,farm
a=sys.argv[sys.argv.index("--")+1:]; sec,f=a[0],int(a[1]); s=bpy.context.scene; r=s.render; finalset.apply(s,{**farm.table(sec,{}),"samples":16}); r.resolution_percentage=50; SH=json.loads(s["shutter"]); s.frame_set(f); r.motion_blur_shutter=SH[str(f)]
def go(n):
    s.cycles.samples=1; t=time.time(); bpy.ops.render.render(); t1=time.time(); s.cycles.samples=33; bpy.ops.render.render(); t2=time.time(); print("TIME",sec,f,n,"first",round(t1-t,1),"33 samples",round(t2-t1,1),flush=True); return t2-t1
def hide(names):
    for o in s.objects:
        if any(o.name.startswith(n) for n in names) and not o.hide_render:
            if o.animation_data: o.animation_data_clear()
            o.hide_render=True; print("  hid",o.name)
go("asis"); hide(["B3_dust"]); go("no dust"); hide(["FIRE_C_T","FIRE_T","FIRE_EMBERS"]); go("no torches/embers"); hide(["B3_steam"]); go("no steam"); hide(["FIRE_C"]); go("no FIRE_C"); hide(["FIRE"]); go("no FIRE at all")
