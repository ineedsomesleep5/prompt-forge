"""Independent brightness steps at the moving fixtures, compared with the dry pulse audit.

This is a corroboration test. Every pulse in FOLEY's per-print table is
listed, including those outside the shot. No alignment change or retiming.
"""
from picture import *
from collections import Counter

def run(tag):
    track=readjson(QC/(tag+'_lamps.json'))
    meta=readjson(QC/(tag+'_picture.json'))
    version=meta['audio']
    stamp=readjson(QC/(version+'.json'))
    folder=ROOT/'seats'/'FOLEY'/'checks'
    target=folder/('pulses_'+version)
    if not target.with_suffix('.csv').exists():
        print('No per-pulse report for this print.');return
    summary=readjson(target.with_suffix('.json'))
    assert summary['print_sha256']==stamp['print_sha256']
    assert track['master_lamp_sha256']==stamp['master_lamp_report']
    rows=list(csv.DictReader(target.with_suffix('.csv').open(encoding='utf-8-sig')))
    assert len(rows)==summary['pulses']
    out=[]
    for pulse in rows:
        f=int(pulse['frame']); name=pulse['id']
        eligible=[r for r in track['tracks'].get(name,[]) if f in r.get('hits',[])]
        traces=[]
        for row in eligible:
            values={int(n):.4*item[0]+.6*item[1] for n,item in row['samples'].items()}
            rise={k:values[k]-values[k-1] for k in range(f-1,f+2) if k in values and k-1 in values}
            if f not in rise:continue
            maximum=max(rise,key=rise.get)
            floor=max(12.,row.get('threshold',0.))
            entry=(f-1 not in rise and f+1 in rise and rise[f]>=96 and rise[f]+rise[f+1]>=80)
            traces.append(dict(fixture=row['name'],entry_edge=entry,step=round(rise[f],3),maximum=maximum,
                local_peak=round(rise[maximum],3),floor=round(floor,3),support=len(rise)))
        score=[r for r in traces if r['local_peak']>=r['floor'] and (r['support']==3 or r['entry_edge'])]
        # A row may carry multiple physical lamps. Record every qualified
        # step, choose the largest local response and retain its offset.
        best=max(score,key=lambda r:r['local_peak']) if score else None
        offset=None
        if best:
            offset=round(f+float(pulse['arrival20_ms'])*ct.FPS/1000-best['maximum'],4)
            result='within' if abs(offset)<=1 else 'ambiguous timing'
        elif not eligible:result='no matching fixture hit'
        elif not traces:result='no projected pair'
        else:result='no clear rise'
        out.append(dict(id=name,frame=f,arrival20_ms=float(pulse['arrival20_ms']),
            peak_ms=float(pulse['peak_ms']),result=result,projected=len(traces),fixtures=len(eligible),
            strongest=best,image_delta=offset,traces=traces))
    counts=dict(Counter(x['result'] for x in out))
    report=dict(audio=version,print_sha256=summary['print_sha256'],counts=counts,total=len(out),rows=out,
        method='Largest signed rise over three frame differences at the moving lamp position, minimum 12/255 or measured noise threshold. A source entering view can qualify with two differences if it rises 96 points and holds at least 80 through the next frame. A stutter can be masked by another lamp, motion or occlusion. Offscreen, absent, uncertain and conflicting readings stay separate.')
    writejson(QC/(tag+'_contacts.json'),report)
    print(version,tag,counts)
    for k in ('DIRECTORY','FOOD_ARROW'):
        print(k,[(r['frame'],r['image_delta'],r['strongest']['local_peak'] if r['strongest'] else '-') for r in out if r['id']==k])
if __name__=='__main__':run(sys.argv[1])
