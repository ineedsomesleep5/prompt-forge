"""Audit the released MP4 only after RENDER has encoded and published it.
Use --validate for local offset controls without any FFmpeg or GPU job.
Use --prepare to refresh the CPU signature cache during production.
"""
from native_cache import *
from scipy.ndimage import uniform_filter1d
from datetime import datetime
FINAL=ROOT/'final'/'closing-time.mp4'
SOURCES=FINAL.with_name('sources.json')

def movement(ref,raster,rr=4):
    """Independent 7-picture matching. Determine the best time offset for
    each frame over its neighbours. If visually ambiguous, prefer actual PTS.
    Return all margins, including visually weak matches, for human inspection.
    """
    n=len(ref)
    assert ref.shape==raster.shape
    cols=[]
    for d in range(-rr,rr+1):
        ij=np.arange(n)+d
        diff=[]
        for k in range(0,n,32):
            dst=ij[k:k+32].clip(0,n-1)
            source=ref[k:k+len(dst)].astype('f4')
            diff.append(np.abs(source-raster[dst]).mean(axis=(1,2),dtype='f8'))
        item=np.concatenate(diff)
        cols.append(item)
    costs=np.stack(cols,axis=1)
    blended=uniform_filter1d(costs,7,axis=0,mode='nearest')
    positions=np.arange(n)
    blended[positions[:,None]+np.arange(-rr,rr+1)[None,:]<0]=np.inf
    blended[positions[:,None]+np.arange(-rr,rr+1)[None,:]>=n]=np.inf
    best=np.argmin(blended,axis=1)
    advantage=blended[:,rr]-blended[positions,best]
    # A competing offset within 0.04 code values is an ambiguous visual match.
    # Packet timestamps take precedence at that limit. Keep the raw result too.
    delay=np.where(advantage>.04,best-rr,0)
    return delay,best-rr,advantage,costs[:,rr]
def contacts(ver,q,v):
    # Lock check includes the D/F trim and the approved extra three F handles.
    reference=load(SOUND/'qc'/'v5.json')
    assert all(reference['sources'][k]==q['sources'][k] for k in ('camera.json','events.json'))
    plan_check('v5',reference)
    listed=cues(ver,v,q)
    important=set((f,n) for f,n,kind,ms in listed)
    rows=[]
    ids={r['id']:r for r in v['events']}
    placements=load(SOUND/'qc'/(ver+'_placement.json'))
    for d in placements:
        if not d['priority']:continue
        f,k=d['frame'],d['id']
        assert ids[k]['frame']==f and d['onset_ms'] is not None
        rows.append((f,k,'onset',d['onset_ms'],(f,k) in important))
    assert len(rows)==262 and sum(k.startswith('TICK_') for f,k,t,ms,_ in rows)==58
    for f,k,kind,ms in listed:
        if kind=='arcade title':rows.append((f,k,'title_chip',ms,True))
    pulse=load(CHECKS/f'pulses_{ver}.json')
    assert pulse['print_sha256']==q['print_sha256'] and pulse['pulses']==599 and not pulse['late']
    with (CHECKS/f'pulses_{ver}.csv').open(encoding='utf-8-sig') as stream:
        for d in csv.DictReader(stream):
            f,k=int(d['frame']),d['id']
            rows.append((f,k,'lamp_retry_or_first_strike',float(d['arrival20_ms']),k=='DIRECTORY'))
    assert len(rows)==863
    if ver.startswith('v6'):
        assert load(CHECKS/f'checked_{ver}.json')['sha256']==q['print_sha256']
        with (CHECKS/f'checked_direct_{ver}.csv').open(encoding='utf-8-sig') as stream:
            for d in csv.DictReader(stream):
                if d['id']=='ROCKET':rows.append((int(d['frame']),'ROCKET','bulb_chaser',float(d['arrival20_ms']),False))
        assert len(rows)==883
    assert all((f,k) in {(a,b) for a,b,ty,ms,hero in rows} for f,k in important)
    return sorted(rows)
def test_signature(x,y,times):
    assert len(x)==len(y)==len(times)==1440
    delay,possible,advantage,err=movement(x,y)
    actual=times*FPS+1
    rows=[]
    for i in range(len(x)):
        rows.append(dict(index=i+1,pts_frame=round(float(actual[i]),6),
            source_match=round(float(actual[i+delay[i]]),6),raw_best_shift=int(possible[i]),
            effective_shift=int(delay[i]),advantage=round(float(advantage[i]),5),luma_mae=round(float(err[i]),4)))
    return rows
def test_audio(x,y,items,pictures):
    result=[]
    # All placements use the signed-off isolated arrival time, never a later
    # strong return in the recording. The two clocks are tested independently.
    for f,k,kind,ms,primary in items:
        pic=pictures[f-1]['source_match']
        center=(f-1)*SPF+round(ms*SR/1000)
        i=max(0,min(center-3*SPF,len(x)-9*SPF))
        lag,corr=estimate(x,y,i,9*SPF)
        audio=1+(center+lag)/SPF
        result.append(dict(id=k,observation=kind,key_frame=f,picture=pic,sound=round(float(audio),6),
            separation=round(float(audio-pic),6),codec_lag_samples=lag,similarity=corr,isolated_ms=ms,requested=bool(primary)))
    return result
