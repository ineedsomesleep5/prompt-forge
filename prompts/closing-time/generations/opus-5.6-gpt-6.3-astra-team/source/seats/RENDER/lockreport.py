"""Read-only resource and integrity report for director review."""
from pathlib import Path
import sys,statistics
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
for tag in sys.argv[1:]:
    trial=local('bench/candidate/'+tag)
    request=json.loads((trial/'proof.json').read_text('utf8'))
    for row in request['passes']:
        groups=['air_records','air'] if row['air'] else ['records','raw']
        records=sorted((trial/groups[0]).glob('f????.json'))
        ts=[];warm=[];cold=[];rss=[];gpu=[];shared=[];complete=[];failed=False;busy=False
        for path in records:
            r=json.loads(path.read_text('utf8'))
            frame=r['frame'];t=r['render_sec'];ts.append(t);complete.append(frame)
            if r['frame']==frange(r['request'])[0]:cold.append(t)
            else:warm.append(t)
        for path in (trial/'logs').glob(row['tag']+'-*.memory.jsonl'):
            busy|='alongside' in Path(str(path).replace('.memory.jsonl','.log')).read_text('utf8',errors='replace')
            for line in path.read_text('utf8',errors='replace').splitlines():
                try:pt=json.loads(line)
                except ValueError:continue
                if 'limit' in pt:failed=True
                if 'rss_mib' not in pt:continue
                rss.append(pt['rss_mib']);gpu.append(pt['dedicated_mib']);shared.append(pt['shared_mib'])
        print(row['tag'],request['scene'][:12],spans(complete),ts,'mean warm',round(statistics.mean(warm),2) if warm else '-',
              'MiB',*[round(max(v)) if v else '-' for v in (rss,gpu,shared)],'terminated',failed,'shared card',busy,flush=True)
    qc=trial/'proof_qc.json'
    if qc.is_file():
        q=json.loads(qc.read_text('utf8'))
        print('PNG',q['done'],'missing',q['missing'],'errors',q['errors'],'recipe',q['recipe'][:12])
