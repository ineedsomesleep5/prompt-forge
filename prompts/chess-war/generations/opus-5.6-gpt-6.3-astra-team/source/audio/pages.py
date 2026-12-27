import re,html,json,requests,time,sys,pathlib
P=pathlib.Path
d=P("downloads/sound")
c={str(x['id']):x for v in json.loads((d/'catalog.json').read_text()).values() for x in v}
out=d/'pages.json'; pages=json.loads(out.read_text()) if out.exists() else {}
for k in sys.argv[1:]:
 if k in pages:continue
 try:
  r=requests.get(c[k]['link'] if k in c else 'https://freesound.org/s/'+k+'/',timeout=25)
  t=r.text;body=re.search(r'id="soundDescriptionSection"[^>]*>(.*?)</div>',t,re.S)
  txt=html.unescape(re.sub(r"<[^>]+>", " ", (body or [0,""])[1]));txt=re.sub(r"s+"," ",txt).strip()
  print(k,r.status_code,txt[:240],flush=True)
  if r.ok:pages[k]=[r.url,'publicdomain/zero' in t,txt];out.write_text(json.dumps(pages,indent=1))
 except Exception as e:print(e)
 time.sleep(4)
