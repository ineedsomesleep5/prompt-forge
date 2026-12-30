import json,glob,os,time,sys
sys.stdout.reconfigure(encoding="utf-8")
sf="board/mail/.mon"; seen=set(open(sf).read().split()) if os.path.exists(sf) else set()
lg="render/log/farm.log"; pos=os.path.getsize(lg)
while True:
    for f in sorted(glob.glob("board/mail/*.json")):
        b=os.path.basename(f)
        if b in seen: continue
        try: m=json.load(open(f,encoding="utf-8"))
        except Exception: continue
        seen.add(b)
        if "," in m["frm"] or (any(" " in str(x) for x in m["to"])):
            if "DIRECTOR" in m["frm"] or m["frm"]=="DIRECTOR": print(f"[{m['t']}] (swapped) {m['frm']}: {', '.join(map(str,m['to']))[:600]}",flush=True); continue
        if m["frm"]!="DIRECTOR" and "DIRECTOR" in m["to"]: print(f"[{m['t']}] {m['frm']}: {m['text'][:600]}",flush=True)
    open(sf,"w").write("\n".join(seen))
    n=os.path.getsize(lg)
    if n>pos:
        h=open(lg,encoding="utf-8",errors="replace"); h.seek(pos); t=h.read(); h.close(); pos=n
        for l in t.splitlines():
            if any(k in l for k in ("DONE","FAILED","missing","restarting","Error")): print("FARM "+l,flush=True)
    k=int(time.time()//60)
    if k!=globals().get("K"):
        K=k; fr=glob.glob("render/frames/R*/*.exr"); new=0
        for q in fr:
            try: new=max(new,os.path.getmtime(q))
            except OSError: pass
        try: ap=json.load(open("render/APPROVED.json")); sec=json.load(open("core/sections.json"))
        except Exception: ap=None
        import shutil; fd=shutil.disk_usage("C:/").free/1e9
        if fd<60 and not globals().get("LOW"): LOW=1; print(f"DISK LOW {fd:.0f} GB",flush=True)
        if time.time()-new>420 and time.time()-globals().get("ST",0)>900: ST=time.time(); print(f"NO NEW FRAME for {(time.time()-new)/60:.0f} min",flush=True)
    time.sleep(6)
