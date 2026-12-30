"""scene -- --python work/ASM/t_keys.py -- a-b step only=POSE : checks every shape-key block against its mesh, then plays all frames (no render). Survives = no crash in key_evaluate_absolute."""
import sys,time,faulthandler; faulthandler.enable(); sys.path.insert(0,'core'); import film, lod; from common import *
A=args(); lo,hi=(int(x) for x in A[0].split('-')); st=int(A[1]); S=film.build([lo],(lo,hi),only=A[2][5:].split(',')); s=S.scene; bad=0; n=0; ab=0
for k in bpy.data.shape_keys:
    u=k.user; v=len(u.vertices) if hasattr(u,'vertices') else None; n+=1; ab+=not k.use_relative
    for b in k.key_blocks:
        if v is not None and len(b.data)!=v: bad+=1; print('BAD',k.name,k.library and k.library.filepath,b.name,len(b.data),v)
print(f'KEYS {n} key sets, {ab} absolute, {bad} blocks with a wrong size',flush=True); film.still_blur(S); lod.join_instances(list(s.objects)); lod.fit(S,list(s.objects),1.); t=time.time(); c=0
for f in range(lo,hi+1,st): s.frame_set(f); c+=1
print(f'PLAYED {c} frames, {(time.time()-t)/c:.2f} s each, commit {film.commit_now():.1f} GB',flush=True)
