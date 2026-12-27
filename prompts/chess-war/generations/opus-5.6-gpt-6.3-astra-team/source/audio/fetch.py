import pathlib,requests,shutil,json,hashlib,urllib.parse
P=pathlib.Path
d=P('downloads/sound'); old=P('../raindrop_worlds/downloads/sound')
lib=json.loads((old/'sources.json').read_text());src={}
for k in 'air bell creak drop fall fire gear glass hit ice rock sand sea splash thunder canvas'.split():
 p=next(old.glob(k+'.*'));shutil.copy(p,d/p.name);src[k]=lib[k]
field=json.loads(P('../world slices xl/audio/downloads/rezsfx/field.json').read_text(encoding='utf8'))['sounds']
catalog={x['id']:x for v in json.loads((d/'catalog.json').read_text()).values() for x in v}
def save(k,suffix,url,meta,sha=None):
 p=d/(k+suffix)
 if not p.exists():
  r=requests.get(url,timeout=40)
  if not r.ok:print(k,r.status_code,url,flush=True);return
  if sha:assert hashlib.sha256(r.content).hexdigest()==sha
  p.write_bytes(r.content)
 src[k]=meta;print(k,p.stat().st_size,flush=True)
for k,i in dict(chess=765866,slab=578491,herd=547967,frost=737896,slide=162674).items():
 x=catalog[i];save(k,'.mp3',x['url'],[x['title'],x['author'],x['link']])
for k,i in dict(crows=56234,wings=153277,grass=424740,neigh=347036,blade=394338,breakage=232176,wind=400992).items():
 x=next(x for x in field if x['id'].endswith('-'+str(i)))
 save(k,'.ogg','https://raw.githubusercontent.com/RezAIT00/rezsfx/v1.3.0/packs/field/'+x['file'],[x['title'],x['creator'],x['sourceUrl']],x['sha256'])
for k,n in dict(drum='BDrumNewhit_v7_rr1_Sum',tom='rtomtom_frame',kettle='Timpani3_Hit_v4_rr2_Sum',horn='MOHorn_sus_D2_v4_1',tuba='Tuba3_sus_D2_v3_rr1_Mid',rub='bassdrum_rub2_v1').items():
 path=urllib.parse.quote(next(x for x in json.loads((d/'paths.json').read_text()) if x.endswith('/'+n+'.wav')))
 save(k,'.wav','https://raw.githubusercontent.com/sgossner/VSCO-2-CE/master/'+path,[n,'Versilian Studios','https://github.com/sgossner/VSCO-2-CE/blob/master/'+path])
(d/'sources.json').write_text(json.dumps(src,indent=2))


