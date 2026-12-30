"""Estimate from real per-zone measurements. Main rates exclude queue. Proof tickets are excluded from new production counts."""
from pathlib import Path
import sys,statistics,argparse,math,itertools,datetime
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
p=argparse.ArgumentParser()
p.add_argument('--chunk',type=int,default=10)
p.add_argument('--airchunk',type=int,default=48)
p.add_argument('--overhead',type=float,default=5.5)
p.add_argument('--preview',type=float,default=11,help='remaining preview minutes')
p.add_argument('--extra',type=float,default=0,help='other outstanding proofs, interruptions or reserve in minutes')
p.add_argument('--air12',action='store_true')
p.add_argument('--verbose',action='store_true')
args=p.parse_args()
base=ROOT/'frames';now=datetime.datetime.now().astimezone()
start=datetime.datetime.fromisoformat('2026-12-30T00:22:06-06:00')
deadline=datetime.datetime.fromisoformat('2026-12-30T04:50:00-06:00')
def rows(path):return [json.loads(x.read_text('utf8')) for x in path.glob('f????.json')]
main=rows(base/'records');air=rows(base/'air_records')
production=set(x.stem for x in (base/'logs').glob('*.json'))
prods=sorted([x for x in main if x['ticket'] in production],key=lambda x:x['time'])
shared=set()
for logfile in (base/'logs').glob('*.log'):
    with logfile.open('r',encoding='utf8',errors='replace') as h:
        if 'alongside' in h.read(8192):shared.add(logfile.stem)
real=[r for r in main if r['ticket'] in production-shared and r['frame']!=frange(r['request'])[0]]
previous=[r for r in air if r['ticket'] in production-shared and r['frame']!=frange(r['request'])[0]]
import boundaries
sections=boundaries.sections()
hpatch=base/'patches/H.json'
hids=[r['sha256'] for r in json.loads(hpatch.read_text('utf8'))] if hpatch.exists() else []
fast=set(json.loads((ROOT/'bench/moves_v2d.json').read_text('utf8'))['fast'])
shaft=set(frange('97-290,690-895,1140-1440'))
caps={'A':8.53,'B':10.97,'C':10.18,'D':9.56,'E':10.25,'F':10.89,'G':8.25,'H':7.68}
mist={'B':2.95,'C':1.88,'E':1.7,'F':1.49,'G':1.34,'H':.75}
def samples(row):return int(next(x.split('=')[1] for x in row['settings'] if x.startswith('samples=')))
out={};to_go=0;overhead=0;need_air=0;need_main=0
for zone in 'CDABEFGH':
    s=sections[zone];fs=set(range(s['first'],s['last']+1))
    def valid(r):
        if r['tag'].startswith(('B_v2ab','D_v2b')):return False
        if zone in 'FH' and r['tag'].endswith('_air') and samples(r)!=12:return False
        if zone in 'BCDEF' and not r.get('patch_ids'):return False
        if zone=='H' and r.get('patch_ids',[])!=hids:return False
        return True
    remain=fs-{r['frame'] for r in main if valid(r)}
    shafts=(fs&shaft)-{r['frame'] for r in air if valid(r)}
    rates={}
    for n in (96,64):
        measured=[r['render_sec'] for r in real if r['frame'] in fs and samples(r)==n][-72:]
        assume=caps[zone]*(1 if n==96 else .706)
        if len(measured)>=4:
            mean=np.mean(measured)
            weight=min(.85,len(measured)/35)
            rate=weight*mean+(1-weight)*assume
        else:rate=assume
        rates[n]=round(float(rate),3)
    t=12 if args.air12 or zone in "BFH" else 24
    measured=[r['render_sec'] for r in previous if r['frame'] in fs and samples(r)==t]
    air_rate=statistics.mean(measured) if len(measured)>=4 else mist.get(zone,0)*(1 if t==24 else .72)
    full=len(remain-fast);quick=len(remain&fast)
    main_sec=rates[96]*full+rates[64]*quick;air_sec=air_rate*len(shafts)
    turns=sum(math.ceil(len(list(group))/args.chunk) for _,group in itertools.groupby(sorted(remain),lambda i:i in fast))
    turns+=math.ceil(len(shafts)/args.airchunk)
    cost=turns*args.overhead
    overhead+=cost;need_main+=main_sec;need_air+=air_sec
    out[zone]=dict(full=full,quick=quick,air=len(shafts),s96=rates[96],s64=rates[64],air_rate=round(air_rate,3),
                   main_sec=round(main_sec),air_sec=round(air_sec),overhead=round(cost),turns=turns)
    if args.verbose:print(zone,out[zone])
    to_go+=main_sec+air_sec+cost
to_go+=60*(args.preview+args.extra)
end=now+datetime.timedelta(seconds=to_go)
print('new',len(prods),'main',len(main),'air',len(air),'through',prods[-1]['frame'] if prods else '-')
gross=None
archive=base/'first40.json'
if archive.exists():
    data=json.loads(archive.read_text('utf8'));gross=data['gross']
    print('40th main',data['stamp'],'gross',round(gross,2))
elif len(prods)>=40:
    gross=(datetime.datetime.fromisoformat(prods[39]['time'])-start).total_seconds()/40
    print('40th main',prods[39]['time'],'gross',round(gross,2))
    jsonfile(archive,dict(stamp=prods[39]['time'],gross=gross,rows=prods[:40]))
print('minutes main/air/overhead/preview/other',*[round(v,1) for v in [need_main/60,need_air/60,overhead/60,args.preview,args.extra]])
print('ETA',end.isoformat(timespec='seconds'),'margin',round((deadline-end).total_seconds()/60,2))
jsonfile(base/'pace.json',{'asof':utc(),'estimate':end.isoformat(timespec='seconds'),'main':len(main),'air':len(air),'production':len(prods),'first40':gross,'assumptions':vars(args),'remaining':out})
