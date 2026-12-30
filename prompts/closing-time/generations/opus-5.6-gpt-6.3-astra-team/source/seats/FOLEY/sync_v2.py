"""V2 MP4 timing audit. Output to the board only on a confirmed error > 1 picture frame.
Track alignment is measured even where the hand is gone, the object is occluded,
or the encoded programme masks the individual sound. Timing there uses the
source animation key plus the isolated onsets from the matching direct pass.
"""
from mux_sync import *
import re
from collections import Counter
from PIL import Image
ROOT=BASE.parents[1]
FPS=24
SPF=SR//FPS
def cues(version,v,report):
    actual=load(SOUND/'qc'/(version+'_placement.json'))
    direct={r['id']:r for r in actual if r['priority']}
    boot=load(CHECKS/('front17_'+version+'.json'))
    assert boot['print_sha256']==report['print_sha256']
    titles={r['id']:r for r in boot['observations']}
    starts=sorted(e['frame'] for e in v['events'] if e['type']=='bank')[:6]
    checklist=[]
    for e in v['events']:
        name=e['id'];f=e['frame'];typ=e['type']
        if typ=='tick':kind='clock'
        elif typ=='bank' and f in starts:kind='opening'
        elif typ=='crt':kind='TV relay'
        elif name in titles:kind='arcade title'
        elif name in ('ESC_JAM','ESC_SLIP'):kind='drive'
        elif name.startswith('BOOTH_FLASH_'):kind='flash'
        elif name=='PALM':kind='palm'
        elif name.startswith('FROND_'):kind='frond'
        elif typ=='bank_off':kind='shutdown'
        elif name in ('CHAIR_CREAK','TABLE_DRIP'):kind='food court'
        else:continue
        d=direct[name]
        assert d['frame']==f and d['onset_ms'] is not None
        ms=d['onset_ms']
        if kind=='arcade title':
            assert f==titles[name]['relay_frame']
            f=titles[name]['title_target']
            ms=titles[name]['chip_direct_ms']
        checklist.append((f,name,kind,ms))
    counts=Counter(t for f,t in set((f,k) for f,n,k,m in checklist))
    assert len(checklist)==122 and counts['shutdown']==10
    assert Counter(k for f,n,k,m in checklist)==Counter({'clock':58,'opening':6,'TV relay':28,'arcade title':2,'drive':2,'flash':4,'palm':1,'frond':8,'shutdown':11,'food court':2})
    if any(e['id']=='DIRECTORY' for e in v['events']):
        with (CHECKS/('pulses_'+version+'.csv')).open(encoding='utf-8-sig') as handle:
            extra=[r for r in csv.DictReader(handle) if r['id']=='DIRECTORY']
        assert len(extra)==3
        for r in extra:
            checklist.append((int(r['frame']),'DIRECTORY','sign switch',float(r['arrival20_ms'])))
    return sorted(checklist)
def movie_frames(movie,total):
    # NUT is unnecessary. Consecutive uncompressed PGM frames are self-delimiting.
    # showinfo after the scale gives independent PTS for every decoded picture.
    args=[sys.executable,str(ROOT/'tools'/'bl.py'),'ff','FOLEY','-nostdin','-loglevel','info','-nostats','-copyts',
        '-i',str(movie),'-map','0:v:0','-an','-filter_threads','1','-vf','scale=240:135:flags=area:in_color_matrix=bt709:out_range=full,format=gray,showinfo',
        '-fps_mode','passthrough','-c:v','pgm','-threads','1','-f','image2pipe','pipe:1']
    p=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=ROOT)
    log=p.stderr.decode('utf8','replace')
    if p.returncode:raise RuntimeError(log[-1400:])
    tb=re.search(r'config in time_base:\s*(\d+)/(\d+)',log)
    assert tb,log[:750]
    timebase=int(tb.group(1))/int(tb.group(2))
    pts=[(int(a),int(b)) for a,b in re.findall(r'Parsed_showinfo[^]]*\]\s+n:\s*(\d+)\s+pts:\s*(-?\d+)',log)]
    assert len(pts)==total,(len(pts),log[-500:])
    seconds=np.array([b*timebase for a,b in pts])
    assert all(i==k for i,(k,t) in enumerate(pts))
    header=b'P5\n240 135\n255\n'
    size=240*135
    raw=p.stdout
    j=raw.find(header)
    assert j>=0,raw[:125]
    x=np.empty((total,135,240),np.uint8)
    for i in range(total):
        assert raw[j:j+len(header)]==header,i
        j+=len(header)
        x[i]=np.frombuffer(raw,dtype=np.uint8,count=size,offset=j).reshape(135,240)
        j+=size
    return x,seconds
