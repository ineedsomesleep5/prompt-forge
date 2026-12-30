import json, urllib.request, urllib.parse, os, re
OUT = "ref/FIRE"; UA = {"User-Agent": "Mozilla/5.0 (reference-fetch)"}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read()
for tag, q in (("bonfire", "bonfire flames night"), ("sheet", "flame close-up black background"), ("house", "burning wooden house night fire"), ("ember", "charcoal embers glowing wood"), ("cloth", "burning flag cloth flames"), ("torch", "torch flame night")):
    u = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(action="query", format="json", generator="search", gsrsearch=q + " filetype:bitmap", gsrnamespace=6, gsrlimit=5, prop="imageinfo", iiprop="url|extmetadata", iiurlwidth=960))
    try: pages = json.loads(get(u)).get("query", {}).get("pages", {})
    except Exception as e: print(tag, "search failed", e); continue
    for i, p in enumerate(sorted(pages.values(), key=lambda p: p.get("index", 9))):
        ii = p["imageinfo"][0]
        try: open(f"{OUT}/{tag}_{i}.jpg", "wb").write(get(ii["thumburl"])); print(tag, i, p["title"], ii["extmetadata"].get("LicenseShortName", {}).get("value"))
        except Exception as e: print(tag, i, "failed", e)
