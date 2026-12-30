import json, os, sys, urllib.request, concurrent.futures as cf
D = r"{{FOLDER}}/assets/decay_models"; H = {"User-Agent": "asset-fetch/1.0"}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=60).read()
def one(a, res):
    try:
        f = json.loads(get(f"https://api.polyhaven.com/files/{a}"))["blend"]; r = res if res in f else sorted(f)[0]; b = f[r]["blend"]; d = f"{D}/{a}"; os.makedirs(d, exist_ok=True)
        jobs = [(b["url"], f"{d}/{a}.blend")] + [(v["url"], f"{d}/{k}") for k, v in b.get("include", {}).items()]
        for u, p in jobs:
            assert os.path.abspath(p).startswith(os.path.abspath(D))
            if os.path.exists(p): continue
            os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(get(u))
        return a, r, sum(os.path.getsize(p) for _, p in jobs) // 1024
    except Exception as e: return a, "FAIL", repr(e)[:120]
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(lambda a: one(a, "1k"), sys.argv[1:]): print(*r, flush=True)
