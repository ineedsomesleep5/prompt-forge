"""Measure CRT and arcade raster visibility around the emitted electrical cue.
The picture is dark until the deflection circuits open. An absent image is not
evidence of an audio offset. All reported detections are threshold proxies.
"""
from check import *
from functools import lru_cache
from scipy.spatial.transform import Rotation
from PIL import Image
from collections import Counter
def run(frames,camera):
    cam=json.loads(Path(camera).read_text('utf8'))
    q=json.loads((SOUND/'qc'/'last_build.json').read_text('utf8'))
    assert hashlib.sha256(Path(camera).read_bytes()).hexdigest()==q['sources']['camera.json']
    direct={p['id']:p for p in json.loads((SOUND/'qc'/'placement.json').read_text('utf8')) if p['priority']}
    @lru_cache(58)
    def rgb(f):
        p=frames/f'f{f:04d}.png'
        if not p.exists():return None
        with Image.open(p) as im:return np.array(im.convert('RGB'))
    def value(e,f):
        x=rgb(f)
        if x is None:return None
        h,w=x.shape[:2]
        pose=cam['frames'][f-1]
        u,v,z=Rotation.from_quat(np.roll(pose['quat'],-1)).inv().apply(np.subtract(e['pos'],pose['pos']))
        if z>=0:return (None,'behind')
        s=pose['lens']*w/(cam['sensor']*-z)
        px=round(w/2+u*s);py=round(h/2-v*s)
        r=max(3,round(.107*s))
        if px<r or px>=w-r or py<r or py>=h-r:return (None,'offscreen')
        area=x[py-r:py+r+1,px-r:px+r+1]
        peak=area.max(axis=2).astype('f4').ravel()
        return (round(float(np.mean(np.sort(peak)[-4:])),2),f'{px}x{py}')
    rows=[]
    events=Path(camera).with_name('events.json')
    if not events.is_file():events=Path(ct.COMMON)/'events.json'
    assert hashlib.sha256(events.read_bytes()).hexdigest()==q['sources']['events.json']
    for e in json.loads(events.read_bytes())['events']:
        if e['type'] not in ('crt','cabinet'):continue
        key=e['id'];f=e['frame']
        assert direct[key]['frame']==f
        sample={i:value(e,i) for i in range(f-3,f+13)}
        if any(x is None for x in sample.values()):continue
        pre=[v for i,(v,_) in sample.items() if v is not None and i<f]
        if sample[f][0] is None:state='centre outside usable image'
        elif len(pre)<3:state='insufficient baseline'
        else:state='no clean rise'
        fr=None
        if len(pre)==3 and sample[f][0] is not None:
            threshold=max(13.,2.5*float(np.std(pre)))
            up=[i for i,(v,_) in sample.items() if v is not None and i>=f and v>np.median(pre)+threshold]
            if up:
                fr=up[0];state='rise at cue' if fr==f else 'later projected rise'
        rows.append(dict(id=key,cue=f,projection=sample[f][1],status=state,
                   first_brightness_increase=fr,delay_frames=fr-f if fr else None,
                   sound_ms=direct[key]['onset_ms'],nearby_peak_values='/'.join(str(a[0]) for a in sample.values())))
    print('Raster samples',len(rows),Counter(row['status'] for row in rows))
    if rows:
        savecsv('raster_'+q['version']+'.csv',rows)
        print('Direct range, ms',min(r['sound_ms'] for r in rows),max(r['sound_ms'] for r in rows))
        print('Rise from f to f+12',[(r['id'],r['delay_frames']) for r in rows if r['delay_frames'] is not None])
if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
