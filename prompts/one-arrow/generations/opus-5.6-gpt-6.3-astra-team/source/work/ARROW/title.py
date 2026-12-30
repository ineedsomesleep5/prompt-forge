import json,urllib.request,urllib.parse,sys
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"RefViewer/1.0"}),timeout=15).read()
r=json.loads(get("https://commons.wikimedia.org/w/api.php?action=query&format=json&prop=imageinfo&iiprop=url&iiurlwidth=1000&titles="+urllib.parse.quote("File:Yajiri (yanone) 1.jpg|File:Antique Japanese (samurai) yumi and ya.jpg")))
for k,p in r["query"]["pages"].items(): open(f"ref/ARROW/big_{k}.jpg","wb").write(get(p["imageinfo"][0]["thumburl"])); print(p["title"],k)
