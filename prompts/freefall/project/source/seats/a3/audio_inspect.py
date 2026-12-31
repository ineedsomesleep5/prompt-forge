"""Speech and transient inspection. CPU runs 0-5kHz FFmpeg spectra."""
from a3io import *
import soundfile as sf
from scipy import signal
from PIL import Image,ImageDraw
import subprocess, argparse

D=ROOT/'downloads'/'a3'
INSPECT=HERE/'audio_qc'
INSPECT.mkdir(exist_ok=True)
def analyze(path):
    # Dynamics and transient location without changing recordings.
    y,sr=sf.read(path,always_2d=True,dtype='float32')
    a=y.mean(axis=1)
    dur=len(a)/sr
    dt=.025 if dur<1 else .1 if dur<10 else .5 if dur<90 else 2
    stride=int(sr*dt)
    b=a[:len(a)//stride*stride].reshape(-1,stride)
    rms=10*np.log10(1e-12+np.mean(b**2,1))
    peaks=signal.find_peaks(rms,distance=2,prominence=3)[0]
    strongest=peaks[np.argsort(-rms[peaks])[:6]]
    f,v=signal.welch(a,sr,nperseg=min(len(a),sr))
    tops=signal.find_peaks(v,distance=8)[0]
    top=tops[np.argsort(-v[tops])[:5]]
    print(f"{path.stem} {dur:.3f}s {sr}Hz, stereo={y.shape[1]}, peak {np.argmax(abs(a))/sr:.4f}s, dom Hz {f[top].astype(int)}, rms p5/50/95 {np.round(np.percentile(rms,[5,50,95])).astype(int)}"+f"\n  step {dt}s"+"".join(" .-~:!*#"[int(n)] for n in np.clip(7+(rms-rms.max())/3,0,7))+"  peaks "+str(strongest*dt))
def spectra(path):
    out=INSPECT/(path.stem+".png")
    if out.exists() and out.stat().st_mtime>path.stat().st_mtime:return out
    filt="aformat=channel_layouts=mono,aresample=10000,showspectrumpic=s=960x280:legend=0:scale=log:color=intensity:win_func=hann:drange=88"
    subprocess.run([FFMPEG,"-loglevel","error","-nostdin","-y","-threads","1","-i",str(path),"-filter_complex_threads","1",
                    "-filter_complex",filt,"-frames:v","1",str(out)],check=True)
    return out
def grids(paths):
    for i in range(0,len(paths),8):
        group=paths[i:i+8]
        sheet=Image.new("RGB",(1680,270*((len(group)+1)//2)))
        for j,p in enumerate(group):
            x,y=840*(j%2),270*(j//2)
            sheet.paste(Image.open(spectra(p)).resize((832,238)),(x,y+24))
            ImageDraw.Draw(sheet).text((x+2,y+1),f"{p.stem}     {sf.info(p).duration:.2f} seconds    0 to 5 kHz",font_size=17)
        sheet.save(INSPECT/f"sheet{i//8}.jpg",quality=95)
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--spec",action="store_true")
    p.add_argument("--worker",action="store_true",help=argparse.SUPPRESS)
    a=p.parse_args()
    paths=sorted(D.glob("*.mp3"))+sorted(D.glob("*.wav"))+sorted(D.glob("*.flac"))+([MIX] if MIX.exists() else [])
    if a.spec:
        grids(paths)
    else:
        for path in paths:
            if path.suffix!=".flac":analyze(path)
