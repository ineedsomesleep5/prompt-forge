"""Offline checks of the actual on-disk PCM. No playback or subjective rating."""
from dsp import *
from plots import panel
import csv,json,sys
sys.path.insert(0,str(BASE.parents[1]/'common'))
import ct
CHECKS=BASE/'checks'
def db(a):return 20*np.log10(np.maximum(1e-10,a))
def readdry(key):
    return sf.read(LIB/(key+'.wav'))[0]
def stats(file):
    meta=sf.info(file)
    assert meta.samplerate==SR and meta.channels==1 and meta.subtype=='PCM_24'
    x=sf.read(file)[0]
    peak=abs(x).max()
    assert np.isfinite(x).all() and peak<.8913
    i=np.where(abs(x)>=peak*.05)[0][0]
    n=min(len(x),SR)
    # Average spectrum over the first second of a source.
    f,ps=sig.welch(x[:n],SR,nperseg=min(4096,n),scaling='spectrum')
    phone=ps[(f>=120)&(f<=400)].sum()/ps.sum()
    hi=ps[f>=14500].sum()/ps.sum()
    c=np.sum(ps*f)/ps.sum()
    loop='_bed_' in file.name or file.stem.startswith(('snow_','loop_'))
    seam=abs(x[0]-x[-1])/rms(np.diff(x))
    if not loop:assert x[0]==x[-1]==0,file.name
    n0=round(.125*SR)
    return dict(file=file.name,s=round(len(x)/SR,5),peak=round(db(peak),3),rms=round(db(rms(x)),3),attack125=round(db(rms(x[:n0])),3),onset_ms=round(i*1000/SR,3),centroid_hz=round(c,1),band120_400_pct=round(phone*100,2),above14500_db=round(10*np.log10(hi+1e-15),1),loop=loop,seam_diff_sigma=round(seam,2),dc=round(x.mean(),7),sha256=hashlib.sha256(file.read_bytes()).hexdigest())
def savecsv(name,data):
    with (CHECKS/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
def library():
    data=[stats(file) for file in sorted(LIB.glob('*.wav'))]
    savecsv('dry_qc.csv',data)
    with (SOUND/'LEDGER_FOLEY.csv').open(encoding='utf-8') as f:
        files={r['name'] for r in csv.DictReader(f)}
    assert all('dry/'+r['file'] in files for r in data)
    assert len({k['sha256'] for k in data})==len(data)
    shots=[d for d in data if not d['loop']]
    loops=[d for d in data if d['loop']]
    print('Files',len(data),'max peak',max(r['peak'] for r in data),'max DC',max(abs(r['dc']) for r in data))
    print('Attacks',len(shots),'latest 5% onset ms',max(r['onset_ms'] for r in shots),[(r['file'],r['onset_ms']) for r in shots if r['onset_ms']>15])
    print('Loops',len(loops),'maximum seam step / rms derivative',max(r['seam_diff_sigma'] for r in loops))
    for key in ['bank_on','bank_off','contactor','clock_0','crt_','esc_','drip_']:
        q=[d for d in data if d['file'].startswith(key)]
        if not q:continue
        print('%s, n=%d'%(key,len(q)),'125ms attack dB',min(d['attack125'] for d in q),max(d['attack125'] for d in q),'120-400Hz %',np.round(np.percentile([d['band120_400_pct'] for d in q],[0,50,100]),1),'centroids Hz',np.round(np.percentile([d['centroid_hz'] for d in q],[0,50,100])))
    return data
def compare():
    pairs=[]
    for key,rkey,start,d in [('clock_00','clock',.534,.23),('starter_08','starter',5.13,.32),('contactor_00','switch',.078,.45),('bank_on_00','switch',.078,.5),('bank_off_01','switch',.163,.27),('ballast_bed_01','lamp',0,1.6),('crt_03','tube',.216,1.3),('neon_arc_02','starter',1.84,.64),('esc_run','escalator',2,4.9),('esc_jam','switch',.07,.47),('drip_00','drip',5.404,.23),('coffee_00','drip',5.404,.18),('booth_charge','flash',.51,.42),('booth_flash_00','flash',.51,.68),('booth_strip','printer',.91,.59),('esc_head','escalator',1,3.8),
         ('vinyl_track','groove',.7,3.),('fashion_ribbon','cloth',6.,2.6),
         ('spinner','motor',2.,3.),('turntable','motor',4.,2.8),
         ('rocket_motor','motor',5.,3.4),('esc_slip','escalator',4.,.88),
         ('leaves','leaves',3.,.56),('fronds','leaves',5.,1.),
         ('cup_seam','leaves',5.,.31),('crushed_cup','leaves',2.,.33),
         ('chair_pass_l','cloth',7.,.46),('chair_pass_r','cloth',9.3,.46),
         ('filament_bed_00','lamp',.02,1.9),('security','motor',.3,1.2),
         ('fan','motor',5.,2.3),('claw','motor',.01,1.6),
         ('esc_start','escalator',3,1.4),('esc_rail','escalator',6,1.1),
         ('neon_bed_00','lamp',.2,2.),('mercury_bed_00','lamp',.6,2.),
         ('mercury_ignite_00','starter',3.,.73),('bad_choke_bed_00','lamp',.2,2.),
         ('television_bed_00','tube',.2,1.5),('snow_01','tube',.74,1.2),
         ('arcade_00','tube',.216,.55),('chaser','switch',.078,.48),
         ('receipt','leaves',3.,1.1),('steam_bed_00','groove',2.,2.),
         ('pendant_bed_00','lamp',.4,2.),('silk_release','leaves',2.,.125),
         ('mica_dust','leaves',1.,.4),('glass','switch',.14,.28),
         ('clock_flex','clock',1.5,.22),('rocket_dust','leaves',4.,.65),
         ('relay_00','switch',.078,.28),('vent_bed_01','motor',2.,1.8),
         ('clock_57','clock',.534,.082),('table_drop','drip',5.404,.228),
         ('lamp_food_arrow','starter',1.84,.86),('oak_settle','motor',5.,.51)]:
        if not (LIB/(key+'.wav')).exists():continue
        x,sr=reference(rkey)
        pairs.extend([(key, readdry(key)[:round(d*SR)], SR),('reference / '+rkey,x[round(start*sr):round((start+d)*sr)],sr)])
    for i in range(0,len(pairs),8):panel('compare_'+str(i//8),pairs[i:i+8])
def blind():
    keys=['crt_03','clock_00','neon_arc_00','bank_on_06','ballast_bed_00','contactor_00']
    panel('blind1',[(chr(65+i),readdry(n),SR) for i,n in enumerate(keys)])
    keys=['esc_jam','coffee_02','drip_03','esc_run','spinner','arcade_02','rocket_motor','steam_bed_00']
    if all((LIB/(k+'.wav')).exists() for k in keys):
        panel('blind2',[(chr(65+i),readdry(n)[:SR*5],SR) for i,n in enumerate(keys)])
if __name__=='__main__':
    library()
    if '--plots' in sys.argv:compare();blind()
