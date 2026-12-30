import json,sys
T="{{FOLDER}}/seats/DECAY/test/"; A,B=(json.load(open(T+x+".json")) for x in sys.argv[1:3]); print(sys.argv[1:3],"objects",len(A),len(B),"| gone:",[n for n in A if n not in B][:20],"| new:",[n for n in B if n not in A][:20],"| changed:",[(n,A[n],B[n]) for n in A if n in B and A[n]!=B[n]][:20])
