import sys; sys.path.insert(0,'core'); from common import *; import catch as C, cam, samurai as SM
pz,D=C.solve(828); W=SM.place_matrix(pz)@D['head']
for v in ((0,-.180,1.566),(0,-.190,1.545),(0,-.175,1.60),(.034,-.1395,1.6355)): p=W@Vector(v); print('HEAD',v,[round(x,4) for x in p],[round(x,3) for x in cam.project(p,828)])
d=(W.to_3x3()@Vector((.12,-1,.30))).normalized(); l=W@Vector((0,-.18,1.566))
for t in (0,.05,.1,.15,.2,.3): print('JET',t,[round(x,3) for x in cam.project(l+d*t,828)])
print(cam.at(828)['loc'],cam.at(828)['lens'])
