"""scene -- --python work/ASM/t_frames.py -- a-b 62,63,64,65,63,62 : s per frame, same settings, GPU alone (max 100 s)"""
import sys,time; sys.path.insert(0,'core'); sys.path.insert(0,'tools'); import film,lod; from common import *
A=args(); lo,hi=(int(x) for x in A[0].split('-')); F=[int(x) for x in A[1].split(',')]; S=film.build([F[0]],(lo,hi),only=A[2][5:].split(',') if len(A)>2 else None); s=S.scene; film.settings(S,48,.5,final=True); film.still_blur(S); s.frame_set(F[0]); lod.join_instances(list(s.objects)); lod.fit(S,list(s.objects),1.); s.cycles.denoiser='OPENIMAGEDENOISE'; film.fmt(s,'png'); film.gpu_slot(); import qlock; held=qlock.lease(60); print('alone',qlock.running('gpu'),flush=True)
def go(f,spp): s.cycles.samples=spp; t=time.time(); s.frame_set(f); s.render.motion_blur_shutter=S.cam_at(f).shutter; s.render.filepath=P('work/ASM/fin/fr.png'); bpy.ops.render.render(write_still=True); return time.time()-t
go(F[0],4)
for f in F: a=go(f,1); b=go(f,48); print(f'TF f{f}: 1 spp {a:.1f} s, 48 spp {b:.1f} s, shutter {s.render.motion_blur_shutter:.2f}',flush=True)
qlock.unlease(held)
