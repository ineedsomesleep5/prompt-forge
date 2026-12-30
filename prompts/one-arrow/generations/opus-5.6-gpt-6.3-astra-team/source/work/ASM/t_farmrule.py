"""the scheduling loop of farm_new.py with fake workers and fake renders: which sections run together over time"""
import sys,os,json,time,types,tempfile,shutil; R=tempfile.mkdtemp(dir='work/ASM'); os.environ['FARM_R']=os.path.abspath(R)
src=open('work/ASM/farm_new.py',encoding='utf-8').read().replace('HERE = os.path.dirname(os.path.abspath(__file__))','HERE = os.path.abspath("render")').split('if __name__ ==')[0]
F=types.ModuleType('farm'); F.__file__=os.path.abspath('render/farm.py'); exec(compile(src,'farm','exec'),F.__dict__); D={}; pairs=set(); clock=[0]
class W(F.Worker):
    def start(w,s,m,a): w.s=s; w.p=1; w.m=m
    def poll(w):
        if w.p:
            left=[f for f in F.used(w.s) if f not in D[w.s]]; D[w.s]|=set(left[:{'R04':10,'R03':14}.get(w.s,25)])
            if len(D[w.s])==len(F.used(w.s)): w.p=None
F.Worker=W; F.done=lambda s: D.setdefault(s,set()); F.lock_in=lambda s,a:{'rev':1,'fail':{}}; F.say=lambda t: print('  ',t) if 'DONE' in t else None
json.dump({s:{'rev':1} for s in F.ALL},open(os.path.join(R,'APPROVED.json'),'w')); json.dump({'procs':2,'stop_when_done':True,'order':['R07','R08','R09','R10','R11','R06','R01','R02','R03','R04','R05']},open(os.path.join(R,'farm.json'),'w'))
import builtins; L=[]
def sl(x):
    if x==2:
        import gc; ws=[o for o in gc.get_objects() if isinstance(o,W)]; run=tuple(sorted(w.s for w in ws if w.p)); L.append(run)
        if len(L)>400: raise SystemExit('endless')
F.time=types.SimpleNamespace(**{k:getattr(time,k) for k in ('time','strftime')},sleep=sl); F.run()
u=[]; [u.append(x) for x in L if not u or u[-1]!=x]; print('ran together:',u); H={'R03','R04','R05'}; print('two heavy at once:',any(sum(s in H for s in x)>1 for x in L)); shutil.rmtree(R,ignore_errors=True)
