"""Rehearse the actual AAC preset and measure decoded audio through the project gateway."""
from mix import *
import subprocess,re

def gateway(tag,opts):
    command=[sys.executable,str(ROOT/'tools/bl.py'),'ff','MIX','-nostdin','-filter_threads','2',*map(str,opts)]
    log=QC/(tag+'.log')
    with log.open('wb') as f:
        subprocess.run(command,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,check=True)
    return log.read_text('utf-8',errors='replace')
def test(version):
    source=SOUND/f'mix_{version}.wav'
    if not source.exists():raise FileNotFoundError(source)
    dest=QC/(version+'_320.m4a')
    origin=sha(source)
    gateway(version+'_encode',['-i',source,'-c:a','aac','-profile:a','aac_low','-b:a','320k','-ac','2','-ar','48000','-t',str(SECONDS),dest])
    ledger([(dest,'codec.py',version+' AAC-LC verification copy, 320k requested')])
    probe=gateway(version+'_decode',['-i',dest,'-af','loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json','-vn','-f','null','-'])
    decoded=json.loads(re.search(r'\{\s*"input_i".*?\}',probe,re.S)[0])
    result=dict(name=dest.name,sha=sha(dest),source_sha=origin,decoded=decoded)
    writejson(QC/(version+'_aac.json'),result)
    print(result)
if __name__=='__main__':test(sys.argv[1])
