"""WAV and AAC diagnostics, including the sample clock, stereo compatibility and edit seams."""
from a3io import *
from encode_and_check import loudness,aac_offsets
import soundfile as sf
from scipy import signal,ndimage
import subprocess,json,argparse
import freefall_common as fc

QC=HERE/'audio_qc'
def db(v):return 20*np.log10(np.maximum(1.e-10,v))
def edit_check(y,cues):
    # Look at every cut and frame boundary, as well as isolated single-sample spikes
    # anywhere in the take. Strong musical transients extend beyond one sample.
    residual=np.max(abs(y[1:-1]-(y[2:]+y[:-2])*.5),axis=1)
    d=np.max(abs(np.diff(y,axis=0)),axis=1)
    flank=ndimage.maximum_filter1d(residual,size=19)
    flank=np.maximum(np.roll(flank,12),np.roll(flank,-12))
    ids=np.flatnonzero((residual>.006)&(residual>flank*10.5))+1
    positions=np.unique([i*2000 for i in range(1,720)]+[int(c['sample']) for c in cues])
    outside=ndimage.maximum_filter1d(d,size=83)
    p=positions-1
    context=np.maximum(outside[p-45],outside[p+45])
    edits=positions[(d[p]>.007)&(d[p]>context*4.)]
    return dict(max_end_amplitude=float(np.max(abs(y[[0,-1]]))),cut_positions_tested=len(positions),
                suspicious_edit_samples=edits.tolist(),isolated_spikes=ids.tolist())
def spectral(y):
    ans={}
    for key,a,b in [('first',1,41),('pings',63,92),('suspended',548,604),('bulb',703,717)]:
        mono=y[(a-1)*2000:(b-1)*2000].mean(axis=1)
        fr,power=signal.welch(mono,48000,nperseg=min(len(mono),48000))
        peaks=signal.find_peaks(power,distance=10)[0]
        ids=peaks[np.argsort(power[peaks])[::-1][:6]]
        ans[key]=dict(hz=fr[ids].round(1).tolist(),db=(10*np.log10(power[ids])).round(1).tolist())
    return ans

def check(mix,qc,proof,strict=False):
    y,sr=sf.read(mix,dtype='f',always_2d=True)
    assert np.isfinite(y).all() and y.shape==(1440000,2) and sr==48000
    assert qc['wav_sha256']==sha(mix)
    assert np.max(abs(y))<.85
    # The AAC must stay centred at the same sample as the original stereo master.
    sync=aac_offsets(proof,mix)
    assert all(abs(d['offset'])<=1 and d['correlation']>.9 for d in sync.values()),sync
    wav=loudness(mix)
    compressed=loudness(proof)
    for d in (wav,compressed):
        assert abs(d['input_i']+16.)<.5 and d['input_tp']<-1.5
    assert qc['mono_loss_db']>-2. and qc['stereo_correlation']>.25
    assert all(levels['mono_loss_db']>-4. for levels in qc['sections'].values())
    # For impulses measure onset on the isolated actual clip after resampling, filtering, pan,
    # envelope and gain. A late strongest sample inside the hall tail is not the attack.
    markers=qc['markers']
    names={'strand 1':'ping1','strand 2':'ping2','strand 3':'ping3','snap':'snap','power cable tear':'power',
           'touch':'touch','chipping corner':'chip','frame rocks':'rock','enters':'enter','stop':'stop'}
    for name,mark in [('first debris','debris'),('brass','brass')]:
        if mark in markers:names[name]=mark
    main={c['name']:c for c in qc['cues']}
    alignment={}
    for name,mark in names.items():
        if name not in main:continue
        actual=main[name]['first_sample']/2000.+1
        picture=markers[mark]
        if name=='touch':picture=float(fc.S_HIT*24+1)
        alignment[name]=dict(picture=round(picture,5),attack=round(actual,5),error=round(actual-picture,5))
    for i,(f,pan) in enumerate(qc['contacts']):
        name='last drop bounce '+str(i)
        actual=main[name]['first_sample']/2000.+1
        alignment[name]=dict(picture=round(f,5),attack=round(actual,5),error=round(actual-f,5))
    for i,(f,pan,level) in enumerate(qc.get('ticks',[])):
        name='settling pieces '+str(i)
        actual=main[name]['first_sample']/2000.+1
        alignment[name]=dict(picture=round(f,5),attack=round(actual,5),error=round(actual-f,5))
    import sync_events
    aligned=sync_events.report(qc)
    missed=[item for item in aligned if abs(item['error'])>=1.]
    assert not missed,missed[:5]
    print('O2 timing',len(aligned),'events, maximum error',max((abs(c['error']) for c in aligned),default=0.),'frames')
    peak_delay=max(float(row['delay_frames']) for row in qc['cues'])
    assert all(abs(v['error'])<1. for v in alignment.values()),alignment
    assert peak_delay<1.,peak_delay
    frames=qc['frame_lkfs']
    assert min(frames[103:119])<-42. and np.median(frames[548:604])<-33.
    assert 612<=qc['strongest_second']['start']<=627
    assert max(frames[611:640])>max(frames[:606])
    edits=edit_check(y,qc['cues'])
    signatures=spectral(y)
    if strict:
        assert qc['events'] and aligned,'Missing events.json'
        assert qc['event_cache']['same'],qc['event_cache']
        assert max(abs(e['clock_error_sec']) for e in aligned)<.001,'Stale simulation clock'
        for filename,value in qc['code'].items():
            assert sha(HERE/filename)==value,f'Stale audio code {filename}'
        assert not edits['suspicious_edit_samples'] and not edits['isolated_spikes']
        for name,value in qc['inputs'].items():
            assert sha(ROOT/name)==value,f'Stale audio source {name}'
    result=dict(wav=wav,encoded=compressed,clock_alignment=sync,attacks=alignment,max_attack_delay_frames=peak_delay,
                timed_impulses=len(qc['cues']),o2_events=aligned,event_sources=qc.get('event_cache'),edits=edits,spectrum=signatures,sections=qc['sections'],
                correlation=qc['stereo_correlation'],mono_loss_db=qc['mono_loss_db'],
                timing_origin='events.json + O2 caches' if qc['events'] else 'contract + O2 caches and hero contact keys',
                waveform_sha256=sha(mix),audio_test_sha256=sha(proof))
    print('Measured',result['timed_impulses'],'attacks. Slowest onset',peak_delay,'frames')
    print('AAC offsets',sync)
    print('Edits',edits)
    print('Key spectral peaks',signatures)
    print('Sync',len(alignment),'anchor events, maximum error',max(abs(v['error']) for v in alignment.values()))
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--strict',action='store_true')
    p.add_argument('--mp4',type=local,default=QC/'aac_check.m4a')
    p.add_argument('--report',type=local,default=QC/'validation.json')
    a=p.parse_args()
    report=check(MIX,json.loads((QC/'mix_report.json').read_text()),a.mp4,a.strict)
    save_json(a.report,report)