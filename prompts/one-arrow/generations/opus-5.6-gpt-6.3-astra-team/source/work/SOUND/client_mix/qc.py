"""Measure the actual written files. Run through tools/q.py run."""
import sys
sys.dont_write_bytecode=True
from edit import (ROOT,OUT,STAGE,STEMS,EV,N,SPF,RATE,path,sample,filterband,peak,rms,db,
                  sf,true_curve,meter,np)
import subprocess,csv,re
def ebu(p):
    result=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",str(p),"-vn",
        "-af","ebur128=peak=true:framelog=verbose","-f","null","-"],check=True,
        stderr=subprocess.PIPE,encoding="utf-8",errors="replace")
    text=result.stderr.split("Summary:")[-1]
    return [float(re.search(key+r"\s+(-?[\d.]+)",text)[1]) for key in ("I:","LRA:","Peak:")]
def check(dest):
    p=dest/"one_arrow_mix.wav"
    y,rate=sf.read(p)
    stems={}
    for name in (*STEMS,"mix"):
        file=dest/f"one_arrow_{name}.wav"
        info=sf.info(file)
        assert (info.samplerate,info.channels,info.frames,info.subtype)==(RATE,2,N,"PCM_24")
        if name!="mix": stems[name]=sf.read(file)[0]
    error=peak(y-sum(stems.values()))
    assert error==0
    assert peak(y[sample(EV["arrow_stopped"]):sample(EV["real_time"])])==0
    assert peak(y[sample(EV["black"]):])==0
    ff,lra,tp=ebu(p)
    li=meter(y)
    cross=db(peak(true_curve(y,8)))
    print(f"Integrated {li:.3f} LUFS / {ff:.1f} LUFS, LRA {lra:.1f} LU, {tp:.1f} dBTP, 8x {cross:.3f} dBTP")
    assert abs(ff+14)<=.1 and abs(li+14)<.08 and max(tp,cross)<-1
    mono=y.mean(1)
    phone=filterband(mono,285,5300,4)
    corr=np.corrcoef(y.T)[0,1]
    with (dest/"edit.csv").open(encoding="utf8",newline="") as fp:
        edit=list(csv.DictReader(fp))
    markers={"release":"snap","nock_leaves_string":"twang","swords":"blade","banner_touch":"mitt",
             "points_meet":"blade","hand_shut":"mitt","real_time":"blade","blink":"bead"}
    rows=["# ONE ARROW / sound QC","",
          f"The print runs {len(y)/RATE:.3f} seconds ({N:,} stereo sample frames). "
          "All six WAVs are 48 kHz, 24-bit integer PCM. The sum of the five stems is sample-identical to the mix.",
          "",f"FFmpeg EBU R128 measured {ff:.1f} LUFS integrated, {lra:.1f} LU loudness range and {tp:.1f} dBTP. "
          f"A separate measurement gave {li:.3f} LUFS integrated and {cross:.2f} dBTP at 8x oversampling.",
          "",f"Stereo correlation is {corr:.2f}. Mono fold-down is {meter(mono):.1f} LUFS. "
          f"A mono speaker simulation with 285 Hz and 5.3 kHz cutoffs measures {meter(phone):.1f} LUFS.",
          "",f"All samples from frame {EV['arrow_stopped']} through {EV['real_time']-1} and from frame {EV['black']} through 864 are zero.",
          "","## Attacks","",
          "Frame 1 starts at sample zero. Attack is the first sample at 20% of the isolated source peak "
          "before reflection and linked gain. Pre and Peak measure the printed stem over the prior 20 ms "
          "and first frame respectively. The last two columns are mono 150 Hz to 2 kHz and simulated phone RMS "
          "over the first frame of the complete mix.",
          "","| Cue | Frame | Time (s) | Stem / cue | Pre RMS (dBFS) | Attack (ms) | Peak (dBFS) | Mids | Phone |",
          "|---|---:|---:|---|---:|---:|---:|---:|---:|"]
    mid=filterband(mono,150,2000,4)
    for key,tag in markers.items():
        f=EV[key]
        start=sample(f)
        bus={"real_time":"battle","blink":"close","nock_leaves_string":"flight"}.get(key,"impacts")
        hit=stems[bus][start:start+SPF]
        record=next(x for x in edit if x["source"]==tag and x["stem"]==bus and float(x["start_frame"])==f)
        first=sample(float(record["dry_attack_frame"]))-start
        assert 0<=first<SPF and peak(hit)>.001
        pre=db(rms(stems[bus][start-960:start]))
        row=f"| {key.replace('_',' ')} | {f} | {start/RATE:.5f} | {bus} / {tag} | {pre:.1f} | {1000*first/RATE:.2f} | {db(peak(hit)):.1f} | {db(rms(mid[start:start+SPF])):.1f} | {db(rms(phone[start:start+SPF])):.1f} |"
        rows.append(row)
        print(row)
    rows+=["","## Beat measurements","","| Beat | Frames | RMS dBFS | Peak dBFS | Phone RMS | Correlation |",
           "|---|---|---:|---:|---:|---:|"]
    for key,(lo,hi) in path.BEATS.items():
        sel=slice(sample(lo),sample(hi+1))
        x=y[sel]
        row=f"| {key} | {lo}–{hi} | {db(rms(x)):.1f} | {db(peak(x)):.1f} | {db(rms(phone[sel])):.1f} | {np.corrcoef(x.T)[0,1]:.2f} |"
        rows.append(row)
        print(row)
    (dest/"QC.md").write_text("\n".join(rows)+"\n",encoding="utf-8")
if __name__=="__main__": check(STAGE if "--stage" in sys.argv else OUT)
