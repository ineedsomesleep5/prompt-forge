"""tiny patch helper: every replacement must match, nothing is written unless all of them do"""
import sys
class P:
    def __init__(s, p): s.p, s.s = p, open(p, encoding="utf-8").read()
    def r(s, a, b, n=1):
        c = s.s.count(a)
        if c < 1 or (n and c != n): sys.exit("PATCH FAILED %s: %d matches for: %s" % (s.p, c, a[:110]))
        s.s = s.s.replace(a, b); return s
    def span(s, a, b, new):
        i = s.s.find(a); j = s.s.find(b, i)
        if i < 0 or j < 0: sys.exit("PATCH FAILED %s: span %s ... %s" % (s.p, a[:60], b[:60]))
        s.s = s.s[:i]+new+s.s[j:]; return s
def save(*L):
    for q in L: compile(q.s, q.p, "exec")
    for q in L: open(q.p, "w", encoding="utf-8", newline="\n").write(q.s)
    print("patched", [q.p for q in L])
