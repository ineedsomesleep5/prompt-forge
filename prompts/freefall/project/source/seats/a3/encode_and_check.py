"""Encode and fully decode FREEFALL, CPU only. Publish the candidate only after mandatory checks pass."""
import argparse, json, subprocess, time, shutil
from fractions import Fraction
from concurrent.futures import ThreadPoolExecutor
from a3io import *
import soundfile as sf
START=time.monotonic()
SHEET=[1,89,144,209,292,385,447,495,560,618,652,713]
def log(*msg):
    print(f"[{time.monotonic()-START:6.1f}s]",*msg,flush=True)

def read_json(cmd):
    return json.loads(subprocess.check_output(list(map(str,cmd)),text=True,encoding='utf8'))

def loudness(path):
    run=subprocess.run([FFMPEG,"-nostdin","-hide_banner","-threads","2","-i",str(path),"-vn","-af",
                        "loudnorm=I=-16:LRA=11:TP=-1.5:print_format=json","-f","null","-"],
                       capture_output=True,encoding='utf8',errors='replace',check=True)
    stats=json.loads(run.stderr[run.stderr.rfind("{"):run.stderr.rfind("}")+1])
    return {k:float(v) for k,v in stats.items() if k.startswith("input_")}

def preflight(a):
    report=json.loads((HERE/'audio_qc/mix_report.json').read_text())
    if sha(a.audio)!=report['wav_sha256']: raise ValueError('WAV not the approved mix')
    info=sf.info(a.audio)
    if (info.frames,info.channels,info.samplerate)!=(1440000,2,48000):raise ValueError('Wrong sound format')
    import finish,render_final as driver,snapshot
    expected=finish.revision()
    # Sound can span multiple frozen cameras, with a possible picture repair.
    # Evaluate the exact camera row used at every frame, not the snapshot's name.
    heard=[]
    for lo,hi,key in report['camera_order']:
        records=json.loads((ROOT/key).read_text(encoding='utf-8-sig'))['frames']
        if lo!=len(heard)+1:raise ValueError('Missing camera frames in sound report')
        heard.extend(records[lo-1:hi])
    if len(heard)!=720:raise ValueError('Incomplete audio camera')
    seen={}
    for filename,digest in report['inputs'].items():
        if sha(ROOT/filename)!=digest:raise ValueError(f'Audio input changed {filename}')
    records={}
    snapshots={}
    sources={}
    by_snapshot={}
    def verify_source(n):
        name=f'{n:04d}'
        record=json.loads((a.src/'_stamps'/(name+'.json')).read_text())
        png=a.src/(name+'.png')
        if record['frame']!=n or record['sha256']!=sha(png):raise ValueError(f'Bad PNG {n}')
        if record['grade']!=expected:raise ValueError(f'Stale grade {n}')
        raw=driver.rawfile(RAW,n)
        rec=driver.load_json(driver.stampfile(RAW,n))
        if rec['frame']!=n or record['input']!=rec['sha256'] or rec['sha256']!=sha(raw):
            raise ValueError(f'Raw or grade changed {n}')
        if rec['settings']['res']!=[1920,1080] or rec['settings']['test']:raise ValueError(f'Wrong source {n}')
        if rec['fingerprint']!=record['fingerprint'] or rec['fingerprint']!=snapshot.digest(rec['settings']):
            raise ValueError(f'Fingerprint mismatch {n}')
        return rec,record
    with ThreadPoolExecutor(5) as pool:
        for n,(raw,grade) in enumerate(pool.map(verify_source,range(1,721)),1):
            key=raw['snapshot']
            if key not in snapshots:
                snapshots[key]=driver.source_record(key)
                seen[key]=json.loads((snapshot.tree(key)/'layout/camera.json').read_text(encoding='utf-8-sig'))['frames']
            if any(seen[key][n-1][prop]!=heard[n-1][prop] for prop in ('frame','matrix','lens')):
                raise ValueError(f'Audio and picture camera mismatch at frame {n}')
            if snapshots[key]!=raw['settings']['source']:raise ValueError(f'Unknown lock {n}')
            if raw['settings'].get('mode')=='--final':
                driver.profile_at(snapshot.tree(key),n,{n:raw.get('cycles')})
            if raw['rgb'] in sources:raise ValueError(f'Duplicate raw f{n} and {sources[raw["rgb"]]}')
            sources[raw['rgb']]=n
            by_snapshot.setdefault(key,[]).append(n)
            records[n]=dict(snapshot=key,render=raw['fingerprint'],exr=raw['sha256'],png=grade['sha256'],cycles=raw.get('cycles'))
    log('PASS 720 frames with verified snapshots, EXRs, grades and WAV')
    return dict(snapshots=snapshots,by_snapshot={k:ranges(v) for k,v in by_snapshot.items()},
                grade=expected,wav=report['wav_sha256'],frames=records)

