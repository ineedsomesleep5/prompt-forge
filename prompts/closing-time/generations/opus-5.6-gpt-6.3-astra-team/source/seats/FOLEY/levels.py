"""Audit a MIX print without changing any MIX file.

Reconstruct a short isolated direct feed at each cue with MIX's own transfer,
compare to the measured bed and stem sum. No reverb credit to foreground hits.
Exported source includes automation, routing and direct distance, but estimated
levels use nominal trim and may overstate peaks during gain reduction.
"""
from check import *
sys.path.insert(0,str(BASE.parent/'MIX'))
import mix
import meter
def dbk(x):return round(float(meter.lufs((meter.weight(x).astype('f8')**2).mean(axis=0).sum())),2)
def load(p):return json.loads(p.read_text('utf-8-sig'))
def audit():
    m=load(SOUND/'qc'/'last_build.json');rows=load(SOUND/'foley.json')['events']
    log=load(SOUND/'qc'/'placement.json')
    logged={(q['id'],q['reference']):q for q in log}
    s=mix.Stage()
    old=0
    bed=sum(sf.read(SOUND/'stems'/(n+'.wav'),dtype='float32')[0] for n in ['music','plant','atmosphere'])
    master=sf.read(SOUND/('mix_'+m['version']+'.wav'),dtype='float32')[0]
    summed=sum(sf.read(SOUND/'stems'/(n+'.wav'),dtype='float32')[0] for n in m['stems'])
    print(m['version'],'stem reconstruction residual dB',round(db(abs(summed-master).max()),2))
    if abs(summed-master).max()>.001:raise RuntimeError('Stems changed during revision, please rerun')
    direct=[]
    for row in rows:
        k=row['id'];ref=row['file']
        if (k,ref) not in logged or k not in s.events:old+=1;continue
        at=(row['frame']-1)*mix.SPF
        e=s.events[k]
        z=logged[(k,ref)]
        dry=sf.read(SOUND/ref,frames=SR//4,dtype='float32')[0]
        stem,opts=mix.event_level(s,row,e)
        if row['loop']:dry=mix.fade(dry,.06,0)
        # Isolate first quarter second. Preserve the gain at onset in the published print.
        opts['level']=z['gain_db_start'];opts['priority']=z['priority']
        if 'unit' in s.direct:s.direct['unit'][at:at+SR//2]=0
        s.route(k,'unit',dry,e['frame'],e['pos'],**opts)
        x=s.direct['unit'][at:at+SR//4].copy()
        x=mix.filt(x,32,'highpass')
        if stem=='plant':x=mix.bell(mix.bell(x,120,8,-3.),240,8,-1.)
        x*=amp(m['master']['trim']+{'plant':-.5,'cup':.9}.get(stem,0))
        start=min(round((z['onset_ms'] or 0)*SR/1000),len(x)-SR//10)
        x=x[start:start+SR//10]
        at+=start
        b=bed[at:at+len(x)]
        v=master[at:at+len(x)]
        own=dbk(x);base=dbk(b)
        direct.append(dict(id=k,source=ref,frame=e['frame'],role=row['role'],offset_ms=z['onset_ms'],distance=z['distance_m'],
            direct_est_k_db=own,bed_k_db=base,delta_to_bed=round(own-base,2),print_k_db=dbk(v),
            onset_peak_log=z['first_167ms_peak'],onset_peak_recomputed=s.log[-1]['first_167ms_peak']))
    print('Rows',len(direct),'not matched to current mix',old,'peak log vs recomputed maximum difference',max(abs(d['onset_peak_log']-d['onset_peak_recomputed']) for d in direct))
    savecsv('bed_'+m['version']+'.csv',direct)
    subset=['DRIP_01','CONTACTOR','TICK_02','TICK_03','THREAD_SNAP','TICK_04','B5','ESC','COURT','B1','WEST','FOUNTAIN_01','SPINNER','TV_01','TURNTABLE','CAB_01','ROCKET_MOTOR','ESC_START','ESC_JAM','ESC_SLIP','ESC_RUN','ESC_HEAD','BOOTH_CHARGE','BOOTH_FLASH_1','BOOTH_FLASH_4','BOOTH_STRIP','PALM','FROND_01','FAN','MENU_05','CUP_PAPER','RING_01','RING_10','OFF_WEST','OFF_F1','OFF_F2','TICK_57','TICK_58','TICK_59']
    for d in direct:
        if d['id'] in subset and d['role']!='bed':print('%s %6.1f / %6.1f (%+5.1fdB over bed)'%(d['id'],d['direct_est_k_db'],d['bed_k_db'],d['delta_to_bed']))
if __name__=='__main__':audit()
