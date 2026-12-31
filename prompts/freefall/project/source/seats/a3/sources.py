"""Collect permitted field recordings and locally held single-note samples. No recorded music."""
from pathlib import Path
import hashlib, shutil, time, sys, urllib.parse, urllib.error
import soundfile as sf
import urllib.request,json
def get(url):
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36'}),timeout=15) as h: return h.read()

HOME=Path(__file__).resolve().parent
ROOT=HOME.parents[1]
DIR=ROOT/'downloads'/'a3'
DIR.mkdir(exist_ok=True,parents=True)
HISTORY=DIR/'metadata'
HISTORY.mkdir(exist_ok=True)
AUDIO={
 'chandelier':(345745,'Glass Chandelier Rattle'),
 'hall':(423712,'Knights Hall IR'),
 'crystal':(458408,'Wine glass clink'),
 'tinkles':(193823,'Wine glass clink'),
 'bottles':(253337,'Wine glass clink'),
 'stem':(235724,'Wine glass clink'),
 'low_crystal':(178178,'Wine glass clink'),
}
# Verified CC0 (except InspectorJ, CC BY 4.0) on each Freesound page on 2026-12-31. Public high-quality previews.
FIELD={
 'roll':('InspectorJ',429104,5121236,'Marble, Rolling on Wood, A.wav'),
 'marble':('qubodup',87373,71257,'Marble Bathroom'),
 'wire':('vnss',100401,57225,'steelcable_deck_contact2.wav'),
 'lamp':('Andreas.Mustola',84526,1216015,'0005_Crystal Lamp with Swing Front.wav'),
 'shatter':('unfa',221528,1038806,'Glass Break'),
 'glass':('leandrocordeiro',328611,4301641,'Glass breaking'),
 'timber':('craigsmith',675967,2524442,'S10-19 Falling wooden beam, big interior crash, house collapses, long.wav'),
 'wood':('wjoojoo',179728,93137,'post_in_the_ground.flac'),
 'metal':('therover',550182,9739291,'metal hurlant 1.wav'),
 'rattle':('Wigglesworth',828101,6775466,'Clatter of glass falling onto glass from a short distance, no shatter'),
 'debris':('kyles',453823,612689,'construction glass debris falling though chute into dumpster.flac'),
 'drop':('SpliceSound',188206,1480854,'Metal pole, dropping, set down, metal ring.wav'),
 'snap':('Sonicquinn',518791,8913961,'Foley_Elements_Wood_Breaking-Ply_StereoSP_192000.wav'),
 'clang':('SamsterBirdies',581596,5487341,'Metal drop Streetsign 1'),
}
def field_record(k):
    author,number,id,title=FIELD[k]
    url=f'https://cdn.freesound.org/previews/{number//1000}/{number}_{id}-hq.mp3'
    dst=DIR/(k+'.mp3')
    if not dst.exists():
        data=get(url)
        if len(data)<1000 or data.startswith(b'<'):raise ValueError('Bad file')
        dst.write_bytes(data)
    print('OK',k,author,round(sf.info(dst).duration,2),sf.info(dst).channels,flush=True)
    return dict(key=k,file=dst.name,title=title,artist=author+(' (www.jshaw.co.uk) of Freesound.org' if k=='roll' else ''),source=f'https://freesound.org/people/{author}/sounds/{number}/',license=('https://creativecommons.org/licenses/by/4.0/' if k=='roll' else CC0),preview=url,sha256=sha(dst))
LOCAL={
 'tenant':['clunk','catch','wood_creak','C2v3','A2v3','Ds3v3','Fs3v3','A3v3','C4v3','Ds4v3','Fs4v3','A4v3','harp_B3','harp_E5'],
 'neon':['swish','arc','buzz','ding','transformer']
}
CC0='https://creativecommons.org/publicdomain/zero/1.0/'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def find(q):
    url='https://api.openverse.org/v1/audio/?q='+urllib.parse.quote(q)
    path=HISTORY/(hashlib.sha256(url.encode()).hexdigest()[:12]+'.json')
    if not path.exists():
        time.sleep(9.2)
        raw=json.loads(get(url))
        path.write_text(json.dumps(dict(url=url,**raw),indent=2))
    return json.loads(path.read_text())['results']

