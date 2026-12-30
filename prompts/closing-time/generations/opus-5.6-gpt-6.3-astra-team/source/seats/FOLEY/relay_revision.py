"""Deterministic in-place-in-time *alternates* for the arcade and court.
All v5 media stay untouched. Use --export to write the candidate and ledger,
otherwise only generate a timing/level table in seats/FOLEY/checks.

Every starter attempt has a physical frame. Only the contact travel, ignition
noise, recoil, balance of force and damping are variable. Preserve all late
restrikes and the receding chaser outside the requested ranges bit for bit.
"""
from verify import load,sha,savecsv,CHECKS
from electrical import *
from collections import Counter
import csv,json
from copy import deepcopy
ROOT=BASE.parents[1]
SPF=SR//ct.FPS
FRONDS='--fronds' in sys.argv
ALT='v6f' if FRONDS else 'v6'
def companion():
    return SOUND/('foley_'+ALT+'.json')
def current():
    q=load(SOUND/'qc'/'v5.json')
    path=next(p for p in (SOUND/'foley_v5.json',SOUND/'foley.json') if p.exists() and q['sources']['foley.json']==sha(p))
    old=load(path)
    assert q['print_sha256']==sha(SOUND/'mix_v5.wav')
    assert q['sources']['events.json']==sha(ROOT/q['assembly']/'events.json')
    assert q['sources']['camera.json']==sha(ROOT/q['assembly']/'camera.json')
    ev={r['id']:r for r in load(ROOT/q['assembly']/'events.json')['events']}
    lamp=load(CHECKS/'lamp_source.json')
    source=ROOT/q['assembly']/'lamps.json'
    assert lamp['sha256']==sha(source)
    lamps=load(source)
    hits=load(CHECKS/'lamp_hits.json')
    sources={}
    for r in old['events']:
        name=r['id']
        if r['role']=='bed' or FRONDS!=name.startswith('FROND_'):continue
        if name=='ROCKET':
            assert Path(r['file']).name=='chaser.wav'
            # Exact local cadence from MACHINES' three-frame chase.
            keys=list(range(r['frame'],r['end_frame'],3))
            kind='chaser'
        elif name.startswith(('ARCADE_','MENU_','FROND_')) or name in ('F2_N','F2_S','F3_N','F3_S'):
            v=hits[name]
            keys=v['hits']
            assert Path(r['file']).stem==v['file']
            assert keys==sorted({f for l in lamps if l['ev']==name and l['kind'] in ('sign','tube','neon') and l['fate']!='dead'
                                 for f in l['hits'] if r['frame']<=f<ev[name]['end']})
            kind='neon' if v['kind']=='neon' else 'tube'
            assert v['uses_starter']==(kind=='tube')
        else:continue
        assert r['frame']==ev[name]['frame'] and not r['loop']
        start=r['frame']
        # Simultaneous local switch and ignition are one compound contact.
        # A supply without an immediately burning tube still has a feed relay.
        all_hits=sorted(set([start]+keys))
        limit=923 if FRONDS else (560 if kind!='tube' else 1090)
        work=[f for f in all_hits if f<=limit]
        assert work
        sources[name]=dict(row=r,kind=kind,keys=keys,work=work,all_hits=all_hits,start=start)
    assert Counter(x['kind'] for x in sources.values())==(Counter(neon=8) if FRONDS else Counter(neon=8,tube=12,chaser=1))
    return q,old,sources

