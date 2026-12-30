"""One-off provisional assembly while LIGHT fixes rig.py whitespace in their source.
Same file, correcting only the extra space at the start of the denoising settings line.
"""
import sys,types,runpy
from pathlib import Path
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'common'))
source=root/'common/rig.py'
s=source.read_text(encoding='utf-8-sig')
fixed=s.replace('\n     c.use_denoising = True;', '\n    c.use_denoising = True;')
if s!=fixed:
    print('PREVIEW RUN: rig.py denoising line indentation repaired in memory only',flush=True)
    module=types.ModuleType('rig');module.__file__=str(source);sys.modules['rig']=module
    exec(compile(fixed,str(source),'exec'),module.__dict__)
runpy.run_path(str(root/'master/assemble.py'),run_name='__main__')
