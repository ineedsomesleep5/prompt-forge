import json,urllib.request,urllib.parse,os,sys
B="https://collectionapi.metmuseum.org/public/collection/v1"
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=30).read()
ids=[]
for q in sys.argv[1:]:
    try:
        r=json.loads(get(f"{B}.1/search?q={urllib.parse.quote(q)}&hasImages=true&limit=12")); ids+= [ (q,i) for i in (r.get("objectIDs") or [])[:12]]
    except Exception as e: print(q,e)
seen=set()
for q,i in ids:
    if i in seen: continue
    seen.add(i)
    try:
        o=json.loads(get(f"{B}/objects/{i}"))
        print(i,o["title"],"|",o["culture"],"|",o["objectDate"],"|",o["dimensions"][:110].replace("\n"," "),"|",o["isPublicDomain"])
        if o["primaryImageSmall"] and ("apan" in o["culture"]):
            p=f"ref/ARROW/met_{i}.jpg"
            if not os.path.exists(p): open(p,"wb").write(get(o["primaryImageSmall"].replace(" ","%20")))
    except Exception as e: print(i,e)
