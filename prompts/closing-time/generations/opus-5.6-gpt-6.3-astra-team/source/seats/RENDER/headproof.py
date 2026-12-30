"""Show matched 1:1 crop pairs before and after the authorized mannequin correction."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
out=ROOT/'board'/'render_tests';base=ROOT/'frames'
tiles=[]
for f,box in [(313,(515,478,1235,818)),(457,(1200,445,1920,1080))]:
    data=json.loads(framefile(base/'records',f,'json').read_text())
    if not data.get('patch_ids'):continue
    qc=json.loads((base/'qa_abcd.json').read_text())['rows'][str(f)]
    if qc['input_sha256']!=data['sha256']:continue
    target=framefile(base/'final',f)
    assert digest(target)==qc['output_sha256']
    old=read(framefile(ROOT/'board'/'lock'/'CD',f))
    new=read(target)
    x0,y0,x1,y1=box
    delta=cv2.absdiff(new,old).max(2)
    yy,xx=np.where(delta>=25)
    print(f,data['patch_ids'][0][:12],data['render_sec'],'change',len(xx),'px', (xx.min(),yy.min(),xx.max(),yy.max()) if len(xx) else None)
    tile=np.hstack([i[y0:y1,x0:x1] for i in [old,new]])
    label=np.full((36,tile.shape[1],3),20,dtype=np.uint8)
    for i,title in enumerate(('Previous','SHOPS  /  headless')):
        cv2.putText(label,f'f{f:04d}    {title}',(10+i*(x1-x0),24),cv2.FONT_HERSHEY_DUPLEX,.55,(214,214,214),1,cv2.LINE_AA)
    tiles.extend([label,tile])
    png(out/('headless_%d.png'%f),np.vstack([label,tile]))
if len(tiles)==4:png(out/'headless.png',np.vstack(tiles))