def texture(r,L,kind,feed,active,body_speed):
    # A fixed contact has real mass and a short, off-centre return. The
    # bobbin recoil is absent on most weak retriggers. All timings are local.
    speed=body_speed*r.uniform(.89,1.147)
    t=ar(L)
    y=np.zeros(L)
    def hit(at,frequencies,duration,force,friction,cutoff,width):
        put(y,at,whack(r,frequencies,duration,speed,friction,110,cutoff,width),force)
    travel=r.uniform(.00045,.0049)
    if feed or kind=='chaser':
        hit(travel*.18,[237,398,635,941,1545,2549],r.uniform(.014,.026),.50,.70,3510,.0029)
        hit(travel+.002,[342,678,978,1482,2703],r.uniform(.007,.014),r.uniform(.14,.39),.58,4600,.0016)
    if kind=='tube' and active:
        # Same CC0 source and excerpt length as v5. The diffuser damps the
        # glass response. Heat makes the second return shorter and quieter.
        i=int(r.integers(len(STARTERHITS)))
        put(y,travel*.53,grain('starter',STARTERHITS[i],.005,.024,r.uniform(.75,1.03),510,11300),.78)
        hit(.001,[558,964,1431,2210,3181,4174],r.uniform(.008,.019),.26,.68,4850,.0011)
        hit(.004+travel,[857,2017,3412,4282,5324],r.uniform(.004,.009),r.uniform(.08,.18),.67,7280,.0024)
        y+=.096*air(r,t,280,2720)*decay(t,r.uniform(.014,.030),.0045)
        y+=.11*(tone(241,t)+tone(359,t,.27)+.4*tone(719,t))*decay(t,.039,.003)
    if kind=='neon':
        # Arc breaks across a small gap. Only the initial jolt has the mass of
        # a remote feed relay. Later attempts are filament hiss and small ticks.
        hiss=air(r,t,1120,r.uniform(4190,8490))*(.81+.19*tone(120,t,r.uniform(0,TAU)))
        y+=.21*hiss*decay(t,r.uniform(.005,.017),r.uniform(.0004,.002))
        hit(travel,[413,811,1610,2678,4320],r.uniform(.003,.012),.29,.76,4300,.0016)
        y+=.125*air(r,t,160,1820)*decay(t,r.uniform(.012,.026),.0025)
        y+=.109*(tone(239,t,.37)+.79*tone(358,t)+.49*tone(601,t))*decay(t,.036,.003)
    if kind=='chaser':
        y+=.095*air(r,t,407,2820)*decay(t,r.uniform(.005,.014),.001)
    # At most a few asymmetric rebounds, often no late one. Create gaps by
    # terminating the envelope and varying the rebound time, not by deleting
    # or moving a lamp contact. A tiny short-lived tick precedes any rebound.
    count=int(r.choice([0,1,2,3],p=[.31,.39,.24,.06]))
    recoil=travel+r.uniform(.004,.014)
    for n in range(count):
        hit(recoil,[554,985,1785,2346,4115],r.uniform(.0024,.0064),r.uniform(.13,.4)*.56**n,.94,5350,.0012)
        recoil+=r.uniform(.0027,.0091)*.73**n
    # Irregular pressure while the contacts part, a broad flare rather than a
    # second metronomic head. The choke and hot glass radiate after the arc.
    if kind=='neon':
        y+=r.uniform(.13,.215)*air(r,t,825,r.uniform(2630,4550))*decay(t,r.uniform(.014,.033),.008)
    else:
        y+=r.uniform(.05,.106)*air(r,t,651,3510)*decay(t,r.uniform(.016,.038),.009)
    if kind=='chaser':
        y+=.104*air(r,t,240,1480)*decay(t,.032,.006)
    u=r.uniform(.009,.022)
    broad=air(r,t,770,r.uniform(2500,4450))*np.exp(-((t-u)/r.uniform(.003,.009))**2)
    y+=r.uniform(.04,.102)*broad
    last=min(L/SR-.001,r.uniform(.054,.114) if feed else r.uniform(.041,.094))
    if FRONDS:
        # The palm is exposed bending glass, not a boxed shop sign. On the
        # second strike most of the current is already in the transformer.
        # Let the travelling arc sustain beyond the ignition pinprick.
        y*=.64 if feed else .43
        tube=air(r,t,530,r.uniform(2700,3990))
        field=tone(120,t,r.uniform(-.12,.12))
        glow=tone(361,t)+.54*tone(601,t)+.24*tone(838,t)
        flame=tube*(.65+.25*field+.19*drift(r,t,184))
        y+=(.173*flame+.137*glow)*decay(t,.039,.0038)
        grains(r,y,.001,.029,int(r.integers(8,20)),1070,7390,.0016,.142)
        last=min(L/SR-.001,r.uniform(.078,.137))
    y*=1-smooth(t,last*.57,last)
    y=band(y,89,r.uniform(3580,5380) if kind!='neon' else r.uniform(4330,6430),2)
    return fade(y,.00041,.0025),count,travel

