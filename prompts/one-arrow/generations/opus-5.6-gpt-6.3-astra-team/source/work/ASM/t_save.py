"""test of save_scene in film_new.py: POSE only, R04"""
import sys,time; sys.path.insert(0,'core'); import importlib.util, film as F0; from common import *
sp=importlib.util.spec_from_file_location('film_new',P('work/ASM/film_new.py')); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
S=F0.build([322,413],(322,413),only=["POSE"]); s=S.scene; F0.settings(S,96,1,final=True); F0.fmt(s,'exr'); t=time.time(); m.save_scene(S,'T_POSE'); print(f'SAVE took {time.time()-t:.1f} s; libs now',[l.filepath for l in bpy.data.libraries][:3])
