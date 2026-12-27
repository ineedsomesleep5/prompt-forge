"""edit.py: safe edits. sub(file, (old, new), ...) writes only when every replacement is unique and the result compiles"""
def sub(fn, *rs):
    s = open(fn, encoding="utf8").read()
    for a, b in rs:
        if s.count(a) != 1: raise SystemExit("%s: %d x %r" % (fn, s.count(a), a[:80]))
        s = s.replace(a, b)
    if fn.endswith(".py"): compile(s, fn, "exec")
    open(fn, "w", encoding="utf8").write(s)
