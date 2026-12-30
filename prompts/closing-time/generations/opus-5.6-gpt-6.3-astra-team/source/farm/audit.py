"""Check machine, sample count, source, correction, grade and PNG provenance end to end.
Use --partial A_v2ab while rendering. Without --partial require every frame and both manifests.
"""
from imaging import *
import argparse,collections,patches
def load(p):return json.loads(p.read_text('utf-8-sig'))
def require(condition,error):
    if not condition:raise ValueError(error)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--partial',action='store_true')
    p.add_argument('tags',nargs='+')
    args=p.parse_args();base=ROOT/'frames'
    zones=[t.split('_')[0] for t in args.tags]
    require(len(set(zones))==len(zones) and all(re.fullmatch('[A-H]_v[0-9a-z]+',t) for t in args.tags),'unexpected tags')
    required=set(range(1,1441));shafts=set(frange('97-290,690-895,1140-1440'))
    if not args.partial:require(set(zones)==set('ABCDEFGH'),'all eight sections required')
    reports={};manifests={};frames={};counts=collections.Counter()
    for fset,suffix in [(set('ABCD'),'abcd'),(set('EFGH'),'eh')]:
        if not fset.intersection(zones):continue
        rpt=load(base/f'qa_{suffix}.json');reports[suffix]=rpt
        if not args.partial:require(not (rpt['missing'] or rpt['errors'] or rpt['exact_duplicates']),'incomplete grade '+suffix)
    if not args.partial:
        for air,filename in [(False,'manifest.json'),(True,'air_manifest.json')]:
            doc=load(base/filename);manifests[air]=doc['rows']
            require(not doc['errors'] and not doc['missing'] and set(map(int,doc['rows']))==(shafts if air else required),'manifest contents '+filename)
    for name in args.tags:
        info=load(base/'approval'/(name+'.json'));zone=name[0]
        require(info['name']==name and info['approval'] and info['zone']==zone,'no approval '+name)
        report=reports['abcd' if zone in 'ABCD' else 'eh']
        require(report['recipe']==info['recipe_sha']==digest(local(info['recipe'])/'recipe.json'),'recipe mismatch for '+name)
        for row in info['passes']:
            tag=row['tag'];air=row['air'];d=base/'locks'/tag;lock=load(d/'lock.json')
            require(info['scene']==digest(d/'section.blend')==lock['sha256'] and digest(d/'lock.json')==row['config'],tag+' lock mismatch')
            require(digest(d/'drive.py')==lock['driver'] and digest(d/'quality.py')==lock['pre'],tag+' pre mismatch')
            pre,fix=patches.resolve(zone,d/'quality.py');phash=digest(pre)
            corr=[r['sha256'] for r in fix];libs=[r['library']['sha256'] for r in fix if 'library' in r]
            if zone in 'BCDEF':require(any(x.startswith('a71eadeb23ac') for x in corr),name+' lacks correction')
            if not air:
                from moves import velocities
                v=velocities(d/'camera.json')
                fast={f for f in v if min(v.get(i,[0,0])[1] for i in (f-1,f,f+1))>15}
            from boundaries import audit_frames
            for f in audit_frames(tag,frange(lock['frames'])):
                path=framefile(base/('air_records' if air else 'records'),f,'json')
                if args.partial and not path.is_file():continue
                r=load(path);strf=str(f);err=f'{tag} f{f:04d}'
                require(r['tag']==tag and r['frame']==f and r['blend_sha256']==info['scene'],err+' source')
                if patches.retained(r,fix):
                    require(digest(d/'overrides'/(r['pre_sha256']+'.py'))==r['pre_sha256'],err+' retained pre')
                else:
                    require(r.get('patch_ids',[])==corr and r.get('patch_libraries',[])==libs and r.get('pre_sha256',lock['pre'])==phash,err+' correction')
                    if zone=='D' and any(p['key']=='arcade' for p in fix):
                        require(r['cycles_audit']['arcade_hidden']==int(f<476),err+' arcade key')
                if not args.partial:require(manifests[air][strf]==r,err+' changed since manifest')
                require(r['machine'] in ('local','l4a','l4b') and r['device'] and ('4070 Ti' in r['device'] if r['machine']=='local' else 'L4' in r['device']),err+' device')
                settings=dict(item.split('=',1) for item in r['settings'])
                n=int(settings['samples'])
                require(settings['pct']=='100' and settings['exr']=='PIZ',err+' output settings')
                if air:
                    require(f in shafts and n==(12 if zone in 'BFH' else 24),err+' air')
                else:
                    c=r['cycles_audit']
                    if zone=='H' and patches.H_SHA in corr:
                        require(c['key_trace']==patches.H_DIAGNOSTIC and abs(c['indirect_clamp']-patches.h_clamp(f))<.0002,err+' H light clamp')
                    require(n==96 or (n==64 and f in fast),err+' pan')
                    require(int(c['samples'])==n and c['adaptive']=='0' and float(c['mb'])==.5 and int(c['tree'])==int(f<1345),err+' Cycles')
                q=report['rows'].get(strf)
                if args.partial and not q:continue
                gradefix=None
                receipt=framefile(base/'adjustments',f,'json')
                if receipt.exists() and not air:
                    gradefix=load(receipt)
                    adir=local(base/'adjust'/gradefix['name'])
                    require(gradefix['approval'] and gradefix['frame']==f and gradefix['recipe']==report['recipe'],err+' correction approval')
                    require(gradefix['original']==r['sha256'] and gradefix['filter_sha']==digest(adir/'filter.py'),err+' raw correction input')
                    require(gradefix['adjusted']==digest(framefile(adir/'adjusted',f,'exr'))==gradefix['grade']['input_sha256'],err+' filtered source')
                    require(gradefix['before']==digest(framefile(adir/'previous',f)),err+' archived grade')
                    q=gradefix['grade']
                else:require(r['sha256']==q['air_sha256' if air else 'input_sha256'],err+' grade input')
                if args.partial:require(r['sha256']==digest(framefile(base/('air' if air else 'raw'),f,'exr')),err+' raw changed')
                dest=framefile(base/'final',f)
                if not air:
                    require(q['output_sha256']==digest(dest),err+' PNG changed')
                    require(q['mean']>=1.2 and q['peak']>=10 and 'mist' in q,err+' black or lost mist')
                    require(bool(q.get('air_sha256'))==(f in shafts),err+' shaft inclusion')
                    require(f not in frames,err+' multiple sections')
                    frames[f]=dict(frame=f,png=dest.name,sha256=q['output_sha256'],recipe=report['recipe'],mean=q['mean'])
                record=frames[f]
                if gradefix:record['correction']=gradefix
                record['air' if air else 'main']={k:r.get(k) for k in ('tag','machine','device','ticket','blend_sha256','sha256','patch_ids','patch_libraries','render_sec')}
                record['air' if air else 'main']['samples']=n
                counts[(tag,n)]+=1
        print(name,'checked',sum(n for (tag,s),n in counts.items() if tag.startswith(name)),flush=True)
    if not args.partial:
        require(set(frames)==required and {i for i,r in frames.items() if 'air' in r}==shafts,'sequence range')
        require({p.name for p in (base/'final').glob('*.png')}=={r['png'] for r in frames.values()},'extra PNGs')
        require(len({r['sha256'] for r in frames.values()})==1440,'duplicate frames')
        jsonfile(base/'final_manifest.json',dict(time=utc(),frames=len(frames),counts={f'{t}@{s}':n for (t,s),n in counts.items()},rows=dict(sorted(frames.items()))))
    print('GRADE VERIFIED',len(frames),'frames',sum('air' in r for r in frames.values()),'air',flush=True)
if __name__=='__main__':main()
