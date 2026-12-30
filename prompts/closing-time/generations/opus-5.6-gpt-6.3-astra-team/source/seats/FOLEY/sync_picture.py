"""Cross-check the opening clock's red hand and booth flashes on available preview frames.
The ROI covers the dial's upper centre in CAMERA's v1.2 grey movie through frame 100.
Measuring motion requires real individual pictures; no interpolation is performed.
"""
from check import *
from PIL import Image
def frames(root,f,count=4):
    numbers=range(f-count,f+count+1)
    paths=[root/f'f{n:04d}.png' for n in numbers]
    if not all(p.is_file() for p in paths):return []
    arrays=[]
    for file in paths:
        with Image.open(file) as im:arrays.append(np.asarray(im.convert('RGB'),dtype='float32'))
    return list(zip(numbers,arrays))
def tilt(im):
    # Separate the hand from bronze trim and pale enamel by dominant red chroma.
    h,w,_=im.shape
    region=im[round(h*.29):round(h*.66),round(w*.677):round(w*.863)]
    R,G,B=region.transpose(2,0,1)
    y,x=np.where((R>55)&(R>1.68*G+15)&(R>1.69*B+15))
    if len(y)<34:return float('nan')
    return float(np.arctan(np.polyfit(y,x,1)[0])*180/pi)
def run(root):
    records=[]
    log=json.loads((SOUND/'qc'/'placement.json').read_text('utf8'))
    log={r['id']:r for r in log if r['priority']}
    report=json.loads((SOUND/'qc'/'last_build.json').read_bytes())
    source=Path(ct.COMMON)/'events.json'
    if report.get('assembly'):
        selected=(BASE.parents[1]/report['assembly']/'events.json').resolve()
        if selected.is_relative_to(BASE.parents[1]) and selected.is_file():source=selected
    assert hashlib.sha256(source.read_bytes()).hexdigest()==report['sources']['events.json']
    for event in json.loads(source.read_bytes())['events']:
        k=event['id']
        if k not in ('TICK_02','TICK_03','TICK_04','CLOCK_SHIVER') and not k.startswith('BOOTH_FLASH_'):continue
        f=event['frame']
        pictures=frames(root,f,3)
        if not pictures:print('unavailable',k);continue
        if k.startswith('BOOTH_FLASH_'):
            # Warm moving lights can confound this proxy. Inspect exceptions by eye.
            values=np.array([((im[...,2]+im[...,1])/2).mean() for n,im in pictures]);metric='blue+green mean positive rise'
            movement=np.diff(values)
        else:
            values=np.array([tilt(im) for n,im in pictures])
            metric='absolute change, degrees'
            movement=np.abs(np.diff(values))
        if not np.isfinite(movement).all():print('unresolved',k);continue
        peak=pictures[1+np.argmax(movement)][0]; onset=log[k]['onset_ms']
        records.append(dict(id=k,frame=f,visual_peak=peak,delta_frames=peak-f,metric=metric,
            measurements='/'.join('%.2f'%d for d in values),direct_ms=onset,offset_frames=round(onset*ct.FPS/1000+f-peak,4)))
        print(k,records[-1])
    if records:savecsv('picture_'+root.name+'.csv',records)
if __name__=='__main__':run(Path(sys.argv[1]) if len(sys.argv)>1 else BASE.parent/'CAMERA'/'out'/'grey12')
