"""Read both versions of the ride and compare candidate PCM in memory."""
from check import *
from unittest.mock import patch
from tempfile import TemporaryDirectory
import os,details,dsp,moving,io
def render(target):
    samples={}
    write=sf.write
    def capture(ignored,y,*args,**kwargs):
        temp=io.BytesIO()
        write(temp,y,*args,**kwargs)
        samples['wav']=hashlib.sha256(temp.getvalue()).hexdigest()
        samples['signal']=y.copy()
    def intercept(name,x,*args,**kwargs):
        if name!='rocket_dust':return
        with patch.object(dsp.sf,'write',capture),patch.object(Path,'replace',lambda self,path:None):
            dsp.out(name,x,*args,**kwargs)
    with patch.dict(os.environ,CT_MIX_ASSEMBLY=str(target)),patch.object(details,'out',intercept):
        details.rustle()
        samples['keys']=moving.dust_offsets()
        samples['input']=moving.dust_source().name
    return samples
def run():
    old=render(BASE.parents[1]/'master'/'v2')
    assert len(old['keys'])==41
    report=json.loads((SOUND/'qc'/'v4.json').read_bytes())
    assert old['wav']==report['effects']['dry_files']['rocket_dust.wav']
    read=json.loads((CHECKS/'motion_readback.json').read_bytes())['ride']
    with TemporaryDirectory(dir=CHECKS) as tmp:
        target=Path(tmp)
        (target/'build.json').write_text(json.dumps(dict(inputs=dict(RIDE=dict(mtime=read['mtime_ns'],bytes=read['bytes'])))))
        new=render(target)
    assert len(new['keys'])==read['impacts']
    start=round(min(k['offset'] for k in old['keys']+new['keys'])*SR/ct.FPS)
    x=old.pop('signal');y=new.pop('signal')
    assert np.array_equal(x[:start],y[:start])
    def stats(sample,p):
        k=sample.pop('keys')
        return dict(**sample,impacts=len(k),first_frame=min(r['offset'] for r in k),last_frame=max(r['offset'] for r in k),
            rms_landing_dbfs=round(float(db(rms(p[start:]))),3),rms_release_dbfs=round(float(db(rms(p[:start]))),3))
    result=dict(v4=stats(old,x),next=stats(new,y),identical_head_ms=round(start*1000/SR,3))
    (CHECKS/'dust_variants.json').write_text(json.dumps(result,indent=1))
    print(result)
if __name__=='__main__':run()
