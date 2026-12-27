import json,glob,time
for f in sorted(glob.glob("{{GPU_QUEUE_DIR}}/queue/*.json")):
    try: j=json.load(open(f))
    except Exception: continue
    print(j.get("name"), j.get("state"), j.get("queuedAt","")[11:19], j.get("startedAt","")[11:19], ("ROOK " if "rook" in j["cmd"] else "")+j["cmd"][-120:].replace("\n"," "))
print(time.strftime("%H:%M:%S"))
