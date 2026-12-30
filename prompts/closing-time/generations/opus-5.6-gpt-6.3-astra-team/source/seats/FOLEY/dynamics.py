"""Compare delivered PCM and stems at the director's three quiet intervals.
All time origins come from the current event table and ct.BEATS. Ratios refer
to simultaneous energies, so they include tails from nearby sources.
"""
from check import *
sys.path.insert(0,str(BASE.parent/'MIX'))
import meter
def kdb(x):return round(float(meter.lufs((x.astype('f8')**2).mean(axis=0).sum())),2)
def load(p):return json.loads(p.read_text('utf-8-sig'))
def dynamics():
    m=load(SOUND/'qc'/'last_build.json')
    mix=sf.read(SOUND/('mix_'+m['version']+'.wav'),dtype='float32')[0]
    stems={p:sf.read(SOUND/'stems'/(p+'.wav'),dtype='float32')[0] for p in m['stems']}
    residual=max(abs((sum(stems.values())-mix).ravel()))
    if residual>.001:raise RuntimeError('Print in progress, retry once stems are stable')
    print(m['version'],'stem residual %.2f dB'%db(residual))
    stems['print']=mix
    stems['bed']=stems['atmosphere']+stems['music']+stems['plant']
    stems['phone']=sig.sosfilt(sig.butter(3,[180,6700],'bandpass',fs=SR,output='sos'),mix,axis=0)
    stems['presence']=sig.sosfilt(sig.butter(3,[1650,9000],'bandpass',fs=SR,output='sos'),stems['power'],axis=0)
    for k in stems:stems[k]=meter.weight(stems[k])
    events=ct.events()
    times={e['id']:ct.t(e['frame']) for e in events}
    rows=[]
    def sample(label,a,b):
        z=dict(name=label,start=round(a,4),end=round(b,4))
        for k,v in stems.items():
            z[k]=kdb(v[round(a*SR):round(b*SR)])
        z['raw']=round(float(db(rms(mix[round(a*SR):round(b*SR)]))),2)
        z['power_room']=round(z['power']-z['reverb'],2)
        z['hf_fraction']=round(z['presence']-z['power'],2)
        rows.append(z)
        return z
    esc=times['ESC']; wide=ct.BEATS['hero'][0]
    pre=sample('pre-strike',esc-.5,esc)
    attack=sample('first strike',esc,esc+.200)
    print('4-second impact vs previous .5s, K %.2f dB, phone %.2f dB, unweighted RMS %.2f dB'%(attack['print']-pre['print'],attack['phone']-pre['phone'],db(rms(mix[round(esc*SR):round((esc+.2)*SR)])/rms(mix[round((esc-.5)*SR):round(esc*SR)]))))
    for key in [e['id'] for e in events if e['type']=='bank']:
        a=times[key];row=sample(key,a,a+.215)
        print('%-7s print %6.2f, direct %6.2f, room %6.2f, direct minus room %+5.2f, HF ratio %6.2f'%(key,*[row[n] for n in ('print','power','reverb','power_room','hf_fraction')]))
        sample(key+' tail',a+.25,a+.49)
        sample(key+' half',a,a+.5)
    half=[(w['name'].split()[0],w['raw']) for w in rows if w['name'].endswith(' half')]
    print('Half-second raw RMS',half)
    at=times['CONTACTOR']
    print('Contactor .5s from hit, next .5s grid, last .5s before the wide:',sample('mains',at,at+.5)['raw'],sample('mains grid',np.ceil(at*2)/2,np.ceil(at*2)/2+.5)['raw'],sample('wide dip',wide-.5,wide)['raw'])
    for name,a,b in [('opening',0,.45),('before clock',times['TICK_03']-.25,times['TICK_03']),('after tick',times['TICK_03']+.24,esc),('ride',wide-1.05,wide-.55),('pre-wide',wide-.5,wide),('wide',wide+.26,wide+.8)]+[(k+q,times[k]+lo,times[k]+hi) for k in ('TICK_57','TICK_58','TICK_59') for q,lo,hi in [(' hit',0,.16),(' tail',.42,.95)]]:
        z=sample(name,a,b)
        print('%-14s level %6.2f bed %6.2f room %6.2f top: '%(name,z['print'],z['bed'],z['reverb'])+' '.join('%s %.1f'%(k,z[k]) for k in sorted(m['stems'],key=lambda k:-z[k])[:3]))
    for j in range(round(ct.t(ct.F_END+1)*10)):
        sample('interval',j*.1,(j+1)*.1)
    savecsv('dynamics_'+m['version']+'.csv',rows)
if __name__=='__main__':dynamics()
