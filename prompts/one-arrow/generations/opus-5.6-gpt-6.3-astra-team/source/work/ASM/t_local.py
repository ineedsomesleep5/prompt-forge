import sys,time; sys.path.insert(0,'core'); import film; from common import *
S=film.build([370],(322,413),only=["POSE"]); s=S.scene
def left(): return [i for i in bpy.data.user_map() if i.library]
L=left(); import collections; print('LINKED',len(L),collections.Counter(type(i).__name__ for i in L).most_common(8),'libs',len(bpy.data.libraries),flush=True)
t=time.time(); k=0
for i in L[:20]: i.make_local(); k+=1
print(f'LOOP one by one {(time.time()-t)/k:.2f} s each',flush=True)
t=time.time(); hid=[(o,o.hide_viewport,o.hide_get()) for o in bpy.context.view_layer.objects]
for o,_,_ in hid: o.hide_viewport=False; o.hide_set(False); o.select_set(True)
print(bpy.ops.object.make_local(type='ALL'),flush=True)
for o,a,b in hid: o.hide_viewport=a; o.hide_set(b); o.select_set(False)
print(f'ALL at once {time.time()-t:.1f} s, left {len(left())}',collections.Counter(type(i).__name__ for i in left()).most_common(8),flush=True)