def encode(a,video):
    summary="Original score. Single-note samples from Salamander Grand Piano v3 by Alexander Holm, CC BY 3.0 https://creativecommons.org/licenses/by/3.0/ https://sfzinstruments.github.io/pianos/salamander/"
    credits=(ROOT/'final/audio_credits.txt').read_text(encoding='utf8')
    if 'InspectorJ' in credits:
        summary+=' | Marble, Rolling on Wood, A.wav by InspectorJ (www.jshaw.co.uk) of Freesound.org, CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ https://freesound.org/people/InspectorJ/sounds/429104/'
    summary+=' | Samples edited, retuned, filtered and mixed. Additional CC0 field recordings listed in audio_credits.txt.'
    credit=['-metadata','title=FREEFALL','-metadata','comment='+summary]
    cmd=[FFMPEG,"-y","-nostdin","-hide_banner","-loglevel","warning","-stats","-stats_period","4",
         "-threads","4","-framerate","24","-start_number","1","-i",str(a.src/"%04d.png"),"-i",str(a.audio),
         "-map","0:v:0","-map","1:a:0","-map_metadata","-1","-t","30.000",
         "-filter_threads","2","-vf","scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709",
         "-x264-params","colorprim=bt709:transfer=bt709:colormatrix=bt709",
         "-c:v","libx264","-preset",a.preset,"-threads:v","12","-profile:v","high","-level:v","4.1",
         "-crf",str(a.crf),"-maxrate","47M","-bufsize","58M","-g","48","-keyint_min","24",
         "-sc_threshold","0","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709",
         "-colorspace","bt709","-color_range","tv","-fps_mode","cfr","-r","24",
         "-c:a","aac","-b:a","320k","-ar","48000","-ac","2",*credit,"-movflags","+faststart",str(video)]
    subprocess.run(cmd,check=True)

def faststart(video):
    with video.open("rb") as f:
        while True:
            hdr=f.read(8)
            if len(hdr)!=8:return False
            if hdr[4:]==b"moov": return True
            if hdr[4:]==b"mdat": return False
            size=int.from_bytes(hdr[:4],"big")
            if size<8:return False
            f.seek(size-8,1)

def timing(video):
    frames=read_json([FFPROBE,'-v','error','-select_streams','v','-show_packets','-show_entries','packet=pts_time','-of','json',video])['packets']
    stamps=sorted(float(p['pts_time']) for p in frames)
    return max(abs(t-n/24) for n,t in enumerate(stamps))

def aac_offsets(video,mix):
    from scipy import signal
    data=subprocess.check_output([FFMPEG,'-nostdin','-v','error','-xerror','-i',str(video),'-vn','-ac','2','-ar','48000','-f','f32le','pipe:1'])
    y=np.frombuffer(data,'<f4').reshape(-1,2)
    src=sf.read(mix,dtype='f',always_2d=True)[0]
    if len(y)<len(src):raise ValueError('Truncated AAC')
    ans={}
    for f in (63,74,85,97,229,342,418,447,495,615,632,650,685):
        i=(f-1)*2000
        ref=src[i-4000:i+16000].mean(axis=1)
        v=y[i-7000:i+19000].mean(axis=1)
        corr=signal.correlate(v,ref,mode='valid',method='fft')
        j=int(corr.argmax())
        rho=float(corr[j]/max(1.e-12,np.linalg.norm(ref)*np.linalg.norm(v[j:j+len(ref)])))
        ans[f]=dict(offset=j-3000,correlation=round(rho,5))
    return ans

