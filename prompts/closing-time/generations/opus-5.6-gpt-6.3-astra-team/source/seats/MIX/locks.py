"""Reconcile the stereo master with the immutable timeline of each delivered shot range.

Read only the render receipts and CAMERA's checksummed files. Never open a
production scene for writing. Differing camera exposures alone do not move a
source or listener. List them separately from position, lens or timing edits.
"""
from picture import *
from collections import defaultdict
PROD=ROOT/'frames'

def relevant_lamps(rows,lo,hi):
    def item(l):
        hits=tuple(i for i in l.get('hits',[]) if lo<=i<=hi)
        on=l.get('on',0);off=l.get('off',0)
        if on>hi or (off<lo and not hits):return None
        if not hits and not (lo<=on<=hi or lo<=off<=hi):return None
        return l['name'],l['kind'],l['ev'],tuple(l['pos']),hits,l['fate'],on,off
    return {x for x in map(item,rows) if x is not None}

def stamp(assembly,meta,tag,seen,lo,hi):
    base=ROOT/meta['assembly']
    cue,cam,paths=matching_timeline(meta)
    observed={n:sha(assembly/n) for n in ('events.json','camera.json','lamps.json')}
    want={'events.json':meta['sources']['events.json'],'camera.json':meta['sources']['camera.json'],
        'lamps.json':meta['master_lamp_report']}
    byte_different=[k for k,h in observed.items() if h!=want[k]]
    out=dict(tag=tag,first=lo,last=hi,files=seen,sha256=observed,shared_differences=byte_different)
    if 'camera.json' in byte_different:
        shot=readjson(assembly/'camera.json')
        pose=lambda r:[r['f'],r['pos'],r['quat'],r['lens']]
        out['motion_changed']=[a['f'] for a,b in zip(cam['frames'][lo-1:hi],shot['frames'][lo-1:hi]) if pose(a)!=pose(b)]
        out['sensor_changed']=cam['sensor']!=shot['sensor']
    if 'events.json' in byte_different:
        def active(s):
            return {e['id']:(e['frame'],e.get('end'),e['type'],e['pos'],e['strength'])
                 for e in s if e['frame']<=hi and e.get('end',ct.F_END+1)>=lo}
        prior=active(cue)
        after=active(readjson(assembly/'events.json')['events'])
        out['cue_change']=[k for k in prior.keys()|after.keys() if prior.get(k)!=after.get(k)]
    if 'lamps.json' in byte_different:
        if sha(base/'lamps.json')!=want['lamps.json']:raise RuntimeError('Mix lamp reference unavailable')
        original=relevant_lamps(readjson(base/'lamps.json'),lo,hi)
        actual=relevant_lamps(readjson(assembly/'lamps.json'),lo,hi)
        out['fixture_change']=sorted({r[0] for r in original^actual})
    # In the earlier sections the directory was assigned to COURT_S. In B v2d
    # it got a new ignition cue. In later sections validate its physical lamp
    # state independently of its original trigger name, retaining any discrepancy.
    if 'DIRECTORY' in out.get('cue_change',[]) or 'SHELL_DIRECTORY' in out.get('fixture_change',[]):
        def lookup(where):
            rows=[r for r in readjson(where/'lamps.json') if r['name']=='SHELL_DIRECTORY']
            return rows[0] if len(rows)==1 else None
        a,b=lookup(base),lookup(assembly)
        if (a and b and {a['ev'],b['ev']}=={'COURT_S','DIRECTORY'}
            and max([a['on'],b['on'],*a['hits'],*b['hits']])<lo
            and all(a[k]==b[k] for k in ('name','kind','fate','off','pos'))):
            # An already completed starter with no continuing dry bed can
            # differ by name. Its shutdown frame still has to match exactly.
            prior=next((r for r in cue if r['id']=='DIRECTORY'),None)
            if prior and prior['pos']==a['pos'] and prior['end']==a['off'] and prior['frame']==a['on']:
                out['earlier_directory_start']=dict(mix=a['hits'],section=b['hits'],
                    off=a['off'],state='Both finished starting before this section. Position, state and cutoff match.')
                if 'DIRECTORY' in out.get('cue_change',[]):out['cue_change'].remove('DIRECTORY')
                if 'SHELL_DIRECTORY' in out.get('fixture_change',[]):out['fixture_change'].remove('SHELL_DIRECTORY')
    out['matches']=not any(out.get(k) for k in ('motion_changed','sensor_changed','cue_change','fixture_change'))
    return out

