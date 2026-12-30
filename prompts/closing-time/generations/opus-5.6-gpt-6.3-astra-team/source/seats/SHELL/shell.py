import sys,time; sys.path[:0]=[r"{{FOLDER}}/seats/SHELL"]
from kit import *
ARG=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []; ONLY=set(ARG[0].split(",")) if ARG and ARG[0]!="all" else None; NAME=ARG[1] if len(ARG)>1 else "shell.blend"
ct.reset(); t0=time.time(); MT.build_all(); TOP=ct.coll("SHELL"); Z={k:ct.coll("SHELL."+k,TOP) for k in ("COURT","CONC","UPPER","ESC","FOOD","WEST","OUT")}
import zone_a as A
import importlib.util as iu
steps=[("floors",A.floors),("edge",A.edge_band),("ceilings",A.ceilings),("walls",A.walls)]
if iu.find_spec("zone_b"):
    import zone_b as Bz; steps+=Bz.STEPS
if iu.find_spec("zone_c"):
    import zone_c as Cz; steps+=Cz.STEPS
if iu.find_spec("zone_d"):
    import zone_d as Dz; steps+=Dz.STEPS
for n,f in steps:
    if ONLY and n not in ONLY: continue
    t=time.time(); R.seed(hash(n)%9999 if False else sum(map(ord,n))); f(Z); print(f"{n} {time.time()-t:.1f}s",flush=True)
MT.dress()
for m in list(bpy.data.materials):
    if m.users==0: bpy.data.materials.remove(m)
for im in bpy.data.images:
    if im.users and not im.packed_file and im.filepath: im.pack()
bad=[im.name for im in bpy.data.images if im.users and im.type!="RENDER_RESULT" and (im.size[0]==0 or im.size[1]==0)]
if bad: print("BROKEN IMAGE, nothing saved:",bad,flush=True); sys.exit(1)                    # somebody was still writing it: build again
tri=sum(sum(len(p.vertices)-2 for p in me.polygons)*1 for me in bpy.data.meshes); print("TRIS unique",tri,"objects",len(bpy.data.objects),"time",round(time.time()-t0,1)); ct.save("SHELL",NAME)
