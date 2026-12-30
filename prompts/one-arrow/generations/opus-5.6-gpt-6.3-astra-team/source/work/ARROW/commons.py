import json,urllib.request,urllib.parse,sys
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"RefViewer/1.0"}),timeout=15).read()
q=sys.argv[1]; r=json.loads(get("https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6&gsrlimit=8&prop=imageinfo&iiprop=url&iiurlwidth=500&gsrsearch="+urllib.parse.quote(q)))
for k,p in (r.get("query",{}).get("pages",{})).items():
    u=p["imageinfo"][0]["thumburl"]; print(p["title"])
    try: open(f"ref/ARROW/{sys.argv[2]}_{k}.jpg","wb").write(get(u))
    except Exception as e: print(e)
