"""Head-to-head at the same listener position. No build, GPU or print changes.
The audition preview here replaces the 21 dry sources in the direct path only.
Use MIX's actual candidate movie print for a verdict including room response.
"""
from relay_revision import *
sys.path.insert(0,str(BASE.parent/'MIX'))
import mix,meter
from hear import send
from isolate import color,curves
from scipy.ndimage import gaussian_filter1d

def measure(z):
    return float(np.round(meter.lufs(np.sum(np.mean(meter.weight(z)**2,axis=0))),3))
def watts(y):
    return np.sum(np.square(y,dtype='f8'),axis=1)
def pair(a,b,f):
    j=(f-1)*SPF
    return a[j:j+SPF],b[j:j+SPF]

def generate(validate=False,ondisk=False):
    q,old,sources,data,design=construct()
    assert all(q['sources'][key]==value for key,value in mix.inputs().items() if key in ('camera.json','events.json','ct.py'))
    if ondisk:
        new=load(companion())
        if FRONDS:old=load(SOUND/'foley_v6.json')
        assert len(new['events'])==len(old['events'])
        n=0
        for x,y in zip(old['events'],new['events']):
            if x==y:continue
            name=y['id']
            assert x==sources[name]['row'] and y==dict(x,file=x['file'].replace('.wav','_'+ALT+'.wav'))
            p=SOUND/y['file']
            assert np.array_equal(sf.read(p)[0],data[name][1])
            meta=sf.info(p)
            assert meta.samplerate==SR and meta.channels==1 and meta.subtype=='PCM_24'
            n+=1
        assert n==len(sources)
    s=mix.Stage()
    log={(r['id'],r['reference']):r for r in load(SOUND/'qc'/'v5_placement.json')}
    checks=[];stats=[]
    for name,info in sources.items():
        row=info['row']
        f=info['start']
        event=s.events[name]
        bus,settings=mix.event_level(s,row,event)
        assert bus=='fixtures'
        settings=mix.stores.perspective(s,row,event,settings)
        old,new=data[name]
        for key,a in [('old',old),('new',new)]:
            b,args=mix.focus.foreground(s,row,a.astype('f4'),settings.copy())
            if row.get('end_frame'):
                b=mix.fade(b[:(row['end_frame']-row['frame'])*SPF],0,.036)
            s.route(name,key,b,f,event['pos'],**args)
            measured=s.log[-1].copy()
            if key=='old':
                official=log[name,row['file']]
                assert abs(measured['first_167ms_peak']-official['first_167ms_peak'])<.055
                assert measured['onset_ms']==official['onset_ms']
            else:
                stats.append(dict(id=name,frame=f,v5=official['onset_ms'],v6=measured['onset_ms'],v5_peak=official['first_167ms_peak'],v6_peak=measured['first_167ms_peak']))
            if not validate:continue
            for k in info['all_hits']:
                if k not in info['work']:continue
                j=(k-1)*SPF
                p=(k-f)*SPF
                span=slice(j,j+SPF*3)
                if 'isolated' in s.direct:s.direct['isolated'][span]=0
                s.route(name,'isolated',b[p:p+round(.012*SR)],k,event['pos'],**args)
                test=np.linalg.norm(s.direct['isolated'][span],axis=1)
                peak=float(np.max(test))
                assert peak>0
                onset=int(np.flatnonzero(test>.20*peak)[0])
                attack_peak=int(np.argmax(test))
                checks.append(dict(id=name,frame=k,take=key,kind=info['kind'],lamp=k in info['keys'],
                    arrival20_ms=round(1000*onset/SR,3),peak_ms=round(1000*attack_peak/SR,3),
                    head_peak_dbfs=round(float(dbv(peak/np.sqrt(2))),2)))
    if validate:
        paired={}
        for r in checks:paired.setdefault((r['id'],r['frame']),{})[r['take']]=r
        assert len(paired)==len(design)
        oldrows=[r['old'] for r in paired.values()]
        newrows=[r['new'] for r in paired.values()]
        assert len(newrows)==len(oldrows)
        savecsv('relay_'+ALT+'_pulses.csv',checks)
        savecsv('relay_'+ALT+'_sources.csv',stats)
        savecsv(ALT+'_contact_design.csv',design)
        for label,rows in [('old',oldrows),('new',newrows)]:
            print(label,len(rows),'measured edges. Latest 20% and peak',max(r['arrival20_ms'] for r in rows),max(r['peak_ms'] for r in rows))
            assert all(0<=r['arrival20_ms']<1000/ct.FPS for r in rows)
        print('Changes in time',np.percentile([b['arrival20_ms']-a['arrival20_ms'] for a,b in zip(oldrows,newrows)],[0,50,100]))
        print('Latest direct event',max(r['v6'] for r in stats))
        assert all(r['v6']<1000/ct.FPS for r in stats)
        for kind in ('neon','tube','chaser'):
            y=[r for r in newrows if r['kind']==kind]
            if not y:continue
            print(kind,len(y),'latest',max(r['arrival20_ms'] for r in y),'peaks 10-90 percentiles',np.round(np.percentile([r['head_peak_dbfs'] for r in y],[10,90]),1))
    return s

