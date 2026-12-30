"""Shoot an original empty-beach insert for the television wall. No external footage.
tools/bl.py script MACHINES seats/MACHINES/homevideo.py"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import shopfloor as sf
from shopfloor import *
from workshop import Kit
begin('HOMEVIDEO','CONC')
s=sf.sc
s.render.resolution_x=768;s.render.resolution_y=576;s.render.resolution_percentage=100
s.render.engine='CYCLES';s.cycles.max_bounces=3;s.cycles.samples=12;s.cycles.use_denoising=True
pf=bpy.context.preferences.addons['cycles'].preferences;pf.compute_device_type='OPTIX';pf.refresh_devices()
for d in pf.devices:d.use=d.type=='OPTIX'
assert any(d.use for d in pf.devices)
s.cycles.device='GPU'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.5
sun=bpy.data.lights.new('Late afternoon','SUN');sun.energy=5.13;sun.color=(1,.766,.522);sun.angle=.033
obj('Late sun',sun,rot=Vector((-.71,-.82,-.24)).to_track_quat('-Z','Y').to_euler())
w=s.world=bpy.data.worlds.new('MACHINES_beach_sky');w.use_nodes=True
nt=w.node_tree
sky=node(nt,'TexCoord').outputs['Normal']
v=node(nt,'SeparateXYZ');connect(nt,v.inputs[0],sky)
alt=mathn(nt,'ABSOLUTE',v.outputs[2])
clr=ramp(nt,alt,[(0.,'efdbab'),(.091,'dfb692'),(.286,'73a9c4'),(.585,'317399')])
cloud=ramp(nt,noise(nt,5.8,5,sky),[(.55,0.),(.66,.61),(.8,.74)])
connect(nt,nt.nodes['Background'].inputs[0],mix(nt,clr,'fcdec1',cloud));nt.nodes['Background'].inputs[1].default_value=1.34
camera=bpy.data.cameras.new('Camcorder');camera.lens=37.
s.camera=obj('Camcorder',camera,loc=(0,-6,2.74),rot=Vector((.029,1,-.103)).to_track_quat('-Z','Y').to_euler())
R=random.Random(708)
sand=aged('Foreshore','d9b688','a88c6f',.87,.0,3.5,.0012)
sea,nt,bs=base('Water','368c9e',.201,.44)
c=node(nt,'TexCoord').outputs['Object']
v=node(nt,'VectorMath',operation='MULTIPLY')
connect(nt,v.inputs[0],c);v.inputs[1].default_value=(.72,3.6,1)
wav=noise(nt,3,3,v.outputs[0]);relief(nt,bs,wav,.053)
connect(nt,bs.inputs['Base Color'],mix(nt,'18536b','4d9d9b',wav))
foam=base('White water','edf3e5',.65)[0]
grass=base('Sea oats','786537',.71)[0]
grass2=base('Dune dry','ccaa64',.75)[0]
plank=aged('Pier','64412b','39291d',.69,.06,6,.001)
mist=base('Headland','817975',.91)[0]
box('Ocean',(0,250,-.23),(650,520,.4),sea)
def beach(x):return 3-.41*x+.2*sin(2*x)+.44*sin(.62*x)
k=Kit()
for j in range(190):
    x=j*.2-19;u=x+.2
    k.add([(x,-12,1.3),(u,-12,1.3),(u,beach(u),-.029),(x,beach(x),-.029)],sand)
    for i in range(4):
        y=i*1.52
        a=beach(x)+y+R.uniform(0,.16)
        b=beach(u)+y+R.uniform(0,.16)
        k.add([(x,a,.001),(u,b,.002),(u,b+R.uniform(.04,.21),.0),(x,a+R.uniform(.03,.25),.005)],foam)
k.emit('Tideline')
for i in range(10):
    x=-39+i*3;y=63+R.uniform(-3,5)
    ball('Headland',(x,y,-.3),(R.uniform(1.7,5.2),R.uniform(4,7),R.uniform(1,5)),mist,None,24)
for i in range(20):
    x=-17+i*.681;y=9.35+i*.181
    cylinder('Piling',(x,y,.35),.072,2.95,plank,n=12)
    box('Pier deck',(x,y,1.25),(.737,1.66,.23),plank,None,.014,(0,0,.26))
    box('Guard rail',(x,y,1.822),(.722,.05,.074),plank,None,.01,(0,0,.26))
for i in range(50):
    x=R.uniform(-5.4,5.4);y=R.uniform(-5.9,-.95)
    if abs(x)<2.48 and R.random()<.88:continue
    k=Kit()
    for j in range(31):
        q=x+R.gauss(0,.104);a=R.uniform(-.6,.52);b=R.uniform(.57,1.53)
        z=(beach(x)-y)/(beach(x)+12)*1.30-.018
        k.add([(q,y,z),(q+.026,y,z),(q+a,y-.17,z+b)],grass if j%2 else grass2)
    k.emit('Beach grass')
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.filepath=str(HERE/'art'/'homevideo.png')
bpy.ops.render.render(write_still=True)
