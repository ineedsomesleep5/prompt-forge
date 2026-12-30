# stand-in lights for looking at the building alone. ARGS: dark=1 only moon; exp=EV
import bpy,sys,math; sys.path[:0]=[r"{{FOLDER}}/common"]; import ct
from mathutils import Vector
s=bpy.context.scene; w=bpy.data.worlds.new("w"); s.world=w; w.use_nodes=True; b=w.node_tree.nodes["Background"]; b.inputs[0].default_value=(.25,.42,.9,1); b.inputs[1].default_value=.05
L=bpy.data.collections.new("TESTL"); s.collection.children.link(L)
def area(n,x,y,z,sx,sy,p,c=(1,.93,.80)):
    d=bpy.data.lights.new(n,"AREA"); d.shape="RECTANGLE"; d.size,d.size_y=sx,sy; d.energy=p; d.color=c; o=bpy.data.objects.new(n,d); o.location=(x,y,z); L.objects.link(o); o.visible_camera=False; return o
sun=bpy.data.lights.new("moon","SUN"); sun.energy=.9; sun.angle=.009; sun.color=(.62,.76,1); o=bpy.data.objects.new("moon",sun); o.rotation_mode="QUATERNION"; o.rotation_quaternion=Vector(ct.MOON_DIR).to_track_quat("Z","Y"); L.objects.link(o)
if ARGS.get("dark")!="1":
    import random; r=random.Random(2)
    for k,(x,a,c) in ct.BANKS.items():
        col=r.choice([(1,.95,.82),(.92,1,.86),(1,.88,.80)])
        if k[0]=="F": area(k,x,0,9.0,.3,9,60,col); continue
        if k=="COURT":
            for q in range(4): an=q*math.pi/2+.78; area(k+str(q),-1.5+7.3*math.cos(an),7.3*math.sin(an),9.3,.4,.4,90,(.8,.93,1))
            for y in (-7.4,7.4): area(k+"s",-1.5,y,4.1,.6,.6,25,(1,.8,.6))
            continue
        area(k,x,0,9.02,.12,6.3,190,col)
        if k!="WEST":
            for y in (-4.8,4.8): area(k+"s",x,y,4.12,1.1,.5,26,(1,.82,.58))
        else: area(k+"g",-15.5,0,4.0,1,2,40)
    for nm,(t,sd,x0,x1) in ct.STORES.items():
        c={"RECORD":(1,.2,.7),"TV":(.3,.5,1),"ARCADE":(.5,.25,1),"FASHION":(1,.7,.5)}.get(nm,(1,.75,.5)); o=area(nm,(x0+x1)/2,sd*7.4,2.6,x1-x0-.6,1.6,34 if nm in("RECORD","TV","ARCADE","FASHION") else 7,c); o.rotation_euler=(sd*-.7,0,0)
c=s.cycles; c.max_bounces=6; c.diffuse_bounces=2; c.glossy_bounces=3; c.transparent_max_bounces=10; c.transmission_bounces=3; c.sample_clamp_indirect=4; c.caustics_reflective=False; c.caustics_refractive=False; c.use_light_tree=True
s.view_settings.view_transform="AgX"; s.view_settings.look="AgX - Medium High Contrast"; s.view_settings.exposure=float(ARGS.get("exp","1.2"))
c=[o for o in s.objects if o.type=="CAMERA"]
if ARGS.get("at"):
    v=[float(q) for q in ARGS["at"].split(",")]; cd=bpy.data.cameras.new("T"); o=bpy.data.objects.new("T",cd); s.collection.objects.link(o); o.location=v[:3]; o.rotation_mode="QUATERNION"; o.rotation_quaternion=(Vector(v[3:6])-Vector(v[:3])).to_track_quat("-Z","Y"); cd.lens=v[6] if len(v)>6 else 28; cd.sensor_width=36; s.camera=o
elif not c: ct.film_camera(s)
if ARGS.get("nodof")=="1": s.camera.data.dof.use_dof=False
