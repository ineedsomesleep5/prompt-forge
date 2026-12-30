"""Queue short GPU turns through bl.py and combine actual frames in order. No frame interpolation.
    python seats/CAMERA/preview.py grey [--draw] [--film] [--sound sound/mix_v0.wav]
    python seats/CAMERA/preview.py v1 --source master/master.blend --draw --film
"""
import os,sys,time,subprocess,json,argparse,math,re
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
import numpy as np
here=Path(__file__).resolve().parent
root=here.parents[1];board=root/'board/preview'
sys.path.insert(0,str(root/'common'))
import ct as c
os.chdir(root)
P=argparse.ArgumentParser()
P.add_argument('name');P.add_argument('--source',default=str(here/'out/previz.blend'))
P.add_argument('--draw',action='store_true');P.add_argument('--film',action='store_true')
P.add_argument('--sound',default='sound/mix_v0.wav');P.add_argument('--pct',type=int,default=30)
P.add_argument('--samples',type=int,default=5);P.add_argument('--budget',type=int,default=40)
P.add_argument('--pre');P.add_argument('--keys',action='store_true')
P.add_argument('--dir',type=Path);P.add_argument('--range',default='1-1440')
a=P.parse_args()
folder=a.dir or here/f'out/{a.name}frames'
folder.mkdir(exist_ok=True,parents=True)
key_frames=[1,49,73,97,119,151,180,214,230,274,305,313,378,386,448,460,512,528,576,600,644,668,681,684,699,715,725,745,793,845,863,889,926,970,1004,1038,1062,1084,1112,1163,1200,1249,1296,1344,1392,1440]
def path(f):return folder/f'f{f:04d}.png'
def run(args,log):
    t=time.monotonic()
    with (here/'out'/log).open('a',encoding='utf8') as h:
        p=subprocess.Popen([sys.executable,str(root/'tools/bl.py'),*args],cwd=root,stdout=h,stderr=subprocess.STDOUT)
        if p.wait(): raise RuntimeError('bl.py failed: '+log)
    return time.monotonic()-t
def render():
    u,v=map(int,a.range.split('-'))
    frames=key_frames if a.keys else list(range(u,v+1))
    while True:
        todo=[n for n in frames if not path(n).exists()]
        if not todo: return
        log=f'{a.name}_gpu.log'
        print(f'{time.ctime()}  next f{todo[0]}   {len(todo)} left',flush=True)
        rng=','.join(map(str,todo)) if a.keys else f'{todo[0]}-{v}'
        cmd=['render','CAMERA',str(a.source),'frames='+rng,'out='+str(folder),f'samples={a.samples}',f'pct={a.pct}',f'budget={a.budget}']
        if a.pre: cmd+=['pre='+str(Path(a.pre).resolve())]
        dt=run(cmd,log)
        if not path(todo[0]).exists(): raise RuntimeError('failed to write '+str(todo[0]))
        print(f'{time.ctime()}  GPU round including queue {dt:.1f} s',flush=True)
def sheet(frames,stem,cols=4,w=384):
    frames=[i for i in frames if path(i).exists()]
    if not frames:return
    h=round(w*c.RES[1]/c.RES[0]); pad=20
    S=Image.new('RGB',(cols*w,math.ceil(len(frames)/cols)*(h+pad)),(14,22,27))
    d=ImageDraw.Draw(S)
    for j,f in enumerate(frames):
        x=(j%cols)*w;y=(j//cols)*(h+pad)
        with Image.open(path(f)) as im: S.paste(im.convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(x,y+pad))
        beat=next((k for k,(b,e) in c.BEATS.items() if b<=c.t(f)<e),'clock')
        d.text((x+6,y+3),f'{f:04d}   {c.t(f):05.2f} s   {beat.upper()}',fill=(231,203,134))
    S.save(board/(stem+'.jpg'),quality=92,subsampling=0)
def metric():
    prev=None;rows=[];samples=[1,49,73,97,150,215,275,313,379,456,533,605,668,684,699,715,793,844,916,1008,1064,1120,1197,1264,1343,1404,1440]
    diff=Image.new('L',(320*4,180*math.ceil((len(samples)-1)/4)))
    for f in range(c.F_START,c.F_END+1):
        with Image.open(path(f)) as im: x=np.array(im.convert('L').resize((320,180),Image.Resampling.BOX),np.float32)
        d=abs(x-prev) if prev is not None else np.zeros_like(x)
        if f in samples[1:]:
            i=samples.index(f)-1; diff.paste(Image.fromarray(np.minimum(255,4*d).astype('uint8')),(320*(i%4),180*(i//4)))
        rows.append([f,float(x.mean()),float(d.mean()),float((d>60).mean()),float(np.quantile(x,.995))]);prev=x
    diff.save(board/(a.name+'_diff.png'))
    np.savetxt(board/(a.name+'_motion.csv'),rows,fmt=['%i','%.3f','%.3f','%.6f','%.3f'],delimiter=',',header='f,mean_luma,mean_abs_delta,frac_abs_delta_over_60,p995',comments='')
    arr=np.asarray(rows);print('min luma, max mean abs movement, top 10 deltas',arr[:,1].min(),arr[:,2].max(),arr[:,2].argsort()[-10:]+1)
def encode():
    target=board/(a.name+'.mp4');tmp=target.with_suffix('.tmp.mp4')
    assert all(path(i).exists() for i in range(c.F_START,c.F_END+1))
    sound=Path(a.sound).resolve()
    cmd=['ff','CAMERA','-framerate',str(c.FPS),'-start_number',str(c.F_START),'-i',str(folder/'f%04d.png')]
    if sound.is_file():cmd+=['-i',str(sound),'-map','0:v:0','-map','1:a:0','-c:a','aac','-ar','48000','-b:a','320k']
    else:raise FileNotFoundError(sound)
    cmd+=['-c:v','libx264','-threads','4','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','-t',str(c.F_END/c.FPS),str(tmp)]
    run(cmd,a.name+'_encode.log')
    os.replace(tmp,target)
    print('WROTE',target)
if a.draw:render()
sheet(key_frames[:24],a.name+'_sheet1')
sheet(key_frames[24:],a.name+'_sheet2')
if a.film:
    encode();metric()
    for i in range(3):sheet(list(range(i*480+1,(i+1)*480+1,24)),a.name+f'_sec{i+1}')
