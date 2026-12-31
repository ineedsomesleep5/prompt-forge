import bpy, numpy as np, os, sys
H=os.path.dirname(os.path.abspath(__file__)); A={}
def rd(path):
    with bpy.data.libraries.load(path) as (a,b): b.objects=list(a.objects); n=list(a.objects)
    r={}
    for nm,ob in zip(n,b.objects):
        if ob is None or ob.type!='MESH': continue
        m=ob.data; v=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',v); l=np.empty(len(m.loops),np.int32); m.loops.foreach_get('vertex_index',l); mi=np.empty(len(m.polygons),np.int32); m.polygons.foreach_get('material_index',mi); at=None
        if 'ao' in m.attributes: at=np.empty(len(m.attributes['ao'].data),np.float32); m.attributes['ao'].data.foreach_get('value',at)
        r[nm]=(v.reshape(-1,3),l,mi,at,[s.name.split('.')[0] if s else None for s in m.materials])
    return r
a=rd(H+'/parts.blend'); b=rd(H+'/stage/parts.blend'); print('CMP objects',len(a),len(b),'same names',set(a)==set(b)); eq=lambda x,y:(x is None and y is None) or (x is not None and y is not None and x.shape==y.shape and np.array_equal(x,y)); bad=[n for n in a if n in b and not (all(eq(a[n][k],b[n][k]) for k in range(4)) and a[n][4]==b[n][4])]; print('CMP different meshes:',bad)
for n in bad:
    va,vb=a[n][0],b[n][0]
    if va.shape==vb.shape: d=np.abs(va-vb).max(1); br={i for p,m in zip(range(len(a[n][2])),a[n][2]) for i in ()}; print('CMP',n,'verts moved',int((d>0).sum()),'of',len(va),'max mm',round(1000*float(d.max()),3),'| z of moved from',round(float(va[d>0][:,2].min()),5),'to',round(float(vb[d>0][:,2].max()),5),'| faces, slots same',eq(a[n][1],b[n][1]),eq(a[n][2],b[n][2]))
    else: print('CMP',n,va.shape,vb.shape)
np.savez(H+'/stage/hero_new.npz',v=b['O3_hero_drop'][0],l=b['O3_hero_drop'][1],bead=b['O3_oct14'][0])