def validate(ver):
    q=load(SOUND/'qc'/(ver+'.json'))
    v=load(ROOT/q['assembly']/'events.json')
    work=contacts(ver,q,v)
    print('Timing observations',Counter(z[2] for z in work),'boundaries',len(set(f for f,k,c,m,p in work)))
    old=sf.read(SOUND/('mix_'+ver+'.wav'),dtype='float32',always_2d=True)[0]
    mock=[dict(source_match=i+1) for i in range(1440)]
    # Controls on real high-motion production frames, and known sample delays
    # on the actual held print, both within and beyond the one-frame limit.
    cache=np.memmap(ARRAY,mode='r',shape=SIZE,dtype='uint8')
    x=np.array(cache[410:550])
    assert np.all(np.max(x,axis=(1,2))>12)
    for d in (-2,0,2):
        delay=movement(x,np.roll(x,d,axis=0))[0]
        assert np.all(delay[8:-8]==d),(d,np.unique(delay[8:-8],return_counts=True))
    subset=work
    for d in (-2544,0,2544):
        report=test_audio(old,np.roll(old,d,axis=0),subset,mock)
        failures=[row['id'] for row in report if row['codec_lag_samples']!=d]
        assert not failures,(d,len(failures),failures[:8])
    print('Matched synthetic -2/0/+2 picture and -2544/0/+2544 sample delays on movie sources')
def main():
    current=load(SOUND/'qc'/'last_build.json')
    assert current['published']
    ver=current['version']
    assert digest(SOUND/'final_mix.wav')==current['print_sha256']
    assert digest(SOUND/'foley.json')==current['sources']['foley.json']
    assert FINAL.is_file()
    before=digest(FINAL)
    reference,records=cache(require=True)
    origin,encoded,v,q,movie=decode(FINAL,ver)
    assert q['print_sha256']==current['print_sha256']
    assert v['fps']==24 and len(origin)==len(encoded)==60*SR
    work=contacts(ver,q,v)
    y,times=movie_frames(movie,len(origin)//SPF)
    pictures=test_signature(reference,y,times)
    results=test_audio(origin,encoded,work,pictures)
    weak=[r for r in results if r['similarity']<.8]
    errors=[r for r in results if abs(r['separation'])>1.0]
    vmax=max(abs(r['pts_frame']-r['index']) for r in pictures)
    offsets=[r for r in pictures if r['effective_shift']!=0]
    assert digest(FINAL)==before and digest(SOUND/'final_mix.wav')==q['print_sha256']
    native=digest(ROOT/'frames'/'final_manifest.json')
    if SOURCES.is_file():
        receipts=load(SOURCES)
        assert receipts['film_sha256']==before and receipts['manifest_sha256']==native and receipts['mix_sha256']==q['print_sha256']
    stem='delivery_'+ver
    savecsv(stem+'_contacts.csv',results);savecsv(stem+'_frames.csv',pictures)
    report=dict(film_sha256=before,mix_sha256=q['print_sha256'],native_manifest=native,version=ver,
        source_rows=len(records),tested_audio_pairs=len(origin),frames=len(y),date=datetime.now().isoformat(timespec='seconds'),
        comparisons=dict(Counter(r['observation'] for r in results)),distinct_picture_boundaries=len(set(r['key_frame'] for r in results)),
        maximum_pts_deviation_frames=vmax,largest_local_audio_offset_samples=max(abs(r['codec_lag_samples']) for r in results),
        minimum_correlation=min(r['similarity'] for r in results),largest_separation_frames=max(abs(r['separation']) for r in results),
        mean_luma_error=round(float(np.mean([r['luma_mae'] for r in pictures])),5),largest_luma_error=max(r['luma_mae'] for r in pictures),
        ambiguous_nonzero_matches=sum(bool(r['raw_best_shift']) and not r['effective_shift'] for r in pictures),
        possible_picture_shifts=offsets,unresolved_audio=weak,over_one_frame=errors,
        method='Every native PNG signature vs each decoded picture and its neighbours. PTS on static or visually ambiguous frames. Direct isolated onset plus local AAC lag against the approved print. This does not prove individual audibility in the final stereo mix.')
    (CHECKS/(stem+'.json')).write_text(json.dumps(report,indent=1)+'\n')
    print({k:v for k,v in report.items() if k not in ('possible_picture_shifts','unresolved_audio','over_one_frame','method')})
    print('Picture shifts',len(offsets),'unresolved',len(weak),'over one frame',len(errors),errors[:3])
    if weak or errors or offsets or vmax:raise RuntimeError('Inspect observed alignment exceptions')
if __name__=='__main__':
    if '--validate' in sys.argv:validate(sys.argv[2])
    elif '--prepare' in sys.argv:cache()
    else:main()
