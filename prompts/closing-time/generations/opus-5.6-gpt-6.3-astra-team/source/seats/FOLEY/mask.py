"""How prominent is each visible sound over the complete stereo mix minus itself?
Analysis only. Estimate direct contributions through measured per-stem output gains.
The late room return always remains on the other side of this comparison.
"""
from isolate import *
from collections import defaultdict
class Wider(Direct):
    def route(self,name,bus,source,frame,pos,**kw):
        super().route(name,bus,source,frame,pos,**kw)
        k,j,r,x=self.early[-1]
        length=round((5.0 if name.startswith(('TV_','ROCKET','FAN')) else 2.7)*SR)
        if name in ('PENDANT','STEAM','TURNTABLE','VINYL','SPINNER','MENU_05','FASHION_RIBBON'):return
        n=min(length,len(source)+2*mix.SPF)
        if n>len(x) and not name.startswith(('VENT_','EXIT_','TICK_','B1_','B2_','B3_','B4_','B5_')):
            self.early[-1]=(k,j,r,self.direct['one'][j:j+n].copy())
def compact(x,stamp,rows):
    f=round(SR/ct.FPS)
    # 83.33 ms windows centred on a frame boundary.
    def pair(v):
        n=2*f*((len(v)+2*f-1)//(2*f))
        w=np.pad(v,((0,n-len(v)),(0,0))).reshape(-1,f,2)
        en=np.sum(w.astype('f8')**2,axis=(1,2))/f
        return .5*(en[1:]+en[:-1])
    def stereo(v):
        n=2*f*((len(v)+2*f-1)//(2*f))
        w=np.pad(v,((0,n-len(v)),(0,0))).reshape(-1,f,2).astype('f8')
        lr=(w*w).mean(axis=1)
        mid=(w.mean(axis=2)**2).mean(axis=1)
        energy=np.column_stack([lr,mid])
        return .5*(energy[1:]+energy[:-1])
    for bandname,y in [('broad',meter.weight(x)),('presence',sig.sosfilt(sig.butter(3,[2000,6000],btype='bandpass',fs=SR,output='sos'),x,axis=0))]:
        ref=stamp[bandname][:len(y)]
        a=pair(y)
        b=pair(ref-y)
        rows[bandname]=10*np.log10(np.maximum(1e-15,a)/np.maximum(1e-15,b))
        rows[bandname+'_level']=meter.lufs(a)
        if '--ears' in sys.argv:
            p=stereo(y);q=stereo(ref-y)
            for ix,tag in enumerate(('left','right','mono')):
                key=bandname+'_'+tag
                rows[key]=10*np.log10(np.maximum(1e-15,p[:,ix])/np.maximum(1e-15,q[:,ix]))
                rows[key+'_level']=meter.lufs(p[:,ix])
def go():
    q=load(SOUND/'qc'/'last_build.json')
    version=q['version']
    if '--version' in sys.argv:assert version==sys.argv[sys.argv.index('--version')+1]
    assert q['published'] and all(q['sources'][k]==d for k,d in mix.inputs().items())
    stage=Wider()
    coeff=curves(stage)
    info=mix.effects(stage)
    assert info['dry_files']==q['effects']['dry_files']
    lookup={(z['id'],z['reference']):z for z in load(SOUND/'qc'/(version+'_placement.json'))}
    assert max(abs(z['first_167ms_peak']-lookup[z['id'],z['reference']]['first_167ms_peak']) for _,_,z,_ in stage.early)<.05
    g={};errs={}
    for bus in list(stage.samples):
        prior=color(stage.samples.pop(bus),bus,coeff)
        after=mix.snd(SOUND/'stems'/(bus+'.wav'))
        def avg(arr):return uniform_filter1d(np.sum(arr,axis=1,dtype='f8'),SR//500)
        g[bus]=(avg(prior*after)/np.maximum(avg(prior*prior),1e-12)).clip(0,32).astype('f4')
        errs[bus]=float(db(rms(prior*g[bus][:,None]-after)/rms(after)))
    x=mix.snd(SOUND/('mix_'+version+'.wav'))
    ref={'broad':meter.weight(x),'presence':sig.sosfilt(sig.butter(3,[2000,6000],btype='bandpass',fs=SR,output='sos'),x,axis=0)}
    rows=[]
    def collect(name,file,bus,j,y):
        if '--ears' in sys.argv and name not in ('VINYL','FASHION_RIBBON','TURNTABLE','RIDE_ALL','CAB_PAIR','CAB_BACK','CAB_01','CAB_02','ROCKET_DUST','DRIP_06','ESC_CUP','ESC_RAIL','ESC_RUN','BOOTH_FLASH_2','TV_SNOW_WALL','TV_GLASS_WALL','DRIP_11','TABLE_DRIP','CHAIR_CREAK','FAN','STEM_music','DIRECTORY','ESC_JAM','CUP_PAPER','FOOD_ARROW','CONTACTOR2','PALM_ALL','MENUS','GRIT'):return
        summary={}
        compact(y,{k:v[j:] for k,v in ref.items()},summary)
        for n,v in enumerate(summary['broad']):
            frame=j//mix.SPF+2+n
            if frame>ct.F_END:break
            if max(summary['broad_level'][n],summary['presence_level'][n])<-70:continue
            rows.append(dict(id=name,file=file,bus=bus,frame=frame,t=round((frame-1)/24,4),
                **{key:round(float(arr[n]),2) for key,arr in summary.items()}))
    groups={k:np.zeros_like(x) for k in ('TV_SNOW_WALL','TV_GLASS_WALL','CAB_PAIR','CAB_BACK','FROND_BANK','MENUS','PALM_ALL','RIDE_ALL')}
    for bus,at,z,w in stage.early:
        name=z['id'];file=Path(z['reference']).stem
        if file.startswith('clock_') and file[-2:].isdigit():continue
        y=color(w,bus,coeff,at)*g[bus][at:at+len(w),None]
        collect(name,file,bus,at,y)
        tags=[]
        if name in ('CAB_01','CAB_02'):tags.append('CAB_PAIR')
        elif name.startswith('CAB_'):tags.append('CAB_BACK')
        if file.startswith(('snow_','television_bed')):tags.append('TV_SNOW_WALL')
        if file.startswith('crt_'):tags.append('TV_GLASS_WALL')
        if name.startswith('MENU_'):tags.append('MENUS')
        if name.startswith('FROND_'):tags+=['FROND_BANK','PALM_ALL']
        if name=='PALM':tags.append('PALM_ALL')
        if name.startswith('ROCKET'):tags.append('RIDE_ALL')
        for k in tags:groups[k][at:at+len(y)]+=y
    for k,y in groups.items():collect(k,k,'GROUP',0,y)
    for name in q['stems']:
        collect('STEM_'+name,name,name,0,mix.snd(SOUND/'stems'/(name+'.wav')))
    assert sha(SOUND/'final_mix.wav')==q['print_sha256']
    savecsv(('mask_by_ear_' if '--ears' in sys.argv else 'mask_')+version+'.csv',rows)
    print('frame windows',len(rows),'relative error',errs)
if __name__=='__main__':go()
