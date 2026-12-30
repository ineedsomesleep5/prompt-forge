"""Measure the director's v5 changes against the actual v4b print and FOLEY's matched direct estimates."""
from mix import *
import csv

VERSIONS=('v4b','v5')
EVENTS={row['id']:row for row in ct.events()}
def frame(key,delta=0):
    return EVENTS[key]['frame']+delta
def masters(v):
    data=readjson(QC/(v+'.json'))
    path=SOUND/('mix_'+v+'.wav')
    assert sha(path)==data['print_sha256']
    y=snd(path)
    assert y.shape==(N,2)
    step=FS//100
    w=weight(y).reshape((-1,step,2))
    e=np.mean(w**2,axis=1,dtype=float).sum(axis=1)
    momentary=lufs(np.convolve(e,np.ones(40)/40,'valid'))
    t=np.arange(len(momentary))*.01+.2
    def peak(event,lo=-.25,hi=.28):
        seconds=ct.t(frame(event))
        mask=(t>=seconds+lo)&(t<=seconds+hi)
        return float(momentary[mask].max())
    a=(frame('ESC')-1)*SPF
    return dict(strike=float(db(rms(y[a:a+FS//2]))),court=peak('COURT',-.15,.42),
                jam=peak('ESC_JAM'),peak=float(momentary.max()),peak_at=float(t[momentary.argmax()]),
                loud=data['output']['lufs'],true=data['output']['estimated_dbtp'])
def readmask(v):
    p=ROOT/'seats'/'FOLEY'/'checks'/('mask_by_ear_'+v+'.csv')
    rows=list(csv.DictReader(p.open(encoding='utf-8-sig')))
    def level(voice,event,offset,stop,band='broad',relative=False):
        samples=[r for r in rows if r['id']==voice and frame(event,offset)<=int(r['frame'])<=frame(event,stop)]
        assert samples, (v,voice,event,offset,stop)
        energy=lambda key:np.array([10**(float(row[key])/10.) for row in samples])
        q=energy(band+'_level')
        return 10*np.log10(np.sum(q)/np.sum(q/energy(band))) if relative else 10*np.log10(np.mean(q))
    return level

def comparison():
    output=[masters(v) for v in VERSIONS]
    reading=[readmask(v) for v in VERSIONS]
    data=[]
    def row(title,x,y):data.append((title,float(x),float(y),float(y-x)))
    for key,title in [('strike','First strike, first 0.5 s RMS, dBFS'),('court','Court peak, LUFS M'),('jam','Escalator jam peak, LUFS M')]:
        row(title,*(d[key] for d in output))
    def pair(title,*args):row(title,*(g(*args) for g in reading))
    last=max((e for e in EVENTS.values() if e['type']=='crt'),key=lambda e:e['frame'])['id']
    pair('TV snow, broadband','TV_SNOW_WALL',last,5,21)
    pair('Ribbon, 2–6 kHz','FASHION_RIBBON','FASHION_RIBBON',2,25,'presence')
    pair('Rocket dust under title, 2–6 kHz','ROCKET_DUST','ROCKET_DUST',1,4,'presence')
    pair('First cabinet vs rest, 2–6 kHz','CAB_01','ROCKET_DUST',1,4,'presence',True)
    pair('Escalator cup, 2–6 kHz','ESC_CUP','ESC_CUP',1,5,'presence')
    pair('Second flash vs rest in mono, 2–6 kHz','BOOTH_FLASH_2','BOOTH_FLASH_2',1,1,'presence_mono',True)
    pair('Fan by menus, broadband','FAN','MENU_07',0,19)
    pair('Menu starters and beds, broadband','MENUS','MENU_07',1,17)
    pair('Fan vs rest, broadband','FAN','MENU_07',0,19,'broad',True)
    pair('Distant drip, broadband','DRIP_11','DRIP_11',1,2)
    pair('Distant drip vs rest, 2–6 kHz','DRIP_11','DRIP_11',1,2,'presence',True)
    pair('Table drop vs rest, 2–6 kHz','TABLE_DRIP','TABLE_DRIP',1,2,'presence',True)
    for key,title in [('loud','Whole film, LUFS I'),('true','Whole film, dBTP')]:row(title,*(d[key] for d in output))
    info=readjson(QC/'v5.json')
    fixture=next(r for r in readjson(ROOT/info['assembly']/'lamps.json') if r['ev']=='DIRECTORY')
    place=next(r for r in readjson(QC/'v5_placement.json') if r['id']=='DIRECTORY')
    assert fixture['on']==place['frame']==frame('DIRECTORY')
    directory=reading[1]('DIRECTORY','DIRECTORY',1,1,'presence',True)
    lines=['# Print comparison for CLOSING TIME','',
           '| Measurement | v4b | v5 | Change |','|---|---:|---:|---:|']
    for label,a,b,delta in data:
        change=f'{delta:+.2f}' if abs(delta)>=.005 else '<0.005'
        lines.append(f'| {label} | {a:.2f} | {b:.2f} | {change} |')
    desc=[]
    for v,x in zip(VERSIONS,output):
        desc.append(f"{v} {x['peak']:.2f} LUFS at {x['peak_at']:.2f} s")
    lines.extend(['','The loudest 400 ms by midpoint moved from '+' to '.join(desc)+'.',
        f"Directory starter at frames {', '.join(map(str,fixture['hits']))}. First direct onset {place['onset_ms']:.2f} ms after picture. Its first 2–6 kHz window is {directory:+.2f} dB against everything else.",
        '','Master figures use the 24-bit prints. The 400 ms windows advance every 10 ms. Other figures use FOLEY’s estimated direct sound in matched two-frame windows. Broadband uses K-weighting. Relative levels compare each contribution to the print minus itself, including the room. The filtered rows use only the stated frequency range. Nobody has listened.'])
    (QC/'v5_comparison.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    writejson(QC/'v5_comparison.json',dict(versions=VERSIONS,output=output,rows=data,directory=place))
    print('\n'.join(lines))
if __name__=='__main__':comparison()