def align_picture(x,times,png,f):
    # Compare a cue and its neighbouring frames to the original PNG sequence.
    # Aggregate across seven frames to reduce quantisation noise on static shots.
    # Half-size 2x2 area averages avoid fractional-pixel resampling bias.
    def rgb(p):
        with Image.open(p) as im:z=np.array(im.convert('RGB').resize((240,135),Image.Resampling.BOX),dtype='f4')
        return z[:,:,0]*.2126+z[:,:,1]*.7152+z[:,:,2]*.0722
    src=np.stack([rgb(png/f'f{i:04d}.png') for i in range(f-3,f+4)])
    errors={k:float(np.mean(abs(x[f-4+k:f+3+k]-src))) for k in range(-3,4)}
    best=min(errors,key=errors.get)
    if errors[0]-errors[best]<.06:best=0
    return float(times[f-1+best]*FPS+1),round(errors[0],4),round(errors[0]-errors[best],4)
def plan_check(version,q):
    stamp='preview2_sources.json' if version=='v4b' else version+'_plan_sources.json'
    plan=load(SOUND/'qc'/stamp)
    assert plan['reference']==version and set(plan['groups'])==set('ABCDEFGH')
    source=ROOT/q['assembly']
    assert digest(source/'events.json')==q['sources']['events.json']
    assert digest(source/'camera.json')==q['sources']['camera.json']
    full=load(source/'camera.json')
    events=load(source/'events.json')['events']
    lock=load(ROOT/'master'/'v2lock'/'take.json')['sections'] if version=='v5' else None
    review=load(ROOT/'master'/'v2lock'/'audit'/'review_timeline.json') if lock else None
    if review:
        assert digest(ROOT/'frames'/'fg_override.json')==review['override']
        for fix in review['replacement']:
            assert digest(BASE.parent/'CAMERA'/'out'/'v2lockframes'/f"f{fix['frame']:04d}.png")==fix['sha256']
        intervals=[(row['first'],row['last']) for row in review['sections'].values()]
        assert [n for a,b in sorted(intervals) for n in range(a,b+1)]==list(range(1,1441))
    # Section snapshots can carry the newer camera file, while the baked section
    # was built with an older one. Compare the actual active keys of both.
    cams={}
    for candidate in ('v2b','v2d'):
        path=ROOT/'master'/candidate/'camera.json'
        cams[digest(path)]=load(path)
    parts=set()
    for part,row in plan['groups'].items():
        kind=row['tag'].split('/')[0]
        if lock:
            assert kind==lock[part]['version'] and row['scene_sha256']==lock[part]['sha256'],(part,'lock mismatch')
            assert review['sections'][part]['sha256']==row['scene_sha256']
            assert any(all(row[k]==r[k] for k in ('first','last')) for r in (lock[part],review['sections'][part])),(part,'boundary mismatch')
        parts.add(kind)
        base=(ROOT/'master'/kind).resolve()
        assert base.is_relative_to((ROOT/'master').resolve())
        assert row['matches'],(part,'MIX plan mismatch')
        for name,hashval in row['sha256'].items():
            assert digest(base/name)==hashval,(part,name,'receipt changed')
        # Changes outside an assembled section must not invalidate that section.
        cut=review['sections'][part] if review else row
        a,b=cut['first'],cut['last']
        other=load(base/'camera.json')
        if lock:
            baked=cams[lock[part]['conform']['camera']]
            assert baked['sensor']==other['sensor']
            assert baked['frames'][a-1:b]==other['frames'][a-1:b],(part,'baked camera motion')
        assert full['sensor']==other['sensor']
        assert full['frames'][a-1:b]==other['frames'][a-1:b],(part,'different motion')
        starts=lambda items:{r['id']:r['frame'] for r in items if a<=r['frame']<=b}
        assert starts(events)==starts(load(base/'events.json')['events']),(part,'different cue key')
    return parts
