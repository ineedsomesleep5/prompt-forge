"""A/B of the last frame: bounces, pendant offset. bl.py script TABLE work/test.blend ab.py"""
import bpy,sys; sys.path.insert(0,r"{{FOLDER}}/seats/TABLE"); sys.argv+=['--','out=work/ab','pct=40','samples=48','rig=rig_none.py','views=film:1400']
src=open(r"{{FOLDER}}/seats/TABLE/views.py").read(); i=src.index("for q in a['views']"); exec(src[:i])
import os
L=[o for o in bpy.data.objects if o.type=='LIGHT' and 'pendant' in o.name.lower()]; print('VIEW',[(o.name,tuple(round(v,3) for v in o.location),o.data.energy,o.data.type) for o in L]); sc.frame_set(1400); print('VIEW pend energy',L[0].data.energy,tuple(L[0].data.color),'exposure',sc.view_settings.exposure,'EV world',sc.world.name)
B=bpy.data.objects['TABLE_bulb']; parts=[o for o in bpy.data.objects if o.name.startswith('TABLE_pend') or o.name=='TABLE_bulb']
def shot(n): r.filepath=f'{out}/{n}.png'; bpy.ops.render.render(write_still=True); print('VIEW',n,flush=True)
shot('a_base'); sc.cycles.diffuse_bounces=3; sc.cycles.max_bounces=6; shot('b_bounce3')
def mv(dx):
    for o in parts+[L[0]]: o.location.x+=dx
mv(.10); shot('c_b3_off12'); mv(.12); shot('d_b3_off0')
