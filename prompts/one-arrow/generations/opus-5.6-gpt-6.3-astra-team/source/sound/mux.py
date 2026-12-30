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
        "start_time,channels,sample_rate,color_space,color_range,color_transfer,color_primaries","-of","json",str(path)]))["streams"]
def mux(src,dest):
    from picture import conform
    original=next(x for x in probe(src) if x["codec_type"]=="video")
    picture,description=conform(src,original)
    video=next(x for x in probe(picture) if x["codec_type"]=="video")
    if picture!=src:
        assert video.get("color_range")=="tv" and all(video.get(k)=="bt709" for k in (
            "color_primaries","color_transfer","color_space")),video
        description+=" The colour matrix, transfer, primaries and limited range are tagged for Rec. 709."
    assert abs(float(video["start_time"]))<.00005,video
    assert abs(float(video["duration"])-36)<.0001,video
    rate=Fraction(video["avg_frame_rate"])
    assert int(video["nb_frames"])==round(rate*36),video
    master=dest/"one_arrow_mix.wav"
    mp4=STAGE/"check_mux.mp4"
    subprocess.run(["ffmpeg","-hide_banner","-v","warning","-y","-i",str(picture),"-i",str(master),
        "-map","0:v:0","-map","1:a:0","-map_metadata","-1","-c:v","copy","-c:a","aac",
        "-b:a","384k","-ar","48000","-ac","2","-movflags","+faststart",str(mp4)],check=True)
    if src.stem in ("preview_v1","preview_v1_sound"):
        description+=("\n\nThis first colour proof predates the lower pass between the soldiers and has the earlier stop at frame 776. "
                      "The attached print follows the director’s revised catch at frame 769 and hard stop at 772. "
                      "The motion samples for the revised gesture are in QC.md.")
    if src.stem=="frozen_picture":
        description+=("\n\nSound review from ASM’s frozen picture. Frames 1–120 use the full-rate R01 section movie. "
                      "Frames 121–499 are the v2f images held for three frames. The hold on 499 also covers 500. "
                      "Frames 501–551 use the v2 back-half images held for two frames through 550 and one frame at 551. Frames 552–846 are from the "
                      "R07–R11 clips with linear-light dissolves over their shared frames. The R07–R09 review clips are from revision 3. "
                      "ASM confirmed that the revision 4 spark adjustment leaves action and timing unchanged. "
                      "Black runs from 847 through 864. The holds affect picture only.")
    report=check_result(mp4,dest,description,video)
    (STAGE/"check_mux.md").write_text(report,encoding="utf-8")
    mp4.replace(dest/"preview_final.mp4")
    if picture!=src: picture.unlink()
    (STAGE/"check_mux.md").replace(dest/"preview_final_QC.md")

