"""Proof index and simultaneous post-master energy. Never modifies a proof or audio."""
from check import *
from verify import load,sha
from PIL import Image,ImageDraw,ImageFont
import re
from functools import lru_cache
from collections import Counter
def proof(section):
    root=BASE.parents[1]
    q=load(SOUND/'qc'/'v4b.json')
    version='v4b'
    source=CHECKS/('dynamics_'+version+'.csv')
    with source.open(encoding='utf-8-sig') as handle:bins=[r for r in csv.DictReader(handle) if r['name']=='interval']
    with (CHECKS/('direct_'+version+'.csv')).open(encoding='utf-8-sig') as handle:impulses=list(csv.DictReader(handle))
    with (CHECKS/('sustain_'+version+'.csv')).open(encoding='utf-8-sig') as handle:sustain=list(csv.DictReader(handle))
    proofs=sorted((root/'board'/'lock'/section).glob('f*.png'))
    assert all(re.match(r'f[0-9]{4}.png$',p.name) for p in proofs)
    print(section,len(proofs),'proofs')
    if not proofs:return
    font=ImageFont.truetype('{{FONTS}}/consola.ttf',16)
    records=[]
    for start in range(0,len(proofs),6):
        batch=proofs[start:start+6]
        im=Image.new('RGB',(1300,((len(batch)+1)//2)*418),'#151e24')
        ctx=ImageDraw.Draw(im)
        for i,p in enumerate(batch):
            f=int(p.stem[1:])
            t=(f-1)/24
            ix=round((t-.05)/.1)
            k=bins[max(0,min(ix,len(bins)-1))]
            active=sorted([(s,round(float(k[s]),1)) for s in q['stems']],key=lambda z:-z[1])
            recent=sorted([(x['id'],round(float(x['direct100_k']),1),int(x['frame'])) for x in impulses if f-12<=int(x['frame'])<=f+1],key=lambda a:-a[1])
            sustained=[(x['id'],x['k100'],x['over_bed']) for x in sustain if float(x['time'])<=t<float(x['time'])+.10]
            x=(i%2)*650+5;y=(i//2)*418
            with Image.open(p) as raw:im.paste(raw.convert('RGB').resize((640,360),Image.Resampling.LANCZOS),(x,y))
            words='  '.join('%s %.1f'%a for a in active[:4])
            ctx.text((x+3,y+364),f'f{f}  {t:.2f}s  '+words,font=font,fill='#ffcf81')
            ctx.text((x+3,y+385),'   '.join('%s %d at %d'%a for a in recent[:3]),font=font,fill='#e1e6e8')
            records.append(dict(frame=f,time=round(t,3),proof=p.relative_to(root).as_posix(),sha256=sha(p),stems=active,attacks=recent,sustain=sustained))
        im.save(CHECKS/('proof_'+section+'_'+str(start//6)+'.png'))
    (CHECKS/('review_'+section+'.json')).write_text(json.dumps(records,indent=1))
if __name__=='__main__':proof(sys.argv[1])
