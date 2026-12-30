import bpy,sys,json,numpy as np; sys.path[:0]=["core"]; import path
s=bpy.context.scene; print("REL",path.EV["release"])
for n in ("ARROW_FROSTDUST","ARROW_FROSTCLUMPS"):
    o=bpy.data.objects[n]; me=o.data; N=len(me.vertices); t0=np.empty(N,'f4'); li=np.empty(N,'f4'); me.attributes["t0"].data.foreach_get("value",t0); me.attributes["life"].data.foreach_get("value",li); end=t0+li
    print("DEAD",n,"max end",end.max(),"99.9%",np.quantile(end,.999)); 
    for f in range(118,192,3): print("  f",f,"ta",round(path.ta(f),5),"alive",int((end>path.ta(f)).sum()/N*100000)/1000,"%")
    for f in (145,153,157,159,161,177):
        s.frame_set(f); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); c=np.empty(len(e.vertices)*3,'f4'); e.vertices.foreach_get("co",c); c=c.reshape(-1,3); a=np.empty(len(e.polygons),'f4'); e.polygons.foreach_get("area",a); print("  M",f,"nan",int(np.isnan(c).sum()),"box",c.min(0),c.max(0),"faces with area",int((a>0).sum()),"of",len(a),"max",a.max())