def check_result(mp4,dest,description,video=None,no_score=False):
    """Check a finished file without transcoding the video or writing to it."""
    streams=probe(mp4)
    v,a=[next(s for s in streams if s["codec_type"]==kind) for kind in ("video","audio")]
    master=dest/("one_arrow_no_score.wav" if no_score else "one_arrow_mix.wav")
    rate=Fraction(v["avg_frame_rate"])
    assert rate==24 and int(v["nb_frames"])==864,v
    for stream in (v,a):
        assert abs(float(stream["duration"])-36)<.0001 and abs(float(stream["start_time"]))<.00005
    assert a["channels"]==2 and int(a["sample_rate"])==RATE
    if video is not None:
        for key in ("codec_name","width","height","avg_frame_rate","nb_frames"):
            assert video[key]==v[key],(video,v)
    pcm=subprocess.check_output(["ffmpeg","-v","error","-i",str(mp4),"-map","0:a:0",
                                  "-acodec","pcm_f32le","-f","f32le","-"])
    check=np.frombuffer(pcm,dtype="<f4").reshape(-1,2)[:N]
    assert check.shape==(N,2)
    ref=sf.read(master)[0]
    li,lra,tp=ebu(mp4)
    assert tp<-1 and abs(li+14)<=.3,(li,lra,tp)
    if video is None:
        # Include the channel order and the quieter material between sync points.
        err=np.max(np.abs(ref-check))
        similarity=np.array([np.corrcoef(ref[:,ch],check[:,ch])[0,1] for ch in (0,1)])
        print(f"{master.name}, {li:.1f} LUFS, {tp:.1f} dBTP, {a['codec_name']} L/R correlation", similarity)
        assert np.min(similarity)>.99,similarity
        # The score is deliberately quiet enough for a wrong alternate to
        # sound close at normal level. Test the difference against the stem.
        score=sf.read(dest/"one_arrow_score.wav")[0]
        score_error=float(np.sum((check-ref)*score)/np.sum(score**2))
        assert abs(score_error)<.03,("Unexpected score level",score_error)
        if a["codec_name"].startswith("pcm_"):
            bound=0 if a["codec_name"]=="pcm_s24le" else 1/32768
            assert err<=bound,(a["codec_name"],err)
        encode=f"Codec {a['codec_name']}."
    else:
        encode="Stereo AAC at 48 kHz, requested 384 kb/s."
    rows=["# ONE ARROW / preview check","",
          description,"",
          f"Review video is {v['codec_name']}, {v['nb_frames']} frames at {float(rate):g} fps, "
          f"{v['width']} × {v['height']}. Both tracks start at 0.000 and end at 36.000 seconds.",
          "",f"{encode} After decoding, FFmpeg measured {li:.1f} LUFS "
          f"integrated and {tp:.1f} dBTP. The master is the PCM WAV.",
          "","The offsets below compare the decoded preview against the WAV by cross-correlation. "
          "This checks encoder delay independently of the picture review.",
          "","| Event | Film frame | AAC offset (samples) | Similarity |","|---|---:|---:|---:|"]
    timing=json.loads((dest/"motion.json").read_text(encoding="utf8"))
    gl=timing.get("glove",{})
    low=timing.get("actors",{}).get("LOWER",{})
    cues={**EV,"hand_shut":gl.get("hit",EV["hand_shut"]),"first_tear":EV["banner_touch"]+7,"look_into_lens":EV["blink"]+6,
          "first_contact":gl.get("contact",EV["hand_shut"]),"fingers":gl.get("closed",773),
          "shaft_over_lens":low.get("shaft",[266.375])[0]}
    shoulders={side+"_shoulder":row[0] for side,row in timing.get("shoulders",{}).items()}
    cues.update(shoulders)
    marks=["release","nock_leaves_string",*shoulders,"shaft_over_lens","swords","banner_touch","first_tear","banner_through",
           "points_meet","first_contact","hand_shut","fingers","arrow_stopped","real_time","blink","look_into_lens","black"]
    if gl.get("wrap"):
        additional={"archer_exhale":108,"near_miss":185,"first_snow":205,"second_snow":236,"lifted_blade":402.25,
                    "rafters":555.19,"last_fibres":658.5,"waiting_breath":gl["waiting"],
                    "sleeve":gl["whip"],"fist":gl["wrap"],"exhale":820,"last_steam":830}
        cues.update(additional)
        marks.extend(additional)
    for name in sorted(marks,key=cues.get):
        f=cues[name]
        i=sample(f)
        # Include 83 ms on each side, testing up to one film frame of drift.
        x=ref[i-SPF*2:i+SPF*2].mean(1)
        y=check[i-SPF*3:i+SPF*3].mean(1)
        lag=int(np.argmax(signal.correlate(y,x,mode="valid",method="fft"))-SPF)
        similarity=np.corrcoef(x,y[SPF+lag:SPF+lag+len(x)])[0,1]
        assert abs(lag)<=2 and similarity>.93,(name,lag,similarity)
        rows.append(f"| {name.replace('_',' ')} | {f} | {lag} | {similarity:.4f} |")
    report="\n".join(rows)+"\n"
    if video is None:
        report=report.replace("AAC offset","Audio offset")
    print(report,end="")
    return report
if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("picture",type=Path,nargs="?",default=ROOT/"work/SOUND/frozen_picture.mp4")
    ap.add_argument("--stage",action="store_true")
    ap.add_argument("--check",action="store_true",help="Check an existing local MP4 or MOV, read-only")
    ap.add_argument("--no-score",action="store_true",help="Check against the alternate WAV")
    args=ap.parse_args()
    if args.no_score and not args.check:
        ap.error("--no-score is only available for --check")
    src=args.picture.resolve()
    assert src.is_relative_to(ROOT) and src.is_file(),src
    dest=STAGE if args.stage else OUT
    if args.check:
        check_result(src,dest,src.relative_to(ROOT).as_posix(),no_score=args.no_score)
    else:
        mux(src,dest)
