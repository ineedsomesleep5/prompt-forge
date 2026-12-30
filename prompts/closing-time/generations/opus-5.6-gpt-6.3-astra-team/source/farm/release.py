"""Freeze, render and recover approved releases. One local worker. Remote jobs use only existing run_l4.cmd.
python farm/release.py seal A01 --blend master/sec_A.blend --frames 1-96 --samples 48
python farm/release.py run A01 --budget 180 --limit 36
python farm/release.py run A01 --frames 15-16 --redo
python farm/release.py manifest
A separate --base bench/rehearsal keeps test files away from production.
"""
from imaging import *
import subprocess,shutil,argparse,collections
def preview_hold():
    changes=(ROOT/'board'/'CHANGES.md').read_text('utf8',errors='replace')
    notice=re.search(r'(?im)^.{0,40}CAMERA[. :*]+PREVIEW (START|DONE)\b',changes)
    return bool(notice and notice.group(1).upper()=='START')
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cmd',choices=['seal','run','manifest','upload'])
    p.add_argument('tag',nargs='?',default='all')
    p.add_argument('--base',default='frames')
    p.add_argument('--blend');p.add_argument('--frames');p.add_argument('--samples',type=int,default=48)
    p.add_argument('--extra',nargs='*',default=[])
    p.add_argument('--machine',choices=['local','l4a','l4b'],default='local')
    p.add_argument('--budget',type=int,default=900);p.add_argument('--limit',type=int,default=60)
    p.add_argument('--rotate',action='store_true',help='Finish ticket early if near the memory cap')
    p.add_argument('--pan64',action='store_true',help='Approved fast pans only, holds retain locked samples')
    p.add_argument('--air12',action='store_true',help='After native air side-by-side approval only')
    p.add_argument('--once',action='store_true');p.add_argument('--redo',action='store_true')
    p.add_argument('--air',action='store_true',help='Native resolution moon shafts, isolated outputs and records')
    p.add_argument('--ext',choices=['exr','png'],default='exr')
    args=p.parse_args();tag=args.tag
    if not re.fullmatch('[A-Za-z0-9_-]+',tag):raise ValueError(tag)
    base=local(args.base);locks=base/'locks';d=locks/tag;records=base/'records';raw=base/'raw';logs=base/'logs'
    if args.air:
        records=base/'air_records';raw=base/'air'
    production=base==ROOT/'frames' or base.is_relative_to(ROOT/'bench'/'candidate')
    if args.redo and not args.frames:raise ValueError('--redo requires --frames for the intended replacements')
    for folder in (d,records,raw,logs):folder.mkdir(exist_ok=True,parents=True)
    cfg=d/'lock.json';blend=d/'section.blend';pre=d/'quality.py'
    if args.cmd=='manifest':
        rows={};errors=[]
        for m in sorted(records.glob('f????.json')):
            row=json.loads(m.read_text('utf8'));f=row['frame'];path=framefile(raw,f,row['ext'])
            if not path.exists() or digest(path)!=row['sha256']:errors.append(f)
            else:rows[f]=row
        out={'time':utc(),'counts':dict(collections.Counter(i['machine'] for i in rows.values())),'frames':len(rows),
             'missing':spans(set(frange(args.frames or f'{FSTART}-{FEND}'))-rows.keys()),
             'errors':errors,'rows':rows}
        jsonfile(base/('air_manifest.json' if args.air else 'manifest.json'),out);print({k:v for k,v in out.items() if k!='rows'})
        return int(bool(errors) or bool(out['missing']))
    if args.cmd in ('seal','run','upload') and ((base/'PAUSE').exists() or (base.parent/'PAUSE').exists()):
        raise SystemExit('Release scheduling paused.')
    if args.cmd=='seal':
        if cfg.exists() or blend.exists():raise FileExistsError(f'use a new tag, {tag} already exists')
        source=local(args.blend);frames=frange(args.frames)
        if not source.is_file() or source.suffix.lower()!='.blend':raise ValueError(source)
        allowed={'threshold','minimum','adaptive','total','diffuse','glossy','transmission','transparent','volume','tree','direct','indirect','compression','seed'}
        if not all(k.partition('=')[0] in allowed and re.fullmatch('[.0-9]+',k.partition('=')[2]) for k in args.extra):raise ValueError(args.extra)
        frozen_parent=source.is_relative_to(locks)
        identification=source.parent/'source.json' if frozen_parent else source.with_suffix('.json')
        record=json.loads(identification.read_text('utf-8-sig')) if identification.exists() else {}
        if production:
            if not record.get('section') or not record.get('sha256'):raise ValueError('Use a verified individual CAMERA section')
            if min(frames)<record['first'] or max(frames)>record['last']:raise ValueError('Frames outside this section')
            if args.ext!='exr' or args.samples<1 or any(x.startswith('adaptive=') and x!='adaptive=0' for x in args.extra):
                raise ValueError('Release needs fixed samples and EXR')
            if digest(source)!=record['sha256']:raise ValueError('CAMERA section has changed since verification')
        if frozen_parent:os.link(source,blend)
        else:shutil.copyfile(source,blend)
        if record.get('sha256') and record['sha256']!=digest(blend):raise ValueError('Frozen scene checksum mismatch')
        shutil.copyfile(ROOT/('common/air_pre.py' if args.air else 'farm/quality.py'),pre)
        shutil.copyfile(ROOT/'farm'/'drive.py',d/'drive.py')
        if identification.exists():shutil.copyfile(identification,d/'source.json')
        dependencies={}
        for name in ('build.json','camera.json','events.json','look.json','lamps.json'):
            path=source.parent/name
            if not path.exists():path=ROOT/'common'/name
            if path.exists():
                shutil.copyfile(path,d/name)
                dependencies[name]={'path':str(path.relative_to(ROOT)),'sha256':digest(d/name)}
        sections=json.loads((ROOT/'master'/'sections.json').read_text('utf-8-sig'))
        tree_from=sections['H']['first']
        if (d/'events.json').exists():
            events=json.loads((d/'events.json').read_text('utf-8-sig'))['events']
            tree_from=next((int(event['frame']) for event in events if event['id']=='OFF_F1'),tree_from)
        row={'tag':tag,'sealed':utc(),'source':str(source.relative_to(ROOT)),'sha256':digest(blend),'bytes':blend.stat().st_size,
             'driver':digest(ROOT/'farm'/'drive.py'),'pre':digest(pre),'frames':spans(frames),'ext':args.ext,
             'settings':['pct=100','final=1',f'samples={args.samples}',f'tree_from={tree_from}','separate_air=1','rgba=1',*args.extra]+(['exr=PIZ'] if args.ext=='exr' else [])}
        row['dependencies']=dependencies
        row['air']=args.air
        if args.air:
            assert args.ext=='exr'
            row['settings']=['pct=100','exr=PIZ',f'samples={args.samples}']
        jsonfile(cfg,row);print(json.dumps(row));return 0
    data=json.loads(cfg.read_text('utf8'))
    assert data.get('air',False)==args.air,'pass mismatch'
    assert data['driver']==digest(ROOT/'farm'/'drive.py') and data['pre']==digest(pre) and data['sha256']==digest(blend),'Frozen file or driver changed'
    fixes=[]
    if production:
        import patches
        ident=json.loads((d/'source.json').read_text('utf-8-sig'))
        zone=ident['section']
        pre,fixes=patches.resolve(zone,pre)
        if zone in 'BCDEF' and not any(r['key']=='headless' for r in fixes):
            raise RuntimeError('Director hold for mannequin correction. Main and air use the same correction.')
    patch_ids=[f['sha256'] for f in fixes]
    pre_hash=digest(pre)
    remote=f"RENDER/{tag}_{data['sha256'][:12]}_{pre_hash[:10]}"
    if args.cmd=='upload':
        if data['bytes']>1_500_000_000:raise ValueError('Pack and compress first')
        t=time.monotonic()
        assets=[(pre.parent/r['library']['name'],remote+'/'+r['library']['name']) for r in fixes if 'library' in r]
        for path,rel in assets+[(pre,remote+'/quality.py'),(blend,remote+'/section.blend')]:
            subprocess.run([str(ROOT/'farm'/'run_l4.cmd'),'put',str(path),rel],cwd=ROOT,check=True)
        jsonfile(d/'uploaded.json',dict(time=utc(),remote=remote,pre_hash=pre_hash,seconds=round(time.monotonic()-t,2)))
        return 0
    frames=frange(args.frames or data['frames']);ext=data['ext']
    if not set(frames).issubset(frange(data['frames'])):raise ValueError('outside lock range')
    from boundaries import requested
    frames=requested(tag,frames,base)
    if args.limit<1 or args.budget<1:raise ValueError('positive chunk size and budget required')
    stage=base/'stage'/tag/args.machine
    stage.mkdir(parents=True,exist_ok=True)
    def rec(f):return framefile(records,f,'json')
    def confirmed(f):
        if not rec(f).is_file():return False
        v=json.loads(rec(f).read_text('utf8'))
        if v['tag']!=tag:raise ValueError(f"f{f} already belongs to {v['tag']}. Use explicit --redo for authorized replacement.")
        if v.get('patch_ids',[])!=patch_ids and not (production and patches.retained(v,fixes)):return False
        if args.air12 and 'samples=12' not in v['settings']:return False
        path=framefile(raw,f,ext)
        return path.is_file() and path.stat().st_size==v['bytes'] and digest(path)==v['sha256']
    todo=frames if args.redo else [f for f in frames if not confirmed(f)]
    prefix=f'{tag}-{args.machine}'
    fast=set()
    if args.pan64:
        if args.air or 'samples=96' not in data['settings']:raise ValueError('pan64 requires a 96-sample main lock')
        from moves import velocities
        camera=d/'camera.json'
        if digest(camera)!=data['dependencies']['camera.json']['sha256']:raise ValueError('camera hash')
        speeds=velocities(camera)
        fast={i for i in speeds if min(speeds.get(k,[0,0])[1] for k in (i-1,i,i+1))>15}
        jsonfile(base/'motion'/(tag+'.json'),{'camera':digest(camera),'fast':spans(set(frames)&fast),'velocity_percentiles':speeds})
    if args.air12 and not args.air:raise ValueError('air12 requires an air lock')
    fail=0
    while todo:
        if (base/'PAUSE').exists() or (base.parent/'PAUSE').exists():raise SystemExit('Release scheduling paused.')
        if args.machine=='local' and preview_hold():
            raise SystemExit('Full-size queue paused for CAMERA preview.')
        if not args.redo and base==ROOT/'frames' and args.machine=='local' and (base/'proof_queue').is_dir() and not (base/'FILM_ONLY').is_file():
            import insert
            insert.visit()
        import itertools,math
        use64=todo[0] in fast
        if (base/'FILM_ONLY').is_file() and args.machine=='local' and not args.redo:
            # Independent frame keys allow disjoint ranges at the same sample count in one Blender.
            run=[f for f in todo if (f in fast)==use64]
        else:
            run=list(itertools.takewhile(lambda f:(f in fast)==use64,todo))
        chunk=math.ceil(len(run)/math.ceil(len(run)/args.limit))
        selection=run[:chunk];range_str=spans(selection)
        ticket=f'{prefix}-{selection[0]:04d}-{time.time_ns()}'
        folder=stage/ticket;folder.mkdir()
        log=logs/(ticket+'.log')
        settings=data['settings']+[f'budget={args.budget}']
        if use64 or args.air12:
            samples=64 if use64 else 12
            settings=[f'samples={samples}' if x.startswith('samples=') else x for x in settings]
        rotate=(args.rotate or production) and args.machine=='local'
        if rotate:settings.append('rotate=1')
        if args.machine=='local':
            cmd=[sys.executable,str(ROOT/'tools'/'bl.py'),'render','RENDER',str(blend),'frames='+range_str,'out='+str(folder),'pre='+str(pre),*settings]
        else:
            if not (d/'uploaded.json').exists() or json.loads((d/'uploaded.json').read_text('utf8')).get('pre_hash')!=pre_hash:raise RuntimeError('upload frozen file first')
            cmd=[str(ROOT/'farm'/'run_l4.cmd'),'render',remote+'/section.blend',range_str,remote+'/'+ticket,'pre=@/'+remote+'/quality.py',*settings,'--get',str(folder)]
        meta={'ticket':ticket,'request':range_str,'machine':args.machine,'start':utc(),'tag':tag,'source':data['source'],'blend_sha256':data['sha256'],'settings':settings,'patch_ids':patch_ids,'pre_sha256':pre_hash,'patch_libraries':[r['library']['sha256'] for r in fixes if 'library' in r]}
        jsonfile(log.with_suffix('.json'),meta)
        print('START',ticket,range_str,len(todo),'left',utc(),flush=True)
        verified={};loaded=[];arcade={};hclamp={};hlight=[]
        def publish(f,seconds,device,call):
            if production and loaded!=patch_ids:
                input_errors.append(f'Missing patch audit at frame {f}')
                return False
            if not args.air and production and f not in verified:
                input_errors.append(f'Missing Cycles settings audit for frame {f}')
                return False
            if any(x['key']=='h_zero' for x in fixes):
                if hlight!=[patches.H_DIAGNOSTIC] or abs(hclamp.get(f,0)-patches.h_clamp(f))>.0002:
                    if rotate:(folder/'ROTATE').touch()
                    input_errors.append(f'Wrong H light audit at frame {f}: {hlight}, {hclamp.get(f)}')
                    return False
                verified[f]['indirect_clamp']=hclamp[f]
                verified[f]['key_trace']=hlight[0]
            if any(x['key']=='arcade' for x in fixes):
                if arcade.get(f)!=int(f<476):
                    input_errors.append(f'Arcade visibility mismatch at {f}')
                    return False
                if not args.air:verified[f]['arcade_hidden']=arcade[f]
            src=framefile(folder,f,ext)
            if not src.is_file():return False
            try:im=read(src,require_alpha=ext=='exr' and 'rgba=1' in settings)
            except Exception as exc:print('RETRY',f,exc,flush=True);return False
            if im.shape!=(HEIGHT,WIDTH,3) or (ext=='exr' and (im.dtype!=np.float32 or (not args.air and im.max()<.00001))) or (ext=='png' and im.max()<10):
                print('RETRY',f,'invalid frame',flush=True);return False
            path=framefile(raw,f,ext);size=src.stat().st_size;checksum=digest(src)
            replace(src,path)
            jsonfile(rec(f),{**meta,'time':utc(),'frame':f,'ext':ext,'render_sec':seconds,'device':device,'modal_call':call,'cycles_audit':verified.get(f),'sha256':checksum,'bytes':size})
            print('PUBLISH',f,seconds,utc(),flush=True)
            return True
        started=time.monotonic();device=None;call=None;timings={};done=set();input_errors=[]
        with log.open('w',encoding='utf8') as h:
            child=subprocess.Popen(cmd,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf8',errors='replace')
            if args.machine=='local':
                import resources
                resources.start(child.pid,log.with_suffix('.memory.jsonl'),stop=folder/'ROTATE' if rotate else None)
            for line in child.stdout:
                h.write(line);h.flush()
                if any(s in line.lower() for s in ('openimageio read failed','libpng error','unknown file-format','failed to load image','image not found','out of gpu memory')):
                    input_errors.append(line.strip())
                if line.startswith('PRE LIGHT h_zero '):hlight.append(line.strip())
                if line.startswith('H CLAMP '):
                    words=line.split();hclamp[int(words[2])]=float(words[3])
                if line.startswith('ARCADE FRAME '):
                    parts=line.split();arcade[int(parts[2])]=int(parts[4])
                if line.startswith('PRE PATCH '):loaded.append(line.split()[-1])
                if line.startswith('PRE FRAME '):
                    pieces=line.split()
                    verified[int(pieces[2])]=dict(zip(pieces[3::2],pieces[4::2]))
                if line.startswith('RENDER DEVICE:'):device=line.strip().partition(':')[2].strip()
                if line.startswith('CALL '):call=line.split()[1]
                m=re.fullmatch(r'FRAME (\d+) ([\d.]+)',line.strip())
                if m:
                    f=int(m[1]);timings[f]=float(m[2]);assert f in selection
                    if args.machine=='local' and not (production and input_errors) and publish(f,timings[f],device,call):done.add(f)
            code=child.wait()
        if args.machine!='local' and not (production and input_errors):
            for f in selection:
                if publish(f,timings.get(f),device,call):done.add(f)
        meta.update({'wall_sec':round(time.monotonic()-started,2),'done':spans(done),'exit_code':code,'end':utc(),'call':call})
        jsonfile(log.with_suffix('.json'),meta)
        print('END',ticket,meta['done'],meta['wall_sec'],code,flush=True)
        if input_errors:
            print('INPUT ERRORS',*input_errors,flush=True)
            if production:raise RuntimeError('Review incomplete production input in '+str(log))
        telemetry=log.with_suffix('.memory.jsonl')
        if telemetry.exists() and '"limit": "memory"' in telemetry.read_text('utf8'):raise RuntimeError('Scene exceeded local working set cap. See '+str(telemetry))
        if code or not done:fail+=1
        else:fail=0
        if fail>=2 or (code and args.machine!='local'):raise RuntimeError('see '+str(log))
        todo=[f for f in todo if f not in done]
        if args.once:break
    print('REMAINING',spans(todo) or 'none',flush=True)
    return 0
if __name__=='__main__':sys.exit(main())
