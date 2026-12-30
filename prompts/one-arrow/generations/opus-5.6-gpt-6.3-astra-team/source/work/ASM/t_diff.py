"""scene -- --python work/ASM/t_diff.py -- a-b F G : what is switched on/off between two frames; all volumes and transparent cards"""
import sys; sys.path.insert(0,'core'); import film; from common import *
A=args(); lo,hi=(int(x) for x in A[0].split('-')); F,G=int(A[1]),int(A[2]); S=film.build([F],(lo,hi),only=A[3][5:].split(',') if len(A)>3 else None); s=S.scene
def st(f):
    s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); d={}
    for o in s.objects: e=o.evaluated_get(dg); d[o.name]=(e.hide_render,o.type,tuple(round(x,3) for x in e.scale),tuple(round(x,2) for x in e.location))
    return d
a,b=st(F),st(G)
for k in a:
    if a[k][0]!=b[k][0]: print('SWITCH',k,a[k][1],'hidden',a[k][0],'->',b[k][0])
print('LIGHTS',[(o.name,o.data.type) for o in s.objects if o.type=='LIGHT' and not b[o.name][0]])
for o in s.objects:
    if b[o.name][0]: continue
    ms=[m.material for m in o.material_slots if m.material]; vol=[m.name for m in ms if m.node_tree and any(n.type=='OUTPUT_MATERIAL' and n.inputs['Volume'].is_linked for n in m.node_tree.nodes)]
    if o.type=='VOLUME' or vol: print('VOLUME',o.name,o.type,vol,[round(x,2) for x in o.dimensions],b[o.name][3], getattr(o.data,'filepath','')[-60:] if o.type=='VOLUME' else '')
