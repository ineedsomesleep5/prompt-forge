"""Used by tools/bl.py render via pre=seats/MACHINES/test_pre.py with common camera, optional real rig."""
import bpy, sys, math
from mathutils import Vector
sys.path.insert(0,r'{{FOLDER}}/common')
import ct,power
s=bpy.context.scene
if ARGS.get('candidate')=='1':
    import json
    from pathlib import Path
    fn=Path(ct.COMMON).parent/'seats'/'CAMERA'/'out'/'candidate.json'
    test=json.loads(fn.read_text(encoding='utf-8-sig'))
    print('CAMERA candidate',test['version'])
    original=ct.load
    try:
        ct.load=lambda name:test if name=='camera.json' else original(name)
        cam=ct.film_camera(s)
    finally:ct.load=original
else:cam=ct.film_camera(s)
for owner in ARGS.get('include','').split(','):
    if owner:ct.append(ct.out('MACHINES',owner+'.blend'),owner.upper())
s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=2
s.cycles.transparent_max_bounces=8;s.cycles.sample_clamp_indirect=6
s.render.use_motion_blur=True
s.render.motion_blur_shutter=.5
s.view_settings.look='AgX - Medium High Contrast'
if ARGS.get('rig')=='1':
    ct.append(ct.out('LIGHT','light.blend'),'LIGHT')
    if 'shell' in ARGS:
        cname=ARGS['shell']
        ct.append(ct.out('SHELL', cname+'.blend'),cname.upper())
        for owner,proxy in [('CLOCK','GREY_clock'),('ESC','GREY_escalators'),('SMALL','GREY_small'),('RIDE','GREY_small'),('SCREENS','GREY_shops')]:
            if owner in bpy.data.collections and proxy in bpy.data.objects:bpy.data.objects[proxy].hide_render=True
    if ARGS.get('food')=='1':
        ct.append(ct.out('TABLE','food.blend'),'FOOD')
    if ARGS.get('arcade')=='1':
        for group in ('SHOPS.CONC.ARCADE','SHOPS.CONC.SIGNS'):
            ct.append(ct.out('SHOPS','shops.blend'),group)
    if ARGS.get('shops')=='1':
        ct.append(ct.out('SHOPS','shops.blend'),'SHOPS')
        for o in list(bpy.data.objects):
            if o.name.startswith('GREY_store_'):bpy.data.objects.remove(o,do_unlink=True)
    if ARGS.get('nearshops')=='1':
        for root in ['SHELL','SHOPS']:
            if root not in bpy.data.collections:continue
            for coll in list(bpy.data.collections[root].children):
                if coll.name.split('.')[-1] not in ('CONC','UPPER','ESC'):
                    bpy.data.collections[root].children.unlink(coll)
    if ARGS.get('foodonly')=='1':
        for name,zones in [('SHELL',('FOOD','UPPER','CONC')),('SMALL',('FOOD',))]:
            g=bpy.data.collections.get(name)
            if g is not None:
                for c in list(g.children):
                    if c.name.split('.')[-1] not in zones:g.children.unlink(c)
    import rig
    bpy.context.view_layer.update()
    rig.make_lamps(s,ct.coll('LIGHT_LAMPS'))
    for o in power.tagged(s):
        power.key_object(o,power.curve_of(o))
        for sl in o.material_slots:power.patch_material(sl.material)
    if 'LIGHT_sky' in bpy.data.worlds:s.world=bpy.data.worlds['LIGHT_sky']
    rig.settings(s)
    s.cycles.samples=int(ARGS.get('samples',16))
    if ARGS.get('preview')=='1':
        s.cycles.max_bounces=3
        s.render.use_motion_blur=False
        s.render.image_settings.compression=2
else:
    for o in power.tagged(s):
        power.key_object(o,power.curve_of(o))
        for sl in o.material_slots:power.patch_material(sl.material)
    w=s.world=bpy.data.worlds.new('MACHINES_lookdev')
    w.use_nodes=True
    w.node_tree.nodes.get('Background').inputs[0].default_value=(.046,.064,.094,1)
    def light(kind,loc,tar,energy,col,size):
        d=bpy.data.lights.new(kind,kind)
        o=bpy.data.objects.new(kind,d);s.collection.objects.link(o)
        o.location=loc
        o.rotation_euler=(Vector(tar)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
        d.energy=energy;d.color=col
        if kind=='SUN':d.angle=size
        else:d.size=size
    light('SUN',ct.MOON_DIR,(0,0,0),float(ARGS.get('sun','1.74')),(.66,.807,1.),.024)
    light('AREA',(-2,2.5,5.6),ct.CLOCK,23,(.68,.79,1),2.8)
    if 'CLOCK' not in bpy.data.collections:
        for x,y,z in ((28.5,-1.75,4.6),(34,2,8.7),(40.5,-.5,8.8),(22,3,4),(13.6,5,3.65),(18,-4,4.2)):
            light('AREA',(x,y,z),(x+1,y,0.),160,(1,.85,.675),3.6)
    if 'straight' in ARGS:
        cam.animation_data_clear();cam.data.animation_data_clear();cam.location=(-2.3,.001,3.4)
        cam.rotation_quaternion=(Vector(ct.CLOCK)-cam.location).to_track_quat('-Z','Y')
        cam.data.lens=42;cam.data.dof.use_dof=False
s.frame_set(1)
print('CAMERA',cam.location,cam.data.lens,cam.data.dof.focus_distance,flush=True)
if ARGS.get('albedo')=='1':
    s.render.use_motion_blur=False;cam.data.dof.use_dof=False
    s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0
    for mat in bpy.data.materials:
        if not mat.node_tree:continue
        nt=mat.node_tree
        bs=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
        final=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),None)
        if not bs or not final:continue
        if any(n.type=='BSDF_TRANSPARENT' for n in nt.nodes) and 'Vermilion' not in mat.name:
            tr=nt.nodes.new('ShaderNodeBsdfTransparent')
            nt.links.new(tr.outputs[0],final.inputs[0]);continue
        em=nt.nodes.new('ShaderNodeEmission')
        c=bs.inputs['Base Color']
        if c.is_linked:nt.links.new(c.links[0].from_socket,em.inputs[0])
        else:em.inputs[0].default_value=c.default_value
        nt.links.new(em.outputs[0],final.inputs[0]);mat.cycles.emission_sampling='NONE'
