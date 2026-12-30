"""Build a through-the-lens proof with any finished assets against GREY.
No revisions to the shared light report. No production changes to the assets.
"""
from pathlib import Path
import sys,os,math
import bpy,bmesh
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'common'))
import ct as c,power,rig
s=c.reset()
def append(seat,name):
    return c.append(c.out(seat,name+'.blend'),name.upper())
g=append('SHELL','grey')
for n in ['GREY_clock','GREY_pendant_bulb','GREY_pendant_shade']:
    ob=s.objects.get(n)
    if ob:bpy.data.objects.remove(ob,do_unlink=True)
ob=s.objects['GREY_tables']
bm=bmesh.new();bm.from_mesh(ob.data)
kill=[v for v in bm.verts if math.dist(v.co[:2],c.TABLE[:2])<.61]
bmesh.ops.delete(bm,geom=kill,context='VERTS');bm.to_mesh(ob.data);bm.free()
for ob in g.all_objects:
    if 'ct_power' in ob: ob['ct_power']=1.0
    if ob.name.startswith('GREY_store_') and ob.name[11:] in ('RECORD','ARCADE','TV','FASHION'):
        ob['ct_ev']=ob.name[11:]+'_SIGN_01'
append('MACHINES','clock')
append('TABLE','table')
append('LIGHT','light')
preview='--preview' in sys.argv
if preview:
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import proxies
    proxies.place(s)
    for o in s.objects:
        if o.name.startswith('LIGHT_haze'): o.hide_render=True
cam=c.film_camera(s)
# Use LIGHT's pipeline without emitting grey placeholders to common/lamps.json.
power.WINDOWS={}; bpy.context.view_layer.update(); col=c.coll('LIGHT_LAMPS')
lamps=rig.make_lamps(s,col)
for ob in power.tagged(s):
    power.key_object(ob,power.curve_of(ob))
    for m in ob.data.materials:
        if m: power.patch_material(m)
s.world=bpy.data.worlds.get('LIGHT_sky');rig.settings(s)
s.frame_set(1)
print('calibration',len(s.objects),'objects',len(lamps),'lamps',flush=True)
if preview:
    s.cycles.max_bounces=2; s.cycles.transparent_max_bounces=6
    s.cycles.glossy_bounces=1; s.cycles.use_adaptive_sampling=False
    s.cycles.sample_clamp_indirect=2.25; s.cycles.volume_bounces=0
    s.render.resolution_percentage=30
    s.render.image_settings.compression=4
    s.render.use_motion_blur=False
    s.cycles.samples=4
    c.save('CAMERA','previz.blend')
else: c.save('CAMERA','proof.blend')
