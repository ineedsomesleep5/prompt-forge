"""One turn of a fixed/adaptive, tree on/off comparison in a frozen film master.
Run tools/bl.py script RENDER scene.blend seats/RENDER/mode_test.py -- bench/modes 'T48:48:1:0:1215,1300,1400' ...
"""
import bpy,sys,time
from pathlib import Path
root=Path(__file__).resolve().parents[2];driver=root/'farm'/'drive.py';base=list(sys.argv[:sys.argv.index('--')+1]);start=time.monotonic()
dest,*cases=sys.argv[sys.argv.index('--')+1:]
for case in cases:
    tag,n,tree,ad,frames=case.split(':')
    sys.argv=base+['out='+str(root/dest/tag),'samples='+n,'threshold=0.035','tree='+tree,'adaptive='+ad,'frames='+frames,'final=1','exr=PIZ','budget='+str(max(1,46-(time.monotonic()-start))),'pre='+str(root/'farm'/'quality.py')]
    print('MODE',tag,flush=True)
    exec(compile(driver.read_text(),str(driver),'exec'),{'__name__':'__main__'})
    if time.monotonic()-start>43:break
