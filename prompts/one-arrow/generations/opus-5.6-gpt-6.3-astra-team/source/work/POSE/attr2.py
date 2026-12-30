import sys; sys.path.insert(0,'core'); from common import *
Z={'FLOAT':4,'INT':4,'FLOAT_VECTOR':12,'FLOAT_COLOR':16,'BYTE_COLOR':4,'STRING':16,'BOOLEAN':1,'FLOAT2':8,'INT8':1,'INT16_2D':4,'INT32_2D':8,'QUATERNION':16,'FLOAT4X4':64}
for n in args():
    reset()
    with bpy.data.libraries.load(P(f'publish/F_{n}.blend'),link=False) as (a,b): b.collections=[f'F_{n}']
    o=bpy.data.objects[f'F_{n}_body']; me=o.data; L=sorted(((len(a.data)*Z.get(a.data_type,4)/2**20,a.name,a.domain,a.data_type) for a in me.attributes),reverse=True)
    print('A2',n,'%.0f MB'%sum(l[0] for l in L),'deform groups/vert %.1f'%(sum(len(v.groups) for v in me.vertices)/len(me.vertices)),' '.join('%s:%s:%s:%.1f'%(l[1],l[2][:2],l[3],l[0]) for l in L))
    print('KEYS',[(q.name,len(q.data.vertices),len(q.data.shape_keys.key_blocks)) for q in b.collections[0].objects if q.type=='MESH' and q.data.shape_keys])
