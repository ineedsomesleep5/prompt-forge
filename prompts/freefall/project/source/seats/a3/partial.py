"""A half-size review export from already finished frames, with current stereo master."""
from a3io import *
from encode_and_check import read_json,faststart
import json,subprocess,argparse,time
import soundfile as sf
from scipy import signal

def proof(n,out):
    duration=n/24.
    count=n*2000
    part=out.with_name('.review_'+out.name)
    for k in range(1,n+1):
        key=f'{k:04d}'
        png=FINISHED/(key+'.png')
        record=json.loads((FINISHED/'_stamps'/(key+'.json')).read_text())
        raw=json.loads((RAW/'_stamps'/(key+'.json')).read_text())
        assert raw['sha256']==record['input'] and record['sha256']==sha(png)
    cmd=[FFMPEG,'-nostdin','-y','-loglevel','error','-threads','4','-framerate','24','-start_number','1',
         '-i',str(FINISHED/'%04d.png'),'-i',str(MIX),'-map','0:v','-map','1:a',
         '-t',f'{duration:.9f}','-filter_threads','2','-vf',
         'scale=960:540:in_range=full:out_range=limited:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p',
         '-c:v','libx264','-threads:v','7','-preset','fast','-profile:v','high','-crf','13','-g','48',
         '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
         '-af',f'atrim=end_sample={count},afade=t=out:ss={count-360}:ns=360',
         '-c:a','aac','-b:a','320k','-ar','48000','-ac','2','-movflags','+faststart',str(part)]
    subprocess.run(cmd,check=True)
    probe=read_json([FFPROBE,'-v','error','-count_frames','-show_streams','-of','json',part])
    v,a=probe['streams']
    assert int(v['nb_read_frames'])==n and (v['width'],v['height'])==(960,540) and v['avg_frame_rate']=='24/1'
    assert abs(float(v['duration'])-duration)<.0001 and abs(float(a['duration'])-duration)<.0015 and faststart(part)
    raw=subprocess.check_output([FFMPEG,'-nostdin','-loglevel','error','-i',str(part),'-vn','-f','f32le','pipe:1'])
    decoded=np.frombuffer(raw,'f').reshape(-1,2)
    mix=sf.read(MIX,dtype='f')[0]
    offsets={}
    for f in (63,74,85,97,165,206,245,330,418,447,620,685):
        if f>=n-3:continue
        i=(f-1)*2000
        y=mix[i:i+5000].mean(axis=1)
        region=decoded[i-2000:i+7000].mean(axis=1)
        delay=int(np.argmax(signal.correlate(region,y,mode='valid',method='fft')))-2000
        offsets[f]=delay
        assert abs(delay)<=1
    part.replace(out)
    detail=dict(source=str(FINISHED),frames=n,duration_s=duration,wav=sha(MIX),sample_offsets=offsets,
                picture='960x540 24 fps graded proof',sound='master excerpt, 7.5 ms end taper',sha256=sha(out))
    save_json(out.with_suffix('.json'),detail)
    print(out,n,'frames',duration,'seconds, offsets',offsets,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('-n',type=int,default=170)
    p.add_argument('--out',type=local,default=REVIEW/'part1.mp4')
    p.add_argument('--wait',type=float,default=0.)
    a=p.parse_args()
    if a.wait:
        end=time.monotonic()+a.wait
        while not all((FINISHED/'_stamps'/f'{n:04d}.json').is_file() for n in range(1,a.n+1)):
            if time.monotonic()>end:raise SystemExit('Waiting for grade timed out')
            time.sleep(1.)
    proof(a.n,a.out)