def bandview(x):
    return sig.sosfilt(sig.butter(3,(2000,6400),btype='bandpass',fs=SR,output='sos'),x,axis=0)

def stripe(x):
    # Fraction of the high-mid envelope repeating once per frame at 24 Hz.
    y=watts(bandview(x))
    p=np.arange(len(y))/SR*2*np.pi*ct.FPS
    return round(float(abs(np.sum(y*np.exp(1j*p)))/max(1e-12,np.sum(y))),3)

def zscore(x):
    band=bandview(x)
    env=np.sqrt(watts(band).reshape(-1,240).mean(axis=1))
    return dict(k=measure(x),high=round(float(dbv(rms(band))),2),envelope24=stripe(x),
        pct_below45=round(float(np.mean(dbv(env)<-45)*100),2))

def stats(s):
    rows=[]
    for part,f,g in ([('fronds',890,926)] if FRONDS else [('arcade',479,511),('chaser',512,561),('menu',923,1045),('court',950,1090)]):
        for key in ['old','new']:
            source=s.direct[key][(f-1)*SPF:(g-1)*SPF]
            item=dict(part=part,first=f,last=g-1,key=key,**zscore(source[:len(source)//240*240]))
            rows.append(item);print(item)
    savecsv('relay_'+ALT+'_levels.csv',rows)
def audition(s,part,mode):
    first,last=dict(fronds=(878,935),arcade=(470,575),menu=(916,1073),both=(916,1073))[part]
    cut=slice((first-1)*SPF,(last-1)*SPF)
    a=s.direct['old'][cut]
    b=s.direct['new'][cut]
    if mode=='solo':
        y=np.concatenate((a,np.zeros((SR//2,2)),b))
    else:
        coeff=curves(s)
        a=color(a,'fixtures',coeff,cut.start)
        b=color(b,'fixtures',coeff,cut.start)
        bed=mix.snd(SOUND/'stems'/'fixtures.wav')[cut]
        orig=mix.snd(SOUND/'mix_v5.wav')[cut]
        # Estimate post-master trim from the old stem using local covariance.
        # Room is fixed here. MIX will rerender it for the actual comparison.
        step=2400
        rows=range(0,len(bed),step)
        gains=np.array([np.sum(bed[j:j+step]*a[j:j+step])/max(1.e-8,np.sum(a[j:j+step]**2)) for j in rows])
        mids=[j+step/2 for j in rows]
        good=(gains>.05)&(gains<100)
        gain=np.interp(np.arange(len(a)),np.array(mids)[good],gains[good])
        if mode=='gain':
            print(np.percentile(gain,[5,50,95]),dbv(rms(bed-a*gain[:,None])/rms(bed)))
            return
        mix6=orig+(b-a)*gain[:,None]
        y=np.concatenate((orig,np.zeros((SR//2,2)),mix6))
    mono=sig.resample_poly(y.mean(axis=1),1,3)
    send(mono/max(1,np.max(abs(mono))/.98))
if __name__=='__main__':
    if '--hear' in sys.argv:
        i=sys.argv.index('--hear')
        audition(generate(),sys.argv[i+1],sys.argv[i+2])
    else:
        s=generate(True,'--disk' in sys.argv);stats(s)
