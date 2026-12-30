"""A material and transport stress test. Never appended to a film master."""
import bpy, numpy as np, random, math, sys
from mathutils import Vector
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'common'))
import ct
s=ct.reset()
ct.film_camera(s,1.8)
s.render.use_motion_blur=True
s.render.motion_blur_shutter=.5
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.75
s.world=bpy.data.worlds.new('TEST_world')
s.world.color=(.003,.004,.008)
rng=random.Random(143)
mix=rng.uniform
root=ct.coll('TEST')
def col(group):return ct.coll('TEST.'+group,root)
def mat(name,c,rough=.6,metal=0,emit=0,bump=0,transmit=0):
    m=bpy.data.materials.new('TEST_'+name)
    if not m.node_tree: m.use_nodes=True
    nt=m.node_tree;b=nt.nodes.get('Principled BSDF')
    for k,v in [('Base Color',(*c,1)),('Roughness',rough),('Metallic',metal),('Emission Color',(*c,1)),('Emission Strength',emit),('Transmission Weight',transmit)]:
        b.inputs[k].default_value=v
    if emit:m.cycles.emission_sampling='NONE'
    if bump:
        n=nt.nodes.new('ShaderNodeTexNoise')
        uv=nt.nodes.new('ShaderNodeTexCoord')
        nt.links.new(uv.outputs['Object'],n.inputs['Vector'])
        n.inputs['Scale'].default_value=bump;n.inputs['Detail'].default_value=3
        b1=nt.nodes.new('ShaderNodeBump')
        b1.inputs['Strength'].default_value=.15;b1.inputs['Distance'].default_value=.006
        nt.links.new(n.outputs['Fac'],b1.inputs['Height']);nt.links.new(b1.outputs['Normal'],b.inputs['Normal'])
    return m
def box(pos,span,m,group='base'):
    return ct.box('TEST_'+group,*[(p-d*.5,p+d*.5) for p,d in zip(pos,span)],col(group),m)
floor=mat('floor',(.38,.31,.23),.41,bump=4)
wall=mat('wall',(.35,.26,.22),.73,bump=13)
oak=mat('wood',(.21,.092,.038),.35,bump=33)
brass=mat('brass',(.49,.26,.089),.28,.85,bump=25)
teal=mat('metal',(.023,.097,.084),.34,.4)
dust=mat('dust',(.48,.42,.31),.81)
wet=mat('wet',(.02,.02,.019),.035,bump=.8)
glass=mat('glass',(.94,.995,.98),.025,transmit=1)
thin=mat('thin',(.96,.97,1),.05,1)
nt=thin.node_tree
tr=nt.nodes.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.95,.98,.96,1)
mx=nt.nodes.new('ShaderNodeMixShader')
fr=nt.nodes.new('ShaderNodeFresnel');fr.inputs[0].default_value=1.5
for pin,pout in [(mx.inputs[0],fr.outputs[0]),(mx.inputs[1],tr.outputs[0]),(mx.inputs[2],nt.nodes['Principled BSDF'].outputs[0]),(nt.nodes['Material Output'].inputs['Surface'],mx.outputs[0])]:nt.links.new(pout,pin)
a,b=ct.WEST_X[0],ct.FOOD_X[1]
mid=(a+b)*.5;run=b-a+1
w=ct.STORE_Y;u=ct.VOID_Y;h=ct.CEIL;z=ct.Z1
box((mid,0,-.2),(run,2*w+6,.4),floor)
box((mid,0,h+.1),(run,2*w+6,.2),wall)
for x in (a,b):box((x,0,h/2),(.1,2*w+6,h),wall)
for side in [-1,1]:
    box((mid,side*(w+3),h/2),(run,.1,h),wall)
    box((mid,side*(w+3+u)/2,z-.2),(run,w+3-u,.4),wall)
    box((mid,side*u,z+1.08),(run,.12,.105),oak)
    for x in np.arange(a,b,.45):
        box((x,side*u,z+.54),(.034,.034,1.08),brass)
    for x in np.arange(a+1,b,2.0):
        for level in (0,z):
            box((x,side*(w+.02),level+1.75),(1.99,.005,3.5),thin,'glass')
            box((x-.99,side*w,level+1.75),(.052,.09,3.5),teal)
            for i in range(6):
                box((x,side*(w+1.2),level+.07+i*.52),(1.88,.65,.042),oak)
                for j in range(5):
                    box((x-.8+.33*j,side*(w+1.19),level+.26+i*.52),(.31,.28,mix(.21,.45)),rng.choice((wall,teal,brass,oak)))
        box((x-1,side*(w-.4),3.88),(1.96,.8,.65),teal)
    for x in np.arange(a+3,b,6.0):
        box((x,side*(u+.22),z/2),(.44,.44,z),wall)
        box((x,side*(u+.22),.12),(.48,.48,.24),brass)
