"""Screen every displayed PNG, including any post-grade replacement, for flash and luma changes.
--follow caches SHA-keyed 160x90 Rec.709 luma grids while production proceeds.
--check locks these grids to the final manifest, then validates all 1,439 transitions.
"""
from imaging import *
import argparse,io
def signature(path):
    s=path.stat()
    return (s.st_mtime_ns,s.st_size)
def collect(source,cache,follow,manifest):
    grids={};keys={};seen={}
    while True:
        for f in range(1,FEND+1):
            p=framefile(source,f)
            try:stat=signature(p)
            except FileNotFoundError:continue
            if seen.get(f)==stat:continue
            expected=manifest['rows'][str(f)]['sha256'] if manifest else digest(p)
            file=cache/(str(f)+'_'+expected+'.npy')
            if file.is_file():
                y=np.load(file,allow_pickle=False)
                assert y.shape==(90,160) and y.dtype==np.uint8
            else:
                rgb=read(p)
                if signature(p)!=stat:continue
                assert rgb.shape==(HEIGHT,WIDTH,3) and digest(p)==expected
                _,y=summary(rgb);buf=io.BytesIO();np.save(buf,y,allow_pickle=False);write(file,buf.getvalue())
            seen[f]=stat;keys[f]=expected;grids[f]=y
            if len(grids)%120==0:print('NATIVE',len(grids),utc(),flush=True)
        if len(grids)==FEND or not follow:break
        time.sleep(7)
    return grids,keys
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--follow',action='store_true')
    p.add_argument('--check',action='store_true')
    a=p.parse_args();assert not (a.follow and a.check)
    base=ROOT/'frames';cache=base/'native_grid'
    manifest=json.loads((base/'final_manifest.json').read_text('utf8')) if a.check else None
    grids,keys=collect(base/'final',cache,a.follow,manifest)
    rows={};blank=[];jumps=[];events=event_map()
    for f in sorted(grids):
        data=grids[f]
        row={'mean':round(float(data.mean()),3),'peak':int(data.max()),'sha256':keys[f]}
        if row['mean']<1.2 or row['peak']<10:blank.append(f)
        if f-1 in grids:
            delta=transition(grids[f-1],data);row.update(delta)
            if abs(delta['jump'])>=9 or delta['mae']>35:
                row['cues']=events.get(f,[])
                if not row['cues']:jumps.append(f)
        rows[f]=row
    flash=flashes(rows)
    result=dict(time=utc(),frames=len(rows),changes=flash,blank=blank,uncued=jumps,
                pairs=sum('jump' in r for r in rows.values()),max_step=max((abs(r.get('jump',0)),f) for f,r in rows.items()),
                manifest_verified=bool(manifest),rows=rows)
    jsonfile((ROOT/'final/native.json') if a.check else (base/'native_live.json'),result)
    print('NATIVE CHECK',len(rows),'uncued',jumps,'blank',blank,'flash',flash['0.75']['max_pairs_in_one_second'],flush=True)
    if a.check:assert len(rows)==FEND and result['pairs']==FEND-1 and not blank and flash['0.75']['max_pairs_in_one_second']<=3
if __name__=='__main__':main()
