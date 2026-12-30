"""Foreground production check. Exits on new direction, proof, job status transition or QA warning."""
import time,json,datetime,pathlib,sys
root=pathlib.Path(__file__).resolve().parents[2];base=root/'frames'
delay=float(sys.argv[1]) if len(sys.argv)>1 else 90
def tail(p,n=1):
    return (root/p).read_text('utf8',errors='replace').strip().splitlines()[-n:]
def read(p):
    try:return json.loads(p.read_text('utf8'))
    except (OSError,ValueError):return {}
def state():
    result={}
    for name in ['board/mail/RENDER.md','board/CHANGES.md','board/DIRECTOR_NOTES.md','frames/PAUSE','frames/batch2.log','frames/batch3.log','frames/batch4.log','frames/batch5.log','frames/joins_first.log','frames/section_watch.log','bench/l4_auto.txt','bench/l4_cuda.txt','board/render_tests/v2_joins/changes.json','final/joins/changes.json']:
        p=root/name
        result[name]=p.stat().st_mtime_ns if p.exists() else None
    for path in (base/'proof_queue').glob('*.json'):
        result[path.stem]=read(path).get('state')
    try:result['L4']=json.loads(tail('bench/l4_stats.jsonl')[0])['jobs']['render']
    except (ValueError,IndexError,KeyError):pass
    for path in base.glob('qa_*.json'):
        data=read(path)
        result[path.stem]=[data.get(k) for k in ('errors','unexpected_jumps','exact_duplicates')]
    active=sorted(base.glob('prod_*.log'),key=lambda p:p.stat().st_mtime_ns)
    if active:
        recent=tail(active[-1],150)
        job=next((s.split()[1] for s in reversed(recent) if s.startswith('START ')),None)
        result['ticket']=job
        if job:
            mem=base/'logs'/(job+'.memory.jsonl')
            if mem.is_file():
                last=tail(mem,1)
                if last:
                    try:
                        row=json.loads(last[0])
                        result['memory_warning']=bool(row.get('limit') or row.get('rotate') or row.get('rss_mib',0)>3600 or row.get('dedicated_mib',0)>3650)
                    except ValueError:pass
    return result
before=state()
end=time.monotonic()+delay
while True:
    after=state()
    if after!=before or time.monotonic()>=end:break
    time.sleep(min(max(0,end-time.monotonic()),4.5))
change=[k for k,v in after.items() if before.get(k)!=v]
print(datetime.datetime.now().isoformat(timespec='seconds'),'change',','.join(change) or '-')
if 'board/mail/RENDER.md' in change:print(tail('board/mail/RENDER.md')[0][:480])
if 'board/CHANGES.md' in change:print((root/'board/CHANGES.md').read_text('utf8')[:310])
if 'L4' in change:print('L4',after['L4'])
if change:
    for k in change:
        if k.startswith('qa_') or k[0].isupper() or k.startswith('00_'):print(k,after.get(k))
logs=sorted(base.glob('prod_*.log'),key=lambda x:x.stat().st_mtime_ns)
if logs:print(logs[-1].name,*tail(logs[-1],1))
print('graded',len(list((base/'final').glob('f????.png'))))
job=after.get('ticket')
if job:
    mem=base/'logs'/(job+'.memory.jsonl')
    if mem.is_file():
        lines=mem.read_text('utf8').splitlines()
        try:q=[json.loads(x) for x in lines[:-1] if 'rss_mib' in x]
        except ValueError:q=[]
        if q:
            print('MiB initial/current/peak',*(str(k)+str([q[min(125,len(q)-1)][k],q[-1][k],max(x[k] for x in q)]) for k in ['rss_mib','dedicated_mib']))
