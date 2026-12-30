"""Conform the frozen sound review to the film frame numbers.
Use the original PNGs for the 3/2-frame holds. The MP4 concat render may
duplicate a sample at different intervals, so check it against the PNGs.
"""
import os,sys,subprocess,time
from pathlib import Path
sys.dont_write_bytecode=True
work=Path("work/SOUND")
os.environ["NUMBA_CACHE_DIR"]=str((work/"cache").absolute())
os.environ["NUMBA_NUM_THREADS"]="2"
os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np,cv2 as cv,soundfile as sf
cv.setNumThreads(2)
asm=Path("stills/ASM")
out=work/"frozen"
out.mkdir(exist_ok=True)
def get(f):
    if f<=120: return out/f"{f:04d}.png"
    if f<=500: return Path("render/preview/v2f")/f"F_{121+(f-121)//3*3:04d}.png"
    if f<=551: return Path("render/preview/v2")/f"F_{501+(f-501)//2*2:04d}.png"
    return out/f"{f:04d}.png"
def opening(limit=10):
    sys.path.insert(0,"post")
    import grade
    done=[]
    for f in range(1,121):
        source=Path(f"render/frames/R01/{f:04d}.exr")
        if not source.is_file() or time.time()-source.stat().st_mtime<3:continue
        dst=get(f)
        if dst.is_file() and dst.stat().st_mtime>source.stat().st_mtime:continue
        rgb,m=grade.read(str(source))
        def half(im):return cv.resize(im,(960,540),interpolation=cv.INTER_AREA)
        frame=grade.grade(half(rgb),None if m is None else half(m),f)
        assert cv.imwrite(str(dst),frame,[cv.IMWRITE_PNG_COMPRESSION,1])
        done.append(f)
        if len(done)>=limit:break
    print("Opening",len(done),"new, waiting for",[i for i in range(1,121) if not get(i).exists()])
def watch():
    from scipy.signal import correlate
    orig=sf.read(work/"one_arrow_mix_2127.wav")[0]
    for tag,start,stop,step in [("preview_v2f_sound",121,499,3),("preview_v2back_sound",501,864,2),("final_R11",809,846,1)]:
        file=asm/(tag+".mp4")
        cap=cv.VideoCapture(str(file));assert cap.isOpened(),file
        count=0;errors=[];offsets=[]
        def lum(im):
            return cv.cvtColor(cv.resize(im,(96,54),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
        for f in range(start,stop+1):
            ok,im=cap.read();assert ok
            count+=1
            if step==1:
                x=cv.resize(im,(960,540),interpolation=cv.INTER_AREA)
                assert cv.imwrite(str(get(f)),x,[cv.IMWRITE_PNG_COMPRESSION,1])
            elif f<809 and (f-start)%step==0:
                png=cv.imread(str(get(f)));assert png is not None
                errors.append((round(cv.absdiff(lum(im),lum(png)).mean(),2),f))
        assert not cap.read()[0];cap.release()
        if step>1:
            pcm=subprocess.check_output(["ffmpeg","-loglevel","error","-i",str(file),"-map","0:a:0","-c:a","pcm_f32le","-f","f32le","-"])
            y=np.frombuffer(pcm,"<f4").reshape(-1,2)[:count*2000]
            sf.write(work/(tag+".wav"),y,48000,subtype="PCM_24")
            for f in range(start+5,stop-6,8):
                i=(f-start)*2000;j=(f-1)*2000
                a=orig[j-3900:j+3900].mean(axis=1)
                b=y[i-5900:i+5900].mean(axis=1)
                offsets.append(int(correlate(b,a,"valid",method="fft").argmax()-2000))
        print(tag,count,"frames",max(errors,default=None),"max luma difference, audio offsets in samples",sorted(set(offsets)),flush=True)
def sheet(name,indices,w=280,cols=5,master=None):
    if master is not None:
        left,right=10*np.log10(1e-13+(master.reshape(864,2000,2)**2).mean(1)).T
    h=round(w*9/16);tiles=[]
    for f in indices:
        if not get(f).is_file():continue
        x=cv.imread(str(get(f)));assert x is not None
        im=np.zeros((h+22,w,3),np.uint8)
        im[:h]=cv.resize(x,(w,h),interpolation=cv.INTER_AREA)
        cv.putText(im,"f%03d"%f,(7,h+16),cv.FONT_HERSHEY_SIMPLEX,.49,(236,230,214),1,cv.LINE_AA)
        if master is not None:
            for j,y in enumerate((left[f-1],right[f-1])):
                end=57+int((w-67)*np.clip(1+y/59,0,1))
                cv.line(im,(57,h+7+7*j),(end,h+7+7*j),[(234,171,115),(100,182,234)][j],3)
        tiles.append(im)
    while len(tiles)%cols:tiles.append(np.zeros_like(tiles[0]))
    assert cv.imwrite(str(name),np.vstack([np.hstack(tiles[j:j+cols]) for j in range(0,len(tiles),cols)]),[cv.IMWRITE_JPEG_QUALITY,93])
def sheets():
    for tag,ff in (("release",[i for i in range(1,100,4)]+list(range(96,121))),
                   ("spear",range(160,290,3)),("blades",range(340,418,3)),
                   ("roof",range(501,602,4)),("wait",range(699,744,2)),
                   ("catch",range(745,779,2)),("eye",range(809,847))):
        sheet(work/(tag+"_frozen.jpg"),ff,256)
def film():
    for tag in ("R01","R07","R08","R09","R10","R11"):
        assert (out/f"{tag}.complete").read_text()==str((asm/f"final_{tag}.mp4").stat().st_mtime_ns),tag
    dest=work/"frozen_picture.mp4"
    opts=["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","960x540","-r","24","-i","-",
        "-an","-vf","scale=out_color_matrix=bt709:out_range=tv","-pix_fmt","yuv420p","-colorspace","bt709","-color_range","tv",
        "-color_primaries","bt709","-color_trc","bt709","-c:v","libx264","-x264-params","colorprim=bt709:transfer=bt709:colormatrix=bt709",
        "-crf","15","-preset","veryfast","-threads","3",str(dest)]
    with subprocess.Popen(opts,stdin=subprocess.PIPE) as p:
        last=None
        for i in range(1,865):
            name=get(i)
            if i>=847: x=np.zeros((540,960,3),np.uint8)
            elif last!=name:
                x=cv.imread(str(name))
                if x is None:raise RuntimeError(name)
                if x.shape!=(540,960,3): x=cv.resize(x,(960,540),interpolation=cv.INTER_AREA)
            p.stdin.write(x.tobytes())
            last=name
        p.stdin.close();assert p.wait()==0
    print("Review picture",dest,flush=True)
if __name__=="__main__":
    for f in sys.argv[1:]:{"watch":watch,"opening":opening,"sheets":sheets,"film":film}[f]()
