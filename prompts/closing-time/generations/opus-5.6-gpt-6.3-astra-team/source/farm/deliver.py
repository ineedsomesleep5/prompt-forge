"""Encode through tools/bl.py and check the actual delivery by decoding every frame.
    python farm/deliver.py --source frames/final --mix sound/final_mix.wav --dest final
Rehearsals require a different destination and may set --count. No resizing or temporal interpolation.
"""
from imaging import *
import argparse,ast,subprocess,struct,shutil
from fractions import Fraction
BL=ROOT/'tools'/'bl.py'
def getprobe():
    for n in ast.parse(BL.read_text('utf8')).body:
        if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='FF' for t in n.targets):
            return Path(ast.literal_eval(n.value)).with_name('ffprobe.exe')
    raise RuntimeError('No FF path in tools/bl.py')
def ff(log,*args):
    """Never launch FFmpeg directly."""
    cmd=[sys.executable,str(BL),'ff','RENDER','-nostdin','-filter_threads','2','-filter_complex_threads','2',*map(str,args)]
    print('FF',log.name,utc(),flush=True)
    with log.open('w',encoding='utf8') as out:
        rc=subprocess.call(cmd,stdout=out,stderr=subprocess.STDOUT,cwd=ROOT)
    data=log.read_text('utf8',errors='replace')
    if rc:raise RuntimeError(data[-2600:])
    return data
def probe(path):
    cmd=[str(getprobe()),'-v','error','-show_entries',
        'stream=index,codec_name,codec_type,profile,level,width,height,pix_fmt,color_range,color_space,color_transfer,color_primaries,sample_aspect_ratio,avg_frame_rate,r_frame_rate,time_base,start_time,duration,nb_frames,channels,channel_layout,sample_rate,bit_rate:format=format_name,duration,size,bit_rate,start_time',
        '-of','json',str(path)]
    return json.loads(subprocess.check_output(cmd,cwd=ROOT))
def faststart(path):
    boxes=[];size=path.stat().st_size
    with open(path,'rb') as h:
        while h.tell()+8<=size:
            pos=h.tell();n,name=struct.unpack('>I4s',h.read(8))
            if n==1:n=struct.unpack('>Q',h.read(8))[0]
            boxes.append(name.decode('ascii','replace'))
            if n<8 or pos+n>size:break
            h.seek(pos+n)
    return 'moov' in boxes and 'mdat' in boxes and boxes.index('moov')<boxes.index('mdat')
def encode(src,mix,dest,count,gain,preset,reuse=None):
    assert count>0
    if not reuse:
        missing=[f for f in range(1,count+1) if not framefile(src,f).is_file()]
        if missing:raise ValueError(f'Missing source frames {spans(missing)}')
        rgb=read(framefile(src,1))
        if rgb.shape!=(HEIGHT,WIDTH,3) or rgb.dtype!=np.uint8:raise ValueError('non-native first frame')
    audio=probe(mix)['streams'][0]
    if int(audio['sample_rate'])!=48000 or audio['channels']!=2 or float(audio['duration'])<count/FPS-.0001:raise ValueError(f'Wrong audio {audio}')
    tmp=dest/'candidate.mp4'
    if reuse and reuse==tmp:raise ValueError('cannot overwrite input')
    if reuse:
        inputs=['-i',reuse];video=['-c:v','copy']
    else:
        inputs=['-framerate',FPS,'-start_number',1,'-i',src/'f%04d.png']
        video=['-vf','scale=iw:ih:out_color_matrix=bt709:in_range=full:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
               '-c:v','libx264','-preset',preset,'-tune','grain','-profile:v','high','-level:v','4.1','-threads:v','5',
               '-b:v','20M','-minrate','20M','-maxrate','20M','-bufsize','10M','-g',FPS*2,'-keyint_min',FPS,
               '-x264-params','nal-hrd=cbr:force-cfr=1:threads=5:lookahead-threads=1:aq-mode=3:aq-strength=0.82:colorprim=bt709:transfer=bt709:colormatrix=bt709',
               '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-pix_fmt','yuv420p','-fps_mode','passthrough']
    ff(dest/'encode.log',*inputs,'-i',mix,'-map','0:v:0','-map','1:a:0','-map_metadata','-1','-map_chapters','-1',
       *video,'-af',f'atrim=end_sample={int(count*48000/FPS)},asetpts=PTS-STARTPTS,volume={gain:.3f}dB',
       '-c:a','aac','-profile:a','aac_low','-b:a','320k','-ac','2','-ar','48000','-t',f'{count/FPS:.9f}',
       '-movflags','+faststart','-video_track_timescale','24000',tmp)
    return tmp
