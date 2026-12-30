"""In-frame dynamic clearance of the cup, synchronized belt travel and tread travel over both transitions."""
import bpy,sys,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import drive_chain as d
import ct,math
sc=bpy.context.scene
cup=bpy.data.objects['MACHINES_ESC_Eastlight crushed']
verts=np.empty(3*len(cup.data.vertices),np.float32)
cup.data.vertices.foreach_get('co',verts)
base=verts.reshape(-1,3)
print('cup mesh vertex count',len(base))
belts=[]
for o in bpy.context.scene.objects:
    if 'Haul rail' in o.name:
        mat=o.data.materials[0];values=[n for n in mat.node_tree.nodes if n.type=='VALUE']
        if values:belts.append((o,values[0].outputs[0]))
print('Belts',len(belts))
assert len(belts)==4
steps={o:[o.matrix_local.translation] for o in sc.objects if o.type=='MESH' and o.data.name.startswith('MACHINES_ESC_Pressure die casting')}
print('Physical steps',len(steps))
minima=[];rail=[];links=[];bad=[];release={}
for f in range(d.begin-3,ct.f(35)+1):
    sc.frame_set(f)
    if d.slip<=f<=d.run+1:
        step=cup.parent
        release[f]=step.location.x
    # The cup lives on one tread and must not slip sideways onto the brush or the neighbouring riser.
    M=cup.matrix_local
    v=np.einsum('ij,kj->ki',np.array(M.to_3x3()),base)+np.array(M.translation)
    minima.append([f,min(v[:,2]),max(abs(v[:,1])),max(abs(v[:,0]))])
    for o,source in belts:
        drift=abs(abs(source.default_value)-d.motion(f))
        rail.append((drift,f,o.name))
    for s in [-1,1]:
        obs=sorted((o.location.x,o.location.z,o.name) for o in steps if o.location.y*s<0 and o.scale.x>.95 and ct.ESC_X0-.236<=o.location.x<=ct.ESC_X1+.236)
        if len(obs)<28:bad.append((f,s,'missing step',len(obs)))
        for a,b in zip(obs,obs[1:]):
            err=abs(math.hypot(b[0]-a[0],b[1]-a[1])-d.pitch)
            links.append((err,f,s,a[2],b[2]))
            if err>.005:bad.append((f,s,'link deviation',err))
        for x,z,n in [obs[0],obs[-1]]:
            if abs(z-(.01+(ct.Z1 if x>ct.ESC_X1-.45 else 0)))>.002:bad.append((f,s,n,x,z))
v=np.array(minima)
print('Cup lowest and highest separation (m)',v[:,1].min(),v[:,1].max(),'max lateral/longitudinal occupancy',v[:,2:].max(axis=0))
print('Worst belt error',max(rail),'worst link error',max(links),'checks',len(links))
print('Bad cases',len(bad),bad[:6])
assert v[:,1].min()>-.002 and v[:,1].max()<.026
assert v[:,2].max()<.42 and v[:,3].max()<.155
assert max(rail)[0]<.002
assert all(release[i]>release[i+1] for i in range(d.slip,d.run))
assert release[d.run+1]>release[d.run]
# The sixth step is on the constant slope, so convert X back to distance along the track.
step_delta=(release[d.slip]-release[d.slip+1])/math.cos(d.theta)
print('Measured first frame rollback, mm',step_delta*1000,'trough',min(release,key=release.get))
assert step_delta>.005
assert not bad
