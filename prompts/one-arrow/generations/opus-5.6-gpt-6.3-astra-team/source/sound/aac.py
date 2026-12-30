"""Check both delivery WAVs through the same AAC encoder as the MP4."""
import sys,subprocess,json
sys.dont_write_bytecode=True
from edit import np,sf,STAGE,OUT,RATE,N,db,peak,true_curve
from qc import ebu
def measure(folder):
    rows=["# AAC delivery measurements","",
          "Both stereo prints were encoded with FFmpeg AAC at 384 kb/s, then decoded to floating point. "
          "The output uses a 36-second presentation interval. The last packet contains AAC padding. "
          "The independent 8× peak and correlation measurements use the 1,728,000 programme samples per channel.","",
          "| Print | Integrated LUFS | LRA in LU | FFmpeg dBTP | 8× dBTP | Left correlation | Right correlation |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    for k in ("mix","no_score"):
        p=folder/f"one_arrow_{k}.wav"
        enc=STAGE/f"check_{k}.m4a"
        try:
            subprocess.run(["ffmpeg","-v","error","-y","-i",str(p),"-map","0:a:0","-c:a","aac",
                       "-b:a","384k","-ar","48000","-ac","2",str(enc)],check=True)
            info=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(enc)]))["streams"][0]
            assert float(info["start_time"])==0 and float(info["duration"])==36
            assert info["channels"]==2 and int(info["sample_rate"])==RATE
            raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(enc),"-c:a","pcm_f32le","-f","f32le","-"])
            x=np.frombuffer(raw,"<f4").reshape(-1,2)[:N].astype(float)
            assert len(x)==N
            li,lra,tp=ebu(enc)
            high=db(peak(true_curve(x,8)))
            ref=sf.read(p)[0]
            L,R=(np.corrcoef(x[:,i],ref[:,i])[0,1] for i in range(2))
            row=f"| {p.name} | {li:.1f} | {lra:.1f} | {tp:.1f} | {high:.3f} | {L:.6f} | {R:.6f} |"
            print(row,flush=True)
            assert min(L,R)>.99 and abs(li+14)<=.1 and max(high,tp)<-1,row
            rows.append(row)
        finally: enc.unlink(missing_ok=True)
    (folder/"AAC.md").write_text("\n".join(rows)+"\n",encoding="utf8")
if __name__=="__main__":measure(STAGE if "--stage" in sys.argv else OUT)