def meter(path,dest):
    data=ff(dest/'loudness.log','-i',path,'-map','0:a:0','-af','loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json','-vn','-f','null','-')
    m=re.search(r'\{\s*"input_i"[^}]+\}',data)
    if not m:raise ValueError('No loudness JSON')
    return json.loads(m.group())
def still_ids(count):
    if count==FEND:return [ct.f(t) for t in (0,4.6,7.5,13,16,19,22,28.8,32.5,41,49,56)]
    return sorted(set(np.linspace(1,count,12).round().astype(int).tolist()))
def decode(path,src,dest,count):
    import av
    shots=still_ids(count);review=dest/'review';stills=dest/'stills'
    review.mkdir(exist_ok=True);stills.mkdir(exist_ok=True)
    compare=set(shots)|set(range(1,count+1,2*FPS))|{count}|set(ct.KEY_FRAMES)
    if count==FEND:
        for f in [97,277,421,577,745,865,868,1105]:compare.update([f-1,f])
    sheet=np.zeros((4*270,3*480,3),np.uint8);rows={};bad_pts=[];black=[];motion={};events=event_map()
    previous=None;frames=0;peak_bits=0;last_sizes=[];packet_bytes=0
    with av.open(str(path)) as container:
        v=container.streams.video[0];v.thread_count=2
        for packet in container.demux(v):
            if packet.size:
                packet_bytes+=packet.size;last_sizes.append(packet.size)
                if len(last_sizes)>FPS:last_sizes.pop(0)
                peak_bits=max(peak_bits,sum(last_sizes)*8)
            for frame in packet.decode():
                frames+=1;f=frames
                if frame.pts is None or frame.pts*frame.time_base!=Fraction(f-1,FPS):bad_pts.append(f)
                if (frame.width,frame.height)!=(WIDTH,HEIGHT):raise ValueError(f'Wrong shape f{f}')
                # Decode luma on its native limited-range Y plane for timing and flash measurements.
                plane=frame.planes[0]
                grid=np.frombuffer(plane,dtype=np.uint8).reshape(-1,plane.line_size)[:HEIGHT,:WIDTH]
                y=cv2.resize(grid,(160,90),interpolation=cv2.INTER_AREA)
                y=np.clip(np.rint((y.astype('float32')-16)*(255/219)),0,255).astype(np.uint8)
                r={'mean':round(float(y.mean()),3),'peak':int(y.max()),'crush':round(float((y<=3).mean()),4)}
                if r['mean']<1.2 or r['peak']<10:black.append(f)
                if previous is not None:
                    r.update(transition(previous,y))
                    if abs(r['jump'])>=9 or r['mae']>35:motion[f]=events.get(f,[])
                previous=y;rows[f]=r
                if f in compare:
                    rgb=frame.reformat(format='rgb24',src_colorspace='ITU709',dst_colorspace='ITU709').to_ndarray()
                    png(framefile(review,f),rgb)
                    if f in shots:
                        k=shots.index(f);row,col=divmod(k,3)
                        sheet[row*270:row*270+270,col*480:col*480+480]=cv2.resize(rgb,(480,270),interpolation=cv2.INTER_AREA)
                        orig=read(framefile(src,f))
                        r['decoded_rgb_mae']=round(float(cv2.absdiff(orig,rgb).mean()),3)
                        write(framefile(stills,f),framefile(src,f).read_bytes())
    png(dest/'contact.png',sheet)
    flash=flashes(rows)
    result={'frames':frames,'bad_timestamps':bad_pts,'black':black,'mean_first':rows[1]['mean'],'mean_last':rows[frames]['mean'],
            'peak_24_video_packets_mbps':round(peak_bits/1e6,3),'video_bytes':packet_bytes,
            'changes':flash,'jumps_without_cue':[f for f,ev in motion.items() if not ev],'still_frames':shots,
            'largest_step':max((abs(v.get('jump',0)),f) for f,v in rows.items()),'rows':rows}
    jsonfile(dest/'decoded.json',result)
    return result
