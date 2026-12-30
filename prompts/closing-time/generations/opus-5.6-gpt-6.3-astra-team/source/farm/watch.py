"""Grade and audit every arriving image, including out-of-order arrivals and replacements.
python farm/watch.py --source frames/raw --out frames/final --frames 1-1440 --ext exr --follow
For already display-referred test PNGs use --ext png --mode display. The release defaults require LIGHT grade.
"""
from imaging import *
import argparse,importlib,traceback
class FrameWatch:
    def __init__(self,args):
        self.args=args
        self.src=local(args.source);self.out=local(args.out)
        self.frames=frange(args.frames)
        self.derived={}
        if self.src==ROOT/'frames'/'raw' and self.out==ROOT/'frames'/'final':
            for f in self.frames:
                receipt=framefile(ROOT/'frames'/'adjustments',f,'json')
                if not receipt.is_file():continue
                r=json.loads(receipt.read_text('utf8'))
                work=local(ROOT/'frames'/'adjust'/r['name'])
                adj=framefile(work/'adjusted',f,'exr')
                if not r['approval'] or r['original']!=digest(framefile(self.src,f,'exr')) or r['adjusted']!=digest(adj):
                    raise ValueError(f'Stale correction f{f}')
                self.derived[f]=adj
        self.out.mkdir(exist_ok=True,parents=True)
        self.state=local(args.report) if args.report else self.out/'qc.json'
        if self.out==self.src:raise ValueError('never overwrite source frames')
        self.shape=(args.height,args.width,3);self.events=event_map()
        self.rows={};self.seen={};self.errors={};self.grids={}
        self.air_frames=set(frange(args.air_frames)) if getattr(args,'air_frames',None) else set()
        self.air=local(getattr(args,'air','frames/air'))
        self.grade=None
        self.recipe=None
        if args.mode=='light':
            if args.ext!='exr':raise ValueError('scene-linear grade requires EXR')
            if getattr(args,'recipe',None):
                from recipe import load_recipe
                self.grade=load_recipe(args.recipe)
                self.recipe=digest(local(args.recipe)/'recipe.json')
            else:self.grade=importlib.import_module('grade').grade
        if getattr(args,'resume',False) and self.state.is_file():
            if self.grade and not self.recipe:raise ValueError('resume requires sealed recipe')
            report=json.loads(self.state.read_text('utf8'))
            if report.get('recipe')!=self.recipe or report.get('grain')!=args.grain or report.get('mode')!=args.mode:raise ValueError('incompatible previous grade')
            for f in self.frames:
                row=report['rows'].get(str(f));src=self.derived.get(f,framefile(self.src,f,args.ext));target=framefile(self.out,f)
                if not row or not target.is_file() or not src.is_file():continue
                if f in self.air_frames:
                    air=framefile(self.air,f,'exr')
                    if not air.is_file() or digest(air)!=row.get('air_sha256'):continue
                elif row.get('air_sha256'):continue
                if digest(src)!=row['input_sha256'] or digest(target)!=row['output_sha256']:continue
                self.rows[f]=row;self.seen[f]=self.signature(f,src)
                self.grids[f]=summary(read(target))[1]
            print('VERIFIED',len(self.rows),'previous frames',flush=True)
    def signature(self,f,inp):
        st=inp.stat()
        if f not in self.air_frames:return (st.st_mtime_ns,st.st_size)
        a=framefile(self.air,f,'exr').stat()
        return (st.st_mtime_ns,st.st_size,a.st_mtime_ns,a.st_size)
    def process(self,f,inp):
        src=read_main(inp,self.grade) if self.grade else read(inp)
        mist=getattr(src,'mist',None)
        if src.shape!=self.shape:raise ValueError(f'bad dimensions {src.shape}, expected {self.shape}')
        if self.args.mode=='display':
            if src.dtype not in [np.uint8,np.uint16]:raise ValueError('display mode requires 8/16-bit file')
            rgb=src if src.dtype==np.uint8 else np.rint(src/257.).astype(np.uint8)
        else:
            if src.dtype.kind=='f' and src.max()<.00001:raise ValueError('blank linear image')
            if f in self.air_frames:
                air=framefile(self.air,f,'exr')
                air_rgb=read(air)
                if air_rgb.shape!=src.shape:raise ValueError('air pass is not native size')
                del air_rgb
                src=self.grade.__globals__['add_air'](src,str(air),f)
                if mist is not None and not np.array_equal(getattr(src,'mist',None),mist):raise ValueError('Distance channel lost during air composite')
            rgb=self.grade(src,f)
        if rgb.dtype!=np.uint8 or rgb.shape!=self.shape:raise ValueError(f'bad grade {rgb.shape} {rgb.dtype}')
        vals,grid=summary(rgb)
        if vals['mean']<1.2 or vals['peak']<10:raise ValueError('effectively black '+str(vals))
        if vals['mean']>253:raise ValueError('effectively white '+str(vals))
        target=framefile(self.out,f)
        final=grain(rgb,f,self.args.grain)
        png(target,final,self.args.compression)
        self.grids[f]=grid
        self.rows[f]={**vals,'input_sha256':digest(inp),'output_sha256':digest(target)}
        if mist is not None:self.rows[f]['mist']=[round(float(mist.min()),5),round(float(mist.max()),5)]
        if f in self.air_frames:self.rows[f]['air_sha256']=digest(framefile(self.air,f,'exr'))
        self.errors.pop(f,None)
        for j in [f,f+1]:
            if j in self.grids and j-1 in self.grids:
                t=transition(self.grids[j-1],self.grids[j])
                self.rows[j].update(t)
                self.rows[j]['cue']=self.events.get(j,[]) if abs(t['jump'])>6 or t['mae']>20 else []
    def check(self):
        start=time.monotonic();changed=[]
        for f in self.frames:
            path=self.derived.get(f,framefile(self.src,f,self.args.ext))
            try:
                sig=self.signature(f,path)
            except FileNotFoundError:
                if f in self.seen:self.seen.pop(f);self.rows.pop(f,None);self.grids.pop(f,None);changed.append(f)
                continue
            if self.seen.get(f)==sig and (f in self.errors or framefile(self.out,f).is_file()):continue
            self.seen[f]=sig;changed.append(f)
            try:self.process(f,path)
            except Exception as exc:
                self.errors[f]=f'{type(exc).__name__}: {exc}'
                self.rows.pop(f,None);self.grids.pop(f,None)
                print('FRAME ERROR',f,self.errors[f],flush=True)
            if len(changed)%16==0:self.report()
        if changed:print('QA',spans(changed),round(time.monotonic()-start,3),'s',flush=True)
        return bool(changed)
    def report(self):
        missing=set(self.frames)-self.rows.keys()
        jumps=[f for f,r in self.rows.items() if (abs(r.get('jump',0))>=9 or r.get('mae',0)>35) and not r.get('cue')]
        out={'time':utc(),'frames':self.args.frames,'done':len(self.rows),'missing':spans(missing),
             'errors':self.errors,'unexpected_jumps':sorted(jumps),'exact_duplicates':[f for f,r in self.rows.items() if r.get('mae')==0],
             'changes':flashes(self.rows),'air':spans(self.air_frames),'recipe':self.recipe,'mode':self.args.mode,'grain':self.args.grain,
             'rows':dict(sorted(self.rows.items()))}
        jsonfile(self.state,out)
        return out
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',default='frames/raw');p.add_argument('--out',default='frames/final')
    p.add_argument('--air',default='frames/air');p.add_argument('--air-frames')
    p.add_argument('--recipe');p.add_argument('--resume',action='store_true')
    p.add_argument('--report');p.add_argument('--frames',default=f'{FSTART}-{FEND}')
    p.add_argument('--ext',choices=('exr','png'),default='exr')
    p.add_argument('--mode',choices=('light','display'),default='light')
    p.add_argument('--width',type=int,default=WIDTH);p.add_argument('--height',type=int,default=HEIGHT)
    p.add_argument('--grain',type=float,default=None);p.add_argument('--compression',type=int,default=1)
    p.add_argument('--follow',action='store_true');p.add_argument('--idle',type=int,default=1800)
    args=p.parse_args()
    if args.grain is None:args.grain=0 if args.mode=='light' else 1.38
    w=FrameWatch(args);last=time.monotonic();first=True
    while True:
        changed=w.check()
        if first or changed:
            first=False;last=time.monotonic();out=w.report()
            print('STATE',out['done'],'of',len(w.frames),'errors',len(out['errors']),'jumps',spans(out['unexpected_jumps']),flush=True)
        if not args.follow or not out['missing'] or time.monotonic()-last>args.idle:break
        time.sleep(3.5)
    return int(bool(out['missing']))
if __name__=='__main__':sys.exit(main())
