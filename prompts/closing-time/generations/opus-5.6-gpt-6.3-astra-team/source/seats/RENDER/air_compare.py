"""Re-use the approved air lock, change only its sample count, use the same native beauty and show recipe."""
import sys,subprocess,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
from recipe import load_recipe
name=sys.argv[1];tag=name+'_air'
src=local('bench/candidate/'+name)
out=local('bench/candidate/air12_'+name)
proof=json.loads((src/'proof.json').read_text('utf8'))
fs=frange(sys.argv[2]);d=out/'locks'/tag
if not d.exists():
    d.mkdir(parents=True)
    for path in (src/'locks'/tag).iterdir():
        if not path.is_file():continue
        if path.name=='section.blend':os.link(path,d/path.name)
        else:shutil.copyfile(path,d/path.name)
    cfg=d/'lock.json';conf=json.loads(cfg.read_text('utf8'))
    require=conf['settings'].index('samples=24');conf['settings'][require]='samples=12';jsonfile(cfg,conf)
subprocess.run([sys.executable,str(ROOT/'farm/release.py'),'run',tag,'--base',str(out),'--air','--frames',spans(fs),'--budget','32','--rotate'],cwd=ROOT,check=True)
grade=load_recipe(proof['recipe']);s=grade.__globals__
for f in fs:
    left=read_main(framefile(src/'raw',f,'exr'),grade)
    img=grade(s['add_air'](left,str(framefile(out/'air',f,'exr')),f),f)
    orig=read(framefile(local('board/lock/'+proof['group']),f))
    diff=cv2.absdiff(img,orig)
    # Locate regions with the most different appearance, independent of content.
    y,x=np.unravel_index(np.argmax(cv2.blur(diff.mean(axis=2).astype(np.float32),(240,140))),diff.shape[:2])
    x=max(0,min(WIDTH-500,x-250));y=max(0,min(HEIGHT-300,y-150))
    print('AIR TEST',name,f,round(float(diff.mean()),5),'p99/p999/max',np.percentile(diff,[99,99.9,100]),'worst crop',x,y,round(float(diff[y:y+300,x:x+500].mean()),4),flush=True)
    pair=np.hstack([v[y:y+300,x:x+500] for v in (img,orig)])
    png(local('board/render_tests/air')/f'air_{f}.png',pair)
