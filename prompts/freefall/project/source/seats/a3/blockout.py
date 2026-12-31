"""Mux an O1 proof at its original cadence with current stereo WAV. CPU only, no retiming."""
from a3io import *
from encode_and_check import read_json,loudness,aac_offsets,faststart
import json,subprocess,argparse

def assemble(src,dest,stride,mixed=False):
    paths=index(src)
    if mixed:
        # A mixed-rate blockout contains every frame on fast action and every other frame
        # in slow passages. Hold only until the next camera sample. Final plates never
        # pass through this diagnostic muxer.
        ids=[]
        for n in range(1,721):
            if n in paths:last=n
            elif not ids or n-last>=stride:raise ValueError(f'Proof gap at {n}')
            ids.append(last)
        stride=1
    else:
        ids=list(range(1,721,stride))
        if set(ids)-paths.keys():raise ValueError('Proof missing '+ranges(set(ids)-paths.keys()))
    dest.parent.mkdir(exist_ok=True,parents=True)
    temp=dest.with_name('_'+dest.name)
    suffix=paths[1].suffix
    rate=24//stride
    assert suffix in ('.jpg','.png') and all(paths[n].suffix==suffix for n in ids)
    cmd=[FFMPEG,'-nostdin','-hide_banner','-loglevel','error','-y','-threads','3','-f','image2pipe',
         '-framerate',str(rate),'-c:v','mjpeg' if suffix=='.jpg' else 'png','-i','pipe:0','-i',str(MIX),
         '-map','0:v:0','-map','1:a:0','-filter_threads','2','-vf',
         'scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p',
         '-c:v','libx264','-threads:v','6','-profile:v','high','-preset','fast','-crf','13',
         '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
         '-fps_mode','passthrough','-c:a','aac','-b:a','320k','-ar','48000','-ac','2','-t','30',
         '-movflags','+faststart',str(temp)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
        for n in ids:p.stdin.write(paths[n].read_bytes())
        p.stdin.close()
        if p.wait():raise RuntimeError('FFmpeg failed')
    streams=read_json([FFPROBE,'-v','error','-show_streams','-of','json',temp])['streams']
    assert all(float(s['duration'])==30. for s in streams) and int(streams[0]['nb_frames'])==len(ids)
    assert streams[0]['avg_frame_rate']==f'{rate}/1' and faststart(temp)
    data=read_json([FFPROBE,'-v','error','-count_frames','-show_entries','stream=nb_read_frames','-select_streams','v','-of','json',temp])
    assert int(data['streams'][0]['nb_read_frames'])==len(ids)
    measurements=loudness(temp)
    offsets=aac_offsets(temp,MIX)
    assert all(abs(i['offset'])<2 for i in offsets.values())
    info=dict(frames=len(ids),source_frames=len(set(ids)),blockout=True,fps=rate,duration=30.,source=str(src),mix=sha(MIX),loudness=measurements,offsets=offsets)
    temp.replace(dest)
    save_json(dest.with_suffix('.json'),info)
    print('Timing proof',dest,rate,'fps',len(ids),'frames',measurements,'AAC sync ok')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--src',type=local,default=ROOT/'review/o1/b1')
    p.add_argument('--out',type=local,default=REVIEW/'blockout_sound.mp4')
    p.add_argument('--stride',type=int,default=2,choices=[1,2,3,4,6])
    p.add_argument('--mixed',action='store_true')
    a=p.parse_args()
    assemble(a.src,a.out,a.stride,a.mixed)
