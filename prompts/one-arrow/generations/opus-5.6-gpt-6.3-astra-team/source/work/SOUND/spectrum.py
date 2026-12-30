import sys
sys.path.insert(0,"sound")
from edit import cut,np,filterband,db,rms,peak,RATE
from scipy import signal
from pathlib import Path
import soundfile as sf
def scan(name,x,step=.1):
    x=x.mean(1) if x.ndim==2 else x
    n=int(step*RATE)
    f,p=signal.welch(x,fs=RATE,nperseg=min(len(x),8192))
    print(name,"peak",round(db(peak(x)),1),"rms",round(db(rms(x)),1),"on",round(np.argmax(abs(x)>.08*peak(x))/RATE,4),"freq",round(f[p.argmax()]),"side",end=" ")
    z=filterband(x,38,116,4)
    print("bass rel",round(db(rms(z)/peak(x)),1),"low .1 s rel max",["%d"%round(db(rms(z[i:i+n])/peak(x))) for i in range(0,min(len(x),int(1.5*RATE)),n)])
for k,a,b,r in [("storm",1,3,.75),("iron",0,1,.4),("step",.195,.67,.34),("bow",.519,.931,.52),("mitt",.23,.59,.25),("heart",4,5,.558),("bonfire",3,4.5,1),("blade2",.025,1.5,.85),("ring",.055,1.78,.68)]:
    scan(k,cut(k,a,b,r))
for file in Path("assets/SOUND/originals").glob("*.wav"):
    y,sr=sf.read(file)
    scan(file.stem,y)
    if file.stem=="keening":
        x=y.mean(1)
        for i in range(4,32,2):
            w=x[4800*i:4800*(i+1)]
            print(i/10,round(db(rms(w)),1),round(np.argmax(abs(np.fft.rfft(w*np.hanning(len(w)))))*10))
