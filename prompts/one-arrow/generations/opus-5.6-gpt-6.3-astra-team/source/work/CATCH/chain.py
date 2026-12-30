"""whole rebuild in one Blender: eye, hand, samurai, far version"""
import sys, os, time, runpy, traceback
ROOT=os.getcwd(); LOG=open('work/CATCH/tmp/chain.log','w',buffering=1); sys.stdout=LOG; sys.stderr=LOG
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['eye','hand','sam','far']
for s in [dict(eye='work/CATCH/eye.py',hand='work/CATCH/hand/build.py',sam='work/CATCH/build_sam.py',far='work/CATCH/far.py')[q] for q in A]:
    t=time.time(); sys.path[:]=[p for p in sys.path if not (p in ('core','beats') or p.startswith('work') or 'one-arrow' in p.replace('\\','/'))]
    for k,m in list(sys.modules.items()):
        f=(getattr(m,'__file__',None) or '').replace('\\','/')
        if 'one-arrow' in f and '/venv/' not in f or f.startswith(('core/','work/')): del sys.modules[k]
    sys.argv=['blender','--python',s]
    try: runpy.run_path(s,run_name='__main__'); print('CHAINSTEP OK',s,round(time.time()-t,1),flush=True)
    except BaseException: traceback.print_exc(); print('CHAINSTEP FAILED',s,flush=True); break