def validate(path,info,level,qa,count):
    v,a=info['streams'];errors=[];duration=count/FPS
    def need(cond,msg):
        if not cond:errors.append(msg)
    need(v['codec_name']=='h264' and v['profile']=='High' and v['pix_fmt']=='yuv420p','video profile')
    need((v['width'],v['height'])==(WIDTH,HEIGHT) and v['sample_aspect_ratio']=='1:1','size or aspect')
    need(Fraction(v['avg_frame_rate'])==FPS and Fraction(v['r_frame_rate'])==FPS,'frame rate')
    need(int(v['nb_frames'])==count and qa['frames']==count and not qa['bad_timestamps'],'frame count or PTS')
    need(all(v.get(k)=='bt709' for k in ('color_primaries','color_transfer','color_space')) and v['color_range']=='tv','colour metadata')
    need(a['codec_name']=='aac' and a['channels']==2 and int(a['sample_rate'])==48000 and int(a['bit_rate'])>=256000,'audio format')
    need(all(abs(float(stream['duration'])-duration)<.001 and abs(float(stream.get('start_time',0)))<.001 for stream in (v,a,info['format'])),'duration or start time')
    need(faststart(path),'moov must precede mdat')
    need(not qa['black'],'black frames')
    need(qa['changes']['0.75']['max_pairs_in_one_second']<=3,'full-frame flash count')
    if count==FEND:
        need(18e6<=int(v['bit_rate'])<=22e6 and int(info['format']['bit_rate'])<25e6,'target bitrate')
        need(abs(float(level['input_i'])+16)<=.7,'integrated loudness')
        need(float(level['input_tp'])<=-1.5,'true peak')
    return errors
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--source',default='frames/final');p.add_argument('--mix',default='sound/final_mix.wav')
    p.add_argument('--dest',default='final');p.add_argument('--count',type=int,default=FEND)
    p.add_argument('--reuse');p.add_argument('--gain',type=float,default=0);p.add_argument('--preset',default='medium')
    p.add_argument('--audit-only',action='store_true')
    a=p.parse_args();src=local(a.source);dest=local(a.dest);mix=local(a.mix);dest.mkdir(parents=True,exist_ok=True)
    if dest==ROOT/'final':
        if a.count!=FEND:raise ValueError('short rehearsal cannot be a release')
        from source_notes import MIX_V6
        if not a.audit_only and (mix!=ROOT/'sound/final_mix.wav' or digest(mix)!=MIX_V6):
            raise ValueError('Delivery requires the approved v6 mix')
    t=time.monotonic();release=dest/'closing-time.mp4'
    path=release if a.audit_only else encode(src,mix,dest,a.count,a.gain,a.preset,local(a.reuse) if a.reuse else None)
    info=probe(path);jsonfile(dest/'ffprobe.json',info)
    lvl=meter(path,dest);jsonfile(dest/'loudness.json',lvl)
    print('ENCODED',info['format'],lvl,flush=True)
    qa=decode(path,src,dest,a.count)
    errors=validate(path,info,lvl,qa,a.count)
    if not errors and path!=release:replace(path,release);path=release
    changes=qa['changes'];shots=', '.join(map(str,qa['still_frames']))
    notes=f"""# Closing Time delivery checks

{path.name} · {utc()} · {path.stat().st_size:,} bytes · SHA-256 `{digest(path)}`

- Decoded {qa['frames']} frames. Incorrect timestamps {len(qa['bad_timestamps'])}. Blank frames {len(qa['black'])}. Fast start {faststart(path)}.
- Integrated loudness {lvl['input_i']} LUFS and true peak {lvl['input_tp']} dBTP after AAC decoding.
- First frame {qa['mean_first']:.2f} mean display luma, last {qa['mean_last']:.2f} on a 0–255 scale. Decoded first frame in review/f0001.png.
- Largest mean luma step {qa['largest_step'][0]:.2f} at f{qa['largest_step'][1]}. Unmatched brightness changes {qa['jumps_without_cue']}.
- Maximum opposing changes within 24 frames covering at least 75% of frame was {changes['0.75']['max_pairs_in_one_second']} pairs. At 25% coverage it was {changes['0.25']['max_pairs_in_one_second']}. Calculated on 160×90 area averages from decoded video luma with a threshold of 25/255 in the same direction. This is a production screen for sudden flashes.
- Peak consecutive 24 video packets {qa['peak_24_video_packets_mbps']:.3f} Mbit. Contact sheet from decoded frames {shots}. Stills preserve the matching pre-encode PNGs.
- Automated exceptions {errors or 'none'}. Manual review recorded separately.

## ffprobe

```json
{json.dumps(info,indent=2)}
```
"""
    write(dest/('CHECKS.md' if not errors else 'FAILED.md'),notes)
    print('AUDIT',errors,'seconds',round(time.monotonic()-t,2),'file',path,flush=True)
    if errors:sys.exit(1)
if __name__=='__main__':main()
