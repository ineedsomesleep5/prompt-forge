"""The real game (Opera Game, 1858) as data. GAME[i] = position after half-move i (0 = start). Position = {square: piece}, piece like 'wP', 'bK'.
START_ID maps every piece of any position back to its first square, so the finale can fly each one home."""
M = "e2e4 e7e5 g1f3 d7d6 d2d4 c8g4 d4e5 g4f3 d1f3 d6e5 f1c4 g8f6 f3b3 d8e7 b1c3 c7c6 c1g5 b7b5 c3b5 c6b5 c4b5 b8d7 e1c1 a8d8 d1d7 d8d7 h1d1 e7e6 b5d7 f6d7 b3b8 d7b8 d1d8".split()
def start():
    p = {}
    for i, c in enumerate("RNBQKBNR"):
        f = "abcdefgh"[i]; p[f+"1"] = ("w"+c, f+"1"); p[f+"2"] = ("wP", f+"2"); p[f+"7"] = ("bP", f+"7"); p[f+"8"] = ("b"+c, f+"8")
    return p
def play():
    p = start(); out = [dict(p)]; cap = []
    for i, m in enumerate(M):
        a, b = m[:2], m[2:]; assert a in p, m; assert p[a][0][0] == "wb"[i % 2], m
        if b in p: assert p[b][0][0] != p[a][0][0], m; cap.append((i+1, b, p[a][0], p[b][0], p[b][1]))
        p[b] = p.pop(a)
        if m == "e1c1": p["d1"] = p.pop("a1")
        out.append(dict(p))
    return out, cap
POS, CAPTURES = play()                       # POS[i][square] = (piece, first square); CAPTURES = (half-move, square, taker, victim, victim's first square)
GAME = [{k: v[0] for k, v in q.items()} for q in POS]
def light(sq): return ("abcdefgh".index(sq[0])+int(sq[1])) % 2 == 0      # a1 dark, h1 light   (index 0 + 1 = odd -> dark)
def fen(q):
    r = []
    for k in "87654321":
        s = ""; e = 0
        for f in "abcdefgh":
            x = q.get(f+k)
            if x: s += (str(e) if e else "")+(x[1] if x[0] == "w" else x[1].lower()); e = 0
            else: e += 1
        r.append(s+(str(e) if e else ""))
    return "/".join(r)
if __name__ == "__main__":
    assert fen(GAME[-1]) == "1n1Rkb1r/p4ppp/4q3/4p1B1/4P3/8/PPP2PPP/2K5", fen(GAME[-1])
    print("final position ok:", fen(GAME[-1]), len(GAME[-1]), "pieces"); print("a1 light?", light("a1"), " h1 light?", light("h1"), " e4", light("e4"), "e5", light("e5"), "b5", light("b5"), "d7", light("d7"), "b8", light("b8"), "d8", light("d8"))
    for c in CAPTURES: print(c)
