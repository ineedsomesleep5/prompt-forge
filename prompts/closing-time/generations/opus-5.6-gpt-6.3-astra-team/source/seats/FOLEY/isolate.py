"""Direct-to-background comparison for the current published MIX build.

Re-run only MIX's direct routes with a scratch accumulator. Apply its linear
filtering, then fit a single shared gain per stem in 2 ms windows against the
actual saved post-master audio, including pocket, trim and peak management.
Store residuals; refuse stale published inputs. No output in sound/.
"""
from check import *
sys.path.insert(0,str(BASE.parent/'MIX'))
import mix
from scipy.ndimage import uniform_filter1d
from verify import sha,load
import meter
def dbk(x):
    return round(float(meter.lufs(np.mean(x.astype('f8')**2,axis=0).sum())),2)
def curves(stage):
    # Read the actual projected ear shadows saved by MIX. Avoid field(),
    # which would rewrite their delivery report in an offline check.
    on=stage.cue['vents']+1
    end=stage.cue['table'][0]+1
    t=mix.FRAME_SEC
    cut=mix.ampframes(mix.ramp(t,on-.46,on+.22)*mix.ramp(t,end+.37,end-.15))[:,None]
    shape=np.asarray(load(SOUND/'qc'/'near_passes.json')['strength'],dtype='f4')
    ears=np.column_stack([mix.ampframes(x) for x in shape.T])
    return ears,cut
def color(y,bus,coeff,at=0):
    if bus in ('fixtures','machines','escalator'):
        y=mix.bell(y,120,12,-4 if bus!='escalator' else -3.1)
        if bus=='fixtures':y=mix.bell(y,360,15,-2.55)
    if bus=='plant':y=mix.bell(mix.bell(mix.perspective.shade(y),120,8,-3.),240,8,-1.)
    # Linear per-channel filters in v4 before volume automation.
    ears,cut=coeff
    span=slice(at,at+len(y))
    if bus in ('plant','machines','fixtures'):
        lo=mix.filt(y,960,n=1)
        damp={'fixtures':.69,'machines':.58}.get(bus,1.)
        y=y-ears[span]*damp*(lo*.25+(y-lo)*.80)
    if bus in ('plant','machines'):
        z=mix.bell(y,197.,.48,-6.42) if bus=='plant' else mix.bell(y,186.,.68,-3.7)
        y=y+cut[span]*(z-y)
    return mix.filt(y,32,'highpass')
