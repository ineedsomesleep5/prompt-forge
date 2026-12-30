"""Follow projected bulb positions while the camera moves.

The lamp list identifies possible screen positions and switch times only. Signal
and detection come from the rendered pixels. The first change is reported even
when a later stutter is brighter or closer to the audio event.
"""
from collections import Counter,defaultdict
import numpy as np
import cv2

class Tracker:
    def __init__(self,events,lamps,camera,project):
        self.project=project
        self.camera=camera
        self.records=defaultdict(list)
        self.needed=defaultdict(list)
        self.images=0
        self.dark=[]
        circuits={e['id']:e.get('bank') for e in events}
        for e in events:
            f=e['frame']
            if f==1:continue
            for lamp in lamps:
                key=lamp['ev']
                what=e['type']
                if what in ('bank','bank_off'):
                    group=e['bank']
                    # Child emitters (e.g. shop fascia, cabinet, and grille)
                    # share a relay but most do not start with the bank name.
                    circuit=circuits.get(key) or key.split('_')[0]
                    if circuit!=group or lamp['off' if what=='bank_off' else 'on']!=f:continue
                elif what=='arrow':
                    if not (key==e['bank'] and lamp['kind']=='sign' and lamp['fate']=='early'
                        and np.linalg.norm(np.subtract(lamp['pos'],e['pos']))<.25):continue
                elif key!=e['id']:continue
                if lamp['fate']=='dead':continue
                row=dict(name=lamp['name'],id=e['id'],kind=lamp['kind'],ev=key,frame=f,
                    reaction=-1 if what=='bank_off' else 1,center=lamp['pos'],samples={})
                self.records[e['id']].append(row)
                row['hits']=list(lamp['hits']) if what not in ('bank','bank_off') else []
                requested=set(range(f-7,f+6))
                for hit in row['hits']:
                    requested.update(range(hit-2,hit+3))
                for j in requested:self.needed[j].append(row)

    def update(self,f,y):
        if f not in self.needed:return
        self.images+=1
        h,w=y.shape
        for row in self.needed[f]:
            p=self.project(self.camera,f,row['center'])
            if p is None:continue
            x,v,scale=p
            if not (0<=x<w and 0<=v<h):continue
            # Use an odd, sub-pixel centred crop. Resolve a few bright pixels
            # in a distant tube as well as scattered light on the ceiling.
            extent={'crt':.155,'tube':.20,'mercury':.185,'neon':.17,'halogen':.155}.get(row['kind'],.19)
            r=int(np.clip(np.rint(extent*scale),3,22))
            patch=cv2.getRectSubPix(y,(2*r+1,2*r+1),(float(x),float(v)))
            cut=-max(3,int(patch.size*.11))
            tail=np.partition(patch.ravel(),cut)[cut:]
            row['samples'][f]=[round(float(i),3) for i in (patch.mean(),tail.mean(),x,v,r)]

    @staticmethod
    def detect(row):
        f=row['frame']
        s=row['samples']
        row['in_frame']=f in s and f-1 in s
        row['first']=None
        if not row['in_frame']:return
        sign=row['reaction']
        changes={k:sign*(.4*(s[k][0]-s[k-1][0])+.6*(s[k][1]-s[k-1][1])) for k in s if k-1 in s}
        base=np.array([changes[k] for k in range(f-6,f-1) if k in changes])
        # A source entering from outside the frame may have a very short
        # history. Only allow an exceptionally clear local step in that case.
        # When an object has just entered the picture, a clean dark frame
        # followed by two decisively bright ones is still a useful measurement.
        # Flag this separately. No noise estimate exists before that frame.
        no_base=not len(base)
        if no_base and (f+1 not in changes or changes[f]+changes[f+1]<80.):return
        brief=len(base)<4
        mid=float(np.median(base)) if not no_base else 0.
        mad=1.4826*float(np.median(abs(base-mid))) if not no_base else 0.
        threshold=max(96. if no_base else 40. if brief else 6.,3.4*mad)
        row['entry_edge']=no_base
        row['short_history']=brief
        row['change']=round(changes[f],3)
        row['baseline']=round(mid,3)
        row['threshold']=round(threshold,3)
        row['z']=round((changes[f]-mid)/max(mad,1.75),2)
        candidates=[k for k in range(f-1,f+5) if k in changes and changes[k]>4 and changes[k]-mid>=threshold]
        if not candidates:return
        row['first']=candidates[0]
        row['strongest']=max(candidates,key=changes.get)
        row['size']=round(changes[candidates[0]],3)
        row['strength']=round((changes[candidates[0]]-mid)/max(mad,1.75),2)

    def finish(self):
        result={}
        for key,rows in self.records.items():
            for r in rows:self.detect(r)
            known=[r for r in rows if 'threshold' in r]
            detected=[r for r in known if r['first'] is not None]
            # Adjacent letters in a defocused sign can occupy the very same
            # patch. Treat overlapping detections as one independent sample,
            # retaining the strongest response rather than the longest word.
            votes=[]
            for r in sorted(detected,key=lambda a:-a['strength']):
                x,y,rad=r['samples'][r['frame']][2:]
                if any((x-a)**2+(y-b)**2<max(rad,r0)**2 for a,b,r0,_ in votes):continue
                votes.append((x,y,rad,r))
            unique=[p[3] for p in votes]
            counts=Counter(r['first'] for r in unique)
            winner=None
            if counts:
                # Vote for the frame with most first responses. Break ties
                # using the sum of clipped strengths, then the earlier time.
                winner=max(counts,key=lambda f:(counts[f],sum(min(15,r['strength']) for r in unique if r['first']==f),-f))
            clear=winner is not None and (counts[winner]>=2 or any(r['strength']>=5 or r['size']>=55
                for r in unique if r['first']==winner))
            result[key]=dict(lamps=len(rows),projected=sum(int(r['in_frame']) for r in rows),
                tested=len(known),detected=len(detected),nonoverlapping=len(unique),votes=dict(counts),first_vote=winner,clear=bool(clear))
        return dict(summary=result,tracks=self.records,
            method='Motion-compensated 40% patch mean, 60% brightest-decile mean. Signed step > 4, exceeding both 6 (40 if little history) and 3.4 robust sigma above preceding trend. Without any prior paired differences require a 96-point rise and at least 80 still held in the following frame. First crossing between -1 and +4 frames. Subject to occlusion, shared light, flicker, and camera movement.')
