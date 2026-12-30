"""where does the memory go: mem.py -- NAME,.. [blur 0|1] [strip 0|1]"""
import sys,time; sys.path.insert(0,'core'); from common import *; import fighters as FT, ctypes
from ctypes import wintypes as W
class PMC(ctypes.Structure): _fields_=[('cb',W.DWORD),('pf',W.DWORD)]+[(k,ctypes.c_size_t) for k in 'a b c d e f g h priv'.split()]
def gb():
    p=PMC(); p.cb=ctypes.sizeof(p); k=ctypes.windll.kernel32; k.GetCurrentProcess.restype=W.HANDLE; f=k.K32GetProcessMemoryInfo; f.argtypes=[W.HANDLE,ctypes.POINTER(PMC),W.DWORD]; f(k.GetCurrentProcess(),ctypes.byref(p),p.cb); return p.priv/2**30,p.f/2**30 if 0 else p.a/2**30
a=args(); names=a[0].split(','); s=reset(); blur=a[1]=='1' if len(a)>1 else True
print('MEM start %.2f peak-ws %.2f'%gb())
C=[]
for n in names: c=FT.bring(P('publish',f'F_{n}.blend'),[f'F_{n}'])[f'F_{n}']; s.collection.children.link(c); C+=[o for o in c.objects if o.type=='MESH']
print('MEM loaded %.2f peak %.2f'%gb(), sum(len(o.data.polygons) for o in C)/1e6,'M faces')
s.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences if 'cycles' in bpy.context.preferences.addons else None
import addon_utils; addon_utils.enable('cycles'); pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices(); [setattr(d,'use',d.type=='OPTIX') for d in pr.devices]; s.cycles.device='GPU'
s.render.use_motion_blur=blur; s.cycles.samples=1; s.cycles.use_denoising=False; s.render.resolution_x=320; s.render.resolution_y=180; cd=bpy.data.cameras.new('C'); co=bpy.data.objects.new('C',cd); s.collection.objects.link(co); co.location=(4,0,1); co.rotation_euler=(1.57,0,1.57); s.camera=co; s.frame_set(372); s.render.filepath=P('tmp/POSE_mem.png')
print('MEM frame %.2f peak %.2f'%gb()); t=time.time(); bpy.ops.render.render(write_still=True); print('MEM rendered %.2f peak %.2f  %.0fs'%(*gb(),time.time()-t))
