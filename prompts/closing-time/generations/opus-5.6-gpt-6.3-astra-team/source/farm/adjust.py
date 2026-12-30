"""Isolated scene-linear correction and subsequent regrade. Keep camera originals untouched.
Use only with an explicit production authorization. Staging and review do not change the live grade.
"""
from imaging import *
import argparse,subprocess
base=ROOT/'frames'
def load(p):return json.loads(p.read_text('utf-8-sig'))
def check(condition,why):
    if not condition:raise ValueError(why)
def stage(a,work):
    src=local(a.src);script=local(a.script);frames=frange(a.frames)
    check(src.is_dir() and src!=(base/'raw') and script.is_file(),'missing correction')
    check(max(frames)<=576 or min(frames)>576,'one frozen grade at a time')
    report='qa_abcd.json' if max(frames)<=576 else 'qa_eh.json'
    recipe='bench/postABCD' if max(frames)<=576 else 'bench/postD2'
    box=list(map(int,a.box.split(',')));x0,y0,x1,y1=box
    check(0<=x0<x1<=1920 and 0<=y0<y1<=1080,'invalid mask region')
    work.mkdir(exist_ok=False,parents=True)
    write(work/'filter.py',script.read_bytes())
    config=dict(created=utc(),name=a.name,frames=spans(frames),box=box,source=str(src.relative_to(ROOT)),
                script=str(script.relative_to(ROOT)),filter_sha=digest(work/'filter.py'),recipe=digest(ROOT/recipe/'recipe.json'),report=report,rows={})
    qa=load(base/report)['rows']
    for f in frames:
        original=framefile(base/'raw',f,'exr');fixed=framefile(src,f,'exr')
        rec=load(framefile(base/'records',f,'json'));sha=digest(original)
        check(rec['sha256']==sha==qa[str(f)]['input_sha256'],f'original changed f{f}')
        backup=framefile(work/'adjusted',f,'exr')
        write(backup,fixed.read_bytes())
        orig=cv2.imread(str(original),cv2.IMREAD_UNCHANGED)
        copy=cv2.imread(str(backup),cv2.IMREAD_UNCHANGED)
        check(orig.shape==copy.shape==(1080,1920,4) and np.isfinite(copy).all(),f'invalid image f{f}')
        check(np.array_equal(orig[...,3],copy[...,3]),f'depth changed f{f}')
        diff=np.any(orig!=copy,axis=2)
        n=int(np.count_nonzero(diff))
        diff[y0:y1,x0:x1]=False
        check(not diff.any(),f'correction outside declared region f{f}')
        config['rows'][str(f)]=dict(raw=sha,adjusted=digest(backup),changed=n)
        if f%24==0:print('MASK OK',f,utc(),flush=True)
    jsonfile(work/'config.json',config)
    cmd=[sys.executable,'farm/watch.py','--recipe',recipe,'--source',work/'adjusted','--out',work/'graded',
         '--frames',a.frames,'--report',work/'qa.json','--air-frames','97-290,690-895,1140-1440']
    subprocess.run(cmd,cwd=ROOT,check=True)
    print('ADJUSTMENT STAGED',work,utc(),flush=True)
def commit(a,work):
    check(a.approval and a.approval.strip(),'director authorization required')
    config=load(work/'config.json');q=load(work/'qa.json');before=load(base/config.get('report','qa_abcd.json'))
    check(q['recipe']==before['recipe']==config['recipe'] and not (q['errors'] or q['missing'] or q['unexpected_jumps'] or q['exact_duplicates']),'QA')
    check(digest(work/'filter.py')==config['filter_sha'],'filter changed')
    todo=[]
    for f in frange(config['frames']):
        orig=framefile(base/'raw',f,'exr');adj=framefile(work/'adjusted',f,'exr')
        live=framefile(base/'final',f);updated=framefile(work/'graded',f)
        old=before['rows'][str(f)];new=q['rows'][str(f)];r=config['rows'][str(f)]
        check(digest(orig)==r['raw']==old['input_sha256'] and digest(adj)==r['adjusted']==new['input_sha256'],f'input mismatch f{f}')
        check(old.get('air_sha256')==new.get('air_sha256'),f'air mismatch f{f}')
        receipt=framefile(base/'adjustments',f,'json')
        original_png=live
        expected=old['output_sha256']
        if a.supersede:
            previous=load(receipt)
            check(previous['name']==a.supersede and previous['original']==r['raw'] and previous['before']==old['output_sha256'],f'wrong prior correction f{f}')
            original_png=framefile(base/'adjust'/a.supersede/'previous',f)
            check(digest(original_png)==old['output_sha256'],f'original PNG differs f{f}')
            expected=previous['grade']['output_sha256']
        else:check(not receipt.exists(),f'already corrected f{f}')
        check(digest(live)==expected and digest(updated)==new['output_sha256'],f'changed grade f{f}')
        record=dict(time=utc(),name=a.name,approval=a.approval,frame=f,filter_sha=config['filter_sha'],recipe=q['recipe'],
                    box=config['box'],changed=r['changed'],original=r['raw'],adjusted=r['adjusted'],before=old['output_sha256'],grade=new)
        todo.append((receipt,record,live,updated,original_png))
    for receipt,record,live,updated,original_png in todo:
        if a.supersede:
            write(work/'superseded'/live.name,live.read_bytes())
            write(work/'superseded'/receipt.name,receipt.read_bytes())
            record['supersedes']=a.supersede
        write(work/'previous'/live.name,original_png.read_bytes())
        jsonfile(receipt,record)
        write(live,updated.read_bytes())
    jsonfile(work/'committed.json',dict(time=utc(),approval=a.approval,frames=config['frames'],name=a.name))
    print('COMMITTED',a.name,len(todo),utc())
def main():
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=('stage','commit'));p.add_argument('name')
    p.add_argument('--frames');p.add_argument('--src');p.add_argument('--script',default='seats/LIGHT/glint_fix.py')
    p.add_argument('--box',default='0,560,520,1080');p.add_argument('--approval')
    p.add_argument('--supersede',help='explicitly replace a particular previous adjustment, archiving it')
    a=p.parse_args();check(re.fullmatch('[A-Za-z0-9_-]+',a.name),'name')
    if a.supersede:check(a.action=='commit' and re.fullmatch('[A-Za-z0-9_-]+',a.supersede) and a.supersede!=a.name,'supersede')
    work=base/'adjust'/a.name
    (stage if a.action=='stage' else commit)(a,work)
if __name__=='__main__':main()
