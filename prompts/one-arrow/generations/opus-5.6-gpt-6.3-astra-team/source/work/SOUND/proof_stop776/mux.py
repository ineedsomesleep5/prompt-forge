"""Remux a local 36-second cut without changing its video stream. Check AAC sync."""
import sys
sys.dont_write_bytecode=True
import subprocess, json, argparse
from fractions import Fraction
from pathlib import Path
from edit import OUT,STAGE,ROOT,RATE,EV,SPF,N,sample,sf,np,signal
from qc import ebu
def probe(path):
    return json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams",
        "-show_entries","stream=index,codec_name,codec_type,width,height,duration,nb_frames,avg_frame_rate,"
        "start_time,channels,sample_rate","-of","json",str(path)]))["streams"]
def mux(src,dest):
    from picture import conform
    original=next(x for x in probe(src) if x["codec_type"]=="video")
    picture,description=conform(src,original)
    video=next(x for x in probe(picture) if x["codec_type"]=="video")
    assert abs(float(video["start_time"]))<.00005,video
    assert abs(float(video["duration"])-36)<.0001,video
    rate=Fraction(video["avg_frame_rate"])
    assert int(video["nb_frames"])==round(rate*36),video
    master=dest/"one_arrow_mix.wav"
    mp4=STAGE/"check_mux.mp4"
    subprocess.run(["ffmpeg","-hide_banner","-v","warning","-y","-i",str(picture),"-i",str(master),
        "-map","0:v:0","-map","1:a:0","-map_metadata","-1","-c:v","copy","-c:a","aac",
        "-b:a","320k","-ar","48000","-ac","2","-movflags","+faststart",str(mp4)],check=True)
    v,a=probe(mp4)
    for stream in (v,a):
        assert abs(float(stream["duration"])-36)<.0001 and abs(float(stream["start_time"]))<.00005
    assert a["channels"]==2 and int(a["sample_rate"])==RATE
    for key in ("codec_name","width","height","avg_frame_rate","nb_frames"):
        assert video[key]==v[key],(video,v)
    pcm=subprocess.check_output(["ffmpeg","-v","error","-i",str(mp4),"-map","0:a:0",
                                  "-acodec","pcm_f32le","-f","f32le","-"])
    check=np.frombuffer(pcm,dtype="<f4").reshape(-1,2)[:N]
    assert check.shape==(N,2)
    ref=sf.read(master)[0]
    li,lra,tp=ebu(mp4)
    assert tp<-1 and abs(li+14)<=.3,(li,lra,tp)
    rows=["# ONE ARROW / preview check","",
          description,"",
          f"Review video is {v['codec_name']}, {v['nb_frames']} frames at {float(rate):g} fps, "
          f"{v['width']} × {v['height']}. Both tracks start at 0.000 and end at 36.000 seconds.",
          "",f"Stereo AAC at 48 kHz, requested 320 kb/s. After decoding, FFmpeg measured {li:.1f} LUFS "
          f"integrated and {tp:.1f} dBTP. The master is the PCM WAV.",
          "","The offsets below compare the decoded preview against the WAV by cross-correlation. "
          "This checks encoder delay independently of the picture review.",
          "","| Event | Film frame | AAC offset (samples) | Similarity |","|---|---:|---:|---:|"]
    timing=json.loads((dest/"motion.json").read_text(encoding="utf8"))
    gl=timing.get("glove",{})
    low=timing.get("actors",{}).get("LOWER",{})
    cues={**EV,"first_tear":EV["banner_touch"]+7,"look_into_lens":EV["blink"]+6,
          "first_contact":gl.get("contact",EV["hand_shut"]),"fingers":gl.get("closed",773),
          "shaft_over_lens":low.get("shaft",[266.375])[0]}
    for name in ("release","nock_leaves_string","shaft_over_lens","swords","banner_touch","first_tear","banner_through",
                 "points_meet","first_contact","hand_shut","fingers","arrow_stopped","real_time","blink","look_into_lens","black"):
        f=cues[name]
        i=sample(f)
        # Include 83 ms on each side, testing up to one film frame of drift.
        x=ref[i-SPF*2:i+SPF*2].mean(1)
        y=check[i-SPF*3:i+SPF*3].mean(1)
        lag=int(np.argmax(signal.correlate(y,x,mode="valid",method="fft"))-SPF)
        similarity=np.corrcoef(x,y[SPF+lag:SPF+lag+len(x)])[0,1]
        assert abs(lag)<=2 and similarity>.93,(name,lag,similarity)
        rows.append(f"| {name.replace('_',' ')} | {f} | {lag} | {similarity:.4f} |")
    print("\n".join(rows))
    (STAGE/"check_mux.md").write_text("\n".join(rows)+"\n",encoding="utf-8")
    mp4.replace(dest/"preview_v2.mp4")
    if picture!=src: picture.unlink()
    (STAGE/"check_mux.md").replace(dest/"preview_v2_QC.md")
if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("picture",type=Path,nargs="?",default=ROOT/"stills/ASM/preview_v1.mp4")
    ap.add_argument("--stage",action="store_true")
    args=ap.parse_args()
    src=args.picture.resolve()
    assert src.is_relative_to(ROOT) and src.is_file(),src
    mux(src,STAGE if args.stage else OUT)
