"""Check the first letters across the hold using real glyph contours and store transforms."""
from path import *
glyph=json.loads((root/'seats/SHOPS/tex/glyphs.json').read_text(encoding='utf8'))
for key,x0,h,y0,f0 in [('VIDEO',14.05,.46,5.842,382),('COSMIC',24.68,.40,5.899,527)]:
    g=glyph[key]
    poly=np.vstack(g['letters'][0]['edge'])
    pts=triples(x0+h*(poly[:,0]-g['width']/2),y0+0*poly[:,0],3.45+h*(poly[:,1]-.5))
    print(key,'left x',round(pts[:,0].min(),4))
    for f in [f0-10,f0-6,f0,f0+3,f0+7,f0+10]:
        i=f-1
        d=rot[i].inv().apply(pts-P[i])
        u=.5-lens[i]/36*d[:,0]/d[:,2]
        print('f%04d'%f,'margin %.2f%%'%(100*u.min()),'yaw %.2f'%yaw[i],'pos',P[i].round(2))
print('speed max',max(np.linalg.norm(np.diff(P,axis=0),axis=1)*c.FPS))
o=(rot[1:]*rot[:-1].inv()).magnitude()*c.FPS*180/np.pi
print('turn concourse',max(o[9*24:24*24]))
