"""Check the exported film's AAC stream with RENDER's one-thread, CPU-only PyAV decoder.

No file transcoding and no additional audio on disk. Use avsync.py through the
shared gateway when the director releases the final verification turn.
"""
from avsync import *
import av
import hashlib
from fractions import Fraction

def checked(path):
    path=Path(path).resolve()
    path.relative_to(ROOT)
    return path

def digest(path):
    stamp=hashlib.sha256()
    with path.open('rb') as fp:
        while block:=fp.read(1024*1024):stamp.update(block)
    return stamp.hexdigest()

def measure_movie(media,source,tag):
    media=checked(media)
    source=checked(source)
    before=digest(media)
    sample_blocks=[]
    gaps=[]
    offset=None
    with av.open(str(media)) as movie:
        if len(movie.streams.audio)!=1:raise ValueError('Expected one audio track')
        audio=movie.streams.audio[0]
        audio.thread_count=1
        if audio.rate!=FS or audio.layout.name!='stereo':raise ValueError('Non-native audio rate or layout')
        duration=Fraction(audio.duration)*audio.time_base
        video=movie.streams.video[0] if movie.streams.video else None
        vstart=video.start_time*video.time_base if video else Fraction(0)
        vlength=video.duration*video.time_base if video else None
        encoded=dict(codec=audio.codec_context.name,layout=audio.layout.name,rate=audio.rate,
                     bit_rate=audio.bit_rate,stream_duration=float(duration),
                     video_start=float(vstart),video_duration=float(vlength) if video else None,
                     movie_rate=str(video.average_rate) if video else None)
        size=0
        for index,frame in enumerate(movie.decode(audio)):
            if frame.format.name!='fltp' or frame.sample_rate!=FS:raise ValueError('Unexpected frame format')
            pts=(frame.pts*frame.time_base-vstart)*FS
            if pts.denominator!=1:raise ValueError('Fractional start relative to video')
            pts=int(pts)
            a=frame.to_ndarray()
            assert a.shape==(2,frame.samples)
            if offset is None:offset=pts
            if pts!=offset+size:gaps.append((index,pts-offset-size))
            sample_blocks.append(a.T)
            size+=frame.samples
    samples=np.ascontiguousarray(np.concatenate(sample_blocks))
    assert samples.dtype==np.float32 and np.isfinite(samples).all()
    log=compare(samples,source,offset)
    log.update(media=media.relative_to(ROOT).as_posix(),media_sha=before,pts_discontinuities=gaps,
           measured_packet_count=len(sample_blocks),float32le_sha256=hashlib.sha256(samples.tobytes()).hexdigest(),
           stream=encoded,decoder='PyAV '+av.__version__+' / 1 CPU thread')
    if digest(media)!=before:raise RuntimeError('Movie updated during readback')
    timing=(not gaps and not log['low_confidence_times'] and log['worst_lag_samples']<=.001*FS
        and duration==Fraction(N,FS) and (vlength is None or vlength==duration))
    log['timing_pass']=timing
    log['level_pass']=abs(log['profile']['lufs']+16)<=.7 and log['profile']['estimated_dbtp']<=-1.5
    writejson(QC/(tag+'_avsync.json'),log)
    print(media.name,log['profile']['lufs'],'integrated,',log['profile']['estimated_dbtp'],'dBTP,',
          len(sample_blocks),'blocks,',len(gaps),'timestamp discontinuities,',log['worst_lag_samples'],'samples maximum offset,',
          log['worst_zero_corr'],'minimum zero-lag correlation. Timing / level:',timing,log['level_pass'])
    return log
if __name__=='__main__':
    report=measure_movie(*sys.argv[1:4])
    if not report['timing_pass'] or not report['level_pass']:raise SystemExit(1)
