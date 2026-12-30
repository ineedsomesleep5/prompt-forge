import bpy,sys,os; sys.path[:0]=[r"{{FOLDER}}/common"]; import ct
s=bpy.context.scene; R0=ct.ROOT+"/seats/"
for seat,f,top in (("LIGHT","light.blend","LIGHT"),("MACHINES","clock.blend","CLOCK"),("MACHINES","esc.blend","ESC"),("SHOPS","shops.blend","SHOPS"),("DECAY","decay.blend","DECAY"),("TABLE","table.blend","TABLE"),("TABLE","food.blend","FOOD")):
    if ARGS.get("add") and seat not in ARGS["add"].split(","): continue
    p=f"{R0}{seat}/out/{f}"
    if os.path.exists(p):
        try: ct.append(p,top); print("ADDED",top)
        except Exception as e: print("rror append",e)
if not [o for o in s.objects if o.type=="CAMERA" and o.name.startswith("CAM_film")]: ct.film_camera(s)
s.camera=[o for o in s.objects if o.name.startswith("CAM_film")][0]
try:
    import power; power.apply(s)
except Exception as e:
    print("rror LIGHT rig broken, stand-in lights:",repr(e)[:120]); exec(compile(open(ct.ROOT+"/seats/SHELL/pre_test.py").read(),"pt","exec"),{"ARGS":{**ARGS,"at":""},"bpy":bpy})
    for o in s.objects:
        if "ct_ev" in o: o["lit"]=0.0 if o.get("ct_fate")=="dead" else 1.0; o["lit_rgb"]=(1,.95,.82); o["cath"]=0.0
if ARGS.get("dexp"):
    for q in (s.view_settings,): pass
if ARGS.get("at"):
    from mathutils import Vector
    v=[float(q) for q in ARGS["at"].split(",")]; cd=bpy.data.cameras.new("T"); o=bpy.data.objects.new("T",cd); s.collection.objects.link(o); o.location=v[:3]; o.rotation_mode="QUATERNION"; o.rotation_quaternion=(Vector(v[3:6])-Vector(v[:3])).to_track_quat("-Z","Y"); cd.lens=v[6] if len(v)>6 else 28; cd.sensor_width=36; s.camera=o
if ARGS.get("nodof")=="1": s.camera.data.dof.use_dof=False
if ARGS.get("noblur")=="1": s.render.use_motion_blur=False
