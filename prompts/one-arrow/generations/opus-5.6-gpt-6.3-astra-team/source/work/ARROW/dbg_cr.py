import sys; sys.path.insert(0,'core')
from common import *
import film
S=film.build([1],None,{},["ARROW"],[]); s=S.scene; s.frame_set(1); bpy.context.view_layer.update()
for o in s.objects:
    if 'CRYST' in o.name or 'HEAD' in o.name: print("DBG",o.name,o.hide_render,o.parent and o.parent.name,[tuple(round(c,3) for c in o.matrix_world@v.co) for v in list(o.data.vertices)[:3]],len(o.data.vertices))
print("DBG warn",getattr(S,'warnings',None))
