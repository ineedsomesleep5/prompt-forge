"""python director/times.py N : renders/times.csv -> renders/times_rN.md (latest full-size measurement of every world, expected end time at both sizes)"""
import sys, csv, collections, time; R="{{FOLDER}}/"; n=sys.argv[1]
O=["board","pawn","knight","rook","bishop","queen","king"]; FR=dict(board=150,pawn=300,knight=300,rook=270,bishop=300,queen=330,king=330); D=collections.defaultdict(list)
for r in csv.reader(open(R+"renders/times.csv")):
    if len(r)==10 and int(r[4])>=64: D[r[1]].append(r)
out=[f"# Round {n}: full-size frame times, {time.strftime('%H:%M')}\n","Limits at 1080x1350, 96 samples, another job on the card: average 6.5 s, worst 12 s; 8 GB graphics memory; RAM 10 GB (board, king 12).\n","| world | when | frames | spp | average s | worst s | gpu GB | RAM GB | card shared | 1440x1800 measured | verdict |","|---|---|---|---|---|---|---|---|---|---|---|"]; tot=big=0; miss=[]
for w in O:
    L=[r for r in D[w] if "@" not in r[2]]; B=[r for r in D[w] if "@1440" in r[2]]; bt=f"{B[-1][5]} / {B[-1][6]} s, RAM {B[-1][8]}" if B else "-"
    if not L: out.append(f"| {w} | - | | | not measured | | | | | {bt} | **MEASURE** |"); miss.append(w); tot+=FR[w]*6.5; big+=FR[w]*(float(B[-1][5]) if B else 11.6); continue
    r=max(L[-3:],key=lambda r:int(r[3])*.001+L.index(r)); av,wo,g,ram,sh=map(float,r[5:10]); k=1 if sh>50 else 1.7; ok=av*k<=6.5 and wo*k<=12 and g<=8 and ram<=(12 if w in("board","king") else 10); tot+=FR[w]*av*k; big+=FR[w]*(float(B[-1][5]) if B else av*k*1.78)
    out.append(f"| {w} | {r[0]} | {r[2]} ({r[3]}) | {r[4]} | {av:.1f} | {wo:.1f} | {g:.1f} | {ram:.1f} | {sh:.0f} % | {bt} | {'ok' if ok else '**OVER BUDGET**'}{'' if k==1 else ' (alone on the card, counted x1.7)'} |")
N=sum(FR.values()); out+=["",f"Film average (weighted, {N} pictures with plates): **{tot/N:.1f} s** at 1080x1350, **{big/N:.1f} s** at 1440x1800"+(f" (not measured yet: {', '.join(miss)}, counted with 6.5 s)" if miss else "")+".",f"Two lanes: **{tot/2/3600:.1f} h** at 1080x1350, **{big/2/3600:.1f} h** at 1440x1800. Started 02:30 that ends about {time.strftime('%H:%M',time.gmtime(2.5*3600+tot/2))} or {time.strftime('%H:%M',time.gmtime(2.5*3600+big/2))}."]
open(R+f"renders/times_r{n}.md","w",encoding="utf8").write("\n".join(out)+"\n"); print("\n".join(out))
