"""Between production tickets, visit one requested, separately isolated proof job."""
from imaging import *
import subprocess
def visit():
    queue=ROOT/'frames'/'proof_queue'
    for path in sorted(queue.glob('*.json')):
        row=json.loads(path.read_text('utf8'))
        if row['state']!='queued':continue
        zone=row['zone'];version=row['version'];samples=row.get('samples',96)
        assert zone in 'ABCDEFGH' and len(zone)==1 and re.fullmatch('[a-zA-Z0-9_]+',version)
        assert re.fullmatch('[A-Za-z0-9_-]+',row['group'])
        folder=ROOT/'master'/version
        receipt=json.loads((folder/f'sec_{zone}.json').read_text('utf-8-sig'))
        assert receipt['sha256']==row['hash']
        recipe=local(row['recipe']);fs=frange(row['frames'])
        assert all(receipt['first']<=f<=receipt['last'] for f in fs)
        log=ROOT/'bench'/f'proof_{version}_{zone}.log'
        cmd=[sys.executable,str(ROOT/'farm'/'lock.py'),'proof',zone,'--version',version,'--frames',row['frames'],
             '--recipe',str(recipe),'--group',row['group'],'--samples',str(samples),'--air-samples',str(row.get('air_samples',24)),
             '--budget','45','--limit','4']
        if row['group']=='Headless':
            assert (zone,row['frames']) in [('C','313'),('D','457')] and version=='v2b'
            cmd=[sys.executable,str(ROOT/'farm'/'release.py'),'run',zone+'_v2b','--frames',row['frames'],'--redo','--limit','1','--budget','40']
        row.update(state='running',start=utc());jsonfile(path,row)
        print('INTERLEAVE',version,zone,utc(),flush=True)
        with log.open('a',encoding='utf8') as h:
            code=subprocess.run(cmd,cwd=ROOT,stdout=h,stderr=subprocess.STDOUT).returncode
        row.update(state='complete' if code==0 else 'failed',end=utc(),code=code)
        jsonfile(path,row)
        print('INTERLEAVE FINISHED',version,zone,utc(),code,flush=True)
        break
def main():
    version=sys.argv[1]
    ordered={'B':'181,223,276','E':'600','F':'793','G':'1100','H':'1106,1190,1300,1440'}
    if version=='v2f':ordered={'D':'576','G':'1000'}
    if version=='v2e':ordered={'E':'668,700','G':'1000','H':'1106,1190'}
    for zone in sys.argv[2]:
        path=ROOT/'frames'/'proof_queue'/f'{zone}_{version}.json'
        if path.exists():continue
        section=json.loads((ROOT/'master'/version/f'sec_{zone}.json').read_text('utf-8-sig'))
        recipe='bench/postABCD' if zone in 'BD' else 'bench/postD2'
        if not (local(recipe)/'recipe.json').is_file():raise ValueError('freeze grade first')
        data={'state':'queued','zone':zone,'version':version,'frames':ordered[zone],'group':'D2',
              'air_samples':12 if zone=='B' else 24,'recipe':recipe,'hash':section['sha256']}
        jsonfile(path,data);print(data)
if __name__=='__main__':main()
