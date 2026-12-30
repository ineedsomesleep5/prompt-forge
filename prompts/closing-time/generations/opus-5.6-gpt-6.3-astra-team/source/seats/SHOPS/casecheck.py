"""Are my poster cases in the v2e section files the approved ones? Loads only those objects, saves nothing."""
import bpy, hashlib, numpy as np
R="{{FOLDER}}/"
def fp(o):
    me=o.data; v=np.empty(len(me.vertices)*3,"f"); me.vertices.foreach_get("co",v)
    u=np.empty(len(me.loops)*2,"f"); (me.uv_layers[0].data.foreach_get("uv",u) if me.uv_layers else None)
    return len(me.vertices),len(me.polygons),hashlib.sha1(v.round(5).tobytes()+(u.round(4).tobytes() if me.uv_layers else b"")).hexdigest()[:10],[m.name.split(".")[0] if m else "" for m in me.materials]
def em(o):
    r={}
    for m in o.data.materials:
        if m and m.node_tree and ("postbox" in m.name or "postback" in m.name):
            r[m.name.split(".")[0]]=[(n.type,round(i.default_value,3)) for n in m.node_tree.nodes for i in n.inputs if "Strength" in i.name and not i.is_linked and hasattr(i,"default_value")]
    return r
ref=None
for f in ("seats/SHOPS/out/shops_case.blend","master/v2e/sec_G.blend","master/v2e/sec_H.blend"):
    with bpy.data.libraries.load(R+f,link=True) as (a,b):
        w=[n for n in a.objects if n in ("SHOPS_CASE_0","SHOPS_CASE_1","SHOPS_CASE_2")]; b.objects=list(w)
        print("FILE",f,"objects",len(a.objects),"cases",w,"mannequins",[n for n in a.objects if "mann" in n.lower()][:9])
    x={o.name:(fp(o),em(o)) for o in b.objects}
    if ref is None: ref=x; [print("REF",k,v) for k,v in sorted(x.items())]
    else: print("SAME AS APPROVED",{k:x.get(k)==ref[k] for k in ref}); [print("  now",k,x.get(k)) for k in ref if x.get(k)!=ref[k]]
