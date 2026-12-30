"""which lit lamps does the coffee mirror into the lens? python mirror.py"""
import json,numpy as np,sys
L=json.load(open('../../common/lamps.json')); C=json.load(open('../../common/camera.json'))['frames']; z0=5.54+.0825; c0=np.array([51.5+.0045*.0825,-1.2-.003*.0825]);
for f in (1249,1273,1300,1320,1345,1356,1400,1440):
    P=np.array(C[f-1]['pos']); h=P[2]-z0; o=[]
    for l in L:
        if not (l['on']<=f<(l['off'] or 9999)): continue
        q=np.array(l['pos'],float); H=q[2]-z0
        if H<=0: continue
        t=h/(h+H); p=P[:2]+(q[:2]-P[:2])*t; d=(p-c0)*1000; r=np.hypot(*d); el=np.degrees(np.arctan2(H,np.hypot(*(q[:2]-p))))
        u=(q[:2]-p)/np.hypot(*(q[:2]-p)); b=(d@u); back=-b+np.sqrt(max(b*b-r*r+38.5**2,0)); clear=np.tan(np.radians(el))*back>7
        if r<140: o.append((round(r),l['name'],[round(v) for v in d],'el%.0f'%el,'ok' if r<37.5 and clear else ('rim hides' if r<37.5 else 'outside'),l['pos']))
    c=P[:2]-c0; print(f,'cam elev over coffee centre %.1f'%np.degrees(np.arctan2(h,np.hypot(*c)))); [print('   ',x) for x in sorted(o)[:7]]
