"""For every clock tick, examine the projected dial in the 24 actual surrounding frames.
A window entirely behind the lens or missing from a split cannot establish visible motion."""
import csv
from motion_audit import *
def audit():
    report=[]
    for e in sorted((r for r in ev.values() if r['id'].startswith('TICK_')),key=lambda item:item['frame']):
        n=e['frame'];start=n-4
        known=[];onscreen=[];px=[]
        for f in range(start,start+24):
            if not (SOURCE/f'f{f:04d}.png').is_file():continue
            known.append(f)
            cam=framing.cam[f-1]
            xyz=np.array(cam['pos']);u,v,d=track('wide' if xyz[0]>.1 else 'dial',f)
            if d<=0:continue
            w=.75*cam['lens']*576/36/d
            if -w/1152<=u<=1+w/1152 and -w/648<=v<=1+w/648:
                onscreen.append(f);px.append(w)
        if not known:continue
        kind='off camera'
        if onscreen:
            kind='hero' if n<=100 else ('distant' if max(px)<20 else 'visible')
            if n>=277 and n<=576 or n>=865:kind='removed in split'
            if len(known)==24 and kind!='removed in split' and n>100:
                width=min(151,max(25,int(max(px)*1.27)))
                path=OUT/(e['id']+'.png')
                if not path.exists():strip(e['id'],start,'dial' if n<277 else 'wide',width,width,24,6)
        report.append((e['id'],n,start,start+23,len(known),len(onscreen),round(max(px,default=0),2),kind))
    with open(OUT/'clock_seconds.csv','w',newline='') as h:
        w=csv.writer(h);w.writerow(('cue','frame','first','last','images','projected','approx diameter in preview pixels','visibility'));w.writerows(report)
    print('Windows with 24 files',sum(row[4]==24 for row in report),'of',len(report))
    for key in ('hero','visible','off camera','distant','removed in split'):
        print(key,[row[1] for row in report if row[-1]==key])
if __name__=='__main__':audit()
