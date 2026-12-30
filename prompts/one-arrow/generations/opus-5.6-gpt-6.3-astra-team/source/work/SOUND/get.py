"""Development only. Retrieve public CC0 previews, never signed downloads."""
from pathlib import Path
import re, subprocess, json, hashlib, html, sys
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
import soundfile as sf
import io
base=Path('assets/SOUND')
def get(url):
    return subprocess.check_output(['curl.exe','--proto','=https','--proto-redir','=https','-LfSs','--max-time','24','--max-filesize','10000000',url])
def collect(row):
    if not row.strip(): return
    name,user,num=row.split()
    file=base/(name+'.mp3')
    url=f'https://freesound.org/people/{quote(user)}/sounds/{num}/'
    try:
        if not file.exists():
            pg=get(url).decode('utf-8')
            if not re.search(r'href="https?://creativecommons.org/publicdomain/zero/1\.0/"',pg):
                print(name,"licence not verified"); return
            title=html.unescape(re.search(r'<title>Freesound - (.*?)</title>',pg,re.S)[1]).strip()
            cdn=re.search(r'https://cdn\.freesound\.org/previews/\d+/'+num+r'_\d+-hq\.mp3',pg)[0]
            blob=get(cdn)
            with sf.SoundFile(io.BytesIO(blob)) as f:
                assert f.format=='MP3' and f.channels<=2 and 12000<=f.samplerate<=96000
            meta=dict(title=title,author=user,url=url,source=cdn,license='CC0 1.0',sha256=hashlib.sha256(blob).hexdigest())
            file.write_bytes(blob)
            file.with_suffix('.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
        f=sf.info(file)
        print(name,round(f.duration,2),f.channels,flush=True)
    except Exception as e:
        print(name,str(e),flush=True)
if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(collect,Path(sys.argv[1]).read_text().splitlines()))