for x in np.arange(a,b,.9):box((x,0,.00005),(.01,2*w,.0001),brass)
for x in np.arange(a+1,b,5.5):
    bpy.ops.mesh.primitive_cylinder_add(vertices=45,radius=1,depth=.0005,location=(x,mix(-1.9,1.9),.0004))
    o=bpy.context.object;o.name='TEST_water';o.scale=(mix(1.2,2.8),mix(.82,2.6),1);o.data.materials.append(wet)
colors=[(.88,1,.82),(.95,.68,.52),(.61,.74,1),(.055,.46,1),(.99,.024,.12)]
lamps=[mat('bulb'+str(j),c,.25,emit=11) for j,c in enumerate(colors)]
def source(p,aim,sz,c,power):
    d=bpy.data.lights.new('TEST_light','AREA');d.shape='RECTANGLE';d.size,d.size_y=sz
    d.energy=power;d.color=colors[c]
    o=bpy.data.objects.new(d.name,d);col('lights').objects.link(o)
    o.location=p;o.rotation_euler=Vector(aim).to_track_quat('-Z','Y').to_euler()
for i,x in enumerate(np.linspace(ct.WEST_X[1],ct.FOOD_X[0]+3,12)):
    c=i%3
    box((x,0,h-.13),(1.8,.24,.06),lamps[c])
    source((x,0,h-.2),(0,0,-1),(1.8,.24),c,210)
    for side in [-1,1]:
        c=(side+i)%2+3
        box((x,side*(w-.95),3.13),(.088,1.3,.28),lamps[c])
        source((x,side*(w-1.08),2.87),(0,-side,-.8),(.86,.26),c,38)
        box((x+.8,side*(w+.45),2.91),(1.1,.09,.078),lamps[1])
        source((x+.8,side*(w+.42),2.8),(0,-side,-.8),(1.4,.42),1,63)
# Metal dial surrogate and etched fine ticks behind glass, through the rough film camera.
cx=-ct.CLOCK_HALF;cz=ct.CLOCK[2];r=ct.DIAL_R
def disc(rad,x,m):
    bpy.ops.mesh.primitive_cylinder_add(vertices=120,radius=rad,depth=.012,location=(x,0,cz),rotation=(0,math.pi/2,0))
    d=bpy.context.object;d.data.materials.append(m);d.name='TEST_disc'
disc(r+.032,cx+.032,brass);disc(r,cx+.023,wall);disc(r-.005,cx-.024,glass)
for i in range(60):
    ang=math.tau*i/60
    d=box((cx+.01,-math.sin(ang)*(r-.045),cz+math.cos(ang)*(r-.045)),(.005,.006,.055 if i%5==0 else .022),teal)
    for v in d.data.vertices:
        y,zv=v.co.y+math.sin(ang)*(r-.045),v.co.z-cz-math.cos(ang)*(r-.045)
        v.co.y+=y*(math.cos(ang)-1)-zv*math.sin(ang)
        v.co.z+=y*math.sin(ang)+zv*(math.cos(ang)-1)
box((cx-.003,0,cz+.15),(.012,.008,.33),brass)
# Batched fine geometry, no alpha lookups.
def chips(group,n,macro=False):
    verts=[]; faces=[]
    for i in range(n):
        if macro:
            x,y,t=cx-.011,mix(-r*.8,r*.8),cz+mix(-.31,.31);size=mix(.0001,.0015)
        else:x,y,t=mix(a,b),mix(-w,w),.002;size=mix(.0003,.006)
        k=len(verts);verts.extend([(x-size,y-size,t),(x,y+size,t+size),(x+size,y,t),(x,y,t+size*2)])
        faces.extend([(k,k+1,k+2),(k,k+2,k+3),(k+2,k+1,k+3),(k,k+3,k+1)])
    me=bpy.data.meshes.new('TEST_grains');me.from_pydata(verts,[],faces);me.materials.append(dust)
    o=bpy.data.objects.new('TEST_grains',me);col(group).objects.link(o)
chips('dust',90000);chips('dust',9000,True)
# Cheap, local and global haze variants. Disabled by default.
vm=bpy.data.materials.new('TEST_haze');vm.use_nodes=True
n=vm.node_tree;n.nodes.remove(n.nodes.get('Principled BSDF'))
v=n.nodes.new('ShaderNodeVolumeScatter');v.inputs['Density'].default_value=.003;v.inputs['Anisotropy'].default_value=.23
n.links.new(v.outputs[0],n.nodes['Material Output'].inputs['Volume'])
box((mid,0,h/2),(run,2*w+4,h+.4),vm,'fog')
box((ct.COURT_C[0],0,h/2),(6,4,h),vm,'shaft')
for g in ['fog','shaft']:col(g).hide_render=True
s.cycles.use_light_tree=True
s.cycles.samples=48
s.cycles.max_bounces=4
s.frame_set(ct.f(33))
print('SCENE',len(s.objects),'objects',len(bpy.data.lights),'lights',sum(len(m.polygons) for m in bpy.data.meshes),'faces')
ct.save('RENDER','fixture.blend')
