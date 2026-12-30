"""Decode the actual supplied film via tools/bl.py and compare to the WAV.

Reads native AAC frame timestamps as well as waveform alignment. All decoded
samples remain in the project. Rehearsal copies do not stand in for the MP4.
"""
from codec import *
import argparse

def alignment(x,y):
    # Use both channels independently to avoid masking a polarity error.
    # A moderately wide band makes the estimate insensitive to a steady hum.
    bias=FS//10
    a=band(x,325,10100,n=2)
    b=np.pad(band(y,325,10100,n=2),((bias,bias),(0,0)))
    samples=[]
    for i in range(SECONDS_INT*2):
        j0=i*FS//2; j1=j0+FS//2
        part=a[j0:j1].astype('float64')
        buf=b[j0:j1+2*bias].astype('float64')
        support=np.cumsum(np.r_[0.,(buf**2).sum(axis=1)])
        norm2=support[len(part):]-support[:-len(part)]
        raw=sum(signal.correlate(buf[:,ear],part[:,ear],mode='valid',method='fft') for ear in (0,1))
        corr=raw/np.sqrt(np.maximum(norm2*(part**2).sum(),1e-30))
        best=int(np.argmax(corr))
        samples.append(dict(s=i*.5,lag_samples=best-bias,best_corr=round(float(corr[best]),5),
            zero_corr=round(float(corr[bias]),5),reference_dbfs=round(float(db(rms(part))),2)))
    return samples

SECONDS_INT=int(SECONDS)
def compare(decoded,source,origin_pts=0):
    x=snd(source)
    if len(x)!=N or x.ndim!=2 or x.shape[1]!=2:raise ValueError('Reference is not the full stereo print')
    signal_out=decoded if isinstance(decoded,np.ndarray) else snd(decoded)
    if len(signal_out)<N-int(.05*FS):raise ValueError('Encoded audio at least .05 s short')
    y=np.zeros_like(x)
    n=min(len(x),len(signal_out))
    y[:n]=signal_out[:n]
    measured=alignment(x,y)
    lag=[r['lag_samples']+origin_pts for r in measured]
    correlation=[r['zero_corr'] for r in measured]
    evidence=dict(source=str(source.relative_to(ROOT)),source_sha=sha(source),decoded='in-memory' if isinstance(decoded,np.ndarray) else decoded.name,
        samples_before_trim=len(signal_out),duration_before_trim=round(len(signal_out)/FS,7),
        trailing_samples=len(signal_out)-N,origin_pts_samples=origin_pts,
        mean_lag_samples=round(float(np.mean(lag)),4),worst_lag_samples=int(max(map(abs,lag))),
        worst_lag_frames=round(float(max(map(abs,lag))/SPF),6),worst_zero_corr=min(correlation),
        low_confidence_times=[r['s'] for r in measured if r['best_corr']<.88],
        profile=profile(y),blocks=measured,method='Both channels, 325 to 10100 Hz, half-second windows and +/-100 ms search. Audio start timestamp in samples added to measured lag. No audio playback.')
    return evidence

def run(media,reference,tag):
    media=Path(media).resolve()
    media.relative_to(ROOT)
    reference=Path(reference).resolve()
    reference.relative_to(ROOT)
    before=sha(media)
    decoded=QC/(tag+'_decoded.wav')
    logs=gateway(tag+'_sync_decode',['-copyts','-i',media,'-map','0:a:0','-vn','-af','ashowinfo',
                '-c:a','pcm_f32le',decoded])
    ledger([(decoded,'avsync.py','Decoded stereo readback of '+media.name+' for sample alignment')])
    data=[(int(j),int(pts),int(rate),int(ns)) for j,pts,rate,ns in re.findall(
        r'ashowinfo[^\]]*\]\s+n:(\d+)\s+pts:(-?\d+)\s+.*?\brate:(\d+)\s+nb_samples:(\d+)',logs)]
    if not data or data[0][0]!=0:raise ValueError('AAC timestamps absent in gateway log')
    if any(row[2]!=FS for row in data):raise ValueError('Unexpected sample rate')
    gaps=[(j,pts-(prior[1]+prior[3])) for prior,(j,pts,rate,ns) in zip(data,data[1:]) if pts!=prior[1]+prior[3]]
    evidence=compare(decoded,reference,data[0][1])
    evidence.update(media=media.relative_to(ROOT).as_posix(),media_sha=before,pts_discontinuities=gaps,
        measured_packet_count=len(data),readback_sha=sha(decoded))
    if before!=sha(media):raise RuntimeError('Film changed during measurement')
    writejson(QC/(tag+'_avsync.json'),evidence)
    print(json.dumps({k:v for k,v in evidence.items() if k not in ('blocks','media_sha','readback_sha','source_sha')},indent=1))
    if gaps or evidence['worst_lag_samples']>FS*.001 or evidence['low_confidence_times']:
        raise RuntimeError('Inspect encoded-audio timing or weak correlation')
    return evidence

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('media')
    parser.add_argument('reference')
    parser.add_argument('tag')
    a=parser.parse_args()
    run(a.media,a.reference,a.tag)
