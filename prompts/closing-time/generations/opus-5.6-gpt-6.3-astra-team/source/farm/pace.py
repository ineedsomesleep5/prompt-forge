"""Production-only ETA based on actual stage receipts, elapsed turns and a rolling wall clock window.
Run with --json frames/pace.json. Uses no GPU. All times are local and timezone-aware.
"""
from imaging import *
import argparse,datetime,statistics,math,itertools
from boundaries import sections
from moves import velocities
def js(path):
    return json.loads(path.read_text('utf-8-sig'))
def when(stamp):
    return datetime.datetime.fromisoformat(stamp).astimezone()
def iso(stamp):
    return stamp.isoformat(timespec='seconds') if stamp else None
def samples(row):
    return int(next(x.split('=')[1] for x in row['settings'] if x.startswith('samples=')))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base',default='frames');p.add_argument('--json',default='frames/pace.json')
    p.add_argument('--chunk',type=int,default=60);p.add_argument('--airchunk',type=int,default=160)
    p.add_argument('--reserve',type=float,default=0,help='additional seconds')
    p.add_argument('--overhead',type=float,help='override observed seconds per turn')
    p.add_argument('--due',default='2026-12-30T04:50:00')
    p.add_argument('--start');p.add_argument('--verbose',action='store_true')
    a=p.parse_args();base=local(a.base);now=when(a.start) if a.start else datetime.datetime.now().astimezone()
    deadline=when(a.due);window=now-datetime.timedelta(minutes=30)
    def records(folder):
        return {r['frame']:r for r in (js(p) for p in (base/folder).glob('f????.json'))}
    rows=records('records');air=records('air_records')
    groups={}
    for v in [*rows.values(),*air.values()]:
        if v.get('machine')=='local':
            groups.setdefault(v['ticket'],[]).append(v)
    turns=[];current=[];warm={}
    for ticket,rr in groups.items():
        path=base/'logs'/(ticket+'.json')
        if not path.is_file():continue
        job=js(path)
        rr.sort(key=lambda x:x['frame'])
        if not job.get('end'):
            if when(job['start'])>window:current.append(ticket)
        for r in rr[1:]:
            key=(r['tag'],samples(r))
            warm.setdefault(key,[]).append((r['time'],float(r['render_sec'])))
        if not job.get('end') or job.get('exit_code') or len(rr)<3:continue
        if set(frange(job['done']))!={r['frame'] for r in rr}:continue
        timings=[float(r['render_sec']) for r in rr]
        overhead=max(0.,job['wall_sec']-sum(timings[1:])-statistics.median(timings[1:]))
        with path.with_suffix('.log').open(encoding='utf8',errors='replace') as stream:
            header=stream.read(16384)
        wait=re.search(r'your turn .*?after (\d+)s',header)
        waited=int(wait[1]) if wait else 0
        turns.append(dict(key=ticket,when=job['end'],overhead=round(overhead,3),size=len(rr),
                          queued_s=waited,light_contention='running now: closing-LIGHT' in header,
                          wall=round(job['wall_sec'],2),first=round((when(rr[0]['time'])-when(job['start'])).total_seconds(),2),
                          warm=round(statistics.mean(timings[1:]),3),long=any(x in ('budget=900','budget=600') for x in job['settings'])))
    turns.sort(key=lambda v:v['when'])
    fresh=[v for v in turns if v['long']]
    history=[v for v in turns if when(v['when'])>=window]
    basis=(fresh or history or turns)[-10:]
    overhead=a.overhead if a.overhead is not None else statistics.mean(v['overhead'] for v in basis)
    recent=lambda rr:sum(window<when(r['time'])<=now for r in rr.values())
    recent_m=recent(rows);recent_a=recent(air)
    marked=set(frange('97-290,690-895,1140-1440'))
    prices={'A':8.53,'B':10.97,'C':10.18,'D':9.56,'E':10.25,'F':10.89,'G':8.25,'H':7.68}
    mist={'B':1.99,'C':1.88,'E':1.7,'F':1.08,'G':1.34,'H':.75}
    out={};main_cost=air_cost=remaining=shafts=jobs=0
    packages=sections()

    for z in 'ACBDFEGH':
        s=packages[z];fs=set(range(s['first'],s['last']+1))
        tag=next(t.stem for t in (base/'approval').glob(f'{z}_*.json') if (base/'locks'/t.stem/'lock.json').exists() and t.stem not in ('D_v2b','B_v2ab','G_v2e'))
        v=velocities(base/'locks'/tag/'camera.json')
        fast={f for f in v if min(v.get(k,[0,0])[1] for k in (f-1,f,f+1))>15}
        ids=[x['sha256'] for x in js(base/'patches'/f'{z}.json')] if (base/'patches'/f'{z}.json').is_file() else []
        def valid(r):
            if not r or not r['tag'].startswith(tag):return False
            if z=='H' and r['tag'].endswith('_air'):return not r.get('patch_ids',[])
            if z=='H' and (base/'hold/H_v2e.json').exists() and not ids:return False
            return r.get('patch_ids',[])==ids or z=='D' and r.get('visibility_retained',{}).get('visible')
        left={f for f in fs if not valid(rows.get(f))}
        ap=12 if z in 'BFH' else 24
        missing={f for f in fs&marked if not valid(air.get(f)) or samples(air[f])!=ap}
        remaining+=len(left);shafts+=len(missing)
        details={}
        for kind,res,number,t,cost,limit in [('hold',left-fast,96,tag,prices[z],a.chunk),('pan',left&fast,64,tag,prices[z]*.706,a.chunk),('air',missing,ap,tag+'_air',mist.get(z,0),a.airchunk)]:
            measured=[v for _,v in sorted(warm.get((t,number),[]))[-90:]]
            weight=min(1.,len(measured)/12.)
            per=weight*statistics.mean(measured)+(1-weight)*cost if measured else cost
            tickets=math.ceil(len(res)/limit)
            details[kind]=dict(left=len(res),samples=number,seconds=round(per,3),measured=len(measured),turns=tickets)
            if kind=='air':air_cost+=len(res)*per
            else:main_cost+=len(res)*per
            jobs+=tickets
        out[z]=details
        if a.verbose:print(z,details)
    # Budget a full cold start for every turn including a partially completed one.
    seconds=main_cost+air_cost+jobs*overhead+a.reserve
    # Also expose sensitivity to the explicitly one-off, director-approved LIGHT slot.
    free=[r['overhead'] for r in basis if not r['light_contention']]
    no_light=statistics.mean(free) if free else overhead
    free_estimate=now+datetime.timedelta(seconds=seconds+jobs*(no_light-overhead))
    estimate=now+datetime.timedelta(seconds=seconds)
    rolling=now+datetime.timedelta(seconds=1800*remaining/recent_m) if recent_m else None
    result=dict(asof=iso(now),estimate=iso(estimate),rolling_estimate=iso(rolling),rolling_main_30m=recent_m,
                rolling_air_30m=recent_a,rolling_main_per_hour=2*recent_m,main=len(rows),air=len(air),
                overhead_per_turn=round(overhead,2),basis=basis,remaining=out,main_left=remaining,air_left=shafts,
                main_seconds=round(main_cost),air_seconds=round(air_cost),turns_left=jobs,slack_seconds=round((deadline-estimate).total_seconds()),
                reserve=a.reserve,current=current,window_overheads=history,no_light_sensitivity=iso(free_estimate))
    jsonfile(local(a.json),result)
    print('AT',iso(now),'MAIN',len(rows),'AIR',len(air),'LEFT',remaining,shafts)
    print('TURNS_LEFT',jobs,'OVERHEAD_MEAN_S',round(overhead,2),'MEASURED_TURNS',len(basis),'LONG',len(fresh),'ETA',iso(estimate),'MARGIN_MIN',round((deadline-estimate).total_seconds()/60,1))
    print('LAST_30M',recent_m,'main',recent_a,'air',2*recent_m,'main/hour','GROSS_ETA',iso(rolling))
    if no_light!=overhead:print('WITHOUT_FURTHER_LIGHT_JOBS',iso(free_estimate))
if __name__=='__main__':main()
