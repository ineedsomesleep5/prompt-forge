"""Do the poster cases go dark with the hall? Reads the opened section H, saves nothing."""
import bpy
sc=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get
def show(nt,ind=1,seen=set()):
    for n in nt.nodes:
        ex=[(i.name,round(i.default_value,3) if isinstance(i.default_value,float) else "") for i in n.inputs if hasattr(i,"default_value") and not i.is_linked and i.name in("Strength","Emission Strength","Value","Scale")]
        lk=[(i.name,i.links[0].from_node.name) for i in n.inputs if i.is_linked]
        print("  "*ind+"N",n.bl_idname,n.name,getattr(n,"attribute_name",""),getattr(n,"attribute_type",""),ex,lk)
        g=getattr(n,"node_tree",None)
        if g and g.name not in seen: seen.add(g.name); print("  "*ind+"GROUP",g.name,"drivers",[ (d.data_path,d.driver.expression) for d in (g.animation_data.drivers if g.animation_data else [])],"action",bool(g.animation_data and g.animation_data.action)); show(g,ind+1,seen)
for m in ("SHOPS_postlit","SHOPS_postbox","SHOPS_postback"):
    x=[y for y in bpy.data.materials if y.name.split(".")[0]==m]
    for y in x: print("MAT",y.name,"users",y.users,"anim",bool(y.animation_data)); show(y.node_tree)
for k in range(3):
    o=bpy.data.objects["SHOPS_CASE_%d"%k]
    ad=o.animation_data
    print("OBJ",o.name,"action",ad.action.name if ad and ad.action else None,"drivers",len(ad.drivers) if ad else 0)
    for f in (1181,1249,1300,1345,1380,1410,1440):
        sc.frame_set(f); e=o.evaluated_get(dg())
        print("  F",f,{q:(round(e[q],3) if isinstance(e[q],float) else str(e[q])[:40]) for q in e.keys() if q!="cycles"},"color",[round(c,3) for c in e.color],"hide",e.hide_render)
