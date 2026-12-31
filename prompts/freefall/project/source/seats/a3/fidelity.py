"""Compare the decoded H.264 in native YUV against every approved RGB source via libvmaf."""
from a3io import *
import subprocess, json, argparse

def measure(movie,frames,report):
    if movie.parent==ROOT/'final':
        if frames!=720:raise ValueError('Compare the complete master')
        scaler='scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int'
    else:
        scaler='scale=960:540:in_range=full:out_range=limited:out_color_matrix=bt709:flags=lanczos+accurate_rnd'
    tmp='ff_metrics.json'
    graph=('[1:v]'+scaler+',format=yuv420p,settb=AVTB,setpts=PTS-STARTPTS[ref];'
           '[0:v]settb=AVTB,setpts=PTS-STARTPTS[encoded];'
           '[encoded][ref]libvmaf=log_fmt=json:log_path='+tmp+':feature=name=float_ssim|name=psnr:n_threads=6:shortest=1')
    cmd=[FFMPEG,'-hide_banner','-nostdin','-loglevel','error','-xerror','-threads','4','-i',str(movie),
         '-framerate','24','-threads','4','-start_number','1','-i',str(FINISHED/'%04d.png'),
         '-an','-filter_complex_threads','4','-filter_complex',graph,'-frames:v',str(frames),'-f','null','-']
    report.parent.mkdir(exist_ok=True,parents=True)
    subprocess.run(cmd,cwd=report.parent,check=True)
    metrics=json.loads((report.parent/tmp).read_text())['frames']
    assert len(metrics)==frames and [r['frameNum'] for r in metrics]==list(range(frames))
    data={'sha256':sha(movie),'frames':frames,'metrics':{},'worst_frames':{}}
    for key in ('vmaf','float_ssim','psnr_y'):
        x=np.array([r['metrics'][key] for r in metrics])
        data['metrics'][key]=dict(mean=float(x.mean()),min=float(x.min()),p05=float(np.percentile(x,5)))
        data['worst_frames'][key]=[int(i+1) for i in x.argsort()[:8]]
    print(data)
    save_json(report,data)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--video',type=local,default=ROOT/'final/freefall.mp4')
    p.add_argument('--frames',type=int,default=720)
    p.add_argument('--report',type=local,default=REVIEW/'master/fidelity.json')
    a=p.parse_args()
    measure(a.video,a.frames,a.report)