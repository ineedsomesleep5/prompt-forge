"""Audit every adjacent pair for unexplained steps, including all section joins.
Reproject the previous frame onto the next using dense flow. No rendering or film modification.
"""
from imaging import *
import argparse, math,csv,io
VISUAL={'tube','crt','neon','sign','bank','bank_off','halogen','cabinet','mercury','bulb','pendant','led','chase','flash','arrow','strip'}
def cues(path,visual=True):
    d=json.loads(path.read_text('utf-8-sig'));out={}
    for row in d['events']:
        if visual and row['type'] not in VISUAL:continue
        for edge in ('frame','end'):
            if not row.get(edge):continue
            pos=int(row[edge])
            for f in range(pos-1,pos+2):
                out.setdefault(f,[]).append(f"{row['id']} {edge} {pos}")
    return out
def percentile(diff,p):
    hist=cv2.calcHist([diff],[0],None,[256],[0,256]).ravel()
    return int(np.searchsorted(np.cumsum(hist),math.ceil(p*diff.size)))
class Pair:
    def __init__(self,hw,maxwidth=576):
        self.h,self.w=hw
        w=min(self.w,maxwidth);h=round(self.h*w/self.w)
        self.grid=(w,h);self.ratio=np.float32([self.w/w,self.h/h])
        self.x=np.arange(self.w,dtype=np.float32)[None,:]
        self.y=np.arange(self.h,dtype=np.float32)[:,None]
        self.flow=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
        self.flow.setUseSpatialPropagation(True)
    def small(self,frame):
        return cv2.resize(frame,self.grid,interpolation=cv2.INTER_AREA)
    def delta(self,prev,current,a,b):
        flow=self.flow.calc(b,a,None)
        flow*=self.ratio
        field=cv2.resize(flow,(self.w,self.h),interpolation=cv2.INTER_LINEAR)
        dx=field[...,0];dy=field[...,1];dx+=self.x;dy+=self.y
        ok=(dx>=1)&(dx<self.w-2)&(dy>=1)&(dy<self.h-2)
        projected=cv2.remap(prev,field,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        d=cv2.absdiff(current,projected)[ok]
        if not len(d):raise ValueError('no camera overlap')
        return {'mean':round(float(d.mean()),4),'p999':percentile(d,.999),
                'raw_mean':round(float(cv2.absdiff(prev,current).mean()),4),'overlap':round(float(ok.mean()),4)}
def assess(rows):
    # Median of 24 surrounding transitions with a four-frame gap around the candidate.
    for field,floor in [('mean',.65),('p999',15)]:
        v=np.array([row[field] for row in rows])
        for i,x in enumerate(v):
            peers=np.r_[v[max(0,i-14):max(0,i-2)],v[i+3:i+15]]
            if not peers.size:peers=v
            baseline=np.median(peers);mad=np.median(abs(peers-baseline))*1.4826
            above=(x-baseline)/max(floor,4.5*mad)
            rows[i][field+'_base']=round(float(baseline),3)
            rows[i][field+'_score']=round(float(above),3)
    for row in rows:
        row['join_peak']=bool(row['join'] and any(row[k]>max(row[k+'_base']*1.35,row[k+'_base']+floor) for k,floor in (('mean',.65),('p999',15))))
        row['spike']=max(row['mean_score'],row['p999_score'])>1.0 or row['join_peak']
    return rows
def chart(dest,rows,sections):
    W,H=1710,817
    im=np.full((H,W,3),(17,24,32),np.uint8)
    label=lambda text,x,y,scale=.48,color=(183,197,205):cv2.putText(im,str(text),(int(x),int(y)),cv2.FONT_HERSHEY_SIMPLEX,scale,color,1,cv2.LINE_AA)
    label('CLOSING TIME    /    frame-to-frame luma changes after motion compensation',65,43,.76,(247,243,233))
    label('One marker per detected spike.  Amber = no matching light cue.   Grey = light cue.   Vertical lines = section boundaries.',65,69)
    px=lambda f:80+round((W-128)*(f-1)/(FEND-1))
    for k,name,top,ymax in [('mean','Mean absolute change',126,max(5,math.ceil(max(r['mean'] for r in rows)))),('p999','99.9th percentile',476,255)]:
        label(name+'    /    8-bit luma',80,top-18,.54,(230,233,234))
        for j in range(5):
            y=top+60*j
            cv2.line(im,(80,y),(W-48,y),(50,63,75))
            label(f'{(1-j/4)*ymax:.1f}',22,y+4,.4)
        for zone,s in sections.items():
            x=px(s['first'])
            cv2.line(im,(x,top),(x,top+240),(98,116,130))
            label(zone+' '+str(s['first']),x+5,top+258,.43)
        py=lambda y:top+240-round(240*y/ymax)
        points=np.array([(px(r['frame']),py(r[k])) for r in rows],np.int32)
        cv2.polylines(im,[points],False,(90,208,194),1,cv2.LINE_AA)
        for r in rows:
            if r[k+'_score']<=1 and not (r['join_peak'] and r[k]>r[k+'_base']*1.35):continue
            cv2.circle(im,(px(r['frame']),py(r[k])),3,(167,176,189) if r['cue'] else (250,158,63),-1,cv2.LINE_AA)
    label('Display luma | previous frame warped to current frame | excluded newly exposed outside borders',80,790,.46)
    png(dest/'curve.png',im)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('source');p.add_argument('dest')
    p.add_argument('--events',default='common/events.json')
    p.add_argument('--frames',default=f'{FSTART}-{FEND}')
    p.add_argument('--width',type=int,default=576,help='optical flow field width only, residuals computed at input resolution')
    p.add_argument('--follow',action='store_true')
    p.add_argument('--idle',type=int,default=3600)
    p.add_argument('--resume',action='store_true')
    a=p.parse_args();source=local(a.source);dest=local(a.dest);dest.mkdir(parents=True,exist_ok=True)
    ev=cues(local(a.events));all_ev=cues(local(a.events),False);fs=frange(a.frames)
    import boundaries
    sections=boundaries.sections()
    joins={s['first']:k for k,s in sections.items() if s['first']>FSTART}
    cache=dest/'pairs.json';rows={};prev=None;last=-1;reader=None
    if a.resume and cache.exists():
        data=json.loads(cache.read_text('utf8'))
        if data['width']==a.width and data['source']==str(source):
            rows={int(k):v for k,v in data['rows'].items()}
    def save():jsonfile(cache,{'width':a.width,'source':str(source),'rows':rows})
    def sig(path):
        s=path.stat();return [s.st_size,s.st_mtime_ns]
    start=time.monotonic();changed=start
    while True:
        pending=[];n=0;last=-1
        for f in fs:
            if f-1 not in fs:continue
            p0=framefile(source,f-1);p1=framefile(source,f)
            try:token=sig(p0)+sig(p1)
            except FileNotFoundError:pending.append(f);rows.pop(f,None);continue
            if rows.get(f,{}).get('signature')==token:continue
            def gray(path):
                pix=read(path)
                if pix.dtype!=np.uint8:raise ValueError(str(path))
                return cv2.transform(pix,np.float32([[.2126,.7152,.0722]]))
            current=gray(p1)
            if reader is None:reader=Pair(current.shape,a.width)
            if f-1!=last:prev=gray(p0);small_prev=reader.small(prev)
            small=reader.small(current)
            rows[f]={'frame':f,**reader.delta(prev,current,small_prev,small),'signature':token}
            prev=current;small_prev=small;last=f;n+=1
            if n%120==0:save();print('PAIRS',len(rows),'elapsed',round(time.monotonic()-start,1),flush=True)
        if n:changed=time.monotonic();save()
        if not pending or not a.follow or time.monotonic()-changed>a.idle:break
        time.sleep(5)
    items=[{**rows[f],'cue':ev.get(f,[]),'events':all_ev.get(f,[]),'join':joins.get(f,'')} for f in sorted(rows) if f in fs]
    if not items:raise ValueError('No complete pairs')
    for r in items:r.pop('signature',None)
    assess(items);chart(dest,items,sections)
    unmatched=[r for r in items if r['spike'] and not r['cue']]
    out={'time':utc(),'source':str(source),'events_hash':digest(local(a.events)),'pairs':len(items),'missing':spans(pending),
         'spike_frames':[r['frame'] for r in items if r['spike']],'unmatched':[r['frame'] for r in unmatched],'without_any_event':[r['frame'] for r in unmatched if not r['events']],'items':items}
    jsonfile(dest/'changes.json',out)
    s=io.StringIO();w=csv.DictWriter(s,fieldnames=list(items[0]));w.writeheader();w.writerows(items);write(dest/'changes.csv',s.getvalue())
    def table(selected):
        header=['| Frame | Join into | Mean | p99.9 | Local mean | Local p99.9 | Light cues |','|---:|---|---:|---:|---:|---:|---|']
        return '\n'.join(header+[f"| {r['frame']} | {r['join']} | {r['mean']:.3f} | {r['p999']} | {r['mean_base']:.3f} | {r['p999_base']:.1f} | {', '.join(r['cue'])} |" for r in selected])
    write(dest/'CHECK.md',f"""# Continuous shot checks

{len(items)} adjacent frame pairs, missing {spans(pending) or 'none'}. Measured the supplied picture at its native size in 8-bit display luma. Dense backward optical flow at up to {a.width} pixels wide estimates camera motion. The previous frame is reprojected to the current frame for measurement only. New borders are excluded. Parallax, object motion, reflections, focus changes and occlusions can remain.

The comparison uses the surrounding 24 transitions, omitting two either side. A peak must exceed 4.5 scaled median absolute deviations above the local median and differ by more than 0.65 mean luma or 15 at the 99.9th percentile. A join is additionally flagged when it beats either local median by 35% and clears the respective absolute minimum. Light cues count within one frame of a start or end. A matched cue can coincide with a seam. All joins still need visual review.

## Section joins

{table([r for r in items if r['join']])}

## Spikes with no matching event of any kind

{', '.join(str(r['frame']) for r in unmatched if not r['events']) or 'None'}

## All {len(unmatched)} spikes with no matching light cue

{table(unmatched)}

## All detected peaks with matching light cues

{table([r for r in items if r['spike'] and r['cue']])}
""")
    print('DONE',len(items),'unmatched',len(unmatched),'joins',[(r['frame'],r['mean'],r['p999']) for r in items if r['join']],'elapsed',round(time.monotonic()-start,1),flush=True)
    return int(bool(pending))
if __name__=='__main__':sys.exit(main())
