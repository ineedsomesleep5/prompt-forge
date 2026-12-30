import bpy,sys,os
s=bpy.context.scene; END=159
for n in ("ARROW_FROSTDUST","ARROW_FROSTCLUMPS"):
    o=bpy.data.objects[n]; act=o.animation_data.action
    for c in [c for l in act.layers for st in l.strips for b in st.channelbags for c in b.fcurves]:
        print("FC",n,c.data_path,[(tuple(k.co),k.interpolation) for k in c.keyframe_points])
        if c.data_path in("hide_render","hide_viewport"):
            for k in c.keyframe_points:
                if k.co.x>=185 and k.co.y>=.5: k.co.x=END
            c.update()
        print("  ->",[(tuple(k.co),k.interpolation) for k in c.keyframe_points])
for f in (115,157,158,159,160,190,191,234):
    s.frame_set(f); print("H",f,[bpy.data.objects[n].hide_render for n in ("ARROW_FROSTDUST","ARROW_FROSTCLUMPS")])
if "save" in sys.argv:
    tmp=os.path.abspath(f"render/scenes/R02_tmp{os.getpid()}.blend"); bpy.ops.wm.save_as_mainfile(filepath=tmp,compress=True,copy=True,relative_remap=False); os.replace(tmp,"render/scenes/R02.blend"); print("SAVED",os.path.getsize("render/scenes/R02.blend"))
