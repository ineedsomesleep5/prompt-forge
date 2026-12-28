def patch(fn, reps):
    s=open(fn,encoding="utf8").read()
    for a,b in reps: assert s.count(a)==1,(fn,s.count(a),a); s=s.replace(a,b)
    open(fn,"w",encoding="utf8").write(s)
