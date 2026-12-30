"""Check frame coverage and freshness of the motion-review products without rendering.
Run after review2.py, then flutter2.py. Does not edit source or camera files."""
from pathlib import Path
import csv,hashlib,itertools,json,sys
home=Path(__file__).resolve().parent
root=home.parents[1]
book=home/'tests'/'review_v2master'
pin=root/'master'/'v2lock'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
src={int(i):d for i,d in read(book/'sources.json').items()}
frames=read(book/'frames.json')
temporal={int(i):d for i,d in read(book/'temporal.json').items()}
def pairs(items):
    result=[]
    for _,g in itertools.groupby(enumerate(sorted(set(items))),key=lambda x:x[1]-x[0]):
        values=[v for _,v in g]
        result.append([values[0],values[-1]])
    return result
stats={}
for f,(path,stamp) in src.items():
    p=root/path
    if root not in p.resolve().parents:raise ValueError(path)
    if not p.is_file() or p.stat().st_mtime_ns!=stamp:stats.setdefault('changed_since_review',[]).append(f)
    elif path.lower().startswith('frames\\final\\'):stats.setdefault('native',[]).append(f)
    elif 'v2lockframes' in path:stats.setdefault('preview',[]).append(f)
    else:stats.setdefault('other',[]).append(f)
coverage={'input_count':len(src),'missing':pairs(set(range(1,1441))-src.keys()),'source_counts':{k:len(v) for k,v in stats.items()},'ranges':{k:pairs(v) for k,v in stats.items()}}
ok=[f for f,t in temporal.items() if t['images']==[src.get(g) for g in range(f-1,f+2)]]
coverage.update(temporal_triplets=len(ok),unscanned=pairs(set(range(2,1440))-set(ok)),identical_gray=[f for f in ok if temporal[f]['change']==0])
stale=[]
for name,entry in frames.items():
    paths=[pin/'events.json',pin/'camera.json']
    paths.extend(root/src[f][0] for f in range(entry['first'],entry['last']+1) if f in src)
    sig='|'.join('%s,%s'%(f,f.stat().st_mtime_ns) for f in paths)
    if hashlib.sha256(sig.encode()).hexdigest()!=entry['hash'] or not (book/(name+'.png')).is_file():stale.append(name)
with (book/'ticks.csv').open() as fp:
    ticks=[int(q['frame']) for q in csv.DictReader(fp) if q['available']=='24']
caps=[g for g in range(1,1441,48) if 'all_%04d'%g in frames]
coverage.update(complete_tick_windows=len(ticks),missing_ticks=sorted(set(range(49,1418,24))-set(ticks)),contact_sheets=len(caps),sheets_missing=sorted(set(range(1,1441,48))-set(caps)),tracked_sheets=len(frames),stale_sheets=stale)
coverage['native_joins']={str(j):all(f in stats.get('native',[]) for f in range(j-3,j+3)) for j in (97,277,421,577,745,868,1105)}
coverage['ready']=bool(len(src)==1440 and all(coverage['native_joins'].values()) and len(ticks)==58 and len(ok)==1438 and len(caps)==30 and not stale and not stats.get('other') and not stats.get('changed_since_review'))
(book/'coverage.json').write_text(json.dumps(coverage,indent=2))
print(json.dumps({k:v for k,v in coverage.items() if k not in ['ranges','unscanned','missing_ticks']}))
