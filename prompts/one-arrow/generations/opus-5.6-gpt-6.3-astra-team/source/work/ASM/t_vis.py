import bpy,sys,json,collections
a=sys.argv[sys.argv.index("--")+1:]; F=[int(x) for x in a]; s=bpy.context.scene; V={}
for f in F:
    s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); c=collections.Counter()
    for i in dg.object_instances:
        o=i.object
        if o.hide_render and not i.is_instance: continue
        c[(i.parent.name if i.is_instance and i.parent else "")+"|"+o.name.split(".")[0]]+=1
    V[f]=c; print("VIS",f,sum(c.values()),"cam",[round(x,2) for x in s.camera.matrix_world.translation],"lens",round(s.camera.data.lens,1))
for p,q in zip(F,F[1:]):
    d={k:(V[p].get(k,0),V[q].get(k,0)) for k in set(V[p])|set(V[q]) if V[p].get(k,0)!=V[q].get(k,0)}; print("CHG",p,q,len(d))
    for k,v in sorted(d.items(),key=lambda x:-abs(x[1][0]-x[1][1]))[:40]: print("  C",k,v)
for o in s.objects:
    if o.type=="LIGHT" and not o.hide_render: print("L",o.name,o.data.type,round(o.data.energy,3))
