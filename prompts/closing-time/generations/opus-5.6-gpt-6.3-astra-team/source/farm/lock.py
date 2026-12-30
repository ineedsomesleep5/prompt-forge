"""Make pre-approval frames separately, then import verified, explicitly approved locks.
Proof example: python farm/lock.py proof C --version v2b --samples 96 --group CD --frames 281,313,345,385,419 --recipe bench/postABCD
Use 'accept' only after the director approves the actual images. 'run' reads imported locks only.
"""
from imaging import *
import argparse,subprocess,shutil
def require(cond,why):
    if not cond:raise RuntimeError(why)
def invoke(script,*args):
    subprocess.run([sys.executable,str(ROOT/'farm'/script),*map(str,args)],cwd=ROOT,check=True)
def install(src,dst):
    dst.parent.mkdir(parents=True,exist_ok=True)
    if dst.exists():
        require(digest(src)==digest(dst),'destination differs '+str(dst));return
    tmp=dst.with_suffix(dst.suffix+'.transfer')
    shutil.copyfile(src,tmp)
    require(digest(src)==digest(tmp),'verification failed '+str(tmp))
    replace(tmp,dst)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['proof','accept','run','seal','grade'])
    p.add_argument('zone',choices=list('ABCDEFGH'))
    p.add_argument('--version',required=True)
    p.add_argument('--group');p.add_argument('--name')
    p.add_argument('--samples',type=int,default=96);p.add_argument('--frames')
    p.add_argument('--recipe',default='bench/postABCD')
    p.add_argument('--air',default='97-290,690-895,1140-1440')
    p.add_argument('--air-samples',type=int,default=24)
    p.add_argument('--budget',type=int,default=900);p.add_argument('--limit',type=int,default=60)
    p.add_argument('--approval')
    p.add_argument('--air-only',action='store_true')
    p.add_argument('--main-only',action='store_true')
    p.add_argument('--once',action='store_true')
    p.add_argument('--air-first',action='store_true')
    p.add_argument('--pan64',action='store_true')
    p.add_argument('--air12',action='store_true')
    p.add_argument('--air-limit',type=int,default=160)
    p.add_argument('--air-budget',type=int,default=600)
    a=p.parse_args()
    zone=a.zone;version=a.version;group=a.group or zone
    name=a.name or zone+'_'+version
    for part in (version,group,name):require(re.fullmatch('[a-zA-Z0-9_-]+',part),'invalid name')
    folder=ROOT/'master'/version;trial=ROOT/'bench'/'candidate'/name
    prod=ROOT/'frames';gradepath=ROOT/'board'/'lock'/group
    choice=trial/'proof.json';info=prod/'approval'/(name+'.json')
    if a.action=='proof' and group=='HRelight':
        require(name=='H_v2e' and a.frames=='1438-1440','unexpected end frame replacement')
        require((prod/'patches/H.json').is_file() and (ROOT/'bench/before_Hfix/end.json').is_file(),'missing lighting patch or backups')
        for suffix,opts in (('_air',['--air','--air12']),('',[])):
            invoke('release.py','run',name+suffix,'--frames',a.frames,'--redo','--limit',3,'--budget',48,*opts)
        return
    if a.action=='proof' and group=='HFinish':
        require(name=='H_v2e' and a.frames=='1438-1439','unexpected end frame request')
        invoke('lock.py','run',zone,'--version',version,'--frames',a.frames,'--air12','--air-first','--limit',2,'--budget',40)
        return
    if a.action=='proof' and group=='FGCompare':
        require(name=='G_v2f' and a.frames=='865-870','unexpected handle frames')
        subprocess.run([sys.executable,str(ROOT/'seats'/'RENDER'/'fg.py')],cwd=ROOT,check=True)
        return
    if a.action=='proof' and group=='Arcade':
        require(name=='D_v2f' and a.frames in ('421-423','475-476','421-423,473-478'),'unexpected correction range')
        invoke('release.py','run',name,'--frames',a.frames,'--redo','--limit',10,'--budget',145)
        return
    if a.action=='proof' and group=='AirCompare':
        require(name=='F_v2d' and a.frames=='793','Only director-approved air comparison')
        subprocess.run([sys.executable,str(ROOT/'seats'/'RENDER'/'air_compare.py'),name,a.frames],cwd=ROOT,check=True)
        return
    if a.action=='run':
        hold=prod/'hold'/(name+'.json')
        if hold.exists():raise SystemExit('Sealed section held for review. See '+str(hold))
        approved=json.loads(info.read_text('utf8'))
        # Restore the eight production frames invalidated by the 02:11 H release once.
        # This shares the sole sequential worker, including normal verified resume semantics.
        priority=prod/'replace_h.json'
        if name=='D_v2f' and priority.exists() and not a.frames:
            import patches
            task=json.loads(priority.read_text('utf8'))
            require(task['hash']==patches.H_SHA and task['frames']=='1105-1107,1190,1300,1438-1440','unexpected H replacement')
            print('H PRIORITY RESTORE',utc(),flush=True)
            cmd=[sys.executable,str(ROOT/'farm/lock.py'),'run','H','--version','v2e','--frames',task['frames'],
                 '--air-first','--air12','--budget','900','--limit','60']
            with (prod/'prod_H_v2e.log').open('a',encoding='utf8') as handle:
                subprocess.run(cmd,cwd=ROOT,stdout=handle,stderr=subprocess.STDOUT,check=True)
            for f in frange(task['frames']):
                item=json.loads(framefile(prod/'records',f,'json').read_text('utf8'))
                require(item['patch_ids']==[patches.H_SHA] and item['cycles_audit']['key_trace']==patches.H_DIAGNOSTIC,'uncorrected H frame')
            task['completed']=utc()
            jsonfile(priority,task);replace(priority,prod/'restored_h.json')
            print('H PRIORITY COMPLETE',utc(),flush=True)
        for row in sorted(approved['passes'],key=lambda r:r['air']!=a.air_first):
            if (a.air_only and not row['air']) or (a.main_only and row['air']):continue
            opts=['--air'] if row['air'] else []
            if a.once:opts+=['--once']
            if a.frames:
                cfg=json.loads((prod/'locks'/row['tag']/'lock.json').read_text('utf8'))
                wanted=set(frange(a.frames));available=set(frange(cfg['frames']))
                if not row['air']:require(wanted<=available,'requested outside section')
                selected=spans(wanted&available)
                if not selected:continue
                opts+=['--frames',selected]
            if a.pan64 and not row['air']:opts.append('--pan64')
            if a.air12 and row['air']:opts.append('--air12')
            invoke('release.py','run',row['tag'],'--budget',a.air_budget if row['air'] else a.budget,'--limit',a.air_limit if row['air'] else a.limit,*opts)
        return
    if a.action in ('proof','seal'):
        src=folder/('sec_'+zone+'.blend');identifier=src.with_suffix('.json')
        data=json.loads(identifier.read_text('utf-8-sig'))
        require(data['section']==zone and data['sha256']==digest(src),'unverified section')
        full=set(range(data['first'],data['last']+1));smoke=set(frange(a.frames))
        require(smoke<=full,'bad proof frame set')
        passes=[];trial.mkdir(parents=True,exist_ok=True)
        for air in (False,True):
            tag=name+('_air' if air else '')
            allowed=full.intersection(frange(a.air)) if air and a.air else set() if air else full
            if not allowed:continue
            proof=spans(smoke.intersection(allowed))
            cfg=trial/'locks'/tag/'lock.json'
            blend=trial/'locks'/name/'section.blend' if air else src
            cap=a.air_samples if air else a.samples
            if not cfg.exists():
                invoke('release.py','seal',tag,'--blend',blend,'--base',trial,'--frames',spans(allowed),'--samples',cap,*(['--air'] if air else []))
            row=json.loads(cfg.read_text('utf8'))
            require(row['sha256']==data['sha256'] and row['frames']==spans(allowed) and f'samples={cap}' in row['settings'],'mismatched proof settings')
            passes.append(dict(air=air,tag=tag,proof=proof,settings=row['settings'],config=digest(cfg)))
        request=dict(zone=zone,version=version,group=group,name=name,scene=data['sha256'],recipe=str(local(a.recipe).relative_to(ROOT)),recipe_sha=digest(local(a.recipe)/'recipe.json'),passes=passes)
        if choice.exists():require(json.loads(choice.read_text('utf8'))==request,'use a new candidate name')
        else:jsonfile(choice,request)
        if a.action=='seal':return
        for row in sorted(passes,key=lambda r:r['air']!=a.air_first):
            if not row['proof']:continue
            if (a.air_only and not row['air']) or (a.main_only and row['air']):continue
            for log in (trial/'logs').glob(row['tag']+'-*.memory.jsonl'):
                require('"limit": "memory"' not in log.read_text('utf8'),'memory-limited candidate, replace section')
            invoke('release.py','run',row['tag'],'--base',trial,'--frames',row['proof'],'--budget',a.budget,'--limit',a.limit,*(['--air'] if row['air'] else []))
        if a.air_only or a.main_only:return
    request=json.loads(choice.read_text('utf8'));passes=request['passes'];gradepath=ROOT/'board'/'lock'/request['group'];qc=trial/'proof_qc.json'
    if a.action in ('proof','grade'):
        air=next((r['proof'] for r in passes if r['air']),'')
        invoke('watch.py','--source',trial/'raw','--out',gradepath,'--frames',passes[0]['proof'],'--report',qc,
               '--recipe',request['recipe'],'--air',trial/'air',*(['--air-frames',air] if air else []))
        print('PROOF READY',name,gradepath,utc(),flush=True);return
    require(a.approval and a.approval.strip(),'explicit director approval required')
    report=json.loads(qc.read_text('utf8'))
    require(not report['missing'] and not report['errors'] and report['recipe']==request['recipe_sha'],'failed grade')
    for row in passes:
        tag=row['tag'];frozen=trial/'locks'/tag
        require(digest(frozen/'lock.json')==row['config'] and digest(frozen/'section.blend')==request['scene'],'invalid lock')
        lock=json.loads((frozen/'lock.json').read_text())
        require(digest(ROOT/'farm'/'drive.py')==lock['driver'] and digest(frozen/'quality.py')==lock['pre'],'pre or driver changed')
        for src in frozen.iterdir():
            if src.is_file():install(src,prod/'locks'/tag/src.name)
        if not row['proof']:continue
        raw='air' if row['air'] else 'raw';records='air_records' if row['air'] else 'records'
        for f in frange(row['proof']):
            v=report['rows'][str(f)]
            require(digest(framefile(gradepath,f))==v['output_sha256'],'proof PNG changed')
            rec=framefile(trial/records,f,'json');r=json.loads(rec.read_text('utf8'));img=framefile(trial/raw,f,'exr')
            require(r['tag']==tag and r['blend_sha256']==request['scene'] and r['sha256']==digest(img)==v['air_sha256' if row['air'] else 'input_sha256'],'wrong proof source')
            install(img,prod/raw/img.name);install(rec,prod/records/rec.name)
    jsonfile(info,{**request,'time':utc(),'approval':a.approval})
    print('ACCEPTED',name,info,flush=True)
if __name__=='__main__':main()
