"""fetch CC0 Poly Haven textures into assets/ph_<name>/ : python fetch.py name:maps:res ..."""
import sys,json,os,urllib.request as u
R=r"{{FOLDER}}/assets"
def get(url,p=None):
    r=u.urlopen(u.Request(url,headers={"User-Agent":"blender-asset-fetch/1.0"}),timeout=60).read()
    if p: open(p,"wb").write(r)
    return r
for a in sys.argv[1:]:
    n,maps,res=(a.split(":")+["diff,nor,rough","2k"])[:3] if a.count(":")==2 else (a,"Diffuse,nor_gl,Rough","2k")
    f=json.loads(get(f"https://api.polyhaven.com/files/{n}")); d=f"{R}/ph_{n}"; os.makedirs(d,exist_ok=True)
    for m in maps.split(","):
        if m in f and res in f[m] and "jpg" in f[m][res]:
            url=f[m][res]["jpg"]["url"]; p=f"{d}/{m}.jpg"
            if not os.path.exists(p): get(url,p)
            print(n,m,os.path.getsize(p)//1024,"KB")
        else: print(n,"no",m,list(f)[:12])