def audit(movie,version,png):
    origin,encoded,v,q,movie=decode(movie,version)
    todo=cues(version,v,q)
    assert v['fps']==FPS and len(origin)==SR*60
    root=Path(png).resolve()
    assert root.is_relative_to(ROOT)
    parts=plan_check(version,q)
    pictures,times=movie_frames(movie,len(origin)//SPF)
    verified={}
    rows=[]
    for f,name,kind,ms in todo:
        if f not in verified:
            verified[f]=align_picture(pictures,times,root,f)
        vf,err,recovery=verified[f]
        center=(f-1)*SPF+round(ms*SR/1000)
        lag,corr=estimate(origin,encoded,center-3*SPF,9*SPF)
        assert corr>.80,(name,corr,'different source or offset too large for a local test')
        af=1+(center+lag)/SPF
        rows.append(dict(id=name,category=kind,source_frame=f,picture_frame=round(vf,5),sound_frame=round(af,5),
                delta_frames=round(af-vf,5),direct_ms=ms,encoded_lag_samples=lag,correlation=corr,luma_mae=err,
                improvement_at_best_shift=recovery))
    errors=[r for r in rows if abs(r['delta_frames'])>1.0]
    key='encoded_'+movie.stem+'_'+version
    savecsv(key+'.csv',rows)
    report=dict(movie=movie.relative_to(ROOT).as_posix(),movie_sha256=digest(movie),print_sha256=q['print_sha256'],assembly_check=sorted(parts),
        timeline_sha256=digest(ROOT/'master'/'v2lock'/'audit'/'review_timeline.json') if version=='v5' else None,
        frame_source=root.relative_to(ROOT).as_posix(),video_frames=len(pictures),audio_frames=len(origin),
        position_checks=len(rows),physical_cues=len(rows)-1,distinct_frames=len(verified),
        max_video_pts_deviation_frames=round(float(np.max(abs(times*FPS-np.arange(len(pictures))))),6),
        max_picture_error_frames=max(abs(r['picture_frame']-r['source_frame']) for r in rows),
        max_audio_offset_samples=max(abs(r['encoded_lag_samples']) for r in rows),
        min_correlation=min(r['correlation'] for r in rows),max_corrected_abs_delta_frames=max(abs(r['delta_frames']) for r in rows),
        exceptions=errors,
        method='Cue key and matching PNG against decoded picture timestamps. Isolated direct onset plus local AAC vs PCM lag. Masked and off-camera sources cannot be identified independently in a full stereo movie.')
    (CHECKS/(key+'.json')).write_text(json.dumps(report,indent=1))
    print('>1 frame',[(r['id'],r['picture_frame'],r['sound_frame']) for r in errors])
if __name__=='__main__':
    if '--validate' in sys.argv:
        version='v5'
        report=load(SOUND/'qc'/(version+'.json'))
        print('Assemblies',sorted(plan_check(version,report)))
        v=load(ROOT/report['assembly']/'events.json')
        rows=cues(version,v,report)
        print(len(rows),'checks,',len(rows)-1,'cues,',len({f for f,n,k,m in rows}),'frame boundaries',Counter(k for f,n,k,m in rows))
        rng=np.random.default_rng(124)
        x=rng.standard_normal((48000,2)).astype('f4')
        for lag in (-2311,0,2311):assert estimate(x,np.roll(x,lag,axis=0),5000,9*SPF)[0]==lag
        # Test two-frame shifts in the approved directory shot.
        directory=BASE.parent/'CAMERA'/'out'/'v2lockframes'
        frame=162
        source=np.zeros((frame+10,135,240),dtype='uint8')
        for i in range(frame-7,frame+8):
            with Image.open(directory/f'f{i:04d}.png') as im:
                a=np.array(im.convert('RGB').resize((240,135),Image.Resampling.BOX),dtype='f4')
                source[i-1]=(a[:,:,0]*.2126+a[:,:,1]*.7152+a[:,:,2]*.0722).round().astype('uint8')
        for lag in (-2,0,2):
            vf,_,recov=align_picture(np.roll(source,lag,axis=0),np.arange(len(source))/24,directory,frame)
            assert round(vf-frame)==lag,(lag,vf)
        print('Controls detected exact audio and picture offsets on both sides of the threshold')
    else:audit(ROOT/'board'/'preview'/'v2.mp4',sys.argv[1] if len(sys.argv)>1 else 'v5',BASE.parent/'CAMERA'/'out'/'v2lockframes')
