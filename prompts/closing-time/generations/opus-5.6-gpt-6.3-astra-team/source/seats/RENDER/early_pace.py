"""Read-only local pace estimator. Reports numerical assumptions for unmeasured sections.
Run after each few tickets to update a local-only forecast. L4 work is counted only on receipt.
"""
from imaging import *
import argparse,statistics,math
def read_json(p):return json.loads(p.read_text('utf-8-sig'))
def load_rows(base,air):
    folder=base/('air_records' if air else 'records')
    rows={}
    for p in folder.glob('f????.json'):
        r=read_json(p);q=framefile(base/('air' if air else 'raw'),r['frame'],r['ext'])
        if q.exists() and q.stat().st_size==r['bytes']:rows[r['frame']]=r
    return rows
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base',default='frames')
    p.add_argument('--air-frames',default='97-290,690-895,1140-1440')
    p.add_argument('--assume',type=float,default=5.5,help='unmeasured main warm seconds')
    p.add_argument('--assume-air',type=float,default=2.5)
    p.add_argument('--overhead',type=float,default=6,help='cold+CLI+queue seconds per ticket')
    p.add_argument('--chunk',type=int,default=28,help='average frames per turn')
    p.add_argument('--reserve',type=float,default=240,help='extra seconds per film')
    p.add_argument('--start',help='ISO local datetime, defaults now')
    p.add_argument('--due',default='2026-12-30T04:50:00')
    p.add_argument('--json')
    a=p.parse_args()
    base=local(a.base)
    sections=read_json(ROOT/'master'/'sections.json')
    now=datetime.datetime.now()
    start=datetime.datetime.fromisoformat(a.start) if a.start else now
    due=datetime.datetime.fromisoformat(a.due);available=(due-start).total_seconds()
    result={};total=0;remain=0;assumed=0;overhead=0;secmain=0;secair=0
    for secondary in [False,True]:
        rows=load_rows(base,secondary)
        required=set(frange(a.air_frames)) if secondary and a.air_frames else set() if secondary else set(range(FSTART,FEND+1))
        predicted=a.assume_air if secondary else a.assume
        subtotal=0
        for k,s in sections.items():
            fs=required.intersection(range(s['first'],s['last']+1))
            if not fs:continue
            done=fs.intersection(rows);left=fs-done
            warm=[rows[f]['render_sec'] for f in sorted(done) if rows[f]['machine']=='local' and rows[f]['render_sec'] and f!=frange(rows[f]['request'])[0]]
            # Do not treat one frame as a mature rate.
            value=float(np.quantile(warm[-90:],.6)) if len(warm)>=3 else predicted
            reason='observed' if len(warm)>=3 else 'assumed'
            if reason=='assumed':assumed+=len(left)
            n=math.ceil(len(left)/max(1,a.chunk))
            ticket=n*a.overhead;overhead+=ticket
            seconds=len(left)*value+ticket
            subtotal+=seconds;remain+=len(left)
            result[k+('_air' if secondary else '')]={'done':len(done),'left':len(left),'warm_seconds':round(value,3),
                'rate':reason,'n_warm':len(warm),'tickets':n,'seconds_left':round(seconds,1)}
        if secondary:secair=subtotal
        else:secmain=subtotal
        total+=subtotal
    total+=a.reserve
    eta=start+datetime.timedelta(seconds=total)
    unknown={'main_assumed':a.assume,'air_assumed':a.assume_air,'reserve_s':a.reserve,
             'overhead_each_s':a.overhead,'chunk':a.chunk}
    print('START',start.isoformat(timespec='seconds'),'DUE',due.isoformat(timespec='seconds'))
    print('REMAIN',remain,'UNMEASURED',assumed,'ASSUMPTIONS',unknown)
    print('MAIN_MIN',round(secmain/60,1),'AIR_MIN',round(secair/60,1),'INCL_TICKET_MIN',round(overhead/60,1))
    print('ETA',eta.isoformat(timespec='seconds'),'SLACK_MIN',round((available-total)/60,1))
    if a.json:
        jsonfile(local(a.json),dict(time=utc(),start=start.isoformat(),due=due.isoformat(),eta=eta.isoformat(),slack_s=round(available-total,1),
                 remaining=remain,unmeasured=assumed,assumptions=unknown,sections=result))
if __name__=='__main__':main()
