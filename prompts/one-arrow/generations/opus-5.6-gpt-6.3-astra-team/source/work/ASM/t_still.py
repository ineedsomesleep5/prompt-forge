"""scene -- --python work/ASM/t_still.py -- only=ARMY 40,240,800 : do the crowds' instances really move from one frame to the next? largest shift in mm per object"""
import sys; sys.path.insert(0,'core'); import film, numpy as np; from common import *
A=args(); only=A[0][5:].split(','); F=[int(x) for x in A[1].split(',')]; S=film.build([F[0]],None,only=only); s=S.scene
def M():
    d={}
    for i in bpy.context.evaluated_depsgraph_get().object_instances:
        if i.is_instance and i.parent: d.setdefault(i.parent.original.name,[]).append([c for r in i.matrix_world[:3] for c in r])
    return {k:np.array(v,'f') for k,v in d.items()}
for f in F:
    s.frame_set(f); a=M(); s.frame_set(f+1); b=M(); print('FRAME',f)
    for k in sorted(a,key=lambda k:-len(a[k]))[:12]:
        if k in b and a[k].shape==b[k].shape: d=np.abs(a[k]-b[k]).max(1); print(f"  {k:26s} {len(d):6d} inst, moved {int((d>1e-7).sum()):6d}, largest {d.max()*1000:.4f} mm")
        else: print(f"  {k:26s} number changes {a[k].shape} {b.get(k,np.empty(0)).shape}")
