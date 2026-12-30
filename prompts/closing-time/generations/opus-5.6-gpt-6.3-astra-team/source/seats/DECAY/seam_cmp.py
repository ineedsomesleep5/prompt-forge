import json,sys
T="{{FOLDER}}/seats/DECAY/test/"
for a,b in [x.split(':') for x in sys.argv[1:]]:
    A,B=json.load(open(T+a+".json")),json.load(open(T+b+".json")); on=lambda D,n: n in D and not D[n][1] and D[n][2]; ar=lambda x:(x[2]-x[0])*(x[3]-x[1]); ok=sum(bool(on(A,n) and on(B,n) and A[n]==B[n]) for n in A)
    print("==",a,b,"equal in frame",ok);
    for t,X,Y in (("only in "+a,A,B),("only in "+b,B,A)):
        l=sorted([(n,X[n]) for n in X if on(X,n) and not on(Y,n)],key=lambda q:-ar(q[1][2])); print(t,len(l)); [print("   ",n,v[0],v[2]) for n,v in l[:14]]
    l=[(n,A[n][0],B[n][0],A[n][2],B[n][2]) for n in A if on(A,n) and on(B,n) and A[n]!=B[n]]; print("different in frame",len(l)); [print("   ",x) for x in sorted(l,key=lambda q:-ar(q[3]))[:22]]
    json.dump([n for n in A if on(A,n) and not on(B,n)],open(T+"only_"+a+".json","w")); json.dump([n for n in B if on(B,n) and not on(A,n)],open(T+"only_"+b+".json","w"))
