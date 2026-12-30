"""Check the projected directory arrow against emitted light attempts and printed timing."""
from check import *
from scipy.spatial.transform import Rotation
from PIL import Image
def read(path):return json.loads(path.read_bytes())
def main(folder):
    qc=SOUND/'qc'
    q=read(qc/'last_build.json')
    frozen=BASE.parents[1]/q['assembly']
    log=read(qc/'placement.json')
    row=next((r for r in log if r['id']=='FOOD_ARROW'),None)
    cam=read(frozen/'camera.json')
    lamp=next(l for l in read(frozen/'lamps.json') if l['name']=='SHELL_FOODCOURT_ARROW')
    idx=sorted({f for f in lamp['hits'] if f<lamp['on']})
    rows=[]
    for f in range(min(idx)-2,max(idx)+5):
        im=folder/f'f{f:04d}.png'
        if not im.exists():continue
        with Image.open(im) as img:a=np.asarray(img.convert('L'))
        h,w=a.shape;pose=cam['frames'][f-1]
        u,v,z=Rotation.from_quat(np.roll(pose['quat'],-1)).inv().apply(np.subtract(lamp['pos'],pose['pos']))
        if z>=0:continue
        s=pose['lens']*w/(cam['sensor']*-z)
        x,y=round(w/2+u*s),round(h/2-v*s)
        rx,ry=round(s*.55),round(s*.136)
        if x<rx or x>=w-rx or y<ry or y>=h-ry:continue
        field=a[y-ry:y+ry+1,x-rx:x+rx+1]
        average=float(field.mean())
        jump=average-rows[-1]['mean'] if rows and rows[-1]['frame']==f-1 else None
        rows.append(dict(frame=f,expected_pulse=f in idx,x=x,y=y,mean=round(average,2),
            rise=round(jump,2) if jump is not None else None,
            estimated_contact_frame=round(f+row['onset_ms']*ct.FPS/1000,3) if f in idx and row else None))
    if rows:
        savecsv('arrow_'+q['version']+'.csv',rows)
        print('Projected sign light',[(r['frame'],r['mean'],r['rise']) for r in rows if r['expected_pulse']])
        print('Dedicated sound cue',row is not None)
if __name__=='__main__':main(Path(sys.argv[1]))
