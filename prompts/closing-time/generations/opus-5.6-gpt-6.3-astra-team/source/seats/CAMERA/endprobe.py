"""Read-only action and evaluated state inspection of H. No rendering or edits."""
import bpy,json
from pathlib import Path
root=Path(__file__).resolve().parents[2]
s=bpy.context.scene
assert s.get('ct_section')=='H'
frames=[1105,1200,1300,1345,1400,1438,1439,1440]
traces=[]
for action in bpy.data.actions:
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for c in bag.fcurves:
                    if c.mute:continue
                    v=[c.evaluate(f)for f in frames]
                    if abs(v[-1]-v[-2])<1e-9:continue
                    abrupt=abs(v[-1]-v[-2])>max(2*abs(v[-2]-v[-3]),1e-6)
                    traces.append([action.name,c.data_path,c.array_index,v,abrupt])
print('LIVE CHANNELS',len(traces),'abrupt',sum(c[-1] for c in traces))
for r in [t for t in traces if t[-1]][:12]:print(r,flush=True)
d={}
def add(k,val):
    d.setdefault(k,[]).append(val)
for f in frames:
    s.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    for obj in s.objects:
        o=obj.evaluated_get(dg)
        add(o.name+' visibility',[int(getattr(o,k)) for k in ('hide_render','visible_camera','visible_diffuse','visible_glossy','visible_shadow')])
        if o.type=='LIGHT':
            add(o.name+' energy',o.data.energy)
            add(o.name+' color',list(o.data.color))
        if o.type=='LIGHT' or o.name.startswith('TABLE') or (o.matrix_world.translation-s.camera.location).length<3:
            add(o.name+' location',list(o.matrix_world.translation))
        if o.name.startswith('TABLE'):
            add(o.name+' materials',[m.material.name if m.material else '' for m in o.material_slots])
    add('tree',s.cycles.use_light_tree)
    add('camera exposure',s.view_settings.exposure)
    add('Camera matrix',[v for row in s.camera.matrix_world for v in row])
    add('Camera clipping',[s.camera.data.clip_start,s.camera.data.clip_end])
    add('Camera optics',[s.camera.data.lens,s.camera.data.dof.focus_distance,s.camera.data.dof.aperture_fstop])
d={k:v for k,v in d.items() if len(v)==len(frames) and (v[-1]!=v[-2] or k.startswith(('Camera','tree')) or 'energy' in k and any(t in k.lower()for t in ('cup','fill','bounce','table','pendant','rim','paper')))}
print('State changes',len(d))
for k,v in d.items():
    if 'energy' in k or 'visibility' in k: print(k,v,flush=True)
(root/'seats/CAMERA/out/endprobe.json').write_text(json.dumps(dict(frame=frames,channels=traces,values=d),indent=1))