def fetch(k,number,q):
    try:
        rows=find(q)
        for row in rows:
            if row['foreign_landing_url'].rstrip('/').split('/')[-1]!=str(number):continue
            if row['license_url']!=CC0 or row['license']!='cc0' or row['provider']!='freesound':raise ValueError(row['license_url'])
            if not row['url'].startswith('https://cdn.freesound.org/previews/'):raise ValueError(row['url'])
            dst=DIR/(k+'.mp3')
            memo=HISTORY/(k+'.json')
            if not memo.exists() or json.loads(memo.read_text())!=row or not dst.exists():
                data=get(row['url'])
                if len(data)<500 or data.startswith(b'<'):raise ValueError('bad file')
                dst.write_bytes(data)
                memo.write_text(json.dumps(row,indent=2))
            print('OK',k,row['creator'],row['title'],round(sf.info(dst).duration,2),sf.info(dst).channels,flush=True)
            return dict(key=k,file=dst.name,title=row['title'],artist=row['creator'],source=row['foreign_landing_url']+'/',license=CC0,preview=row['url'],sha256=sha(dst))
        print('no match',k,[r['title'][:40] for r in rows[:3]],flush=True)
    except Exception as e: print('Error',k,repr(e),flush=True)
def local_records():
    for project,keys in LOCAL.items():
        folder=ROOT.parents[1]/project/ROOT.name/'downloads'/'a3'
        sources=json.loads((folder/'sources.json').read_text(encoding='utf8'))
        for s in sources:
            if project=='neon':
                s=dict(key=s['name'],file=s['name']+'.mp3',title=s['title'],artist=s['author'],source=s['url'],license=s['license'],sha256=s['sha256'])
            if s['key'] not in keys:continue
            if s['license'] not in (CC0,'https://creativecommons.org/licenses/by/3.0/'):raise ValueError(s)
            src=folder/s['file']
            dst=DIR/s['file']
            if not dst.exists():shutil.copyfile(src,dst)
            if sha(dst)!=s['sha256']:raise ValueError(dst)
            yield s
def credits(rows,used=None):
    rows=[s for s in rows if used is None or s['key'] in used]
    if used is not None:assert set(used)=={s['key'] for s in rows}
    out=['FREEFALL   /   Sound and original score','',
         'Field recordings have been excerpted, repitched, filtered, layered, spatialised and reverberated.',
         'The hall response was shortened, filtered and used for stereo convolution.',
         'The original melody is performed with individual recorded instrument samples.','']
    issued=set()
    for s in rows:
        item=(s['title'],s['artist'],s['source'])
        if item in issued:continue
        issued.add(item)
        out.extend([s['title']+'   /   '+s['artist'],s['source'],('CC0 1.0' if s['license']==CC0 else 'CC BY '+s['license'].strip('/').split('/')[-1])+'   '+s['license'],''])
    (DIR/'CREDITS.txt' if used is None else ROOT/'final'/'audio_credits.txt').write_text('\n'.join(out),encoding='utf8')
if __name__=='__main__':
    if sys.argv[1:]:
        for q in sys.argv[1:]:
            try:print(q,[(row['creator'],row['foreign_landing_url'].strip('/').split('/')[-1],row['title']) for row in find(q) if row['license']=='cc0'])
            except Exception as e:print(q,repr(e))
    else:
        rows=list(local_records())
        print('locally verified',len(rows),[r['key'] for r in rows],flush=True)
        for k,(number,q) in AUDIO.items():
            r=fetch(k,number,q)
            if r:rows.append(r)
        for k in FIELD:
            try:rows.append(field_record(k))
            except Exception as e:print(k,e,flush=True)
        credits(rows)
        (DIR/'sources.json').write_text(json.dumps(rows,indent=2))
