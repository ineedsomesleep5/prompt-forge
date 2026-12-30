import sys; sys.path.insert(0,'core')
from common import *
import film
from bpy_extras.object_utils import world_to_camera_view as w2c
S=film.build([505],None,{},["ARROW","LOOK"],[]); s=S.scene; s.frame_set(505); dg=bpy.context.evaluated_depsgraph_get()
for n in ("ARROW_SMOKE",):
    o=s.objects.get(n); print("DBG",n,o and (o.hide_render,tuple(round(x,3) for x in o.location),tuple(round(x,3) for x in o.rotation_euler)))
    if o:
        P=[o.matrix_world@v.co for v in list(o.data.vertices)[::97]]; print("DBG cam",[tuple(round(x,2) for x in w2c(s,s.camera,p)) for p in P[::4]])
        t=o.data.materials[0].node_tree
        for k in t.nodes:
            if k.type=='VALUE': print("DBG value",k.name,k.outputs[0].default_value)
        print("DBG uv", o.data.uv_layers[0].data[500].uv[:], "mat links", len(t.links), [k.type for k in t.nodes if k.type=='OUTPUT_MATERIAL'])
import bpy as b
print("DBG hidden arrow objs",[ (o.name,o.hide_render) for o in s.objects if o.name.startswith("ARROW")])
print("DBG tb", s.cycles.transparent_max_bounces)
