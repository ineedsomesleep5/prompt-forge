"""test inside CAMERA's lean section: the new SHELL meshes and materials replace the old ones, tagged lamps keep LIGHT's bake"""
import bpy,os,ctypes
s=bpy.context.scene; P=r"{{FOLDER}}/seats/SHELL/out/"+ARGS.get("shell","shell.blend")
def peak():
    class C(ctypes.Structure): _fields_=[("cb",ctypes.c_uint32),("pf",ctypes.c_uint32)]+[(k,ctypes.c_size_t) for k in ("peak","ws","a","b","c","d","pagefile","peakpage")]
    c=C(); c.cb=ctypes.sizeof(C); k=ctypes.windll.kernel32; k.GetCurrentProcess.restype=ctypes.c_void_p; f=ctypes.windll.psapi.GetProcessMemoryInfo; f.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_uint32]; f(k.GetCurrentProcess(),ctypes.byref(c),c.cb); return f"ram now {c.ws/1e9:.2f} GB peak {c.peak/1e9:.2f} GB"
print("ADDED section open",peak(),flush=True)
have={o.name:o for o in s.objects if o.name.startswith("SHELL_") and o.type=="MESH"}
with bpy.data.libraries.load(P,link=False) as (src,dst): names=[n for n in src.objects if n.startswith("SHELL_")]; dst.objects=list(names)
n=k=0; par=next(iter(have.values())).users_collection[0] if have else s.collection
for nm,ob in zip(names,dst.objects):
    if ob is None or ob.type!="MESH": continue
    old=have.pop(nm,None)
    if old is None:
        if ((nm=="SHELL_DIRECTORY" or nm.startswith("SHELL_POOLGLOW")) and s.frame_start<277) or nm.startswith(("SHELL_ghostC","SHELL_BANNER","SHELL_skylight_glass_","SHELL_westl","SHELL_spill")) or nm.startswith("SHELL_ghostD") or nm in ("SHELL_gallery","SHELL_ledge","SHELL_PHONES_SIGN","SHELL_PHONES_TUBE") or (nm=="SHELL_palm_ring" and "SHELL_floor_food" in s.objects):
            par.objects.link(ob)
            if "ct_ev" in ob: ob["lit"]=float(ob["ct_power"])*1.6; ob["lit_rgb"]=(.45,.70,1.0) if "SIGN" in nm else (1.0,.86,.62) if "DIRECT" in nm else (.8,.93,1.0); ob["cath"]=0.0      # LIGHT has not baked these yet: rough guess
        k+=1                                                       # objects the section leaves out on purpose stay out
        continue
    if "ct_ev" in old or len(old.constraints): continue
    old.data=ob.data; old.location,old.rotation_mode,old.rotation_euler,old.rotation_quaternion,old.scale=ob.location,ob.rotation_mode,ob.rotation_euler,ob.rotation_quaternion,ob.scale; n+=1
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_recursive=True)
print("ADDED swapped",n,"new",k,"gone",len(have),[a for a in have][:6],peak(),flush=True)
for o in have.values():
    if "ct_ev" not in o: o.hide_render=True
bpy.app.handlers.render_complete.append(lambda *a: print("ADDED",peak(),flush=True))
if ARGS.get("nodof")=="1": s.camera.data.dof.use_dof=False
if ARGS.get("noblur")=="1": s.render.use_motion_blur=False

if ARGS.get("moon"):
    L=bpy.data.objects["LIGHT_moon"].data; f=int(ARGS.get("at","793")); s.frame_set(f); e=L.energy; L.animation_data_clear(); L.energy=e*float(ARGS["moon"]); print("ADDED moon",round(e,2),"->",round(L.energy,2),flush=True)
