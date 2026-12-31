"""A2 | Scene-dependent quality. Applied per frame by O1's master.py --final."""
# Inclusive frame ranges / samples / adaptive threshold / minimum / total bounces.
SCHEDULE=[
    (  1,  39, 64,.041,28,10),
    ( 40,  60, 60,.042,24, 8),
    ( 61, 122, 48,.045,20, 8),
    (123, 227, 36,.052,16, 7),
    (228, 259, 29,.059,14, 7),
    (260, 318, 40,.043,20, 8),
    (319, 365, 48,.047,20,10),
    (366, 421, 40,.044,20, 8),
    (422, 456, 48,.045,20, 9),
    (457, 469, 34,.049,16, 8),
    (470, 533, 23,.055,14, 7),
    (534, 539, 36,.043,20, 8),
    (540, 599, 76,.031,32, 8),
    (600, 604, 48,.042,22, 8),
    (605, 641, 24,.056,14, 7),
    (642, 657, 32,.048,16, 8),
    (658, 675, 44,.043,20, 9),
    (676, 720, 72,.036,30,10),
]

def profile(frame):
    return next(x for x in SCHEDULE if x[0]<=frame<=x[1])

def apply(scene,frame,override=None):
    r,c=scene.render,scene.cycles
    _,_,samples,threshold,minimum,bounces=profile(frame)
    c.samples=samples;c.adaptive_min_samples=minimum;c.adaptive_threshold=threshold
    c.use_adaptive_sampling=True;c.use_animated_seed=False;c.seed=7
    c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE'
    c.denoising_prefilter='ACCURATE';c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    c.denoising_quality='HIGH';c.denoising_use_gpu=True
    c.max_bounces=c.transmission_bounces=bounces
    c.glossy_bounces=5;c.diffuse_bounces=1;c.transparent_max_bounces=14
    c.volume_bounces=0;c.caustics_reflective=False;c.caustics_refractive=False
    c.sample_clamp_indirect=8.5;c.sample_clamp_direct=28.
    c.blur_glossy=.19
    c.filter_width=1.34;c.pixel_filter_type='BLACKMAN_HARRIS'
    if override:
        for prop,val in override.items():setattr(c,prop,val)
    return c.samples,c.adaptive_threshold,c.adaptive_min_samples,c.max_bounces

