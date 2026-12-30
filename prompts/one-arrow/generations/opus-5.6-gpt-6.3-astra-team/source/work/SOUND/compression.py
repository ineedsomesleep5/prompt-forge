"""Check alternate AAC encodes of the same WAV. No production files written."""
import subprocess,sys
sys.dont_write_bytecode=True
sys.path.insert(0,'sound')
from edit import STAGE,ROOT,sf,np,db,true_curve,RATE,SPF,peak
from qc import ebu
master=STAGE/"one_arrow_mix.wav"
y=sf.read(master)[0]
for bitrate in sys.argv[1:]:
    out=STAGE/("rate_"+bitrate+".m4a")
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(master),"-c:a","aac","-b:a",bitrate+"k",str(out)],check=True)
    pcm=subprocess.check_output(["ffmpeg","-v","error","-i",str(out),"-acodec","pcm_f32le","-f","f32le","-"])
    x=np.frombuffer(pcm,dtype="<f4").reshape(-1,2)[:len(y)]
    c=true_curve(x)
    j=int(c.argmax())
    print(bitrate,"LU, LRA, TP",ebu(out),"peak at frame",1+j/SPF,"wav",y[j],"encoded",x[j],"peak dB",db(c[j]),flush=True)
    out.unlink()
