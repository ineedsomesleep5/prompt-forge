"""python director/beats.py [--freeze] : puts the builders' real hit frames into shared/beats.json. Same 57 beats, same order (audio/sync.py needs that); additional hits go into "extra"."""
import json, sys, shutil
P = "{{FOLDER}}/shared/beats.json"; b = json.load(open(P, encoding="utf8")); B = b["beats"]
# index in the list -> real frame
F = {1: 12, 2: 36, 3: 72, 4: 96, 5: 121,                                                             # board
     7: 200, 8: 217, 9: 233, 10: 241, 11: 279, 12: 281, 13: 352, 14: 355, 15: 390,                   # pawn
     17: 452, 18: 483, 19: 503, 20: 529, 21: 594, 22: 624, 23: 638, 24: 661,                                                                      # knight (confirmed 22:49)
     26: 734, 27: 795, 28: 811, 29: 817, 30: 872, 31: 881, 32: 901,                                  # rook
     34: 968, 35: 985, 36: 1063, 37: 1084, 38: 1141, 39: 1171,                                       # bishop
     41: 1246, 42: 1259, 43: 1328, 44: 1360, 45: 1389, 46: 1438, 47: 1468,                           # queen
     49: 1536, 50: 1566, 51: 1573, 52: 1596, 53: 1618, 54: 1676}                                     # king (confirmed by board 22:39)
# "extra": 13 entries, order fixed (audio/sync.py matches them by position: flash1-4, hop4, hop5, flash5, bow, lock, razor, glass_slam, hush, army)
X = [(171, "pawn", 3, "lightning"), (183, "pawn", 3, "lightning"), (211, "pawn", 3, "lightning"), (240, "pawn", 3, "lightning"), (250, "pawn", 4, "fourth slam"), (356, "pawn", 4, "the hero pawn's stone lands (there is no fifth slam any more)"),
     (279, "pawn", 3, "lightning with the contact, stands still until 346"), (717, "rook", 3, "the fortress breaks through its sand bow wave"), (887, "rook", 4, "last block locks at the crown"), (1021, "bishop", 5, "THE CUT: white flash, razor"),
     (1056, "bishop", 4, "the upper cathedral slams back, glass thud, then leaves of glass rain"), (1070, "bishop", 5, "SILENCE until 1083"), (1352, "queen", 3, "the black army hops one step")]
# "more": new hits, free order
M = [(515, "knight", 4, "second take-off, peak c5 bursts"), (600, "knight", 3, "a horse passes over the lens"), (607, "knight", 3, "a horse passes over the lens"), (621, "knight", 4, "the hooves hit the pawn"), (625, "knight", 4, "time stands still, water and splinters hang, until 638")]
M += [(f_, "knight", 3, "the herd knocks over an obsidian sentinel") for f_ in (540, 545, 550, 555, 560, 565, 570, 575, 578, 583, 588, 592)]
M += [(109, "board", 3, "lightning in the storm square"), (124, "board", 3, "lightning, the clouds slide off the gate"), (355, "pawn", 3, "lightning"), (377, "pawn", 3, "lightning"), (401, "pawn", 3, "trapdoor stands open"), (402, "pawn", 3, "lightning"),
     (1580, "king", 3, "second line of fire"), (1587, "king", 3, "barred squares, until 1595"), (1684, "king", 5, "the king BURSTS"), (1686, "king", 4, "the board turns over rank by rank, one rank every 4.3 frames until 1733"), (1748, "king", 4, "the pieces lock in, middle first, until 1766")]
M += [(360, "pawn", 4, "the firecracker row goes on after a breath: 360.4, 361.9, 363.5, 365.0, 366.6, 367.3, then every 0.7 frame until 380, then every 0.5 frame"), (201, "pawn", 3, "about 200 crows burst out of the wheat, until 226"), (330, "pawn", 3, "the crows flee past the sun, until 385"), (392, "pawn", 4, "powder snow blasts out of the trapdoor, until 405")]      # pawn 23:13
W = {w: r for w, r in zip(("board", "pawn", "knight", "rook", "bishop", "queen", "king"), ((1, 150), (151, 420), (421, 690), (691, 930), (931, 1200), (1201, 1500), (1501, 1800)))}
for i, f in F.items(): B[i]["frame"] = f
B[35]["text"] = "the blade of light ignites and sweeps along the diagonal (until 1018)"
for x in B: x["second"] = round((x["frame"]-1)/30, 2); a, z = W[x["world"]]; assert a <= x["frame"] <= z, x
fr = [x["frame"] for x in B]; assert len(B) == 57 and fr == sorted(fr) and len(set(fr)) == 57, "order"
b["status"] = "FROZEN" if "--freeze" in sys.argv else "DRAFT 3: all hit frames confirmed by the builders; freezes at 00:15"
for k_, L_ in (("extra", X), ("more", M)): b[k_] = [dict(frame=f, second=round((f-1)/30, 2), world=w, level=l, text=t) for f, w, l, t in L_]
shutil.copy(P, "{{FOLDER}}/director/work/beats_prev.json"); json.dump(b, open(P, "w", encoding="utf8"), indent=1, ensure_ascii=False); print("beats.json", b["status"], len(B), "beats", len(X), "extra", len(M), "more")
