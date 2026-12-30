"""Single queued settings sweep using animated lights and the normal render driver."""
import bpy,sys,time
from pathlib import Path
root=Path(__file__).resolve().parents[2];base=list(sys.argv[:sys.argv.index('--')+1]);start=time.time()
args=sys.argv[sys.argv.index('--')+1:]
for i,arg in enumerate(args):
    name,*extras=arg.split(',')
    sys.argv=base+['out='+str(root/'bench'/name),'samples=48','frames=1,313,793','final=1','budget='+str(max(1,47-(time.time()-start))),'pre='+str(root/'seats'/'RENDER'/('animated_pre.py' if i==0 else '../../farm/quality.py'))]+extras
    print('SWEEP',name,flush=True)
    exec(compile((root/'farm'/'drive.py').read_text(),str(root/'farm'/'drive.py'),'exec'),{'__name__':'__main__'})
    if time.time()-start>44:break