def decode(video,folder,refs=None):
    """Check every decoded picture. Look for dead images before and after grain, plus rapid flashes."""
    cmd=[FFMPEG,"-nostdin","-hide_banner","-loglevel","error","-xerror","-threads","5","-i",str(video),
         "-an","-filter_threads","2","-vf","scale=in_range=tv:out_range=full:in_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=bgr24",
         "-fps_mode","passthrough","-f","rawvideo","pipe:1"]
    count=0
    seen,repeat,black,still,levels,motion={},{},[],[],[],[]
    sheet=np.zeros((4*360,3*640,3),np.uint8)
    prev=None
    matches={}
    transitions=[]
    saturations=[]
    history=[]
    with subprocess.Popen(cmd,stdout=subprocess.PIPE,bufsize=8*1024*1024) as proc:
        while True:
            b=proc.stdout.read(1920*1080*3)
            if not b:break
            count+=1
            h=hashlib.blake2b(b,digest_size=16).hexdigest()
            if h in seen: repeat[count]=seen[h]
            seen[h]=count
            image=np.frombuffer(b,np.uint8).reshape(1080,1920,3)
            if count==1:
                cv2.imwrite(str(folder/"first.png"),image,[cv2.IMWRITE_PNG_COMPRESSION,2])
            if count in SHEET:
                row,col=divmod(SHEET.index(count),3)
                sheet[row*360:(row+1)*360,col*640:(col+1)*640]=cv2.resize(image,(640,360),interpolation=cv2.INTER_AREA)
            tiny=cv2.resize(image,(240,135),interpolation=cv2.INTER_AREA)
            if count in SHEET and refs is not None:
                reference=cv2.imread(str(refs/f"{count:04d}.png"))
                target=cv2.resize(reference,(240,135),interpolation=cv2.INTER_AREA)
                d=tiny.astype(np.float32)-target
                dark=target.max(axis=2)<25
                matches[count]=dict(rgb_mae=round(float(np.mean(abs(d))),3),
                                     dark_bias=round(float(d[dark].mean()),3) if dark.any() else 0.,
                                     channel_bias=np.mean(d,axis=(0,1))[::-1].round(3).tolist())
            luma=cv2.transform(tiny,np.array([[.0722,.7152,.2126]],np.float32))
            levels.append(round(float(luma.mean()),3))
            linear=(tiny.astype('f')/255.)**2.2
            y=cv2.transform(linear,np.array([[.0722,.7152,.2126]],np.float32))
            red=np.maximum(0.,linear[...,2]-linear[...,0]-linear[...,1])
            if history:
                # Opposing changes in display luminance or saturated red over >=25% of frame.
                # Also catch ramps that take two or three frames. Collapse continuing transitions
                # of the same sign when testing the rolling one-second windows below.
                for index,(channel,events) in enumerate(((y,transitions),(red,saturations))):
                    for prior in reversed(history):
                        old=prior[index]
                        d=channel-old
                        plus=np.mean((d>.10)&(old<.8))
                        minus=np.mean((d<-.10)&(channel<.8))
                        if max(plus,minus)>=.25:
                            events.append((count,1 if plus>minus else -1,round(float(max(plus,minus)),4)))
                            break
            history=(history+[(y,red)])[-3:]
            if levels[-1]<1.8 and (np.count_nonzero(luma>9)<max(10,luma.size//1000)):
                black.append(count)
            if prev is not None:
                diff=cv2.absdiff(tiny,prev)
                delta=float(np.mean(diff))
                motion.append(round(delta,5))
                if delta<.09 and np.count_nonzero(diff>2)<diff.size*.001:
                    still.append(count)
            prev=tiny
            if count%180==0: log("Decoded",count)
        if proc.wait(): raise RuntimeError("Decode failed")
    # Three or more near-identical successive intervals (four frames), including lossy near-duplicates.
    frozen=[n for n in still if n-1 in still and n-2 in still]
    changes=np.diff(levels)
    jumps=np.where(abs(changes)>38)[0]+2
    turns=[]
    for i in jumps:
        if not turns or changes[i-2]*changes[turns[-1]-2]<0:
            turns.append(int(i))
    flash_windows=[int(f) for f in turns if sum(f<=j<f+24 for j in turns)>=8]
    for series in (transitions,saturations):
        switches=[]
        for event in series:
            if not switches or event[1]!=switches[-1][1]:switches.append(event)
        flash_windows.extend(f for f,sign,area in switches if sum(f<=e[0]<f+24 for e in switches)>=8)
    candidates=sorted(set(flash_windows))
    # The broad sweep counts broadening in one region and fading in a
    # different region as a possible flash. A return in the same screen area
    # is required to confirm it. Preserve the original candidates, and retain
    # the independent global change gate even when local motion is clean.
    from flash_check import run as check_returns
    returns=check_returns(video,folder/'flash_details.json')
    global_windows=[int(f) for f in turns if sum(f<=j<f+24 for j in turns)>=8]
    flash_windows=sorted(set(global_windows+returns['flagged']))
    if not cv2.imwrite(str(folder/"contact_sheet.jpg"),sheet,[cv2.IMWRITE_JPEG_QUALITY,96]):
        raise OSError("Contact sheet write failed")
    return dict(decoded=count,black=black,repeated=repeat,near_static=still,freeze_ends=frozen,
                flash_review=flash_windows,flash_candidates=candidates,flash_returns=returns,large_luma_steps=transitions,large_red_steps=saturations,mean_luma=levels,mean_change=motion,sheet=SHEET,png_matches=matches)

def verify(video,folder,refs=None,mix=None):
    report={}
    failures=[]
    def check(key,passed,detail,required=True):
        state="PASS" if passed else ("FAIL" if required else "WARN")
        log(f"{state}  {key}  {detail}")
        if not passed and required: failures.append(key)
        report[key]=[state,detail]
    probe=read_json([FFPROBE,"-v","error","-show_streams","-show_format","-of","json",video])
    v=next(s for s in probe["streams"] if s["codec_type"]=="video")
    a=next(s for s in probe["streams"] if s["codec_type"]=="audio")
    check("frames",int(v["nb_frames"])==720,v["nb_frames"])
    check("size",(v["width"],v["height"])==(1920,1080),f'{v["width"]}x{v["height"]}')
    check("fps",all(Fraction(v[k])==24 for k in ("avg_frame_rate","r_frame_rate")),v["avg_frame_rate"])
    duration=[float(s["duration"]) for s in (v,a,probe["format"])]
    check("duration",all(abs(t-30)<.0005 for t in duration)," / ".join(f"{t:.3f} s" for t in duration))
    pix=[v["codec_name"],v["profile"],v["pix_fmt"]]
    check("format",pix==["h264","High","yuv420p"]," ".join(pix))
    color=[v.get(k,"unknown") for k in ("color_space","color_transfer","color_primaries","color_range")]
    check("color",color==["bt709"]*3+["tv"]," ".join(color))
    check("faststart",faststart(video),"moov before mdat")
    vrate=float(v["bit_rate"])/1e6
    check("bitrate",0<vrate<=50,f"{vrate:.2f} Mbit/s video, {float(probe['format']['bit_rate'])/1e6:.2f} total",False)
    check("audio",(a["codec_name"],a["sample_rate"],a["channels"])==("aac","48000",2),
          f'{a["codec_name"]} {a["sample_rate"]} Hz {a["channels"]} channels')
    loud=loudness(video)
    check("loudness",abs(loud["input_i"]+16)<.6,f'{loud["input_i"]:.2f} LUFS')
    check("true_peak",loud["input_tp"]< -1.5,f'{loud["input_tp"]:.2f} dBTP')
    err=timing(video)
    check('frame_times',err<.000001,f'maximum timestamp error {err:.7f} s')
    if mix and mix.is_file():
        offsets=aac_offsets(video,mix)
        check('AAC alignment',max(abs(i['offset']) for i in offsets.values())<=1 and min(i['correlation'] for i in offsets.values())>.9,offsets)
    pictures=decode(video,folder,refs)
    if pictures["png_matches"]:
        mae=max(x["rgb_mae"] for x in pictures["png_matches"].values())
        bias=max(abs(x["dark_bias"]) for x in pictures["png_matches"].values())
        check("PNG match",mae<4.0 and bias<2.0,f"12 frames, worst 8x8 mean RGB error {mae:.2f} codes, dark bias {bias:.2f}")
    check("decoded",pictures["decoded"]==720,pictures["decoded"])
    for k in ("black","repeated","freeze_ends","flash_review"):
        check(k,not pictures[k],pictures[k])
    report.update(pictures=pictures,loudness_data=loud,failures=failures,sha256=sha(video),bytes=video.stat().st_size)
    (folder/"checks.json").write_text(json.dumps(report,indent=2))
    if failures: raise SystemExit(f"Checks failed: {failures}. See {folder}")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--src",type=local,default=FINISHED)
    parser.add_argument("--audio",type=local,default=MIX)
    parser.add_argument("--out",type=local,default=ROOT/"final")
    parser.add_argument("--preset",choices=("veryfast","faster","fast","medium","slow"),default="medium")
    parser.add_argument("--check-only",action="store_true")
    parser.add_argument("--crf",type=float,default=14.5)
    a=parser.parse_args()
    stage=a.out/'_candidate'
    stage.mkdir(exist_ok=True,parents=True)
    video=(a.out if a.check_only else stage)/'freefall.mp4'
    if not a.check_only:
        proof=preflight(a)
        save_json(stage/'provenance.json',proof)
        shutil.copyfile(HERE/'audio_qc/mix_report.json',stage/'sound_checks.json')
        encode(a,video)
    verify(video,stage,a.src if (a.src/'0720.png').is_file() else None,a.audio)
    from check_audio import check as check_sound
    qc=json.loads((HERE/'audio_qc/mix_report.json').read_text())
    audio_report=check_sound(a.audio,qc,video,strict=True)
    save_json(stage/'audio_alignment.json',audio_report)
    names=['contact_sheet.jpg','first.png','checks.json','audio_alignment.json','flash_details.json']
    if not a.check_only:names+=['provenance.json','sound_checks.json','freefall.mp4']
    for name in names:(stage/name).replace(a.out/name)
    log('Checked',a.out/'freefall.mp4')
    return 0
if __name__=='__main__':raise SystemExit(main())
