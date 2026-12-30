"""Conservative camera motion mask. Uses only CAMERA's frozen transforms, not image interpolation."""
from imaging import *
from scipy.spatial.transform import Rotation
def velocities(path):
    data=json.loads(path.read_text('utf-8-sig'));rows=data['frames'];sensor=data['sensor'];out={}
    u,v=np.meshgrid(np.linspace(-.43,.43,9)*WIDTH,np.linspace(-.43,.43,5)*HEIGHT)
    pixel=np.c_[u.ravel(),v.ravel()]
    def rot(row):return Rotation.from_quat(np.roll(row['quat'],-1)).as_matrix()
    for i,row in enumerate(rows[1:],1):
        prev=rows[i-1];a=rot(prev);b=rot(row)
        # Static scene from just inside the near shop glass to the far end of the concourse.
        dist=np.array([2,4,8,16,32,max(row['focus'],.2)])[:,None,None]
        z=-np.ones((len(pixel),1))
        points=np.c_[pixel*(sensor/(WIDTH*prev['lens'])),z][None,:,:]*dist
        xyz=(points@a.T+np.array(prev['pos'])-np.array(row['pos']))@b
        new=(xyz[...,:2]/-xyz[...,2:3])*(WIDTH*row['lens']/sensor)
        vel=np.linalg.norm(new-pixel[None,:,:],axis=2)
        q=np.percentile(vel,[5,25,50,90])
        out[int(row['f'])]=[round(float(x),3) for x in q]
    return out
if __name__=='__main__':
    data=velocities(local(sys.argv[1])/'camera.json')
    mask=[i for i in data if min(data.get(k,[0,0])[1] for k in (i-1,i,i+1))>15]
    print('FAST',len(mask),spans(mask),'f345',data[345])
    jsonfile(local(sys.argv[2]),{'measures':'q05, q25, q50, q90 pixels per frame, 9 x 5 rays at 2/4/8/16/32m and subject depth','frames':data,'fast':mask})
