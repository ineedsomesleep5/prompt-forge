p = "work/POSE/wfilm.py"; s = open(p, encoding="utf8").read()
a = "FT.build(Win()); print("; assert s.count(a) == 1
s = s.replace(a, '''if os.environ.get("POSE_PLACE"):      # "G6:charge1:270:44.6:2.3" = try another heading / place without touching fighters.json
    d_ = FT.data(); [(d_["groups"][g]["members"][n].__setitem__(5, float(h)), d_["groups"][g].update(x=float(x), y=float(y))) for g, n, h, x, y in (q.split(":") for q in os.environ["POSE_PLACE"].split(","))]; FT.data = lambda: json.loads(json.dumps(d_))
''' + a)
open(p, "w", encoding="utf8").write(s)
