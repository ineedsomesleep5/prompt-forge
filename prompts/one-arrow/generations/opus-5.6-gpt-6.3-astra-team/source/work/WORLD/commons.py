"""Wikimedia Commons reference photos: commons.py outdir n "query" ["query" ...] (study only, parallel)"""
import sys, os, requests, concurrent.futures as cf, re
out, n = sys.argv[1], int(sys.argv[2]); os.makedirs(out, exist_ok=True); H = {"User-Agent": "ref-fetch/1.0"}
def q(s):
    r = requests.get("https://commons.wikimedia.org/w/api.php", params={"action": "query", "generator": "search", "gsrsearch": "filetype:bitmap " + s, "gsrnamespace": 6, "gsrlimit": n, "prop": "imageinfo", "iiprop": "url", "iiurlwidth": 960, "format": "json"}, headers=H, timeout=20).json()
    return [(s, p["title"], p["imageinfo"][0].get("thumburl")) for p in r.get("query", {}).get("pages", {}).values()]
def get(j):
    s, t, u = j; f = os.path.join(out, re.sub(r"\W+", "_", s)[:14] + "__" + re.sub(r"\W+", "_", t[5:])[:40] + ".jpg")
    try:
        if not os.path.exists(f): open(f, "wb").write(requests.get(u, headers=H, timeout=25).content)
        return f
    except Exception as e: return "ERR " + t + str(e)[:60]
with cf.ThreadPoolExecutor(6) as ex:
    jobs = [j for r in ex.map(q, sys.argv[3:]) for j in r if j[2]]; print("\n".join(ex.map(get, jobs)))
