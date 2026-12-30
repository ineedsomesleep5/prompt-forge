"""Read light curves only. No rendering, no edits."""
import bpy,json
from pathlib import Path
root=Path(__file__).resolve().parents[2]
s=bpy.context.scene
out=root/'seats/CAMERA/out'
records=[]
lights=[o for o in s.objects if o.type=='LIGHT' and not o.hide_render]
nkeys={}
for o in lights:
    a=o.data.animation_data
    if not a or not a.action:continue
    for layer in a.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for c in bag.fcurves:
                    if c.data_path=='energy' and not c.mute:nkeys[o.name]=c
print('Lamp objects',len(lights),'energy curves',len(nkeys))
print('Cycles sampling',s.cycles.seed,s.cycles.use_animated_seed,s.cycles.sampling_pattern,s.cycles.light_sampling_threshold)
frames=list(range(1105,1441))
last=None
for f in frames:
    values={o.name:float(nkeys[o.name].evaluate(f) if o.name in nkeys else o.data.energy)for o in lights}
    on=sorted(k for k,v in values.items()if v>0)
    if last!=on:records.append(dict(f=f,n=len(on),new=sorted(set(on)-set(last or ())),gone=sorted(set(last or ())-set(on))))
    if last!=on and f>=1343:print(f,len(on),'removed',len(records[-1]['gone']),'added',len(records[-1]['new']))
    last=on
print('LAST',last)
(out/'light_counts.json').write_text(json.dumps(records,indent=1))