class Direct(mix.Stage):
    def __init__(self):
        super().__init__()
        self.samples={}
        self.early=[]
    def route(self,name,bus,source,frame,pos,**kw):
        j=(frame-1)*mix.SPF
        n=min(mix.N-j,len(source)+mix.SPF*2)
        if 'one' in self.direct:self.direct['one'][j:j+n]=0
        super().route(name,'one',source,frame,pos,**kw)
        # MIX folds the late dropout bus into the post-master power stem.
        # Its direct impulses occur after the earlier banks have decayed.
        if bus=='drop':bus='power'
        if bus not in self.samples:self.samples[bus]=np.zeros((mix.N,2),dtype=np.float32)
        x=self.direct['one'][j:j+n]
        self.samples[bus][j:j+n]+=x
        extended=name in ('VINYL','FASHION_RIBBON','SPINNER','TURNTABLE','PENDANT','MENU_05','STEAM')
        self.early.append((bus,j,self.log[-1],x[:None if extended else SR//4].copy()))
def energy(x):return (x*x).mean()
def bandpair(y,b):
    from scipy import signal
    sos=signal.butter(3,(2000,6000),btype='bandpass',fs=SR,output='sos')
    return (signal.sosfilt(sos,x,axis=0) for x in (y,b))
def go():
    m=load(SOUND/'qc'/'last_build.json')
    mismatch=[k for k,v in mix.inputs().items() if k in ('events.json','camera.json','foley.json') and v!=m['sources'].get(k)]
    if mismatch:
        print('PRINT NOT CURRENT. Need updated MIX after changes to',mismatch)
        return
    stage=Direct()
    coeff=curves(stage)
    info=mix.effects(stage)
    assert info['dry_files']==m['effects']['dry_files'],'source revisions require another MIX print'
    recorded=load(SOUND/'qc'/'placement.json')
    lookup={(z['id'],z['reference']):z for z in recorded}
    pkerr=max(abs(z['first_167ms_peak']-lookup[z['id'],z['reference']]['first_167ms_peak']) for _,_,z,_ in stage.early)
    print('Worst peak disagreement',pkerr)
    assert pkerr<.25,'stage changed since publication'
    transfers={};residual={}
    for bus in list(stage.samples):
        prior=color(stage.samples.pop(bus),bus,coeff)
        after=mix.snd(SOUND/'stems'/(bus+'.wav'))
        def avg(arr):return uniform_filter1d(np.sum(arr,axis=1,dtype='f8'),SR//500)
        gain=(avg(prior*after)/np.maximum(avg(prior*prior),1e-12)).clip(0,32).astype('f4')
        residual[bus]=round(db(rms(prior*gain[:,None]-after)/rms(after)),2)
        transfers[bus]=gain
    print('Gain fit residuals in dB relative to the stem',residual)
    b=meter.weight(sum(mix.snd(SOUND/'stems'/(n+'.wav')) for n in ['plant','atmosphere','music']))
    p=meter.weight(mix.snd(SOUND/('mix_'+m['version']+'.wav')))
    events={e['id']:e for e in ct.events()}
    rows=[];long=[]
    for bus,at,z,x in stage.early:
        y=meter.weight(color(x,bus,coeff,at)*transfers[bus][at:at+len(x),None])
        start=int(round(SR*(z['onset_ms'] or 0)/1000))
        peak=max(range(start,min(len(y)-SR//20,start+SR//8),SR//200),key=lambda i:energy(y[i:i+SR//20]))
        first=slice(start,start+SR//10);h=slice(peak,peak+SR//20)
        bed=b[at:at+len(y)].copy()
        if bus=='plant':bed-=y
        measured=dbk(y[first]);other=dbk(bed[first]);id=z['id']
        if len(x)>SR//4:
            a,bnd=bandpair(y,bed)
            step=SR//10
            for off in range(0,len(x)-step+1,step):
                pos=slice(off,off+step)
                loud=dbk(y[pos])
                long.append(dict(id=id,source=z['reference'],time=round((at+off)/SR,4),
                    k100=loud,bed=dbk(bed[pos]),over_bed=round(loud-dbk(bed[pos]),2),
                    mid_over_bed=round(dbk(a[pos])-dbk(bnd[pos]),2)))
        rows.append(dict(id=id,frame=z['frame'],type=events[id]['type'],source=z['reference'],stem=bus,
            lag_ms=z['onset_ms'],direct100_k=measured,bed100_k=other,print100_k=dbk(p[at:at+len(y)][first]),
            over_bed100_db=round(measured-other,2),peak50_over_bed_db=round(dbk(y[h])-dbk(bed[h]),2),
            stem_fit_error_db=residual[bus]))
    savecsv('direct_'+m['version']+'.csv',rows)
    savecsv('sustain_'+m['version']+'.csv',long)
    for z in rows:
        if z['id'] in ('CONTACTOR','TICK_02','TICK_03','TICK_04','TICK_57','TICK_58','TICK_59','ESC','B5','COURT','SPINNER','TURNTABLE','ROCKET_MOTOR','ESC_JAM','ESC_SLIP','BOOTH_FLASH_1','BOOTH_STRIP','MENU_05','FAN','VINYL','FASHION_RIBBON','CHAIR_L','CHAIR_R','FOOD_ARROW','CHAIR_CREAK','TABLE_DRIP','DRIP_11','CUP_PAPER','RING_01','RING_10'):
            print(z['id'],z['stem'],z['over_bed100_db'],z['peak50_over_bed_db'])
if __name__=='__main__':go()
