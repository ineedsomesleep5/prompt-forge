import sys,time; sys.path.insert(0,'core'); import film, lod; from common import *
for f in (40,240):
    S=film.build([f],None,only=["ARMY"]); S.scene.frame_set(f); t=time.time(); print('FRAME',f); lod.join_instances(list(S.scene.objects),measure=True); print('took %.1f s'%(time.time()-t), 'frame', S.scene.frame_current)
