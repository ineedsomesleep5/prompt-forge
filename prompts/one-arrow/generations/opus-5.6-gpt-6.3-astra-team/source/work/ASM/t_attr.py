import sys; sys.path.insert(0,'core'); import film; from common import *
import os; S=film.build([370],None,only=["POSE"]); dg=bpy.context.evaluated_depsgraph_get(); Z={'FLOAT':4,'INT':4,'FLOAT_VECTOR':12,'FLOAT_COLOR':16,'BYTE_COLOR':4,'STRING':16,'BOOLEAN':1,'FLOAT2':8,'INT8':1,'INT16_2D':4,'INT32_2D':8,'QUATERNION':16,'FLOAT4X4':64}
T={}; R=[]
for o in S.scene.objects:
    if o.type!='MESH' or o.hide_render: continue
    me=o.data; ev=o.evaluated_get(dg).data; D={}
    for a in ev.attributes: D[a.name+'/'+a.domain[:3]+'/'+a.data_type]=len(a.data)*Z.get(a.data_type,4)/2**20
    R.append((sum(D.values()),o.name,len(ev.polygons),len(ev.vertices),D,[m.type for m in o.modifiers],len(o.vertex_groups),len(o.material_slots),len(me.shape_keys.key_blocks) if me.shape_keys else 0))
    for k,v in D.items(): T[k]=T.get(k,0)+v
R.sort(key=lambda r:-r[0])
for r in R[:4]: print(f"ATT {r[1]} {r[2]} faces {r[3]} verts {r[0]:.0f} MB mods {r[5]} groups {r[6]} mats {r[7]} keys {r[8]}\n    ",{k:round(v) for k,v in sorted(r[4].items(),key=lambda x:-x[1])})
print('ATT all',round(sum(T.values())),'MB',{k:round(v) for k,v in sorted(T.items(),key=lambda x:-x[1])[:24]})
used=set()
def walk(nt,seen):
    if nt in seen: return
    seen.add(nt)
    for n in nt.nodes:
        if n.type in('ATTRIBUTE','VERTEX_COLOR'): used.add(getattr(n,'attribute_name','') or getattr(n,'layer_name',''))
        if getattr(n,'node_tree',None): walk(n.node_tree,seen)
seen=set(); ms={s.material for r in R for s in bpy.data.objects[r[1]].material_slots if s.material}; [walk(m.node_tree,seen) for m in ms if m.node_tree]; print('ATT used by materials',sorted(used),'|',len(ms),'materials', sum(len(n.nodes) for n in seen),'nodes')
