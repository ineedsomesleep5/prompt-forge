"""old and new fit() on the same scene: time and faces.  -- FRAME a-b only=WORLD"""
import sys,time; sys.path.insert(0,'core'); sys.path.insert(0,'work/ASM'); import film, lod, lod_new, lod_bak2; from common import *
A=args(); f=int(A[0]); sec=tuple(int(x) for x in A[1].split('-')); only=A[2][5:].split(','); which=A[3:]
for nm in which:
    S=film.build([f],sec,only=only); S.scene.frame_set(f); lod.join_instances(list(S.scene.objects)); t=time.time(); {'new':lod_new,'old':lod_bak2}[nm].fit(S,list(S.scene.objects),1.6); print(f'{nm}: fit {time.time()-t:.1f} s',flush=True)
