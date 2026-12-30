"""Build the spatial PA and room atmosphere once per camera or layout revision."""
from building import *
from tape import age
import room
import hashlib

def fingerprint():
    h=hashlib.sha256()
    for p in (COMMON/'ct.py',COMMON/'camera.json',COMMON/'events.json',MUSIC/'clean.wav',
        *(HERE/n for n in ['audio.py','scene.py','room.py','propagate.c','space.py','building.py','program.py','tape.py'])):
        if p.exists(): h.update(p.read_bytes())
    return h.hexdigest()
def prepare(rebuild=False):
    check=SOUND/'qc'/'program.json'
    fp=fingerprint()
    if not rebuild and check.exists() and readjson(check).get('input')==fp:
        return readjson(check)
    age()
    room.build()
    s=Stage()
    music=play(s)
    air=environment(s)+s.convolve()
    s.report()
    docs=dict(input=fp,camera='camera.json' if (COMMON/'camera.json').exists() else 'ct.cam_rough',
              events=s.raw['version'],placements=s.log)
    files=[]
    for name,y in [('pa',music),('atmosphere',air)]:
        print(name,'rms %.1f, peak %.1f'%(db(rms(y)),db(np.abs(y).max())))
        d=db(rms(y.reshape(ct.F_END,SPF,2),axis=(1,2)))
        print('1 s RMS',np.round(db(rms(y.reshape(-1,FS,2),axis=(1,2))),1))
        docs[name+'_dbfs']=np.round(d,2).tolist()
        dest=SOUND/'music'/(name+'_room.wav')
        wav(dest,y,'FLOAT')
        files.append((dest,'building.py',name+' in situ, premaster feed'))
    ledger(files)
    writejson(check,docs)
    return docs
if __name__=='__main__':prepare(True)
