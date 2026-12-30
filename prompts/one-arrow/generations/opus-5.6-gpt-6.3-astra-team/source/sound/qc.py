"""Measure the actual written files. Run through tools/q.py run."""
import sys
sys.dont_write_bytecode=True
from edit import (ROOT,OUT,STAGE,STEMS,EV,N,SPF,RATE,path,sample,filterband,peak,rms,db,
                  sf,true_curve,meter,np)
import subprocess,csv,re,json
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
    hold=slice(sample(EV["arrow_stopped"]),sample(EV["real_time"]))
    black=slice(sample(EV["black"]),None)
    assert 0<peak(y[hold])<.22
    assert peak(y[black])>0 and peak(y[-40:])<.0001
    assert all(peak(v[black])==0 for k,v in stems.items() if k!="flight")
    assert peak(stems["score"][sample(EV["arrow_stopped"]):])==0
    alt=dest/"one_arrow_no_score.wav"
    alternate=sf.read(alt)[0]
    assert peak(y-stems["score"]-alternate)==0
    altinfo=sf.info(alt)
    assert (altinfo.frames,altinfo.channels,altinfo.samplerate,altinfo.subtype)==(N,2,RATE,"PCM_24")
    alt_lu,_,alt_tp=ebu(alt)
    assert abs(alt_lu+14)<=.1 and alt_tp<-1
    alt_cross=db(peak(true_curve(alternate,8)))
    assert alt_cross<-1
    print("No score",alt_lu,alt_tp)
    from metering import sections,describe,max_window
    table=sections(y)
    print("\n".join(describe(table)))
    top,loud=max_window(y)
    print("Top 500 ms",top,loud)
    assert 816<=top<=820
    # The brief uses a mono fold for the half-second comparison.
    results={row[0]:row for row in table}
    assert -9.1<results["Battle"][3]<-7.99
    assert results["Battle"][7]>-16 and results["Battle"][8]>-18
    assert results["Battle"][9]>results["Bow"][9]
    assert -12.8<results["Banner"][2]<-11.45
    assert all(results[n][5]>-6.8 for n in ("Spears","Melee","Banner","Fibres"))
    air_level=db(rms(stems["weather"][sample(778):sample(805)]))
    assert -61<air_level<-54
    assert peak(stems["score"][:sample(EV["release"])])==0
    assert peak(stems["score"][sample(200):sample(EV["swords"])])==0
    assert peak(stems["score"][sample(480):sample(EV["points_meet"])])==0
    assert all(line[6]>.05 for line in table)
    assert max(peak(v[hold]) for k,v in stems.items() if k not in ("close","weather"))==0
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
    timings=json.loads((dest/"motion.json").read_text(encoding="utf8"))
    glove=timings.get("glove",{})
    markers={"release":"snap","nock_leaves_string":"twang","swords":"blade","banner_touch":"mitt",
             "points_meet":"blade","hand_shut":"mitt","real_time":"blade","blink":"bead"}
    rows=["# ONE ARROW / sound QC","",
          f"The print runs {len(y)/RATE:.3f} seconds ({N:,} stereo sample frames). "
          "All eight WAVs are 48 kHz, 24-bit integer PCM. The sum of the six stems is sample-identical to the mix.",
          "",f"FFmpeg EBU R128 measured {ff:.1f} LUFS integrated, {lra:.1f} LU loudness range and {tp:.1f} dBTP. "
          f"A separate measurement gave {li:.3f} LUFS integrated and {cross:.2f} dBTP at 8x oversampling.",
          "",f"Stereo correlation is {corr:.2f}. Mono fold-down is {meter(mono):.1f} LUFS. "
          f"A mono speaker simulation with 285 Hz and 5.3 kHz cutoffs measures {meter(phone):.1f} LUFS.",
          "",f"The alternate is the exact sum of the five effects stems. FFmpeg measured {alt_lu:.1f} LUFS and {alt_tp:.1f} dBTP. The independent 8× true peak is {alt_cross:.2f} dBTP.",
          "",f"The loudest continuous 500 ms begins at frame {top:.3f} and measures {loud:.2f} dBFS RMS. "
          f"The air alone under the hold measures {air_level:.1f} dBFS over frames 778–804.",
          "",f"The score cuts at frame {EV['arrow_stopped']}. The hold contains air, a heartbeat, leather and one spark. Only the ring in the flight stem survives black at frame 847.",
          "","## Level and width","",
          "RMS uses both channels. Mid and Side are half the channel sum and difference. S/M gives side level relative to mid. "
          "Bass and phone measurements use the mono fold. All absolute levels are in dBFS.","",*describe(table),
          "","## Attacks","",
          "Frame 1 starts at sample zero. Attack is the first sample at 20% of the isolated source peak "
          "before reflection and linked gain. Pre and Peak measure the printed stem over the prior 20 ms "
          "and first frame respectively. The last two columns are mono 150 Hz to 2 kHz and simulated phone RMS "
          "over the first frame of the complete mix.",
          "","| Cue | Frame | Time (s) | Stem / cue | Pre RMS (dBFS) | Attack (ms) | Peak (dBFS) | Mids | Phone |",
          "|---|---:|---:|---|---:|---:|---:|---:|---:|"]
    mid=filterband(mono,150,2000,4)
    for key,tag in markers.items():
        f=glove.get("hit",EV[key]) if key=="hand_shut" else EV[key]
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
    rows+=["","## Secondary details","",
           "These edits retain the lead-in of each sound. The times below "
           "measure the isolated recording at its actual playback speed.",
           "","| Detail | Picture frame | Measurement | Sound frame | Offset (ms) |",
           "|---|---:|---|---:|---:|"]
    details=[
        ("First tear",EV["banner_touch"]+7,"impacts","rip","attack"),
        ("Feathers clear the cloth",EV["banner_through"],"impacts","banner","peak"),
        ("Look into lens",EV["blink"]+6,"close","hide","peak")]
    if glove:
        details[2:2]=[("Arm rising",glove["whip"],"close","swish","peak"),
                      ("First contact",glove["contact"],"close","leather","attack"),
                      ("Grip tightens",glove["closed"],"impacts","snap","peak")]
    if "wrap" in glove:
        details[0:0]=[("Spear near miss",185,"flight","fly","peak"),
                      ("Blade rises at left",402,"battle","knife","peak")]
        details[4:4]=[("Last fibres clear",658.5,"flight","staff","peak"),
                      ("Waiting exhale",glove["waiting"],"close","waiting breath2 mask","attack")]
        details.extend([("Fingers close",glove["wrap"],"close","hide","peak"),
                        ("Final exhale",820,"close","breath2 mask","attack"),
                        ("Last steam",830,"close","breath2 mask","peak")])
        details.append(("Archer exhales",108,"close","release breath2 mask","peak"))
        details.sort(key=lambda x:x[1])
    for title,target,bus,src,which in details:
        times=[float(x["dry_"+which+"_frame"]) for x in edit if x["stem"]==bus and x["source"]==src]
        actual=min(times,key=lambda t:abs(t-target))
        assert abs(actual-target)<1
        rows.append(f"| {title} | {target} | {which} | {actual:.4f} | {1000*(actual-target)/path.FPS:+.2f} |")
    if timings.get("turret"):
        assert not any(r["source"] in ("mud","step") and 352<=float(r["start_frame"])<=367 for r in edit)
        arm=next(x for x in edit if x["source"]=="swish" and x["stem"]=="close")
        assert abs(float(arm["start_frame"])-755)<1 and abs(float(arm["end_frame_exclusive"])-766)<1
        t=timings["turret"]
        seen=np.interp(.325,[q[1] for q in t],[q[0] for q in t])
        dist=np.interp(seen,[q[0] for q in t],[q[2] for q in t])
        heard=seen+dist*path.FPS/343
        report=next(float(r["dry_peak_frame"]) for r in edit if r["source"]=="split" and r["stem"]=="weather")
        assert abs(heard-report)<.01
        rows+=["","## Distant roof and approach","",
               f"The roof begins to sink at frame {t[0][0]}. Its sampled flare reaches 0.325 seconds of local motion "
               f"at frame {seen:.2f}. At {dist:.1f} m, a screen-time delay of {dist/343*1000:.0f} ms places "
               f"the first heavy wood break at {report:.3f}. The right-hand mud and footstep at 364 are removed.",
               "",f"The hand leaves the thigh at {glove['lift']}. The sleeve rush runs from frame {arm['start_frame']} "
               f"to {arm['end_frame_exclusive']}. The fingers close before the load transfers to the palm at {glove['hit']}. "
               "The last breath clears at 833. The blink begins closing at 833 and is shut on 834 and 835."]
    if timings.get("handle"):
        stop=EV["arrow_stopped"]
        pos=timings["handle"]
        before=[x for x in pos if x["frame"]<stop]
        still=[x for x in pos if x["frame"]>=stop]
        assert before[-1]["x"]<still[0]["x"] and all(abs(x["x"]-still[0]["x"])<1e-10 for x in still)
        assert peak(stems["impacts"][sample(stop):sample(EV["real_time"])])==0
        assert peak(stems["flight"][sample(stop):sample(EV["real_time"])])==0
        rows+=["","## Catch against the updated motion","",
               "These positions come from the saved "
               "flight curve and flex, sampled every quarter frame. At the stop the impact, flight and score "
               "stems all reach digital zero. The shaft continues to flex without a new impact sound.","",
               "| Frame | Point X (m) | Second bending mode at tail (mm) |","|---:|---:|---:|"]
        for p in pos:
            if p["frame"]%1==0:
                rows.append(f"| {int(p['frame'])} | {p['x']:.5f} | {p['tail_mm']:+.2f} |")
    cues=timings.get("spear_cues",[])
    if cues:
        nearest=max(cues,key=lambda r:abs(r[2]-r[0]))
        delta=abs(nearest[2]-nearest[0])
        assert delta<1,nearest
        rows+=["",f"All {len(cues)} lateral spear passes peak within one frame of closest approach. "
               f"The largest difference is {delta:.3f} frame at frame {nearest[0]}. "
               "The individual dry peaks are in the motion file under `spear_cues`."]
    layout=timings.get("layout_marks")
    if layout:
        matches=timings["army_matches"]
        assert len(matches)==len(layout)
        limit=max(abs(r[0]-r[-1]) for r in matches)
        assert limit<=.5001
        ref=next(x for x in layout if x[0]==185)
        rows+=["","## ARMY pass cross-check","",
               f"All {len(layout)} integer layout marks match a sound within {limit:.3f} frame. "
               "The animation includes sway, the moving soldiers and a further quiet pole at the edge of the range. "
               f"The pass at frame 185 is {ref[1]:.2f} m from the lens in the static layout. Its sound peaks at 185. "
               "The layout and the moving sample agree on the side and frame.",
               "","| Layout | Side | Animated minimum (frame) | Dry peak (frame) | Layout error (frames) |",
               "|---:|---|---:|---:|---:|"]
        for (cue,_,side,x),(f,s,vx,d,minimum,k,hit) in zip(layout,matches):
            assert f==cue and s==side and abs(x-vx)<.09,(cue,f,x,vx)
            rows.append(f"| {cue} | {side} | {minimum:.3f} | {hit:.3f} | {hit-cue:+.3f} |")
    gap=timings.get("shoulders",{})
    if "left" in gap and "right" in gap:
        rows+=["","## Passage between the soldiers","",
               "The distances refer to the lens and the centre of each neck wrap. "
               "Each peak was measured on the dry recording before echoes and master gain.",
               "","| Side | Distance (m) | Nearest frame | Sound | Dry peak | Offset (ms) |",
               "|---|---:|---:|---|---:|---:|"]
        for side,src in (("right","cloth"),("left","hide")):
            f,dist,pan=gap[side]
            peaks=[float(x["dry_peak_frame"]) for x in edit if x["stem"]=="close" and x["source"]==src]
            actual=min(peaks,key=lambda t:abs(t-f))
            assert abs(actual-f)<1,(side,f,actual)
            rows.append(f"| {side} | {dist:.3f} | {f:.3f} | {src} | {actual:.4f} | {1000*(actual-f)/path.FPS:+.2f} |")
    actors=timings.get("actors",{})
    if actors:
        rows+=["","## Lower camera","",
               "The animation was sampled at eighth-frame intervals. The first two rows follow the men. "
               "The last two follow the same spear, first past the arrow and then past the lens. "
               "Both passes use air with no collision.",
               "","| Approach | Distance (m) | Nearest frame | Sound | Dry peak | Offset (ms) |",
               "|---|---:|---:|---|---:|---:|"]
        for who,part,bus,src,title in [
            ("LISTEN","hat","close","cloth","Right hat"),
            ("TURNER","mouth","close","breath2","Left breath"),
            ("LOWER","point","flight","swish","Point over shaft"),
            ("LOWER","shaft","flight","staff","Lens over shaft")]:
            target,dist=actors[who][part][:2]
            peaks=[float(x["dry_peak_frame"]) for x in edit if x["stem"]==bus and x["source"]==src]
            actual=min(peaks,key=lambda t:abs(t-target))
            assert abs(actual-target)<1,(who,target,actual)
            rows.append(f"| {title} | {dist:.3f} | {target:.3f} | {src} | {actual:.4f} | {1000*(actual-target)/path.FPS:+.2f} |")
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