def dbv(x):return 20*np.log10(np.maximum(1e-12,x))
def voice(name,s,old,coincidence):
    kind,body=s['kind'],seed('panel-'+name).uniform(.86,1.19)
    y=old.copy()
    rows=[]
    for i,f in enumerate(s['work']):
        k=seed(f'contact-v6-{name}-{f}')
        hits=s['all_hits']
        p=(f-s['start'])*SPF
        length=min(4*SPF,len(y)-p,(hits[i+1]-f)*SPF if i+1<len(hits) else 4*SPF)
        feed=i==0; active=f in s['keys']
        source=old[p:p+length]
        x,recoil,travel=texture(k,length,kind,feed,active,body)
        # Retain a little of each actual launch, including the previous glass
        # signature, so it still reads as this same building and same switch.
        component=band(source,143,k.uniform(2100,3720),2)
        component*=np.exp(-ar(length)/k.uniform(.012,.029))
        component=fade(component,.00034,.0025)
        x=scale(x)+k.uniform(.105,.287)*scale(component)
        # Accents are per assembly. Neighbours with the same feed do not
        # articulate in unison. Quieter weak strikes form audible rests.
        hot=not feed and (f-hits[i-1]<=2)
        extra=coincidence[f]-1
        if kind=='chaser':
            delta=k.uniform(-3.3,-1.4) if feed else k.uniform(-9.1,-1.7)
            if i and i%4==1:delta-=k.uniform(3.,6.)
        elif feed:
            delta=k.uniform(-2.55,-.85)-min(extra,3)*.63
        elif kind=='neon':
            delta=k.uniform(-6.2,-1.26)-(.94*min(3,extra))
            if hot and k.random()<.62:delta-=k.uniform(3.1,7.4)
        else:
            delta=k.uniform(-5.1,-1.4)-min(2,extra)*.89
            if hot and k.random()<.64:delta-=k.uniform(3.1,7.4)
        # Each small cluster is carried by one live contact. Between them,
        # weaker transfer through the hot contacts produces short quiet spans.
        if not feed and kind!='chaser':
            wear=seed('panel-wear-'+str(f)).random()
            if wear<(.34 if kind=='tube' else .41):delta-=k.uniform(6.0,11.0)
            else:delta+=1.25
        if FRONDS:
            # Let the re-strikes between the eight advancing fronds breathe.
            delta=k.uniform(-4.5,-2.1) if feed else k.uniform(-14.,-6.)
        # Slack before closure measured in milliseconds. Shorter for the cold
        # relay. Repeated testing includes the moving propagation delay.
        offset=round(k.uniform(.00015,.0039 if feed else .0081)*SR)
        x=fade(np.concatenate((np.zeros(offset),x[:-offset])),0.,.003)
        x=scale(x)*rms(source)*amp(delta)
        x*=min(1.,amp(k.uniform(-5.98,-3.7))/np.max(abs(x)))
        # Taper back into the exact old tail at an unmodified later attempt.
        if i==len(s['work'])-1 or length==4*SPF:
            x[-200:]+=source[-200:]*smooth(np.arange(200),0,199)
        y[p:p+length]=x
        rows.append(dict(id=name,frame=f,kind=kind,feed=feed,lamp=active,simultaneous=extra+1,
            return_contacts=recoil,travel_ms=round(travel*1000,3),target_db=round(delta,2),
            measured_db=round(float(dbv(rms(x)/rms(source))),2),head_peak=round(float(dbv(np.max(abs(x[:576])))),2)))
    # Requantise changed samples only, in 24 bits. Preserve authored zeros.
    mask=y!=old
    r=seed('v6-dither-'+name)
    y[mask]=np.rint(y[mask]*8388608+r.random(mask.sum())-r.random(mask.sum()))/8388608
    y[0]=old[0];y[-1]=old[-1]
    assert np.isfinite(y).all() and abs(y).max()<.9
    return y,rows

def construct():
    q,old,src=current()
    simultaneous=Counter(f for s in src.values() for f in s['work'])
    data={};table=[]
    for name,s in src.items():
        file=SOUND/s['row']['file']
        assert sha(file)==q['effects']['dry_files'][file.name]
        audio,sr=sf.read(file)
        assert sr==SR
        revised,rows=voice(name,s,audio,simultaneous)
        data[name]=(audio,revised)
        table+=rows
    return q,old,src,data,table

def export(old,src,data):
    with (SOUND/'LEDGER_FOLEY.csv').open(encoding='utf-8-sig',newline='') as stream:
        ledger={r['name']:r for r in csv.DictReader(stream)}
    manifest=load(SOUND/'foley_v6.json') if FRONDS else deepcopy(old)
    rows=[]
    for r in manifest['events']:
        name=r['id']
        if name not in src or r!=src[name]['row']:continue
        original=r['file']
        candidate=original.replace('.wav','_'+ALT+'.wav')
        assert original!=candidate and candidate.startswith('dry/')
        path=SOUND/candidate
        x=data[name][1]
        if path.exists():
            assert np.array_equal(x,sf.read(path)[0]),'Candidate frozen. Do not overwrite.'
        else:
            tmp=path.with_suffix('.v6tmp')
            sf.write(tmp,x,SR,subtype='PCM_24',format='WAV')
            assert np.array_equal(x,sf.read(tmp)[0])
            tmp.replace(path)
        row=dict(ledger[original],name=candidate,link='../seats/FOLEY/relay_revision.py')
        row['where_used']=row['where_used'].replace('see sound/foley.json',ALT+' alternate | see sound/foley_'+ALT+'.json')+' | retains '+original
        rows.append(row)
        r['file']=candidate
    assert len(rows)==len(src)
    temp=SOUND/('LEDGER_FOLEY_'+ALT+'.tmp')
    with temp.open('w',newline='',encoding='utf8') as handle:
        writer=csv.DictWriter(handle,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    temp.replace(SOUND/('LEDGER_FOLEY_'+ALT+'.csv'))
    p=companion().with_suffix('.tmp')
    p.write_text(json.dumps(manifest,indent=1)+'\n',encoding='utf8')
    p.replace(companion())

if __name__=='__main__':
    q,old,src,data,table=construct()
    savecsv(ALT+'_contact_design.csv',table)
    for name,(a,b) in data.items():
        test=a!=b
        print(name,test.sum(),np.flatnonzero(test)[-1]//SPF+src[name]['start'],round(float(dbv(rms(b[test])/rms(a[test]))),1))
    print(len(table),'edited attacks',len(src),'dry layers')
    if '--export' in sys.argv:export(old,src,data)
