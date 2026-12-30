"""Foreground, short wait. Wake as soon as there is a message, master or L4 change."""
import pathlib,time,json,datetime,sys
root=pathlib.Path(__file__).resolve().parents[2]
paths=['board/mail/RENDER.md','board/DIRECTOR_NOTES.md','bench/l4_auto.txt','bench/l4_cuda.txt','master/master.blend','master/build.json','board/CHANGES.md']
def state():
    state={}
    for name in paths:
        p=root/name
        state[name]=p.stat().st_mtime_ns if p.exists() else 0
    for name in ('bench/full96.log','bench/prodtest/run.log','bench/sample_grade.log'):
        p=root/name
        if p.exists():state[name]=p.stat().st_mtime_ns
    try:
        row=json.loads((root/'bench/l4_stats.jsonl').read_text().strip().splitlines()[-1])
        if row['ok']:state['render']=row['jobs']['render']
    except Exception:pass
    return state
before=state()
end=time.monotonic()+float(sys.argv[1])
while time.monotonic()<end:
    after=state()
    if after!=before:break
    time.sleep(min(max(end-time.monotonic(),0),5))
print(datetime.datetime.now().isoformat(timespec='seconds'),after.get('render'))
print('changes',[k for k,v in after.items() if before.get(k)!=v])
if after[paths[0]]!=before[paths[0]]:print((root/paths[0]).read_text('utf8',errors='replace')[-1000:])
