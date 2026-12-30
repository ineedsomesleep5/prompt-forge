"""In-memory v5 preflight against the actual LIGHT patch, never a production lamp report."""
from check import *
from verify import sha,load
from unittest.mock import patch
import fixtures,place,dsp,ast,tempfile
sys.path.insert(0,str(BASE.parent/'MIX'))
import mix
def run():
    root=BASE.parents[1]
    old=load(root/'master'/'v2ab'/'lamps.json')
    e=ct.events(id='DIRECTORY')[0]
    patch_file=BASE.parent/'LIGHT'/'out'/'v2d_B.py'
    literals=next(n.value.left for n in ast.walk(ast.parse(patch_file.read_text('utf-8-sig'))) if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='_K')
    law={ast.literal_eval(node.elts[0]):ast.literal_eval(node.elts[1]) for node in literals.elts if isinstance(node.elts[1],ast.Constant)}
    lit=0;ons=[]
    for f,v in sorted(law.items()):
        if v>.25 and lit<.1:ons.append(f)
        lit=v
    item=next(r for r in old if r['name']=='SHELL_DIRECTORY')
    new=dict(item,ev=e['id'],kind='sign',pos=e['pos'],on=e['frame'],off=e['end'],hits=ons,fate='ok')
    try:fixtures.lamps_for(e,old)
    except RuntimeError:print('Old lamps correctly rejected')
    else:raise RuntimeError('Accepted old bake!')
    tracks={}
    def collect(name,x,**kwargs):
        def save(_,y,*a,**k):tracks[name]=y.copy()
        with patch.object(dsp.sf,'write',save),patch.object(Path,'replace',lambda self,p:None):
            dsp.out(name,x,**kwargs)
    with tempfile.TemporaryDirectory(dir=CHECKS) as tmp:
        folder=Path(tmp);(folder/'checks').mkdir()
        path=folder/'lamps.json';path.write_text(json.dumps([new]))
        with patch.object(fixtures,'BASE',folder),patch.object(fixtures,'lamp_report',lambda:path),patch.object(ct,'events',lambda:[e]),patch.object(fixtures,'out',collect):
            fixtures.fixtures()
        base=load(CHECKS/'lamp_hits.json')
        base.update(load(folder/'checks'/'lamp_hits.json'))
    files={p.name for p in LIB.glob('*.wav')}|{'lamp_directory.wav'}
    index=place.index(ct.events(),base,files)
    r=next(row for row in index if row['id']=='DIRECTORY')
    prev=load(SOUND/'foley.json')['events']
    def rest(rows):return [a for a in rows if a['id']!='DIRECTORY']
    assert rest(index)==rest(prev)
    print('Unchanged previous placements',len(rest(index)))
    x=tracks['lamp_directory']
    stage=mix.Stage()
    stem,args=mix.event_level(stage,r,e)
    args=mix.stores.perspective(stage,r,e,args)
    stage.route(e['id'],stem,x.astype('f4'),e['frame'],e['pos'],**args)
    levels=[]
    for fr in ons:
        i=(fr-e['frame'])*mix.SPF
        a=abs(x[i:i+round(.012*SR)])
        hit=stage.direct[stem][(fr-1)*mix.SPF:fr*mix.SPF]
        b=np.linalg.norm(hit,axis=1)
        levels.append(dict(frame=fr,peak=round(float(db(a.max())),3),dry_ms=round(float(np.flatnonzero(a>.2*a.max())[0]*1000/SR),4),
                           spatial_ms=round(float(np.flatnonzero(b>.2*b.max())[0]*1000/SR),3)))
    assert all(a['peak']>b['peak'] for a,b in zip(levels,levels[1:]))
    assert all(z['spatial_ms']<1000/ct.FPS for z in levels)
    out=dict(cue=e['id'],camera_hash=sha(root/'common'/'camera.json'),light_patch_sha256=sha(patch_file),count=len(index),previous=len(rest(index)),
             nominal=r['gain_db'],duration_s=len(x)/SR,attempts=levels)
    print(out)
    (CHECKS/'directory_candidate.json').write_text(json.dumps(out,indent=1))
if __name__=='__main__':run()
