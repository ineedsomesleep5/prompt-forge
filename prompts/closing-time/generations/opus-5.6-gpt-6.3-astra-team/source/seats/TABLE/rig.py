"""Look-test room: NOT for the film. Simple mall with the right light positions, only to judge the hero set."""
import sys,os; sys.path.insert(0,r"{{FOLDER}}/seats/TABLE")
from herolib import *
def em(name,c,s,bank=None):
    m=Mat(name); e=m.n('Emission'); e.inputs[0].default_value=c; e.inputs[1].default_value=s
    if bank:
        d=ct.f(ct.BANKS[bank][2]);
        for fr,v in ((1,s),(d-1,s),(d,0)): e.inputs[1].default_value=v; e.inputs[1].keyframe_insert('default_value',frame=fr)
        for lay in m.nt.animation_data.action.layers:
            for st in lay.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for k in fc.keyframe_points: k.interpolation='CONSTANT'
    return m.done(e)
def flat(name,c,r=.8):
    m=Mat(name); return m.done(m.bsdf(Base_Color=c,Roughness=r))
def view_cam(view):
    P=VIEWS[view]; cd=bpy.data.cameras.new('R_cam'); o=bpy.data.objects.new('R_cam',cd); bpy.context.scene.collection.objects.link(o); o.location=P[0]; o.rotation_euler=(Vector(P[1])-Vector(P[0])).to_track_quat('-Z','Y').to_euler(); cd.lens=P[2]; cd.dof.use_dof=True; cd.dof.focus_distance=P[3]; cd.dof.aperture_fstop=P[4]; cd.clip_start=.01; return o
VIEWS={'final':((51.72,-1.185,5.709),(51.42,-1.203,5.634),29,.205,2.8),'side':((51.80,-1.62,5.70),(51.5,-1.18,5.585),40,.47,4),'top':((51.95,-1.35,6.0),(51.48,-1.19,5.55),35,.62,5.6),'steam':((52.15,-1.16,5.76),(51.5,-1.2,5.70),36,.66,2.8),'dust':((51.80,-1.42,5.63),(51.60,-1.30,5.54),60,.245,8),'pend':((52.6,-1.7,6.1),(51.3,-1.2,6.7),50,1.5,4)}
def rig(view='final'):
    sc=bpy.context.scene; C=ct.coll('RIG'); w=flat('R_wall',lin('B79C86')); fl=flat('R_floor',lin('6E655A'),.35); dk=flat('R_dark',lin('2A2622'))
    B=ct.box; B('fl',(41.5,65.5),(-12,12),(4.7,4.8),C,fl); B('fl0',(-20,41.5),(-6,6),(-.1,0),C,fl)
    for s in (-1,1): B('gal%d'%s,(7.5,41.5),(s*3.6,s*7),(4.2,4.8),C,w); B('up%d'%s,(7.5,41.5),(s*7,s*7.1),(4.8,9.4),C,dk); B('lo%d'%s,(7.5,41.5),(s*6,s*6.1),(0,4.2),C,dk); B('hw%d'%s,(41.4,41.6),(s*7,s*12),(4.8,9.8),C,w); B('sd%d'%s,(41.5,65.5),(s*12,s*12.1),(4.8,10),C,dk)
    B('ceil',(7.5,41.5),(-7,7),(9.4,9.5),C,w); B('end',(-20.6,-20.5),(-8,8),(0,9.6),C,dk); B('hdr',(41.4,41.6),(-7,7),(9.4,9.8),C,w)
    r=np.random.default_rng(5); tc=[(.95,1,.93,1),(1,.93,.86,1),(.9,1,.95,1)]
    for b,(x,_,_) in ct.BANKS.items():
        ys=np.arange(-3,3.1,1.25)
        for k,y in enumerate(ys):
            if r.random()<.25: continue
            m=em(f'R_{b}{k}',tc[r.integers(3)],14,b); z=9.1 if b[0]!='F' else 8.5
            B(f'tb{b}{k}',(x-.02,x+.02),(y,y+1.15),(z,z+.04),C,m)
    for k,(x0,x1,s,c) in enumerate(((9,15,-1,(1,.2,.7,1)),(12,19,1,(.2,.5,1,1)),(18.4,24.4,-1,(1,.75,.5,1)),(22,29,1,(.5,.25,1,1)))):
        B(f'sg{k}',(x0,x1),(s*5.95,s*5.99),(1,2.8),C,em(f'R_s{k}',c,3.0,ct.bank_at((x0+x1)/2)))
    for k in range(8):
        y=(-1)**k*11.9; x=44+2.6*k; B(f'mb{k}',(x,x+2),(y-.03,y),(7.2,7.9),C,em(f'R_m{k}',(1,.85,.65,1),1.6,'F2'))
    pl=bpy.data.lights.new('R_pend','POINT'); pl.color=(1,.70,.42); pl.energy=9; pl.shadow_soft_size=.028; o=bpy.data.objects.new('R_pend',pl); o.location=(ct.PENDANT[0]-(.22 if ct.PENDANT[0]>51.4 else 0),ct.PENDANT[1],ct.PENDANT[2]+.012); C.objects.link(o)
    bpy.data.objects['TABLE_bulb'].visible_shadow=False
    W=bpy.data.worlds.new('R_w'); sc.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.30,.42,.62,1); W.node_tree.nodes['Background'].inputs[1].default_value=.018
    sun=bpy.data.lights.new('R_moon','SUN'); sun.color=(.72,.84,1); sun.energy=.05; sun.angle=.03; o=bpy.data.objects.new('R_moon',sun); o.rotation_euler=Vector(ct.MOON_DIR).to_track_quat('Z','Y').to_euler(); C.objects.link(o)
    ct.film_camera(sc)
    if view!='film': sc.camera=view_cam(view)
    sc.cycles.max_bounces=8; sc.cycles.transparent_max_bounces=24; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.02; sc.cycles.sample_clamp_indirect=6; sc.render.use_motion_blur=True
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=1.0; sc.render.film_transparent=False
from mathutils import Vector
A=globals().get('ARGS',{})
rig(A.get('view','final'))
if A.get('ev'): bpy.context.scene.view_settings.exposure=float(A['ev'])
