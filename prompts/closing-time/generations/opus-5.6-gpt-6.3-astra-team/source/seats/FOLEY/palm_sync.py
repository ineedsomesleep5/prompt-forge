"""Measure first pink/green emission in projected lamp-centre patches on the pinned preview."""
from check import *
from scipy.spatial.transform import Rotation
from PIL import Image
def run(folder):
    read=lambda p:json.loads(p.read_bytes())
    qc=SOUND/'qc'
    candidate=sys.argv[sys.argv.index('--candidate')+1] if '--candidate' in sys.argv else None
    if candidate:assert candidate.isalnum() and candidate.startswith('v6')
    q=read(qc/(candidate+'.json' if candidate else 'last_build.json'))
    frozen=BASE.parents[1]/q['assembly']
    cam=read(frozen/'camera.json')
    lamps=read(frozen/'lamps.json')
    delay={r['id']:r['onset_ms'] for r in read(qc/(q['version']+'_placement.json')) if r['priority']}
    rows=[]
    for lamp in lamps:
        k=lamp['ev']
        if k!='PALM' and not k.startswith('FROND_'):continue
        f0=min(lamp['hits'])
        areas=[]
        for f in range(f0-2,f0+3):
            p=folder/f'f{f:04d}.png'
            if not p.is_file():break
            with Image.open(p) as im:a=np.array(im.convert('RGB'),dtype=np.float32)
            h,w=a.shape[:2]
            c=cam['frames'][f-1]
            u,v,z=Rotation.from_quat(np.roll(c['quat'],-1)).inv().apply(np.subtract(lamp['pos'],c['pos']))
            s=c['lens']/cam['sensor']*w/-z
            x,y=round(w/2+u*s),round(h/2-v*s)
            size=round(s*(.24 if k!='PALM' else .32))
            if k=='FROND_01':
                # At switch-on the centre misses the frame. Only the tip is
                # visible at the extreme right of the picture in the preview.
                x,y,size=w-1,round(h*.375),round(w*.086)
            if z>=0 or x+size<0 or y+size<0 or x-size>=w or y-size>=h:break
            r,g,b=a[max(0,y-size):y+size+1,max(0,x-size):x+size+1].transpose(2,0,1)
            if k=='PALM':mask=(r-g>43)&(r>112)&(b-g>5)
            else:mask=(g-r>24)&(g>95)&(g-b>32)
            areas.append(int(np.sum(mask)))
        if len(areas)!=5:continue
        rows.append(dict(id=k,frame=f0,counts='/'.join(str(n) for n in areas),change=areas[2]-areas[1],audio_ms=delay.get(k)))
    if rows:
        print([(r['id'],r['frame'],r['counts'],r['audio_ms'])for r in rows])
        savecsv('palm_'+q['version']+'_'+folder.name+'.csv',rows)
if __name__=='__main__':run(Path(sys.argv[1]))
