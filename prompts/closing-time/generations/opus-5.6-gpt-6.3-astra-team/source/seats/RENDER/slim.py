"""Create per-view performance fixtures, preserving original lights and geometry in the near field.
This script edits an in-memory copy and writes only local test packages. Never a final master builder.
"""
from pathlib import Path
import bpy,json,time,sys,os
root=Path(__file__).resolve().parents[2]
dest=root/'bench'/'fixed'
s=bpy.context.scene
def drop(o,groups,t):
    name=o.name
    if o.type in ('LIGHT','CAMERA','EMPTY') or 'ct_ev' in o:return False
    if name.startswith(('LIGHT_','TABLE_pend','TABLE_bulb')):return False
    if t in ('B','D'):
        if any(k in groups for k in ('TABLE.FOOD','FOOD.FOOD','DECAY.FOOD','CLOCK.COURT','SHOPS.WEST','DECAY.WEST')):return True
        if t=='B':
            if name.startswith(('SHOPS_FASHION_mann','DECAY_webs_CONC')):return True
            if 'SHOPS.CONC.FASHION' in groups or 'SHOPS.CONC.ARCADE' in groups:return True
        if t=='D':
            if any(k in groups for k in ('DECAY.COURT','SHOPS.CONC.TV','SHOPS.CONC.RECORD')):return True
        if 'DECAY.ESC' in groups:return True
    if t in ('G','H'):
        if 'ESC.ESC' in groups or 'CLOCK.COURT' in groups:return True
        if any(k.startswith('DECAY.') and k!='DECAY.FOOD' for k in groups):return True
        if any(k.startswith('SHOPS.') and k!='SHOPS.CONC.SIGNS' for k in groups):return True
        if t=='G' and name in ('TABLE_lint','TABLE_bubbles','TABLE_hero_top','TABLE_coffee','TABLE_drip'):return True
    return False
links={}
for o in s.objects:links[o]=list(o.users_collection)
for t,first in [('B',190),('D',480),('G',960),('H',1300)]:
    detached=[]
    for o,cs in links.items():
        if drop(o,{c.name for c in cs},t):
            for c in cs:c.objects.unlink(o)
            detached.append(o)
    s.frame_set(first)
    unique={o.data for o in s.objects if o.type=='MESH'}
    info={'tri_est':sum(len(m.loops)-2*len(m.polygons) for m in unique),'objects':len(s.objects),'dropped':[o.name for o in detached],
          'camera':s['ct_camera'],'source':bpy.data.filepath,'build':s['ct_build'],'test':t,'first':first}
    tmp=dest/(t+'.tmp.blend');path=dest/(t+'.blend')
    bpy.data.libraries.write(str(tmp),{s},path_remap='RELATIVE_ALL',fake_user=False,compress=False)
    os.replace(tmp,path);info['size']=path.stat().st_size
    path.with_suffix('.json').write_text(json.dumps(info,indent=2))
    print('TEST',t,info['size'],info['objects'],info['tri_est'],len(detached),flush=True)
    for o in detached:
        for c in links[o]:c.objects.link(o)