def verify(version,tag,segments=None):
    meta=readjson(QC/(version+'.json'))
    groups={}
    problems=[]
    frames={}
    takefile=ROOT/'master'/'v2lock'/'take.json'
    use_take=segments==['--take'] or not segments and version in ('v5','v6') and takefile.exists()
    take=readjson(takefile) if use_take else None
    override=PROD/'fg_override.json'
    fg=readjson(override) if not segments and override.is_file() and take else None
    adjustments=defaultdict(list)
    if fg:
        first,last=map(int,fg['frames'].split('-'))
        replaced=set(range(first,last+1))
        hashes={(int(r['f']),r['pass']):r['new'] for r in fg['receipts']}
        if (fg['before']!='G_'+take['sources']['G'] or fg['after']!='F_'+take['sources']['F']
           or first!=take['sections']['G']['first'] or not fg.get('approval')
           or set(hashes)!={(i,j) for i in replaced for j in ('air','raw')}):
            raise ValueError('Join override inconsistent with frozen take')
    if segments==['--take']:
        segments=[part+'='+key for part,key in take['sources'].items()]
        ordered=[i for r in take['sections'].values() for i in range(r['first'],r['last']+1)]
        if sorted(ordered)!=list(range(1,ct.F_END+1)):problems.append('Take does not cover the timeline exactly once')
    if segments:
        section_data=readjson(ROOT/'master'/'sections.json')
        for spec in segments:
            parts,assembly=spec.split('=')
            source=(ROOT/'master'/assembly).resolve()
            source.relative_to((ROOT/'master').resolve())
            for part in parts:
                row=section_data[part]
                lo=row['first'];hi=row['last']
                groups[part]=stamp(source,meta,assembly+'/'+part,None,lo,hi)
                if take:
                    receipt=readjson(source/('sec_'+part+'.json'))
                    locked=take['sections'][part]
                    groups[part]['scene_sha256']=receipt['sha256']
                    if (receipt['sha256']!=locked['sha256'] or lo!=locked['first'] or hi!=locked['last']
                        or locked['version']!=assembly):problems.append('Scene metadata differs from the approved take '+part)
    else:
        images=index_frames(PROD/'final')
        found=defaultdict(list)
        for f,p in sorted(images.items()):
            path=PROD/'records'/(p.stem+'.json')
            if not path.exists():
                problems.append('No receipt for '+str(f));continue
            data=readjson(path)
            if data['frame']!=f:problems.append('Mismatched receipt for '+str(f))
            adjusted=PROD/'adjustments'/(p.stem+'.json')
            if adjusted.is_file():
                note=readjson(adjusted)
                if (note['frame']!=f or data['sha256']!=note['original'] or
                    sha(p)!=note['grade']['output_sha256']):problems.append('Adjusted grade receipt differs at '+str(f))
                adjustments[note['name']].append(f)
            if fg and f in replaced:
                air=readjson(PROD/'air_records'/(p.stem+'.json'))
                if (data['tag']!=fg['after'] or data['sha256']!=hashes[f,'raw'] or
                    air['sha256']!=hashes[f,'air']):problems.append('F/G replacement mismatch at '+str(f))
            found[data['tag']].append((f,data['blend_sha256']))
            frames[f]=data['tag']
        for name,records in found.items():
            source=(PROD/'locks'/name).resolve()
            source.relative_to((PROD/'locks').resolve())
            lock=readjson(source/'lock.json')
            lo,hi=map(int,lock['frames'].split('-'))
            if take:selected=next((r for r in take['sections'].values() if r['first']<=lo and r['last']>=hi),None)
            if fg and name==fg['after']:hi=last
            if fg and name==fg['before']:lo=last+1
            for f,h in records:
                if h!=lock['sha256'] or not lo<=f<=hi:problems.append('Frame outside sealed section or scene identity '+str(f))
            for n in ('camera.json','events.json','lamps.json'):
                if sha(source/n)!=lock['dependencies'][n]['sha256']:problems.append(name+' '+n+' checksum differs')
            groups[name]=stamp(source,meta,name,len(records),lo,hi)
            if take:
                group=groups[name]
                group['scene_sha256']=lock['sha256']
                group['approved_scene']=bool(selected and selected['sha256']==lock['sha256'])
                if not group['approved_scene']:problems.append(name+' scene superseded in take')
    for name,row in groups.items():
        if not row['matches']:problems.append(name+' timing, source position or listener conflict')
    out=dict(reference=version,tag=tag,mode='preview plan' if segments else 'graded production frames',
        frame_count=None if segments else len(frames),groups=groups,exceptions=problems,
        source_sha256=meta['print_sha256'],note='This verifies the cue sheet, lamp timing and trajectory. It does not measure pixel responses or prove audibility.')
    if take:out.update(locked_take=takefile.relative_to(ROOT).as_posix(),take_sha256=sha(takefile))
    if fg:out.update(join_override=fg,join_sha256=sha(override))
    out['checked_adjustments']=dict(adjustments)
    writejson(QC/(tag+'_sources.json'),out)
    print(version,tag,[(k,g['files'],g['shared_differences']) for k,g in groups.items()],len(problems),'exceptions',problems[:5])
    return out
if __name__=='__main__':
    v=verify(sys.argv[1],sys.argv[2],sys.argv[3:])
    if v['exceptions']:raise SystemExit(1)
