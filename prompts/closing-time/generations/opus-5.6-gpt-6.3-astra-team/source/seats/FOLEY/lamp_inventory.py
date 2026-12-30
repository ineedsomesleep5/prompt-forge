"""Optional read-only fallback before CAMERA has an assembly. Run ONLY with tools/bl.py build FOLEY.
Collect the real per-object switch curves from the source collections. No lighting bake,
render, write to other seats or shared lamp report. Master lamp report always wins.
"""
import sys,json,os
from pathlib import Path
import bpy
here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root/'common'))
import ct,power
groups=[]
for seat,key in [('SHELL','shell'),('SHOPS','shops'),('TABLE','food')]:
    src=root/'seats'/seat/'out'/(key+'.blend')
    if not src.is_file():continue
    ct.reset()
    live=ct.append(str(src),key.upper())
    bpy.context.view_layer.update()
    for obj in live.all_objects:
        if obj.get('ct_kind') not in ('tube','sign','neon'):continue
        c=power.curve_of(obj)
        groups.append(dict(name=obj.name,ev=obj['ct_ev'],kind=obj['ct_kind'],fate=c.fate,
            on=c.on,off=c.off,hits=c.hits,pos=[round(float(v),3) for v in obj.matrix_world.translation]))
    print('FOLEY inventory',seat,len(groups),'tagged lamps so far')
assert len(groups)>0
path=here/'checks'/'source_lamps.json'
tmp=path.with_suffix('.tmp')
tmp.write_text(json.dumps(groups),encoding='utf8')
tmp.replace(path)
print('FOLEY local report',len(groups),'fixtures')
