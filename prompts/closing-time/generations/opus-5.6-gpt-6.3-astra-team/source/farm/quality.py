"""Optional pre= for farm/drive.py. Expects globals bpy and ARGS. Never changes keyframed lighting or lens."""
def configure(scene,params):
    c=scene.cycles
    r=scene.render
    c.use_denoising=True
    c.denoiser='OPENIMAGEDENOISE'
    c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    c.denoising_prefilter='ACCURATE'
    if hasattr(c,'denoising_use_gpu'):c.denoising_use_gpu=True
    c.use_adaptive_sampling=params.get('adaptive','0')!='0'
    c.adaptive_threshold=float(params.get('threshold',.05))
    c.adaptive_min_samples=int(params.get('minimum',4))
    c.samples=int(params.get('samples',48))
    c.seed=int(params.get('seed',42));c.use_animated_seed=params.get('animated','0')=='1'
    c.max_bounces=int(params.get('total',4))
    c.diffuse_bounces=int(params.get('diffuse',1))
    c.glossy_bounces=int(params.get('glossy',2))
    c.transmission_bounces=int(params.get('transmission',4))
    c.transparent_max_bounces=int(params.get('transparent',6))
    c.volume_bounces=int(params.get('volume',0))
    c.caustics_reflective=False;c.caustics_refractive=False
    c.use_light_tree=params.get('tree','1')!='0'
    c.blur_glossy=.6
    c.sample_clamp_direct=float(params.get('direct',0))
    c.sample_clamp_indirect=float(params.get('indirect',4))
    r.image_settings.compression=int(params.get('compression',12))
    r.use_motion_blur=params.get('mb','1')!='0'
    r.motion_blur_shutter=.5
    r.use_persistent_data=True
    return c
if __name__=='pre':
    scene=bpy.context.scene
    cfg=configure(scene,ARGS)
    if 'tree' in ARGS and scene.animation_data and scene.animation_data.action:
        # LIGHT keys this on the scene. Keep explicit comparison overrides through shutter subframes.
        key=scene.animation_data.action.fcurve_ensure_for_datablock(scene,'cycles.use_light_tree')
        key.mute=True
        cfg.use_light_tree=ARGS['tree']!='0'
    elif 'tree_from' in ARGS and scene.animation_data and scene.animation_data.action:
        track=scene.animation_data.action.fcurve_ensure_for_datablock(scene,'cycles.use_light_tree')
        track.mute=False
        track.keyframe_points.clear()
        for t,on in [(1,1),(int(ARGS['tree_from']),0)]:
            track.keyframe_points.insert(t,on).interpolation='CONSTANT'
        track.update()
        cfg.use_light_tree=scene.frame_current<int(ARGS['tree_from'])
    if ARGS.get('final')=='1':
        def audit_frame(scene,*_):
            c=scene.cycles
            expected=ARGS['tree']!='0' if 'tree' in ARGS else scene.frame_current<int(ARGS.get('tree_from',99999))
            assert c.use_light_tree==expected,'animated light tree changed'
            assert c.samples==int(ARGS['samples']),'animated sample count changed'
            assert c.use_adaptive_sampling==(ARGS.get('adaptive','0')!='0'),'animated adaptive sampling changed'
            print('PRE FRAME',scene.frame_current,'samples',c.samples,'tree',int(c.use_light_tree),'adaptive',int(c.use_adaptive_sampling),'mb',scene.render.motion_blur_shutter,flush=True)
        bpy.app.handlers.render_pre.append(audit_frame)
    if ARGS.get('separate_air')=='1':
        for item in ('LIGHT_haze','LIGHT_moon_air'):
            obj=bpy.data.objects.get(item)
            if obj:obj.hide_render=True
    print('PRE',cfg.samples,cfg.adaptive_threshold,cfg.max_bounces,cfg.diffuse_bounces,cfg.denoising_input_passes,cfg.denoising_prefilter,flush=True)
