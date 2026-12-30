"""Seal LIGHT's CPU grading and cue inputs once. Native numerical implementation remains unchanged."""
from imaging import *
import importlib.util,shutil
names=['ct.py','power.py','grade.py','look.json','agx_lut.npy','events.json']
def seal(folder,snapshot=None):
    folder=local(folder)
    folder.mkdir(parents=True,exist_ok=False)
    sources={}
    for n in names:
        paths=([local(snapshot)/n,local(snapshot)/'inputs'/n] if snapshot else [])+[ROOT/'common'/n]
        src=next(q for q in paths if q.is_file())
        shutil.copyfile(src,folder/n)
        sources[n]=str(src.relative_to(ROOT))
    manifest={n:digest(folder/n) for n in names}
    jsonfile(folder/'recipe.json',{'time':utc(),'components':manifest,'sources':sources})
    print('SEALED',folder,digest(folder/'recipe.json'))
def load_recipe(folder):
    folder=local(folder)
    data=json.loads((folder/'recipe.json').read_text('utf8'))
    for n in names:
        if digest(folder/n)!=data['components'][n]:raise ValueError('recipe changed: '+n)
    def load(n):
        spec=importlib.util.spec_from_file_location(n,folder/(n+'.py'))
        mod=importlib.util.module_from_spec(spec);sys.modules[n]=mod;spec.loader.exec_module(mod);return mod
    module=load('ct')
    module.COMMON=folder.as_posix()
    load('power')
    return load('grade').grade
if __name__=='__main__':seal(*sys.argv[1:])
