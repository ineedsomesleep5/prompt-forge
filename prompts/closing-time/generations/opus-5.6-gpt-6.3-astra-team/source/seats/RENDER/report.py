"""Summarise guarded Cycles jobs by package. No renderer launched here."""
import json,sys,re,statistics,datetime,argparse
from pathlib import Path
root=Path(__file__).resolve().parents[2]
cli=argparse.ArgumentParser()
cli.add_argument('--publish',action='store_true')
cli.add_argument('--version',default='v1')
cli.add_argument('--base',default='bench/prodtest')
a=cli.parse_args()
if not re.fullmatch('[A-Za-z0-9_-]+',a.version):raise ValueError('invalid version')
p=root/a.base/'s96'
def rows(path):
    result=[]
    if path.exists():
        for line in path.read_text('utf8',errors='replace').splitlines():
            try:result.append(json.loads(line))
            except ValueError:pass
    return result
body=[]
stamp='## Official '+a.version+' section measurements'
for k in 'ABCDEFGH':
    jobs=sorted((p/'logs').glob(k+'96-*.log'));peaks=[];t=[];frames=[];aborted=False;status='Pending';shared=False;overlap=False
    for job in jobs:
        mem=rows(job.with_suffix('.memory.jsonl'))
        info=job.read_text('utf8',errors='replace')
        overlap|='alongside' in info
        timings=re.findall(r'^FRAME (\d+) ([\d.]+)',info,re.M)
        frames.extend(f for f,_ in timings);t.extend(v for _,v in timings)
        peaks.extend(m for m in mem if 'rss_mib' in m)
        aborted|=any('limit' in m for m in mem)
        status='Complete' if 'DONE ' in info else 'Rendering' if 'RENDER DEVICE:' in info else 'Queued'
    if aborted:status='Stopped at memory guard'
    elif jobs and ('Error:' in info or 'Out of memory' in info):status='Check log'
    mb=lambda field:str(round(max(x[field] for x in peaks))) if peaks else '–'
    provenance=root/'master'/a.version/('sec_'+k+'.json')
    if not provenance.exists():continue
    b=json.loads(provenance.read_text('utf8'))
    row=[k,str(round(b['bytes']/1e6)),', '.join(frames) or '–',', '.join(t) or '–',mb('rss_mib'),mb('dedicated_mib'),mb('shared_mib'),status+('¹' if overlap else '')]
    print(*row)
    body.append('| '+' | '.join(row)+' |')
content=stamp+' · '+datetime.datetime.now().strftime('%H:%M')+'''

Preview only. CAMERA's master/v1/sec_A through sec_H, 96 fixed samples, native 1920×1080, GPU OIDN, centered .5 motion blur, real DoF, PIZ EXR. The memory figures below are peaks of Windows process working set and PDH dedicated/shared GPU counters in MiB, sampled about every 120 ms. The limiter stops our own individual Blender at approximately 3,760 MiB process RSS or 3,810 MiB dedicated allocation, leaving margin below 4 GB. An early stop is a lower bound for actual need. v1 has a known issue with a poster texture. The corrected versions must be checked again. Single-frame times are cold and include GPU load and denoising, but exclude file open, CLI launch and queue. Timings on a shared card are unsuitable to set a final sample cap without a sole-user run.

| File | MB | Frames | Seconds | RSS MiB | GPU MiB | Shared MiB | Status |
|---|---:|---|---|---:|---:|---:|---|
'''+'\n'.join(body)+'''

¹ Another job was active when this Blender started. Other jobs can also arrive mid-run. Source logs in bench/prodtest/s96/logs/.
'''
if a.version!='v1':
    content=content.replace('master/v1/','master/'+a.version+'/').replace('bench/prodtest/',a.base+'/')
    content=content.replace('v1 has a known issue with a poster texture. The corrected versions must be checked again. ','')
if a.publish:
    speed=root/'board'/'SPEED.md'
    old=speed.read_text('utf8')
    header='<!-- rendered-memory-begin -->';footer='<!-- rendered-memory-end -->'
    if a.version!='v1':
        header=header.replace('begin',a.version+'-begin');footer=footer.replace('end -->',a.version+'-end -->')
    before=old.split(header)[0].rstrip();after=old.partition(footer)[2]
    tmp=speed.with_name('SPEED.new.md')
    tmp.write_text(before+'\n\n'+header+'\n'+content+'\n'+footer+'\n'+after.lstrip(),encoding='utf8');tmp.replace(speed)
